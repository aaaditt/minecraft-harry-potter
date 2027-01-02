package dev.saga.mastery.client;

import com.google.gson.*;
import com.mojang.blaze3d.vertex.*;
import com.mojang.math.Axis;
import dev.saga.core.api.Saga;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.*;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import org.joml.*;

import java.io.*;
import java.lang.Math;
import java.nio.charset.StandardCharsets;
import java.util.*;

/**
 * The people of the lessons have the bodies that other modules made for them: teachers and the shade from story, students from creatures, the masked figure from bosses. Only their files are read, when somebody
 * is first seen; if a module is not there, the next best body stands in, and at the very end the straw man. The poses are ours, because in a lesson the pose is the message.
 */
final class Folk {
    private Folk() {}
    static final int STEP = 1, WARD = 2, OPEN = 3, GLAD = 4, HIT = 5, ILL = 6, CROSSED = 7, FOLDS = 8;
    /** Pose number without the flags for lies (+10) and quiet duels (+20). */
    static int pose(int state) { return state >= 30 ? 0 : state % 10; }
    /** What a look is made of. from: body files in order of preference; "story:hooch", "student:3", "foe:death_eater", "foe:dementor". */
    record Look(List<String> from, float scale, boolean shade, int ill, boolean wand) {}
    private static Look student(int n) { return new Look(List.of("student:" + n), 1, false, 0, true); }
    private static final Map<String, Look> LOOKS = Map.ofEntries(Map.entry("student0", student(3)), Map.entry("student1", student(7)), Map.entry("student2", student(10)), Map.entry("champion", student(12)),
            Map.entry("patient0", new Look(List.of("student:2"), 1, false, 1, false)), Map.entry("patient1", new Look(List.of("student:5"), 1, false, 2, false)), Map.entry("patient2", new Look(List.of("student:11"), 1, false, 3, false)),
            Map.entry("crane", new Look(List.of("story:crane", "student:12"), 1, false, 0, true)), Map.entry("lupin", new Look(List.of("story:lupin", "student:9"), 1, false, 0, true)), Map.entry("hooch", new Look(List.of("story:hooch", "student:4"), 1, false, 0, false)), Map.entry("ottilie", new Look(List.of("story:ottilie", "student:6"), 1, false, 0, false)),
            Map.entry("shade", new Look(List.of("story:shade", "foe:dementor"), 1.15f, true, 0, false)), Map.entry("eater", new Look(List.of("foe:death_eater", "story:shade"), 1, false, 0, true)));
    private static final Map<String, Optional<Body>> READY = new HashMap<>();
    static void forget() { READY.clear(); }
    /** Null: the straw man. */
    static Body body(String look) { return READY.computeIfAbsent(look, k -> { Look l = LOOKS.get(k); if (l == null && !k.equals("dummy")) l = new Look(List.of("story:" + k, "student:12"), 1, false, 0, true); if (l != null) for (String f : l.from) { Body b = load(f, l); if (b != null) return Optional.of(b); } return Optional.empty(); }).orElse(null); }

