package dev.saga.core.compat;
import com.google.gson.*;
import java.util.*;

/** Upgrades pre-26.3 datapack JSON (advancement, predicate, loot_table, item_modifier) in memory to the 26.3 format. */
public final class LegacyDataUpgrader {
    private LegacyDataUpgrader() {}

    /** @param registry path of the registry key, e.g. "advancement", "predicate", "loot_table", "item_modifier". */
    public static JsonElement upgrade(String registry, JsonElement in) {
        return switch (registry) {
            case "predicate" -> condition(in);
            case "item_modifier" -> modifier(in);
            case "loot_table" -> lootNode(in);
            case "advancement" -> advancement(in);
            default -> in;
        };
    }

    // ---- predicates ("loot conditions")
    static JsonElement condition(JsonElement e) {
        if (e.isJsonArray()) {                       // old: list = AND
            JsonArray a = e.getAsJsonArray();
            if (a.size() == 1) return condition(a.get(0));
            JsonArray terms = new JsonArray();
            a.forEach(x -> terms.add(condition(x)));
            JsonObject o = new JsonObject(); o.addProperty("type", "minecraft:all_of"); o.add("terms", terms);
            return o;
        }
        if (!e.isJsonObject()) return e;
        JsonObject src = e.getAsJsonObject();
        if (!src.has("condition") || !src.get("condition").isJsonPrimitive()) return e;
        String type = id(src.get("condition").getAsString());
        if (type.equals("minecraft:reference")) return src.get("name");
        JsonObject o = new JsonObject(); o.addProperty("type", type);
        for (var en : src.entrySet()) switch (en.getKey()) {
            case "condition" -> {}
            case "term" -> o.add("term", condition(en.getValue()));
            case "terms" -> { JsonArray t = new JsonArray(); en.getValue().getAsJsonArray().forEach(x -> t.add(condition(x))); o.add("terms", t); }
            case "predicate" -> o.add("predicate", type.equals("minecraft:location_check") ? location(en.getValue()) : en.getValue());
            default -> o.add(en.getKey(), en.getValue());
        }
        return o;
    }

    /** Pre-1.20.5 leftovers that newer codecs silently ignore: block "tag" and fluid "fluid"/"tag". */
    static JsonElement location(JsonElement e) {
        if (!e.isJsonObject()) return e;
        JsonObject o = e.getAsJsonObject().deepCopy();
        if (o.get("block") instanceof JsonObject b && b.has("tag") && !b.has("blocks")) b.addProperty("blocks", "#" + b.remove("tag").getAsString());
        if (o.get("fluid") instanceof JsonObject f && !f.has("fluids")) {
            if (f.has("fluid")) f.add("fluids", f.remove("fluid"));
            else if (f.has("tag")) f.addProperty("fluids", "#" + f.remove("tag").getAsString());
        }
        return o;
    }

    // ---- item modifiers ("loot functions")
    static JsonElement modifier(JsonElement e) {
        if (e.isJsonArray()) { JsonArray a = new JsonArray(); e.getAsJsonArray().forEach(x -> a.add(modifier(x))); return a; }
        if (!e.isJsonObject() || !e.getAsJsonObject().has("function")) return e;
        JsonObject src = e.getAsJsonObject(), o = new JsonObject();
        String type = id(src.get("function").getAsString());
        if (type.equals("minecraft:reference")) return src.get("name");
        o.addProperty("type", type);
        for (var en : src.entrySet()) switch (en.getKey()) {
            case "function" -> {}
            case "conditions" -> o.add("condition", condition(en.getValue()));
            default -> o.add(en.getKey(), en.getValue());
        }
        return o;
    }

    // ---- loot tables: table / pool / entry all use functions+conditions
    static JsonElement lootNode(JsonElement e) {
        if (e.isJsonArray()) { JsonArray a = new JsonArray(); e.getAsJsonArray().forEach(x -> a.add(lootNode(x))); return a; }
        if (!e.isJsonObject()) return e;
        JsonObject o = new JsonObject();
        for (var en : e.getAsJsonObject().entrySet()) switch (en.getKey()) {
            case "functions" -> o.add("modifier", modifier(en.getValue()));
            case "conditions" -> o.add("condition", condition(en.getValue()));
            case "pools", "entries", "children" -> o.add(en.getKey(), lootNode(en.getValue()));
            default -> o.add(en.getKey(), en.getValue());
        }
        return o;
    }

    // ---- advancements
    private static final Set<String> CONDITION_FIELDS = Set.of("player", "entity", "location", "bystander", "child", "parent", "partner",
            "villager", "zombie", "lightning", "source", "projectile", "shooter");
    static JsonElement advancement(JsonElement e) {
        JsonObject o = e.getAsJsonObject().deepCopy();
        if (!(o.get("criteria") instanceof JsonObject crit)) return o;
        for (String k : List.copyOf(crit.keySet())) {
            if (!(crit.get(k) instanceof JsonObject c) || !(c.get("conditions") instanceof JsonObject cond)) continue;
            for (String f : List.copyOf(cond.keySet())) {
                if (!CONDITION_FIELDS.contains(f)) continue;
                JsonElement v = cond.get(f);
                if (v.isJsonArray() || v instanceof JsonObject vo && vo.has("condition")) cond.add(f, condition(v));
                else if (v instanceof JsonObject vo && !vo.has("type")) {   // old shorthand: bare entity predicate
                    JsonObject p = new JsonObject(); p.addProperty("type", "minecraft:entity_properties"); p.addProperty("entity", "this"); p.add("predicate", vo);
                    cond.add(f, p);
                }
            }
        }
        return o;
    }

    private static String id(String s) { return s.indexOf(':') < 0 ? "minecraft:" + s : s; }
}
