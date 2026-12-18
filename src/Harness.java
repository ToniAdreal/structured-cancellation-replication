import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

/**
 * SCP cancellation harness. One JVM process per (scenario, mechanism, JDK) cell.
 * Usage: Harness <scenario S0..S4> <mechanism A|B|C> <reps> <outCsv> <jdkLabel>
 * Contract: EXPERIMENT_CONTRACT.md (frozen 2026-12-19 01:01 CST).
 */
public class Harness {
    static final long BASE_SEED = 20261219L;
    static final long WINDOW_MS = 2000;
    static final long LEAK_GRACE_MS = 500;
    static final long WATCHDOG_MS = 15000;
    static final int WARMUP = 5;

    static long now() { return System.nanoTime(); }
    static double ms(long nanos) { return nanos / 1_000_000.0; }

    static class Probe {
        final AtomicLong cleanupEntry = new AtomicLong(0);
        final AtomicLong terminatedAt = new AtomicLong(0);
        final AtomicBoolean interruptObserved = new AtomicBoolean(false);
        final AtomicBoolean interruptPending = new AtomicBoolean(false);
    }

    static class Ctx {
        final AtomicLong tFail = new AtomicLong(0);
        final List<Probe> siblings = Collections.synchronizedList(new ArrayList<>());
        final List<ExecutorService> executors = Collections.synchronizedList(new ArrayList<>());
        final AtomicLong detectAt = new AtomicLong(0);
        Probe newSibling() { Probe p = new Probe(); siblings.add(p); return p; }
        void register(ExecutorService e) { executors.add(e); }
        void harnessCleanup() {
            for (ExecutorService e : executors) { try { e.shutdownNow(); } catch (Throwable ignored) {} }
            for (ExecutorService e : executors) {
                try { e.awaitTermination(5, TimeUnit.SECONDS); } catch (InterruptedException ie) { Thread.currentThread().interrupt(); }
            }
        }
    }

    // ---------- worker bodies ----------

    static void cleanupPhase(long cleanupMs) {
        if (cleanupMs <= 5) {
            try { Thread.sleep(cleanupMs); } catch (InterruptedException ignored) { /* cleanup completes regardless */ }
        } else {
            long end = now() + cleanupMs * 1_000_000L;
            while (now() < end) {
                try { Thread.sleep(Math.max(1, (end - now()) / 1_000_000L)); }
                catch (InterruptedException ignored) { /* uninterruptible cleanup: keep waiting */ }
            }
        }
    }

    static Callable<Void> failer(Ctx ctx, long failDelayMs) {
        return () -> {
            Thread.sleep(failDelayMs);
            ctx.tFail.set(now());
            throw new RuntimeException("injected failure");
        };
    }

    /** Interruptible worker: sleeps in 10 ms slices up to naturalMs; interrupt -> cleanup. */
    static Callable<Void> interruptibleWorker(Ctx ctx, long startDelayMs, long naturalMs, long cleanupMs) {
        Probe probe = ctx.newSibling();
        return () -> {
            try {
                if (startDelayMs > 0) Thread.sleep(startDelayMs);
                long end = now() + naturalMs * 1_000_000L;
                while (now() < end) {
                    Thread.sleep(10);
                }
            } catch (InterruptedException ie) {
                probe.interruptObserved.set(true);
            } finally {
                probe.cleanupEntry.set(now());
                cleanupPhase(cleanupMs);
                probe.terminatedAt.set(now());
            }
            return null;
        };
    }

    /** Busy worker ignoring interrupts for busyMs, then cleanup. */
    static Callable<Void> busyWorker(Ctx ctx, long busyMs, long cleanupMs) {
        Probe probe = ctx.newSibling();
        return () -> {
            long end = now() + busyMs * 1_000_000L;
            long acc = 0;
            while (now() < end) {
                acc += (acc * 31 + 7) % 1000003; // busy work, never checks interrupt flag
            }
            if (acc == Long.MIN_VALUE) System.out.print(""); // defeat dead-code elimination
            probe.interruptPending.set(Thread.currentThread().isInterrupted());
            probe.cleanupEntry.set(now());
            cleanupPhase(cleanupMs);
            probe.terminatedAt.set(now());
            return null;
        };
    }

