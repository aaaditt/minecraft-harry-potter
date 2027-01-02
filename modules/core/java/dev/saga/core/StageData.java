package dev.saga.core;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.saga.core.api.Saga;
import dev.saga.core.api.Stage;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** What core needs from design/stages.json, which the build copies into the jar: rewards, and the English objective line for the plain fallback. */
public record StageData(List<String> rewards, String title, String objective, Map<String, Goal> goals) {
    public record Goal(String text, String marker, int count, List<String> rewards) {}
    private static final Map<Stage, StageData> ALL = new EnumMap<>(Stage.class);
    private static final StageData NONE = new StageData(List.of(), "", "", Map.of());
    public static StageData of(Stage s) { return ALL.getOrDefault(s, NONE); }

    static void load() {
        try (var in = StageData.class.getResourceAsStream("/data/hogwarts_saga/saga/stages.json")) {
            if (in == null) { Saga.LOG.error("stages.json is missing from the jar: no stage rewards"); return; }
            JsonArray a = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray();
            for (JsonElement e : a) {
                JsonObject o = e.getAsJsonObject(); Stage s = Stage.byId(o.get("id").getAsString());
                if (s == null) { Saga.LOG.error("stages.json names the unknown stage {}", o.get("id")); continue; }
                Map<String, Goal> goals = new LinkedHashMap<>();
                for (JsonElement g : o.getAsJsonArray("goals")) { JsonObject x = g.getAsJsonObject(); goals.put(x.get("id").getAsString(), new Goal(x.get("text").getAsString(), x.get("marker").getAsString(), x.get("count").getAsInt(), list(x.get("reward").getAsString()))); }
                ALL.put(s, new StageData(list(o.get("reward").getAsString()), o.get("title").getAsString(), o.get("objective").getAsString(), goals));
            }
            for (Stage s : Stage.values()) if (!ALL.containsKey(s)) Saga.LOG.error("stages.json has no stage {}", s.id());
        } catch (Exception e) { Saga.LOG.error("stages.json cannot be read", e); }
    }
    private static List<String> list(String s) {
        if (s.isBlank() || s.equals("-")) return List.of();
        List<String> out = new ArrayList<>(); for (String x : s.split(",")) out.add(x.strip()); return out;
    }
    static List<String> allRewards() {
        List<String> out = new ArrayList<>();
        for (StageData d : ALL.values()) { out.addAll(d.rewards); d.goals.values().forEach(g -> out.addAll(g.rewards)); }
        return out.stream().distinct().toList();
    }
}