    // ---- files
    private static JsonObject read(String path) { try (InputStream in = Folk.class.getResourceAsStream(path)) { return in == null ? null : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject(); } catch (IOException | RuntimeException e) { Saga.LOG.warn("mastery: {} cannot be read: {}", path, e.toString()); return null; } }
    private static Body load(String from, Look l) {
        String[] f = from.split(":"); String n = f[0].equals("student") ? f[1].equals("1") ? "student" : "student_" + f[1] : f[1]; boolean story = f[0].equals("story"); JsonObject file = read("/assets/hogwarts_saga/" + (story ? "story/figures/" : "geckolib/models/entity/") + n + ".geo.json"); if (file == null) return null;
        try { return build(file, l, Saga.id("textures/entity/" + (story ? "story/" : "") + n + ".png")); } catch (RuntimeException e) { Saga.LOG.warn("mastery: the body {} is not as expected: {}", from, e.toString()); return null; }
    }
    /** The names used by other modules for the same joints. */
    private static String alias(String n) { return switch (n) { case "hips" -> "body"; case "leg_r" -> "thigh_r"; case "leg_l" -> "thigh_l"; case "wand" -> "wand_r"; default -> n; }; }
    private static Body build(JsonObject file, Look l, Identifier skin) {
        JsonObject g = file.getAsJsonArray("minecraft:geometry").get(0).getAsJsonObject(), d = g.getAsJsonObject("description"); float w = d.get("texture_width").getAsFloat(), h = d.get("texture_height").getAsFloat(), top = 0;
        Map<String, Map<String, ModelPart>> children = new HashMap<>(); Map<String, ModelPart> parts = new LinkedHashMap<>(); Map<String, float[]> pivots = new HashMap<>(); Map<String, String> parents = new HashMap<>(); ModelPart root = null;
        for (JsonElement e : g.getAsJsonArray("bones")) {
            JsonObject b = e.getAsJsonObject(); String n = alias(b.get("name").getAsString()), parent = b.has("parent") ? alias(b.get("parent").getAsString()) : null; float[] p = vec(b, "pivot"), r = vec(b, "rotation"), q = parent == null ? new float[3] : pivots.get(parent); List<ModelPart.Cube> cubes = new ArrayList<>();
            if (b.has("cubes")) for (JsonElement c : b.getAsJsonArray("cubes")) { cubes.add(new Block(c.getAsJsonObject(), p, w, h)); if (n.equals("head")) top = Math.max(top, vec(c.getAsJsonObject(), "origin")[1] + vec(c.getAsJsonObject(), "size")[1]); }
            Map<String, ModelPart> kids = new HashMap<>(); ModelPart m = new ModelPart(cubes, kids); children.put(n, kids); PartPose at = PartPose.offsetAndRotation(p[0] - q[0], parent == null ? 24 - p[1] : q[1] - p[1], p[2] - q[2], r[0] * Mth.DEG_TO_RAD, r[1] * Mth.DEG_TO_RAD, r[2] * Mth.DEG_TO_RAD); if (parent == null) at = at.withScale(l.scale);
            m.setInitialPose(at); m.loadPose(at); if (parent == null) root = m; else { children.get(parent).put(n, m); parents.put(n, parent); } parts.put(n, m); pivots.put(n, p);
        }
        return root == null ? null : new Body(root, l, skin, parts, parents, pivots);
    }
    private static float[] vec(JsonObject o, String k) { if (!o.has(k)) return new float[3]; JsonArray a = o.getAsJsonArray(k); return new float[]{a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()}; }

