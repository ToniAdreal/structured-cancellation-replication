import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.StructuredTaskScope;
import java.util.concurrent.StructuredTaskScope.Joiner;
import java.util.concurrent.atomic.AtomicLong;

/** JDK 25 structured scope (JEP 505 fifth preview): open + awaitAllSuccessfulOrThrow. */
public class AImpl {
    public static void run(List<Callable<Void>> tasks, AtomicLong tCloseOut) throws Exception {
        Exception failure = null;
        try (StructuredTaskScope<Void, Void> scope = StructuredTaskScope.open(Joiner.awaitAllSuccessfulOrThrow())) {
            for (Callable<Void> t : tasks) scope.fork(t);
            scope.join();
        } catch (Exception e) {
            failure = e;
        }
        tCloseOut.set(System.nanoTime());
        if (failure != null) throw failure;
    }
}
