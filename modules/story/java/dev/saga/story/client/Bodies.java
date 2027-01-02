package dev.saga.story.client;

import com.google.gson.*;
import dev.saga.core.api.Saga;
import net.minecraft.client.model.geom.*;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * Who has which body. story/body.json (made by gen/body.py, read once) holds the measures of everybody; the shapes are Blockbench files, one per person, read when somebody is first seen.
 * An entry with `geo` borrows the body that another module has already made for that person; if that module is missing, a student stands in.
 */
final class Bodies {
    private Bodies() {}
    /** Something that hangs. kind: 0 skirt, 1 cloak, 2 hair, 3 dangling thing, 4 beard, 5 tip of a hat. angle: which side of the body, 0 is the front. link: how far down the chain. */
    record Soft(String bone, int kind, float angle, float gain, int link) {}
    record Look(String id, Identifier skin, String file, boolean ghost, boolean stone, boolean borrowed, float scale, float crown, float hip, float chin, float thick, float lid, boolean animal, boolean only, List<Soft> soft, Map<String, float[]> hold, Map<String, Set<Integer>> shine, Set<String> hide) {
        /** Turned to stone; step 0 to 5, how far the colour has come back from the heart. */
        Identifier skin(int step) { return step < 0 || !stone ? skin : Saga.id("textures/entity/story/" + id + "_stone_" + step + ".png"); }
        /** From above the feet, in pixels of the world. */
        float px(float v) { return v * scale; }
    }
    static final Map<String, Look> PEOPLE = new HashMap<>(); static final String NOBODY = "student_1";

    static void load() {
        JsonObject json = read("/assets/hogwarts_saga/story/body.json"); if (json == null) throw new IllegalStateException("story/body.json is not in the jar");
        for (var e : json.getAsJsonObject("people").entrySet()) PEOPLE.put(e.getKey(), look(e.getKey(), e.getValue().getAsJsonObject()));
    }
    static Look look(String who) { Look l = PEOPLE.get(who); return l != null ? l : PEOPLE.get(NOBODY); }
    private static Look look(String id, JsonObject o) {
        boolean geo = o.has("geo"); String name = geo ? o.get("geo").getAsString() : id; List<Soft> soft = new ArrayList<>(); Map<String, float[]> hold = new HashMap<>(); Map<String, Set<Integer>> shine = new HashMap<>(); Set<String> hide = new HashSet<>();
        if (o.has("soft")) for (JsonElement x : o.getAsJsonArray("soft")) { JsonArray a = x.getAsJsonArray(); soft.add(new Soft(a.get(0).getAsString(), a.get(1).getAsInt(), a.get(2).getAsFloat(), a.get(3).getAsFloat(), a.get(4).getAsInt())); }
        if (o.has("hold")) for (var x : o.getAsJsonObject("hold").entrySet()) hold.put(x.getKey(), x.getValue().isJsonArray() ? floats(x.getValue().getAsJsonArray()) : new float[]{0, 0, x.getValue().getAsFloat() * (x.getKey().endsWith("_r") ? 1 : -1)});
        if (o.has("shine")) for (JsonElement x : o.getAsJsonArray("shine")) shine.computeIfAbsent(x.getAsJsonArray().get(0).getAsString(), k -> new HashSet<>()).add(x.getAsJsonArray().get(1).getAsInt());
        if (o.has("hide")) for (JsonElement x : o.getAsJsonArray("hide")) hide.add(x.getAsString());
        float crown = f(o, "crown", 28);
        return new Look(id, Saga.id("textures/entity/" + (geo ? o.get("skin").getAsString() : "story/" + id) + ".png"), "/assets/hogwarts_saga/" + (geo ? "geckolib/models/entity/" : "story/figures/") + name + ".geo.json", o.has("ghost"), o.has("stone"), geo, f(o, "scale", 1), crown, f(o, "hip", crown * .42f), f(o, "chin", crown * .76f), f(o, "thick", 3), f(o, "lid", .2f), o.has("animal"), o.has("only"), soft, hold, shine, hide);
    }
    private static float f(JsonObject o, String k, float d) { return o.has(k) ? o.get(k).getAsFloat() : d; }
    private static float[] floats(JsonArray a) { float[] f = new float[a.size()]; for (int i = 0; i < f.length; i++) f[i] = a.get(i).getAsFloat() * Mth.DEG_TO_RAD; return f; }
    private static JsonObject read(String path) {
        try (InputStream in = Bodies.class.getResourceAsStream(path)) { return in == null ? null : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject(); }
        catch (IOException | JsonParseException e) { Saga.LOG.error("story: {} cannot be read", path, e); return null; }
    }