    // ---------- mechanism runners ----------

    /** B: explicit cancel(true) + awaitTermination. Returns tClose nanos.
     *  If propagate, rethrows the subtask failure after cleanup (nested branches). */
    static long runB(Ctx ctx, List<Callable<Void>> tasks, boolean propagate) throws Exception {
        ExecutorService exec = Executors.newVirtualThreadPerTaskExecutor();
        ctx.register(exec);
        CompletionService<Void> cs = new ExecutorCompletionService<>(exec);
        List<Future<Void>> futures = new ArrayList<>();
        for (Callable<Void> t : tasks) futures.add(cs.submit(t));
        Throwable firstCause = null;
        try {
            int remaining = tasks.size();
            boolean failed = false;
            while (remaining > 0 && !failed) {
                Future<Void> done = cs.take();
                remaining--;
                try { done.get(); }
                catch (ExecutionException ee) { failed = true; firstCause = ee.getCause(); ctx.detectAt.compareAndSet(0, now()); }
            }
            if (failed) {
                for (Future<Void> f : futures) f.cancel(true);
            }
        } catch (InterruptedException ie) {
            // outer cancellation (nested S4): propagate to inner futures, wait for cleanup
            for (Future<Void> f : futures) f.cancel(true);
            exec.shutdown();
            exec.awaitTermination(10, TimeUnit.SECONDS);
            throw ie;
        }
        exec.shutdown();
        exec.awaitTermination(10, TimeUnit.SECONDS);
        long tClose = now();
        if (propagate && firstCause != null) throw new ExecutionException(firstCause);
        return tClose;
    }

    /** C: collect-only. Detect failure, wait out the observation window, return tClose = tFail + WINDOW.
     *  If propagate, rethrows the subtask failure after the window (nested branches). */
    static long runC(Ctx ctx, List<Callable<Void>> tasks, boolean propagate) throws Exception {
        ExecutorService exec = Executors.newVirtualThreadPerTaskExecutor();
        ctx.register(exec);
        CompletionService<Void> cs = new ExecutorCompletionService<>(exec);
        for (Callable<Void> t : tasks) cs.submit(t);
        int remaining = tasks.size();
        boolean failed = false;
        Throwable firstCause = null;
        while (remaining > 0 && !failed) {
            Future<Void> done = cs.take();
            remaining--;
            try { done.get(); }
            catch (ExecutionException ee) { failed = true; firstCause = ee.getCause(); ctx.detectAt.compareAndSet(0, now()); }
        }
        long tFail = ctx.tFail.get();
        long tClose = tFail + WINDOW_MS * 1_000_000L;
        long wait = tClose - now();
        if (wait > 0) Thread.sleep(wait / 1_000_000L);
        if (propagate && firstCause != null) throw new ExecutionException(firstCause);
        return tClose;
    }

    /** A: structured scope via version-specific AImpl. Returns tClose nanos.
     *  Top level swallows the injected failure (the experiment trigger);
     *  nested branches (propagate) rethrow it so the outer scope cancels siblings. */
    static long runA(Ctx ctx, List<Callable<Void>> tasks, boolean propagate) throws Exception {
        AtomicLong tClose = new AtomicLong(0);
        try {
            AImpl.run(tasks, tClose);
        } catch (Exception e) {
            if (tClose.get() == 0) tClose.set(now());
            if (propagate || !isInjected(e)) throw e;
        }
        return tClose.get();
    }

    static boolean isInjected(Throwable t) {
        while (t != null) {
            if (t.getMessage() != null && t.getMessage().contains("injected failure")) return true;
            t = t.getCause();
        }
        return false;
    }

