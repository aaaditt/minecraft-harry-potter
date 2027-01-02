package dev.saga.story;

import com.google.gson.*;
import dev.saga.core.api.Saga;
import dev.saga.core.api.Stage;
import net.minecraft.network.chat.Component;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.*;

/** The texts and people that gen/text.py and gen/people.py wrote: who speaks, how, how long. The words themselves are in the language file. */
public final class Lines {
    private Lines() {}
    public record Scene(List<String> who, List<String> mood, int[] len, int choices) {}
    /** Where somebody stands from one stage to another. */
    public record Spot(Stage from, Stage to, String marker) {}
    /** width, height, eyes and label (the height of the name above the feet) in blocks: the body is drawn at its own size, so nothing else scales it. */
    public record Person(String id, List<Spot> spots, boolean body, float width, float height, float eyes, float label) {
        public String spot(Stage s) { for (Spot x : spots) if (s.ordinal() >= x.from.ordinal() && s.ordinal() <= x.to.ordinal()) return x.marker; return null; }
    }
    private static final Map<String, Scene> SCENES = new HashMap<>(); private static final Map<String, Person> PEOPLE = new LinkedHashMap<>(); private static final Set<String> KEYS = new HashSet<>();
    /** What a stage gives at its start, from design/stages.json. */
    private static final Map<String, List<String>> ENTER = new HashMap<>();

    static void load() {
        try {
            for (var e : read("story/lines.json").getAsJsonObject().entrySet()) { JsonObject o = e.getValue().getAsJsonObject(); SCENES.put(e.getKey(), new Scene(words(o, "who"), words(o, "mood"), o.getAsJsonArray("len").asList().stream().mapToInt(JsonElement::getAsInt).toArray(), o.get("choices").getAsInt())); }
            for (var e : read("story/people.json").getAsJsonObject().entrySet()) {
                JsonObject o = e.getValue().getAsJsonObject(); List<Spot> at = new ArrayList<>(); for (JsonElement x : o.getAsJsonArray("at")) { JsonArray a = x.getAsJsonArray(); at.add(new Spot(Stage.byId(a.get(0).getAsString()), Stage.byId(a.get(1).getAsString()), a.get(2).getAsString())); }
                PEOPLE.put(e.getKey(), new Person(e.getKey(), at, o.get("body").getAsBoolean(), box(o, 0), box(o, 1), box(o, 2), box(o, 3)));
            }
            for (JsonElement e : read("story/keys.json").getAsJsonArray()) KEYS.add(e.getAsString());
            for (JsonElement e : read("saga/stages.json").getAsJsonArray()) { JsonObject o = e.getAsJsonObject(); String s = o.get("enter").getAsString().strip(); if (!s.isEmpty() && !s.equals("-")) ENTER.put(o.get("id").getAsString(), Arrays.stream(s.split(",")).map(String::strip).toList()); }
        } catch (Exception e) { throw new IllegalStateException("The story files in the jar cannot be read", e); }
    }
    private static float box(JsonObject o, int i) { return o.getAsJsonArray("box").get(i).getAsFloat(); }
    private static JsonElement read(String path) throws Exception { try (var in = Lines.class.getResourceAsStream("/data/hogwarts_saga/" + path)) { return JsonParser.parseReader(new InputStreamReader(Objects.requireNonNull(in, path), StandardCharsets.UTF_8)); } }
    private static List<String> words(JsonObject o, String k) { return o.getAsJsonArray(k).asList().stream().map(JsonElement::getAsString).toList(); }

    public static Scene scene(String id) { return SCENES.get(id); }
    public static Map<String, Person> people() { return PEOPLE; }
    public static boolean has(String id) { return SCENES.containsKey(id) || KEYS.contains(id); }
    public static List<String> enter(Stage s) { return ENTER.getOrDefault(s.id(), List.of()); }
    /** How long one line stays when it is spoken over play. */
    public static int ticks(int letters) { return Math.clamp(30 + letters * 3 / 2, 50, 170); }
    public static int length(String scene) { Scene s = SCENES.get(scene); if (s == null) return 20; int n = 0; for (int l : s.len) n += ticks(l); return n; }
    public static Component text(String key, Object... args) { return Component.translatable("story." + Saga.MOD_ID + "." + key, args); }
    public static Component name(String person) { return Component.translatable("person." + Saga.MOD_ID + "." + person); }
}