    // ---- shapes
    /** The names used by other modules for the same joints. */
    private static String alias(String n) { return switch (n) { case "hips" -> "body"; case "leg_r" -> "thigh_r"; case "leg_l" -> "thigh_l"; case "wand" -> "wand_r"; default -> n; }; }
    /** The model of a person, or null if its file is missing. */
    static FigureModel model(Look l) {
        JsonObject file = read(l.file); if (file == null) return null;
        JsonObject g = file.getAsJsonArray("minecraft:geometry").get(0).getAsJsonObject(), d = g.getAsJsonObject("description"); float w = d.get("texture_width").getAsFloat(), h = d.get("texture_height").getAsFloat();
        Map<String, Map<String, ModelPart>> children = new HashMap<>(); Map<String, ModelPart> parts = new LinkedHashMap<>(); Map<String, float[]> pivots = new HashMap<>(); List<Soft> soft = new ArrayList<>(l.soft); ModelPart root = null;
        for (JsonElement e : g.getAsJsonArray("bones")) {
            JsonObject b = e.getAsJsonObject(); String raw = b.get("name").getAsString(), n = l.borrowed ? alias(raw) : raw, parent = b.has("parent") ? b.get("parent").getAsString() : null; if (parent != null && l.borrowed) parent = alias(parent);
            float[] p = vec(b, "pivot"), r = vec(b, "rotation"), q = parent == null ? new float[]{0, 0, 0} : pivots.get(parent); List<ModelPart.Cube> cubes = new ArrayList<>(); int i = 0; Set<Integer> bright = l.shine.getOrDefault(n, Set.of());
            if (b.has("cubes")) for (JsonElement c : b.getAsJsonArray("cubes")) cubes.add(new Block(c.getAsJsonObject(), p, w, h, l.scale, bright.contains(i++)));
            Map<String, ModelPart> kids = new HashMap<>(); ModelPart m = new ModelPart(cubes, kids); children.put(n, kids);
            PartPose at = PartPose.offsetAndRotation(p[0] - q[0], parent == null ? 24 - p[1] : q[1] - p[1], p[2] - q[2], r[0] * Mth.DEG_TO_RAD, r[1] * Mth.DEG_TO_RAD, r[2] * Mth.DEG_TO_RAD); if (parent == null) at = at.withScale(l.scale);
            m.setInitialPose(at); m.loadPose(at); if (parent == null) { if (root == null) root = m; } else children.get(parent).put(n, m); parts.put(n, m); pivots.put(n, p);
            if (l.borrowed) borrow(n, p, soft);
        }
        for (String x : l.hide) if (parts.containsKey(x)) parts.get(x).visible = false;
        return root == null ? null : new FigureModel(root, l, parts, soft);
    }
    /** What hangs on a body from another module, by its name. */
    private static void borrow(String n, float[] p, List<Soft> soft) {
        if (n.matches("(robe|under)\\d+[bc]?")) { int link = n.endsWith("b") ? 1 : n.endsWith("c") ? 2 : 0; soft.add(new Soft(n, 0, link > 0 ? 0 : (float) Math.atan2(-p[0], -p[2]), 1, link)); }
        else if (n.startsWith("sleeve_") || n.startsWith("bunch_")) soft.add(new Soft(n, 3, Mth.PI, 1, 0)); else if (n.equals("hair")) soft.add(new Soft(n, 2, Mth.PI, 1, 0)); else if (n.matches("tail\\d")) soft.add(new Soft(n, 2, Mth.PI, .8f, n.charAt(4) - '0'));
    }
    private static float[] vec(JsonObject o, String k) { if (!o.has(k)) return new float[3]; JsonArray a = o.getAsJsonArray(k); return new float[]{a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()}; }