    /** A box of a Blockbench file: turned about its own point and with a picture for every side, which the game's own boxes cannot do. */
    private static final class Block extends ModelPart.Cube {
        private static final String[] SIDES = {"north", "south", "east", "west", "up", "down"};
        private static final int[][] CORNERS = {{5, 4, 0, 1}, {6, 7, 3, 2}, {7, 5, 1, 3}, {4, 6, 2, 0}, {7, 6, 4, 5}, {1, 0, 2, 3}};              // bit 0: x, bit 1: z, bit 2: top
        private static final float[][] OUT = {{0, 0, -1}, {0, 0, 1}, {1, 0, 0}, {-1, 0, 0}, {0, -1, 0}, {0, 1, 0}};
        private final float[] v, n;
        Block(JsonObject c, float[] at, float w, float h) {
            super(0, 0, vec(c, "origin")[0] - at[0], at[1] - vec(c, "origin")[1] - vec(c, "size")[1], vec(c, "origin")[2] - at[2], vec(c, "size")[0], vec(c, "size")[1], vec(c, "size")[2], 0, 0, 0, false, w, h, Set.of());
            float g = c.has("inflate") ? c.get("inflate").getAsFloat() : 0; float[] r = vec(c, "rotation"), p = vec(c, "pivot"); float px = p[0] - at[0], py = at[1] - p[1], pz = p[2] - at[2]; boolean turned = c.has("rotation"); Quaternionf turn = new Quaternionf().rotationZYX(r[2] * Mth.DEG_TO_RAD, r[1] * Mth.DEG_TO_RAD, r[0] * Mth.DEG_TO_RAD); Vector3f[] k = new Vector3f[8];
            for (int i = 0; i < 8; i++) { k[i] = new Vector3f((i & 1) == 0 ? minX - g : maxX + g, (i & 4) == 0 ? maxY + g : minY - g, (i & 2) == 0 ? minZ - g : maxZ + g); if (turned) k[i].sub(px, py, pz).rotate(turn).add(px, py, pz); }
            JsonObject uv = c.getAsJsonObject("uv"); float[] vs = new float[6 * 20], ns = new float[18]; int faces = 0;
            for (int f = 0; f < 6; f++) {
                if (!uv.has(SIDES[f])) continue; JsonObject o = uv.getAsJsonObject(SIDES[f]); JsonArray a = o.getAsJsonArray("uv"), b = o.getAsJsonArray("uv_size"); float u0 = a.get(0).getAsFloat() / w, v0 = a.get(1).getAsFloat() / h, u1 = u0 + b.get(0).getAsFloat() / w, v1 = v0 + b.get(1).getAsFloat() / h;
                for (int i = 0; i < 4; i++) { Vector3f q = k[CORNERS[f][i]]; int j = faces * 20 + i * 5; vs[j] = q.x / 16; vs[j + 1] = q.y / 16; vs[j + 2] = q.z / 16; vs[j + 3] = i == 1 || i == 2 ? u1 : u0; vs[j + 4] = i > 1 ? v1 : v0; }
                Vector3f q = new Vector3f(OUT[f]); if (turned) q.rotate(turn); ns[faces * 3] = q.x; ns[faces * 3 + 1] = q.y; ns[faces * 3 + 2] = q.z; faces++;
            }
            v = Arrays.copyOf(vs, faces * 20); n = Arrays.copyOf(ns, faces * 3);
        }
        @Override public void compile(PoseStack.Pose pose, VertexConsumer to, int light, int overlay, int color) {
            Matrix4f m = pose.pose(); Vector3f normal = new Vector3f(), q = new Vector3f();
            for (int f = 0; f * 3 < n.length; f++) { pose.transformNormal(n[f * 3], n[f * 3 + 1], n[f * 3 + 2], normal); for (int i = f * 20, end = i + 20; i < end; i += 5) { m.transformPosition(v[i], v[i + 1], v[i + 2], q); to.addVertex(q.x, q.y, q.z, color, v[i + 3], v[i + 4], overlay, light, normal.x, normal.y, normal.z); } }
        }
    }

    // ---- one body
    /** Something that hangs: kind 0 skirt or robe, 1 cloak, 2 sleeve, scarf, hair. angle: side of the body, 0 in front. link: how far down the chain. */
    private record Soft(ModelPart m, int kind, float angle, int link) {}
    static final class Body extends EntityModel<PropState> {
        final Look look; final Identifier skin; final float gown; private final Map<String, ModelPart> parts; private final Map<String, String> parents; private final List<Soft> soft = new ArrayList<>(); private final ModelPart none = new ModelPart(List.of(), Map.of());
        private final ModelPart body, chest, neck, head, armR, armL, foreR, foreL, thighR, thighL, shinR, shinL, skirt;
        Body(ModelPart root, Look look, Identifier skin, Map<String, ModelPart> parts, Map<String, String> parents, Map<String, float[]> pivots) {
            super(root); this.look = look; gown = pivots.containsKey("arm_r") && pivots.containsKey("chest") ? pivots.get("arm_r")[1] - pivots.get("chest")[1] - 4 : 0; this.skin = skin; this.parts = parts; this.parents = parents; body = p("body"); chest = p("chest"); neck = p("neck"); head = p("head"); armR = p("arm_r"); armL = p("arm_l"); foreR = p("fore_r"); foreL = p("fore_l"); thighR = p("thigh_r"); thighL = p("thigh_l"); shinR = p("shin_r"); shinL = p("shin_l"); skirt = p("skirt");
            for (String n : parts.keySet()) { var m = java.util.regex.Pattern.compile("(skirt|robe|under|pleat|cape|mantle|slv_[rl]|scarf|hair|tail|rag|strip)(\\d+)([bcd]?)").matcher(n); if (!m.matches()) continue; float[] p = pivots.get(n); int kind = switch (m.group(1)) { case "skirt", "robe", "under", "pleat" -> 0; case "cape", "mantle" -> 1; default -> 2; }; soft.add(new Soft(parts.get(n), kind, (float) Math.atan2(-p[0], -p[2]), m.group(3).isEmpty() ? 0 : m.group(3).charAt(0) - 'a')); }
            for (String n : parts.keySet()) { boolean off = n.startsWith("prop_") || n.startsWith("spark_") || n.equals("broom") || n.equals("wand_r") && !look.wand || look.shade && (n.startsWith("thigh") || n.startsWith("shin")) || look.ill > 0 && n.matches("(skirt|pleat|scarf|robe|cape)\\d*[bcd]?"); if (off) parts.get(n).visible = false; }
        }
        private ModelPart p(String n) { return parts.getOrDefault(n, none); }
        boolean has(String n) { return parts.containsKey(n); }
        /** Moves the pose to a joint, as it stands now. The model must have been posed for this state. */
        void go(PoseStack ps, String bone) { ArrayDeque<String> way = new ArrayDeque<>(); for (String b = bone; b != null; b = parents.get(b)) way.push(b); for (String b : way) parts.get(b).translateAndRotate(ps); }
        private static void add(ModelPart m, float x, float y, float z) { m.xRot += x; m.yRot += y; m.zRot += z; }

