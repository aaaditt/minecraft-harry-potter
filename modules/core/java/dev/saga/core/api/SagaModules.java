package dev.saga.core.api;

import java.util.List;

/** Starts every module by name, so modules never compile against each other. Only core's entrypoints call this. */
public final class SagaModules {
    private SagaModules() {}
    /** Init order. tools/build.py has the same list. */
    public static final List<String> ORDER = List.of("core", "vfx", "castle", "grounds", "forest", "magic", "mastery", "creatures", "bosses", "story", "guide", "score");

    /** Calls dev.saga.&lt;m&gt;.Saga&lt;M&gt;.init() for every module except core. */
    public static void initAll() { ORDER.stream().skip(1).forEach(m -> call(m, "Saga" + cap(m), "init")); }
    /** Calls dev.saga.&lt;m&gt;.client.Saga&lt;M&gt;Client.initClient() for every module except core. */
    public static void initClientAll() { ORDER.stream().skip(1).forEach(m -> call(m, "client.Saga" + cap(m) + "Client", "initClient")); }

    private static String cap(String s) { return Character.toUpperCase(s.charAt(0)) + s.substring(1); }
    private static void call(String module, String cls, String method) {
        Class<?> c;
        try { c = Class.forName("dev.saga." + module + "." + cls); }
        catch (ClassNotFoundException e) { Saga.LOG.info("Module {} has no {}", module, cls); return; }
        try { c.getMethod(method).invoke(null); }
        catch (ReflectiveOperationException e) { throw new IllegalStateException("Module " + module + " failed to start", e.getCause() != null ? e.getCause() : e); }
    }
}