    /** A box of a Blockbench file: turned about its own point and with a picture for every side, which the game's own boxes cannot do. */
    static final class Block extends ModelPart.Cube {
        /** Set before a figure is drawn: smaller boxes than this (area in square pixels) are left out, because nobody can see them from there. */
        static float least;
        private static final String[] SIDES = {"north", "south", "east", "west", "up", "down"};
        private static final int[][] CORNERS = {{5, 4, 0, 1}, {6, 7, 3, 2}, {7, 5, 1, 3}, {4, 6, 2, 0}, {7, 6, 4, 5}, {1, 0, 2, 3}};              // bit 0: x, bit 1: z, bit 2: top
        private static final float[][] OUT = {{0, 0, -1}, {0, 0, 1}, {1, 0, 0}, {-1, 0, 0}, {0, -1, 0}, {0, 1, 0}};
        private final float[] v, n; private final float area; private final boolean bright;
        Block(JsonObject c, float[] at, float w, float h, float scale, boolean bright) {
            super(0, 0, vec(c, "origin")[0] - at[0], at[1] - vec(c, "origin")[1] - vec(c, "size")[1], vec(c, "origin")[2] - at[2], vec(c, "size")[0], vec(c, "size")[1], vec(c, "size")[2], 0, 0, 0, false, w, h, Set.of());
            this.bright = bright; float[] s = vec(c, "size"), r = vec(c, "rotation"), p = vec(c, "pivot"); float px = p[0] - at[0], py = at[1] - p[1], pz = p[2] - at[2]; boolean turned = c.has("rotation"); area = Math.max(s[0] * s[1], Math.max(s[1] * s[2], s[0] * s[2])) * scale * scale;
            var turn = new org.joml.Quaternionf().rotationZYX(r[2] * Mth.DEG_TO_RAD, r[1] * Mth.DEG_TO_RAD, r[0] * Mth.DEG_TO_RAD); org.joml.Vector3f[] k = new org.joml.Vector3f[8];
            for (int i = 0; i < 8; i++) { k[i] = new org.joml.Vector3f((i & 1) == 0 ? minX : maxX, (i & 4) == 0 ? maxY : minY, (i & 2) == 0 ? minZ : maxZ); if (turned) k[i].sub(px, py, pz).rotate(turn).add(px, py, pz); }
            JsonObject uv = c.getAsJsonObject("uv"); float[] vs = new float[6 * 20], ns = new float[18]; int faces = 0;
            for (int f = 0; f < 6; f++) {
                if (!uv.has(SIDES[f])) continue; JsonObject o = uv.getAsJsonObject(SIDES[f]); JsonArray a = o.getAsJsonArray("uv"), b = o.getAsJsonArray("uv_size"); float u0 = a.get(0).getAsFloat() / w, v0 = a.get(1).getAsFloat() / h, u1 = u0 + b.get(0).getAsFloat() / w, v1 = v0 + b.get(1).getAsFloat() / h;
                for (int i = 0; i < 4; i++) { var q = k[CORNERS[f][i]]; int j = faces * 20 + i * 5; vs[j] = q.x / 16; vs[j + 1] = q.y / 16; vs[j + 2] = q.z / 16; vs[j + 3] = i == 1 || i == 2 ? u1 : u0; vs[j + 4] = i > 1 ? v1 : v0; }
                var q = new org.joml.Vector3f(OUT[f]); if (turned) q.rotate(turn); ns[faces * 3] = q.x; ns[faces * 3 + 1] = q.y; ns[faces * 3 + 2] = q.z; faces++;
            }
            v = Arrays.copyOf(vs, faces * 20); n = Arrays.copyOf(ns, faces * 3);
        }
        interface Corner { void at(float x, float y, float z); }
        void corners(Corner c) { for (int i = 0; i < v.length; i += 5) c.at(v[i], v[i + 1], v[i + 2]); }
        @Override public void compile(com.mojang.blaze3d.vertex.PoseStack.Pose pose, com.mojang.blaze3d.vertex.VertexConsumer to, int light, int overlay, int color) {
            if (area < least) return; var m = pose.pose(); var normal = new org.joml.Vector3f(); var q = new org.joml.Vector3f(); int l = bright ? 0xF000F0 : light;
            for (int f = 0; f * 3 < n.length; f++) {
                pose.transformNormal(n[f * 3], n[f * 3 + 1], n[f * 3 + 2], normal);
                for (int i = f * 20, end = i + 20; i < end; i += 5) { m.transformPosition(v[i], v[i + 1], v[i + 2], q); to.addVertex(q.x, q.y, q.z, color, v[i + 3], v[i + 4], overlay, l, normal.x, normal.y, normal.z); }
            }
        }
    }
}