        @Override public void setupAnim(PropState s) {
            super.setupAnim(s); float t = s.ageInTicks + s.seed % 200, in = Mth.clamp(s.since / 6, 0, 1); in = 1 - (1 - in) * (1 - in); float a = (s.state >= 20 && s.state < 30 ? .78f : 1) * in, b = Mth.sin(t * .07f); boolean rides = s.kind.startsWith("rider:"); int pose = rides ? 0 : pose(s.state);
            chest.xRot += b * .014f; head.xRot += .02f * Mth.sin(t * .05f + 1); head.yRot += pose == 0 && !rides ? .12f * Mth.sin(t * .031f) : 0; add(armR, b * .03f, 0, .06f + b * .02f); add(armL, -b * .03f, 0, -.06f - b * .02f); foreR.xRot -= .12f; foreL.xRot -= .12f;
            if (look.shade) { root.y += -2.4f + Mth.sin(t * .06f) * 1.3f; for (String q : new String[]{"_r", "_l"}) { p("fing" + q).yScale = 1.9f; p("hand" + q).yScale = 1.15f; } float drag = .1f + .05f * Mth.sin(t * .05f); body.xRot += drag; chest.xRot -= drag * .6f; }
            float long_ = look.shade ? 1.22f : 1;
            switch (pose) {
                case STEP -> { add(armR, -2.95f * a, 0, -.12f * a); foreR.xRot += .1f * a; armR.yScale = Mth.lerp(a, 1, long_); add(armL, .55f * a, 0, -.25f * a); chest.xRot -= .24f * a; chest.zRot -= .14f * a; head.xRot += .32f * a; add(thighR, .3f * a, 0, 0); add(thighL, -.25f * a, 0, 0); }                    // one arm far above a body that leans back
                case WARD -> { add(armR, -.72f * a, -.42f * a, 0); add(armL, -.72f * a, .42f * a, 0); add(foreR, -1.15f * a, -.5f * a, 0); add(foreL, -1.15f * a, .5f * a, 0); chest.xRot += .34f * a; head.xRot += .2f * a; root.y += 1.4f * a; if (!look.shade) { add(thighR, -.35f * a, 0, 0); add(thighL, -.1f * a, 0, 0); shinR.xRot += .5f * a; shinL.xRot += .35f * a; } }        // bent round a ball of light
                case OPEN -> { add(armR, .1f * a, 0, 1.52f * a); add(armL, .1f * a, 0, -1.52f * a); foreR.xRot += .12f * a; foreL.xRot += .12f * a; armR.yScale = armL.yScale = Mth.lerp(a, 1, long_); chest.xRot -= .3f * a; head.xRot -= .28f * a; root.y -= 1.2f * a; }                                                                                         // wide open
                case GLAD -> { float hop = Math.abs(Mth.sin(s.since * .33f)); add(armR, -2.5f * a, 0, -.35f * a); add(armL, -2.5f * a, 0, .35f * a); foreR.xRot -= .3f * hop * a; foreL.xRot -= .3f * hop * a; head.xRot -= .2f * a; root.y -= hop * 2 * a; }
                case HIT -> { root.xRot = -.34f * a; root.z += 3 * a; add(armR, -.9f * a, 0, .75f * a); add(armL, -.7f * a, 0, -.75f * a); foreR.xRot -= .6f * a; foreL.xRot -= .5f * a; head.xRot += .42f * a; chest.xRot += .22f * a; add(thighR, -.5f * a, 0, 0); shinR.xRot += .5f * a; }
                case ILL -> { chest.xRot += .2f; head.xRot += .3f; head.zRot += Mth.sin(t * .05f) * .12f; add(armR, -.55f, -.35f, 0); add(armL, -.55f, .35f, 0); add(foreR, -1.3f, -.45f, 0); add(foreL, -1.2f, .45f, 0); root.x += .12f * Mth.sin(t * .9f) * (look.ill == 3 ? 1 : .2f); }
                case CROSSED -> { add(armR, -.85f * a, -.5f * a, 0); add(armL, -.85f * a, .5f * a, 0); add(foreR, -.95f * a, -.9f * a, -.35f * a); add(foreL, -.95f * a, .9f * a, .35f * a); chest.xRot += .12f * a; head.xRot += .16f * a; root.y += .8f * a; if (!look.shade) { add(thighR, -.12f * a, 0, .12f * a); add(thighL, -.12f * a, 0, -.12f * a); } }        // crossed before the face
                case FOLDS -> { float k = Mth.clamp(s.since / 8, 0, 1); add(armR, -.5f * k, 0, .9f * k * (1 - k)); add(armL, -.5f * k, 0, -.9f * k * (1 - k)); head.xRot += .6f * k; chest.xRot += .7f * k; root.xScale *= 1 - .75f * k; root.zScale *= 1 - .75f * k; root.yScale *= 1 - .6f * k * k; root.z += 13 * k * k; root.y -= 4 * k; }                  // back into the wardrobe
                default -> {}
            }
            if (rides) { float lean = .48f + Mth.sin(t * .1f) * .04f; body.xRot += .15f; chest.xRot += lean; head.xRot -= lean + .1f; add(armR, -1, -.2f, 0); add(armL, -1, .2f, 0); foreR.xRot -= .35f; foreL.xRot -= .35f; add(thighR, -.75f, .18f, 0); add(thighL, -.75f, -.18f, 0); shinR.xRot += 1.35f; shinL.xRot += 1.35f; skirt.xRot += .45f; root.y += Mth.sin(t * .13f) * .8f; }
            float arrive = look.shade && s.ageInTicks < 9 ? s.ageInTicks / 9 : 1; if (arrive < 1) { float k = arrive * arrive * (3 - 2 * arrive); root.xScale *= .3f + .7f * k; root.zScale *= .3f + .7f * k; root.yScale *= .35f + .65f * k; root.z += 15 * (1 - k); root.xRot += .9f * (1 - k); }            // pours out of it
            float push = rides ? .7f : pose == HIT ? -.35f * a : pose == STEP || pose == OPEN ? .14f * a : pose == FOLDS ? .6f : 0, rip = look.shade ? 2.6f : 1;
            for (Soft f : soft) { float air = Mth.sin(t * (look.shade ? .11f : .07f) + f.angle * 1.7f + f.link * .9f) * .028f * rip, ca = Mth.cos(f.angle); float out = switch (f.kind) { case 0 -> push * ca * -.6f + Math.max(0, -thighR.xRot * ca) * .25f + (look.shade ? .05f : 0); case 1 -> push * (f.link == 0 ? .9f : .3f); default -> push * .3f; }; f.m.xRot += air - out; }
        }
    }

