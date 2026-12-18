import java.util.List;
import java.util.concurrent.Callable;
import java.util.concurrent.StructuredTaskScope;
import java.util.concurrent.atomic.AtomicLong;

/** JDK 21 structured scope (JEP 453 preview): ShutdownOnFailure. */
public class AImpl {
    public static void run(List<Callable<Void>> tasks, AtomicLong tCloseOut) throws Exception {
        StructuredTaskScope.ShutdownOnFailure scope = new StructuredTaskScope.ShutdownOnFailure();
        Exception failure = null;
        try {
            for (Callable<Void> t : tasks) scope.fork(t);
            scope.join();
            scope.throwIfFailed();
        } catch (Exception e) {
            failure = e;
        } finally {
            scope.close();
        }
        tCloseOut.set(System.nanoTime());
        if (failure != null) throw failure;
    }
}