    static long runMechanism(String mech, Ctx ctx, List<Callable<Void>> tasks, boolean propagate) throws Exception {
        switch (mech) {
            case "A": return runA(ctx, tasks, propagate);
            case "B": return runB(ctx, tasks, propagate);
            case "C": return runC(ctx, tasks, propagate);
            default: throw new IllegalArgumentException("mechanism " + mech);
        }
    }

    // ---------- scenario builders ----------

    static List<Callable<Void>> buildScenario(String scenario, String mech, Ctx ctx, Random rnd) {
        long failDelay = 50 + (rnd.nextInt(21) - 10);
        long natural = Math.round(4000 * (0.95 + 0.10 * rnd.nextDouble()));
        List<Callable<Void>> tasks = new ArrayList<>();
        switch (scenario) {
            case "S0": {
                tasks.add(failer(ctx, failDelay));
                for (int i = 0; i < 3; i++) tasks.add(interruptibleWorker(ctx, 0, natural, 5));
                break;
            }
            case "S1": {
                tasks.add(failer(ctx, failDelay));
                for (int i = 0; i < 15; i++) tasks.add(interruptibleWorker(ctx, rnd.nextInt(31), natural, 5));
                break;
            }
            case "S2": {
                tasks.add(failer(ctx, failDelay));
                for (int i = 0; i < 5; i++) tasks.add(busyWorker(ctx, 1500, 5));
                break;
            }
            case "S3": {
                tasks.add(failer(ctx, failDelay));
                for (int i = 0; i < 5; i++) tasks.add(interruptibleWorker(ctx, 0, natural, 300));
                break;
            }
            case "S4": {
                // 3 branches x 3 leaves; branch 2 (index 1) leaf 0 is the failer.
                for (int b = 0; b < 3; b++) {
                    final int branch = b;
                    List<Callable<Void>> leaves = new ArrayList<>();
                    for (int l = 0; l < 3; l++) {
                        if (branch == 1 && l == 0) leaves.add(failer(ctx, failDelay));
                        else leaves.add(interruptibleWorker(ctx, 0, natural, 5));
                    }
                    tasks.add(() -> {
                        runMechanism(mech, ctx, leaves, true);
                        return null;
                    });
                }
                break;
            }
            default: throw new IllegalArgumentException("scenario " + scenario);
        }
        return tasks;
    }

    // ---------- one repetition ----------