    // ---- what is added to a body
    static void draw(PropState s, Stage g) {
        String who = Draw.model(s.kind); Body b = body(who); PoseStack ps = g.ps(); boolean lie = s.state >= 10 && s.state < 20, seen = !lie || (int) (s.ageInTicks / 2) % 3 != 0, rides = s.kind.startsWith("rider:");
        ps.pushPose(); ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw));
        if (b == null) { if (seen) straw(s, g); }
        else {
            ps.scale(-1, -1, 1); ps.translate(0, -1.501f, 0);
            if (seen) { g.body(b, s, b.skin, b.look.shade || rides && s.color != -1, b.look.shade ? 0xE6FFFFFF : rides && s.color != -1 ? 0xA8000000 | s.color & 0xFFFFFF : -1); b.setupAnim(s); if (b.look.ill > 0) ill(b, s, g); }
        }
        ps.popPose(); if (b != null && b.look.shade && seen) hem(s, g);
        if (seen && (s.state < 20 || s.state >= 30)) tell(s, g, b);
    }
    /** A model of ours on a joint: upright again, its point 8 8 8 on the joint. */
    private static void on(Body b, Stage g, String bone, String model, float x, float y, float z, float k) { if (!b.has(bone)) return; PoseStack ps = g.ps(); ps.pushPose(); b.go(ps, bone); ps.translate(x / 16, -y / 16, z / 16); ps.scale(-k, -k, k); g.piece("lesson/" + model, -1, false); ps.popPose(); }
    /** The gown of the hospital wing, and what is wrong: 1 steam from the ears, 2 a nose like a potato, 3 frost in the hair. */
    private static void ill(Body b, PropState s, Stage g) {
        on(b, g, "chest", "gown_body", 0, b.gown, 0, 1.04f); on(b, g, "arm_r", "gown_sleeve", -.3f, 0, 0, 1); on(b, g, "arm_l", "gown_sleeve", .3f, 0, 0, 1); on(b, g, "fore_r", "gown_cuff", 0, 0, 0, 1); on(b, g, "fore_l", "gown_cuff", 0, 0, 0, 1); int ill = s.state == GLAD ? 0 : b.look.ill; PoseStack ps = g.ps();
        if (ill == 2) { float k = 1 + .08f * Mth.sin(s.ageInTicks * .3f); on(b, g, "head", "nose", 0, 2.6f, -4.6f, k); }
        if (ill == 3) on(b, g, "head", "frost", 0, 7.4f, 0, 1);
        if (ill == 1) for (int q = -1; q <= 1; q += 2) for (int i = 0; i < 4; i++) { float k = (s.ageInTicks * .035f + i / 4f) % 1, r = .32f * Mth.sin(Mth.PI * Math.min(1, k * 1.1f)) + .04f; ps.pushPose(); b.go(ps, "head"); ps.translate(q * (4.4f + 6 * k) / 16, -(4 + 7 * k * k) / 16, 0); ps.scale(-r, -r, r); ps.rotate(Axis.YP.rotationDegrees(i * 80)); g.piece("lesson/puff", 0xFFF2F6F4, true); ps.popPose(); }
    }
    /** Smoke instead of feet. */
    private static void hem(PropState s, Stage g) {
        PoseStack ps = g.ps(); float fold = s.state == FOLDS ? 1 - Mth.clamp(s.since / 6, 0, 1) : 1, in = Mth.clamp(s.ageInTicks / 9, 0, 1) * fold; if (in <= .02f) return;
        for (int i = 0; i < 7; i++) { float k = (s.ageInTicks * .018f + i / 7f) % 1, a = i * 2.4f + s.ageInTicks * .02f, r = (.42f + .4f * k) * Mth.sin(Mth.PI * Math.min(1, k * 1.05f + .12f)) * in; if (r < .02f) continue; ps.pushPose(); ps.translate(Mth.cos(a) * (.12f + .34f * k), .34f - .26f * k, Mth.sin(a) * (.12f + .34f * k)); ps.rotate(Axis.YP.rotationDegrees(i * 51 + s.ageInTicks)); ps.scale(r, r * .62f, r); g.piece("lesson/puff", 0xFF262134, false); ps.popPose(); }
    }
    private static void straw(PropState s, Stage g) {
        PoseStack ps = g.ps(); float t = s.ageInTicks, in = Mth.clamp(s.since / 6, 0, 1); in = 1 - (1 - in) * (1 - in); float lean = 0, rx = 0, rz = 12, lx = 0, lz = -12, in0 = 0; int p = pose(s.state);
        switch (p) { case STEP -> { rx = 178; rz = 6; lx = -28; lean = -12; } case WARD -> { rx = lx = 82; in0 = 34; lean = 12; } case OPEN -> { rz = 88; lz = -88; lean = -10; } case GLAD -> { rx = lx = 150; rz = 20; lz = -20; } case HIT -> { lean = -26; rx = lx = 50; rz = 50; lz = -50; } case CROSSED -> { rx = lx = 70; in0 = 56; lean = 5; } default -> {} }
        float wob = s.state == HIT ? 9 * Mth.sin(s.since * .8f) * Math.max(0, 1 - s.since / 20) : Mth.sin(t * .05f); ps.rotate(Axis.XP.rotationDegrees(-lean * in + wob)); ps.translate(0, .5f, 0); g.piece("lesson/dummy_trunk", -1, false);
        for (int q = -1; q <= 1; q += 2) { ps.pushPose(); ps.translate(q * 4.9f / 16, 11 / 16f, 0); float x = q > 0 ? rx : lx, z = q > 0 ? rz : lz; ps.rotate(Axis.ZP.rotationDegrees(z * in)); ps.rotate(Axis.YP.rotationDegrees(q * in0 * in)); ps.rotate(Axis.XP.rotationDegrees(x * in)); g.piece("lesson/dummy_arm", -1, false); ps.popPose(); }
    }
    /** The language of lessons and fights: a pale ring on the floor, a blue ball before the chest, gold light out of an open chest; a guard shows a rose ring. */
    private static void tell(PropState s, Stage g, Body b) {
        int pose = pose(s.state); if (pose == 0 || pose > 3 && pose != CROSSED) return; PoseStack ps = g.ps(); float grow = Math.min(1, s.since / 10), beat = 1 + .1f * Mth.sin(s.ageInTicks * .5f), tall = b == null ? 1.2f : b.look.shade ? 1.35f : 1.15f; ps.pushPose();
        if (pose == STEP) {
            ps.pushPose(); ps.translate(0, .05f, 0); Glow.flat(ps); g.light((p, v) -> { Glow.ring(p, v, .5f + grow * .7f, .14f, 0xE8E4D8, .8f); Glow.ring(p, v, .4f, .1f, 0xE8E4D8, .4f); }); ps.popPose();
            ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw)); if (b != null && b.has("hand_r")) { ps.scale(-1, -1, 1); ps.translate(0, -1.501f, 0); b.setupAnim(s); b.go(ps, "hand_r"); Vector3f at = ps.last().pose().transformPosition(0, .28f, -.06f, new Vector3f()); ps.popPose(); ps.pushPose(); Vector3f me = ps.last().pose().getTranslation(new Vector3f()); ps.translate(at.x - me.x, at.y - me.y, at.z - me.z); } else ps.translate(-.34f, 1.62f, 0); Glow.face(ps, g.cam()); g.light((p, v) -> { Glow.star(p, v, .55f * grow * beat, 0xFFF6E0, 1); Glow.disc(p, v, .3f * grow, 0xE8E4D8, .5f); });
        } else {
            float f = pose == WARD ? .52f : pose == OPEN ? .24f : .42f; ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw)); ps.translate(0, pose == WARD ? tall * .9f : pose == OPEN ? tall * 1.02f : tall * 1.05f, -f); float k = grow * beat; int rgb = pose == WARD ? 0x6FA8FF : pose == OPEN ? 0xFFC94A : 0xE0607A;
            if (pose == OPEN) g.light((p, v) -> { for (int i = 0; i < 3; i++) { float w = (.24f - i * .07f) * k, h = (.38f - i * .1f) * k, z = -.01f * i; int c = Glow.alpha(i == 2 ? 0xFFF6D8 : i == 1 ? 0xFFDC7A : 0xE08A1E, i == 0 ? .8f : .95f); Glow.quad(p, v, new float[]{0, -h, z}, new float[]{w, 0, z}, new float[]{0, h, z}, new float[]{-w, 0, z}, c, c, c, c); } });             // the open chest itself
            Glow.face(ps, g.cam()); g.light((p, v) -> { if (pose == CROSSED) { Glow.ring(p, v, .46f * k, .07f, rgb, .9f); Glow.ring(p, v, .33f * k, .05f, rgb, .7f); } else if (pose == OPEN) { Glow.star(p, v, .62f * k, rgb, .7f); Glow.disc(p, v, .85f * k, rgb, .35f); } else { Glow.disc(p, v, .62f * k, rgb, .45f); Glow.disc(p, v, .3f * k, 0x9CC4FF, .95f); Glow.disc(p, v, .17f * k, 0xFFFFFF, 1); Glow.ring(p, v, (.34f + .06f * Mth.sin(s.ageInTicks * .3f)) * k, .04f, 0xC8E0FF, .9f); } });
        }
        ps.popPose();
    }
}
