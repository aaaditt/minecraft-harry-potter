package dev.saga.mastery;

import com.google.gson.JsonParser;
import dev.saga.core.api.Saga;
import dev.saga.mastery.lesson.Def;
import net.minecraft.server.packs.resources.ResourceManager;

import java.util.*;

/** All lesson files, read at server start and after /reload. A broken file is reported and skipped. */
final class Lessons {
    private Lessons() {}
    private static final Map<String, Def> ALL = new TreeMap<>();
    static Def get(String id) { return ALL.get(id); }
    static void load(ResourceManager rm) {
        Map<String, Def> m = new TreeMap<>();
        rm.listResources("lessons", x -> x.getNamespace().equals(Saga.MOD_ID) && x.getPath().endsWith(".json")).forEach((id, r) -> {
            String name = id.getPath().substring(8, id.getPath().length() - 5);
            try (var in = r.openAsReader()) { m.put(name, new Def(name, JsonParser.parseReader(in).getAsJsonObject())); } catch (Exception e) { Saga.LOG.error("Lesson {} cannot be read", id, e); }
        });
        ALL.clear(); ALL.putAll(m); Saga.LOG.info("{} lessons", ALL.size());
    }
}