    static String runRep(String scenario, String mech, int rep, String jdkLabel, String jdkVersion) {
        long seed = BASE_SEED + rep;
        Random rnd = new Random(seed);
        Ctx ctx = new Ctx();
        List<Callable<Void>> tasks = buildScenario(scenario, mech, ctx, rnd);
        int nSiblings = ctx.siblings.size();

        AtomicLong tCloseBox = new AtomicLong(0);
        AtomicReference<Throwable> err = new AtomicReference<>(null);
        Thread runner = new Thread(() -> {
            try { tCloseBox.set(runMechanism(mech, ctx, tasks, false)); }
            catch (Throwable t) { err.set(t); if (tCloseBox.get() == 0) tCloseBox.set(now()); }
        }, "rep-runner");
        runner.setDaemon(true);
        runner.start();
        boolean timeout = false;
        try {
            runner.join(WATCHDOG_MS);
            if (runner.isAlive()) {
                timeout = true;
                runner.interrupt();
                ctx.harnessCleanup();
                runner.join(5000);
            }
        } catch (InterruptedException ie) {
            Thread.currentThread().interrupt();
        }
        long tClose = tCloseBox.get();
        long tFail = ctx.tFail.get();

        // leaked: siblings not terminated at tClose + grace
        if (!timeout && tClose > 0) {
            long leakAt = tClose + LEAK_GRACE_MS * 1_000_000L;
            long wait = leakAt - now();
            if (wait > 0) {
                try { Thread.sleep(wait / 1_000_000L); } catch (InterruptedException ie) { Thread.currentThread().interrupt(); }
            }
        }
        int leaked = 0;
        for (Probe p : ctx.siblings) if (p.terminatedAt.get() == 0) leaked++;

        boolean cleanupCancel = mech.equals("C") || timeout;
        if (cleanupCancel) ctx.harnessCleanup();

        // metrics
        String notes = "";
        if (timeout) notes = "watchdog_timeout";
        else if (err.get() != null && !isInjected(err.get())) notes = "runner_error:" + err.get().getClass().getSimpleName();

        int termInWindow = 0, cancelEffective = 0;
        long maxCleanupEntry = 0;
        boolean allCleanupInWindow = tFail > 0;
        long windowEnd = tFail + WINDOW_MS * 1_000_000L;
        for (Probe p : ctx.siblings) {
            long term = p.terminatedAt.get();
            if (term > 0 && term <= windowEnd) termInWindow++;
            if (term > 0 && term <= windowEnd && p.interruptObserved.get()) cancelEffective++;
            long ce = p.cleanupEntry.get();
            if (ce == 0 || ce > windowEnd) allCleanupInWindow = false;
            if (ce > maxCleanupEntry) maxCleanupEntry = ce;
        }
        String cancelLatency = "NaN", cleanupTime = "NaN", totalClose = "NaN", detectLatency = "NaN", maxCleanupOffset = "-1";
        if (tFail > 0 && tClose > 0) {
            totalClose = String.format(Locale.ROOT, "%.3f", ms(tClose - tFail));
            if (maxCleanupEntry > 0) maxCleanupOffset = String.format(Locale.ROOT, "%.3f", ms(maxCleanupEntry - tFail));
            if (allCleanupInWindow) {
                cancelLatency = String.format(Locale.ROOT, "%.3f", ms(maxCleanupEntry - tFail));
                cleanupTime = String.format(Locale.ROOT, "%.3f", ms(tClose - maxCleanupEntry));
            }
            if (ctx.detectAt.get() > 0) detectLatency = String.format(Locale.ROOT, "%.3f", ms(ctx.detectAt.get() - tFail));
        }
        if (timeout) { cancelLatency = "NaN"; cleanupTime = "NaN"; totalClose = "NaN"; }

        return String.join(",",
            scenario, mech, jdkLabel, jdkVersion, String.valueOf(rep), String.valueOf(seed),
            String.valueOf(nSiblings), String.valueOf(termInWindow), String.valueOf(nSiblings),
            String.valueOf(cancelEffective), String.valueOf(leaked),
            cancelLatency, cleanupTime, totalClose, detectLatency, maxCleanupOffset,
            String.valueOf(cleanupCancel), String.valueOf(timeout), notes);
    }

    public static void main(String[] args) throws Exception {
        String scenario = args[0], mech = args[1];
        int reps = Integer.parseInt(args[2]);
        Path out = Paths.get(args[3]);
        String jdkLabel = args[4];
        String jdkVersion = System.getProperty("java.version");
        Files.createDirectories(out.toAbsolutePath().getParent());
        try (BufferedWriter w = Files.newBufferedWriter(out)) {
            w.write("scenario,mechanism,jdk_major,jdk_version,rep,seed,n_siblings,term_in_window_n,term_in_window_d,cancel_effective_n,leaked,cancel_latency_ms,cleanup_time_ms,total_close_ms,detect_latency_ms,max_cleanup_offset_ms,cleanup_cancel,timeout,notes\n");
            w.flush();
            for (int i = 0; i < WARMUP; i++) {
                runRep(scenario, mech, 10000 + i, jdkLabel, jdkVersion);
            }
            for (int rep = 1; rep <= reps; rep++) {
                String row = runRep(scenario, mech, rep, jdkLabel, jdkVersion);
                w.write(row + "\n");
                w.flush();
                System.out.println(row);
            }
        }
        System.out.println("CELL_DONE " + scenario + " " + mech + " " + jdkLabel);
    }
}
