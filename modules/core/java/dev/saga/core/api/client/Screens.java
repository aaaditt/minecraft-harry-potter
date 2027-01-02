package dev.saga.core.api.client;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Consumer;

/** Opens another module's screen by name. "menu", "journal" (guide); "skills" with a subject id or "" (mastery); "map" (magic); "spellbook" (magic). */
public final class Screens {
    private Screens() {}
    private static final Map<String, Consumer<String>> OPENERS = new HashMap<>();
    public static void register(String name, Consumer<String> opener) { OPENERS.put(name, opener); }
    public static boolean has(String name) { return OPENERS.containsKey(name); }
    public static void open(String name, String arg) { var o = OPENERS.get(name); if (o != null) o.accept(arg); }
}
