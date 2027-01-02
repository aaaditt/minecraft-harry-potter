package dev.saga.core.world;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.saga.core.api.Anchors;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Saga;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.ChunkPos;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * Everything the map modules list in data/hogwarts_saga/saga_map/*.json:
 * templates (id and corner), markers (exact spots) and, optionally, "biomes": [{"biome": id, "from": [x,y,z], "to": [x,y,z]}], later boxes win. core.json comes first.
 */
public final class MapIndex {
    private MapIndex() {}
    /** key is unique per place, so that one template file may be used in several columns. */
    public record Piece(String key, Identifier template, BlockPos at) {}
    public record Column(ChunkPos pos, List<Piece> pieces) {}
    public record Box(Identifier biome, BlockPos min, BlockPos max) {
        public boolean touches(ChunkPos c) { return max.getX() >= c.getMinBlockX() && min.getX() <= c.getMaxBlockX() && max.getZ() >= c.getMinBlockZ() && min.getZ() <= c.getMaxBlockZ(); }
        public boolean contains(int x, int y, int z) { return x >= min.getX() && x <= max.getX() && y >= min.getY() && y <= max.getY() && z >= min.getZ() && z <= max.getZ(); }
    }
    private static volatile Map<Long, Column> columns = Map.of();
    private static volatile Map<String, List<BlockPos>> markers = Map.of();
    private static volatile List<Box> boxes = List.of();

    /** False if a list could not be read: then nothing may be taken for deleted. */
    static volatile boolean whole;
    public static Map<Long, Column> columns() { return columns; }
    public static List<Box> boxes() { return boxes; }

    public static void init() {
        Set<String> missing = new HashSet<>();
        Markers.provide(new Markers.Provider() {
            public List<BlockPos> path(String n) {
                List<BlockPos> l = markers.get(n);
                if (l == null) { if (missing.add(n)) Saga.LOG.warn("Marker {} is not on the map; its anchor is used instead (logged once)", n); return List.of(); }
                return l;
            }
            public Set<String> names() { return markers.keySet(); }
        });
    }

    /** At server start and after /reload. */
    public static void load(MinecraftServer server) {
        Map<Long, Column> cols = new LinkedHashMap<>(); Map<String, List<BlockPos>> marks = new HashMap<>(); List<Box> bio = new ArrayList<>();
        var files = new ArrayList<>(server.getResourceManager().listResources("saga_map", id -> id.getNamespace().equals(Saga.MOD_ID) && id.getPath().endsWith(".json")).entrySet());
        files.sort(java.util.Comparator.comparing(e -> (e.getKey().getPath().endsWith("/core.json") ? "0" : "1") + e.getKey().getPath()));
        boolean ok = true;
        for (var f : files) try (var in = f.getValue().openAsReader()) {
            JsonObject o = JsonParser.parseReader(in).getAsJsonObject();
            for (JsonElement e : array(o, "templates")) {
                JsonObject t = e.getAsJsonObject(); String name = t.get("template").getAsString();
                BlockPos at = new BlockPos(t.get("x").getAsInt(), t.get("y").getAsInt(), t.get("z").getAsInt());
                Identifier id = name.indexOf(':') < 0 ? Saga.id(name) : Identifier.parse(name);
                ChunkPos c = ChunkPos.containing(at);
                cols.computeIfAbsent(c.pack(), k -> new Column(c, new ArrayList<>())).pieces().add(new Piece(id + "@" + at.getX() + "," + at.getY() + "," + at.getZ(), id, at));
            }
            if (o.has("markers")) for (var m : o.getAsJsonObject("markers").entrySet()) {
                JsonArray a = m.getValue().getAsJsonArray(); List<BlockPos> l = new ArrayList<>();
                if (!a.isEmpty() && a.get(0).isJsonArray()) a.forEach(p -> l.add(pos(p.getAsJsonArray()))); else if (!a.isEmpty()) l.add(pos(a));
                // lamps are numbered by each map module for itself; every other name has one owner
                marks.merge(m.getKey(), List.copyOf(l), (old, more) -> { if (!m.getKey().startsWith("lamp.")) return more; List<BlockPos> both = new ArrayList<>(old); both.addAll(more); return List.copyOf(both); });
            }
            for (JsonElement e : array(o, "biomes")) {
                JsonObject b = e.getAsJsonObject(); BlockPos p = pos(b.getAsJsonArray("from")), q = pos(b.getAsJsonArray("to"));
                bio.add(new Box(Identifier.parse(b.get("biome").getAsString()), BlockPos.min(p, q), BlockPos.max(p, q)));
            }
        } catch (Exception e) { ok = false; Saga.LOG.error("Map list {} cannot be read", f.getKey(), e); }
        whole = ok; columns = cols; markers = marks; boxes = List.copyOf(bio);
        Saga.LOG.info("Map: {} columns, {} markers, {} biome boxes", cols.size(), marks.size(), bio.size());
    }
    private static JsonArray array(JsonObject o, String k) { return o.has(k) ? o.getAsJsonArray(k) : new JsonArray(); }
    private static BlockPos pos(JsonArray a) { return new BlockPos(floor(a.get(0)), floor(a.get(1)), floor(a.get(2))); }
    private static int floor(JsonElement e) { return (int) Math.floor(e.getAsDouble()); }

    /** The anchor a player is most likely to mean at this place, or null. */
    public static Anchors anchorAt(net.minecraft.world.phys.Vec3 p) { for (Anchors a : Anchors.values()) if (a.contains(p)) return a; return null; }
}
