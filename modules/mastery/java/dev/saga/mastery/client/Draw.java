package dev.saga.mastery.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.util.Mth;
import org.joml.Vector3f;

import java.util.*;

/** All lesson props: single models, and things put together from several models that move. Nothing in here touches the world; time, state and place come with the PropState. */
final class Draw {
    private Draw() {}
    private static final float RAD = Mth.DEG_TO_RAD; private static final String L = "lesson/";
    /** Things that stand on the floor; everything else hangs with its middle at its position. */
    private static final Set<String> STANDS = Set.of("basket", "stand", "pot", "pod", "mandrake", "lantern", "flower", "moonpetal", "sunpetal", "silverfern", "bellfern", "bloodroot", "honeyroot", "starcap", "dullcap", "wardrobe", "cauldron", "track_fresh", "track_old", "thorns", "water", "bridge", "pawn", "roast", "coin",
            "sign", "weight", "bell", "dummy", "stone_rat", "goblet_broken", "desk", "plinth", "board_edge", "broken_piece", "rook", "bishop", "knight", "king");
    /** Signs to read: they turn to the viewer. */
    private static final Set<String> FACES = Set.of("stir_left", "stir_right", "sign_moon", "sign_sun", "sign_lion", "sign_ship", "sign_crown", "sign_tree", "sign_key", "sign_swan");
    /** Things that hang in the air and turn slowly, so that all sides show. Lit like the signs: a class has to tell them apart in a dark room. */
    private static final Set<String> TURNS = Set.of("fern", "berries", "root", "scale", "crystal", "mushroom", "letter", "quill", "coin", "book", "cushion");
    private static final Set<String> FORM = Set.of("goblet", "bird", "stone", "flame"), TILE = Set.of("thorns", "water", "bridge");
    static String model(String kind) { return kind.substring(kind.indexOf(':') + 1); }

    // ---- small helpers
    static float clamp(float v) { return Mth.clamp(v, 0, 1); }
    static float out(float k) { k = 1 - clamp(k); return 1 - k * k * k; }
    /** Out and a little too far, then back. */
    static float over(float k) { k = clamp(k) - 1; return 1 + 2.7f * k * k * k + 1.7f * k * k; }
    static void turn(PoseStack ps, float x, float y, float z) { if (y != 0) ps.rotate(Axis.YP.rotationDegrees(y)); if (x != 0) ps.rotate(Axis.XP.rotationDegrees(x)); if (z != 0) ps.rotate(Axis.ZP.rotationDegrees(z)); }
    /** From a model's middle to a point of it. */
    private static void to(PoseStack ps, float x, float y, float z) { ps.translate((x - 8) / 16, (y - 8) / 16, (z - 8) / 16); }
    private static void part(Stage g, String m, int col, boolean bright, Runnable place) { g.ps().pushPose(); place.run(); g.piece(L + m, col, bright); g.ps().popPose(); }
    private static float wave(float t, float speed, float shift) { return Mth.sin(t * speed + shift); }

    static void submit(PropState s, Stage g) {
        PoseStack ps = g.ps(); float t = s.ageInTicks; int col = s.color;
        switch (s.kind) {
            case "orb" -> { if (s.state == 3) return; ps.pushPose(); Glow.face(ps, g.cam()); float grow = Math.min(1, s.since / 5), base = s.size; int rgb = s.state == 4 ? 0x8A8A92 : col; float a = s.state == 0 ? .35f : 1;
                g.light((p, v) -> { Glow.disc(p, v, base * 1.9f, rgb, .22f * a); Glow.disc(p, v, base, rgb, .8f * a); Glow.disc(p, v, base * .5f, 0xFFFFFF, .9f * a); if (s.state == 1) Glow.ring(p, v, base * (1 + 2.4f * Math.max(0, 1 - s.since / 14)), .05f, 0xFFFFFF, .8f); if (s.state == 2) Glow.ring(p, v, base * (1 + grow * 1.6f), .06f, rgb, Math.max(0, .9f - s.since / 14)); }); ps.popPose(); }
            case "ring" -> { if (s.state == 3) return; ps.pushPose(); ps.rotate(Axis.YP.rotationDegrees(-s.yaw)); float pulse = s.state == 1 ? 1 + .04f * Mth.sin(t * .25f) : 1, a = s.state == 1 ? 1 : s.state == 2 ? .7f : .3f; int rgb = s.state == 2 ? 0x8AE697 : col;
                g.light((p, v) -> { Glow.ring(p, v, s.size * pulse, .5f, rgb, .25f * a); Glow.ring(p, v, s.size * pulse, .16f, rgb, a); Glow.ring(p, v, s.size * pulse, .06f, 0xFFFFFF, .9f * a); if (s.state == 1) Glow.disc(p, v, s.size * pulse, rgb, .1f); }); ps.popPose(); }
            case "mark", "beacon" -> { ps.pushPose(); ps.translate(0, .03f, 0); Glow.flat(ps); float r = s.size, a = s.state == 2 ? .25f : s.state == 1 ? 1 : .6f; g.light((p, v) -> { Glow.ring(p, v, r, .22f * Math.min(1, r), col, .8f * a); Glow.ring(p, v, r * (.35f + .6f * ((t * .03f) % 1)), .08f, 0xFFFFFF, .35f * a); Glow.disc(p, v, r, col, .16f * a); }); ps.popPose();
                if (s.kind.equals("beacon") || s.state == 1 && r > .9f) { ps.pushPose(); ps.rotate(Axis.YP.rotationDegrees(180 - g.cam().yRot)); float high = s.kind.equals("beacon") ? 40 : 2.4f, w = s.kind.equals("beacon") ? .5f : .25f; g.light((p, v) -> { int on = Glow.alpha(col, .4f), off = Glow.alpha(col, 0); Glow.quad(p, v, new float[]{-w, 0, 0}, new float[]{0, 0, 0}, new float[]{0, high, 0}, new float[]{-w, high, 0}, off, on, off, off); Glow.quad(p, v, new float[]{0, 0, 0}, new float[]{w, 0, 0}, new float[]{w, high, 0}, new float[]{0, high, 0}, on, off, off, off); }); ps.popPose(); } }
            case "goal" -> { ps.pushPose(); Glow.face(ps, g.cam()); boolean hit = s.state == 1; float r = s.size * (hit ? 1.1f : 1 + .05f * Mth.sin(t * .15f)); g.light((p, v) -> { Glow.ring(p, v, r, .12f, col, hit ? 1 : .75f); Glow.ring(p, v, r, .04f, 0xFFFFFF, hit ? .9f : .4f); if (hit) Glow.disc(p, v, r, col, .3f); }); ps.popPose(); }
            case "star" -> { ps.pushPose(); Glow.face(ps, g.cam()); float tw = 1 + .12f * Mth.sin(t * .17f + (float) s.x * 3); g.light((p, v) -> { Glow.disc(p, v, s.size * 1.6f, col, .25f); Glow.star(p, v, s.size * 1.5f * tw, col, 1); }); ps.popPose(); }
            case "smoke" -> brew(s, g);
            case "fire" -> fire(s, g);
            case "board" -> board(s, g);
            default -> { if (s.kind.startsWith("ribbon/")) ribbon(s, g); else item(s, g); }
        }
    }
    static void item(PropState s, Stage g) {
        String name = model(s.kind); PoseStack ps = g.ps(); ps.pushPose(); float in = s.ageInTicks < 8 ? over(s.ageInTicks / 8) : 1; boolean stands = STANDS.contains(name) || name.startsWith("jar_");
        // Arrives out of a turn of light and leaves the same way.
        if (s.state == dev.saga.mastery.LessonProp.LEAVING) in = Math.max(.02f, 1 - s.since / 5); float k = s.size * Math.max(.02f, in);
        if (s.state == dev.saga.mastery.LessonProp.LEAVING) s.state = s.stateBefore; if (in < 1) { float a = 1 - in; if (a > .05f) { ps.pushPose(); if (stands) ps.translate(0, .5f * s.size, 0); Glow.face(ps, g.cam()); int rgb = s.color == -1 ? 0xFFE9B0 : s.color; g.light((p, v) -> { Glow.ring(p, v, .15f + .55f * s.size * (1 - a), .06f, rgb, a); Glow.star(p, v, .5f * s.size * a + .1f, 0xFFF2CC, a); }); ps.popPose(); } }
        if (stands) ps.translate(0, .5f * k, 0);
        if (name.startsWith("vine")) { ps.scale(k, k, k); vine(s, g); }
        else if (name.startsWith("seal_")) seal(s, g, name.substring(5));
        else {
            boolean faces = FACES.contains(name), turns = TURNS.contains(name); if (!stands && !name.equals("rack") && !name.equals("drape") && !name.equals("dial") && !name.equals("orrery")) ps.translate(0, .03f * wave(s.ageInTicks, .08f, s.seed), 0);
            ps.rotate(Axis.YP.rotationDegrees((faces ? 180 - g.cam().yRot : turns ? s.ageInTicks * 1.8f % 360 : 180 - s.yaw) + (1 - Math.min(1, in)) * 220)); ps.scale(k, k, k); boolean bright = faces || turns || s.state == 1 || s.state == 2;
            shape(s, g, name, bright);
        }
        ps.popPose();
        if (s.state == 1 && GLOWS.contains(name)) { ps.pushPose(); if (stands) ps.translate(0, .5f * k, 0); Glow.face(ps, g.cam()); float r = .62f * k; g.light((p, v) -> Glow.ring(p, v, r, .08f, s.color == -1 ? 0xFFE9B0 : s.color, .7f)); ps.popPose(); }
    }
    /** Of these, state 1 means: done, or the one that counts. */
    private static final Set<String> GLOWS = Set.of("goblet", "bird", "stone", "flame", "bottle", "book", "cushion");

    /** The middle of the model is at the origin, the front looks north, one unit is one block. */
    private static void shape(PropState s, Stage g, String name, boolean bright) {
        PoseStack ps = g.ps(); float t = s.ageInTicks;
        if (FORM.contains(name) || TILE.contains(name)) { morph(s, g, name, bright); return; }
        if (name.startsWith("jar_")) { part(g, name.substring(4), -1, true, () -> { ps.translate(0, -.03f, 0); turn(ps, 0, 30, 0); ps.scale(.5f, .5f, .5f); }); g.piece(L + "jar", -1, bright); return; }
        switch (name) {
            case "wardrobe" -> wardrobe(s, g);
            case "pod" -> pod(s, g);
            case "orrery" -> orrery(s, g);
            case "dial" -> dial(s, g);
            case "drape" -> drape(s, g);
            case "snitch" -> { float f = 52 * wave(t, 2.6f, 0); ps.scale(.9f, .9f, .9f); g.piece(L + "snitch_ball", -1, bright); part(g, "snitch_wing", -1, bright, () -> { ps.translate(2.5f / 16, 1.2f / 16, 0); turn(ps, 0, -18, f); }); part(g, "snitch_wing_r", -1, bright, () -> { ps.translate(-2.5f / 16, 1.2f / 16, 0); turn(ps, 0, 18, -f); }); }
            case "feather" -> { float fly = s.state == 1 ? out(s.since / 12) : 0, sway = wave(t, .11f, s.seed); ps.translate(.05f * fly * wave(t, .07f, 1), 0, 0); turn(ps, 78 - 58 * fly + 6 * fly * sway, 14 * fly * wave(t, .05f, 2), -44 + 16 * fly * sway); g.piece(L + name, -1, true); if (fly > 0) { ps.pushPose(); ps.translate(0, -.1f, 0); g.light((p, v) -> Glow.disc(p, v, .8f * fly, s.color == -1 ? 0xFFE9B0 : s.color, .22f)); ps.popPose(); } }
            case "mandrake" -> { float mad = s.state == 1 ? 1 : .25f; ps.translate(0, .02f * mad * Math.abs(wave(t, .9f, 0)), 0); turn(ps, 9 * mad * wave(t, .7f, 1), 12 * mad * wave(t, .5f, 0), 13 * mad * wave(t, .9f, s.seed)); g.piece(L + name, -1, bright); }
            case "bell" -> g.piece(L + name, -1, bright);
            case "bludger" -> { turn(ps, t * 11 % 360, t * 7 % 360, 0); g.piece(L + name, -1, bright); }
            case "lantern" -> { g.piece(L + name, -1, bright); ps.pushPose(); ps.translate(0, -.1f, 0); Glow.face(ps, g.cam()); float r = 1.1f + .08f * wave(t, .5f, 0) + .05f * wave(t, 1.3f, 1); g.light((p, v) -> Glow.disc(p, v, r, 0xFFB860, .22f)); ps.popPose(); }
            case "letter" -> { turn(ps, 0, 0, 7 * wave(t, .1f, 0)); g.piece(L + name, -1, bright); }
            default -> g.piece(L + name, s.color, bright);
        }
    }

    // ---- Transfiguration
    /** One thing becomes the other in eight ticks: it is squeezed and spun, lies open like the net of a cube, and the new one swells out of it. */
    private static void morph(PropState s, Stage g, String name, boolean bright) {
        PoseStack ps = g.ps(); float n = s.kindSince; String was = model(s.before); boolean tile = TILE.contains(name), turning = n < 8 && !was.isEmpty() && (FORM.contains(was) || TILE.contains(was));
        if (s.state == 3) return;
        if (!turning) { form(s, g, name, bright); return; }
        float foot = tile ? -.5f : -.3f; ps.pushPose(); turn(ps, 0, n * 55, 0);
        if (n < 3) { float k = n / 3; ps.translate(0, foot, 0); ps.scale(1 + .25f * k, 1 - .72f * k, 1 + .25f * k); ps.translate(0, -foot, 0); form(s, g, was, bright); }
        else if (n > 4.5f) { float k = over((n - 4.5f) / 3.5f); ps.translate(0, foot, 0); ps.scale(.2f + .8f * k, .1f + .9f * k, .2f + .8f * k); ps.translate(0, -foot, 0); form(s, g, name, bright); }
        ps.popPose();
        if (n > 1.5f && n < 7) {
            float fold = n < 4 ? out((n - 1.5f) / 2.5f) : 1 - out((n - 4) / 3), q = tile ? .42f : .2f, a = .75f * (1 - Math.abs(n - 4.2f) / 2.9f); int rgb = s.color == -1 ? 0x5FD8C8 : s.color; ps.pushPose(); ps.translate(0, foot + .05f, 0); turn(ps, 0, n * 22, 0);
            g.light((p, v) -> { side(p, v, q, 0, 0, 0, rgb, a); for (int i = 0; i < 4; i++) { side(p, v, q, i * 90, 90 * (1 - fold), 1, rgb, a); } side(p, v, q, 0, 90 * (1 - fold), 2, rgb, a); }); ps.popPose();
        }
    }
    /** One of the six sides of a box that folds open: 0 floor, 1 wall, 2 lid on a wall. */
    private static void side(PoseStack.Pose p, com.mojang.blaze3d.vertex.VertexConsumer v, float q, float yaw, float up, int which, int rgb, float a) {
        float[][] k = {{-q, 0, -q}, {q, 0, -q}, {q, 0, q}, {-q, 0, q}}; float c = Mth.cos(up * RAD), z = Mth.sin(up * RAD), cy = Mth.cos(yaw * RAD), sy = Mth.sin(yaw * RAD);
        if (which > 0) for (float[] e : k) { float d = e[2] + q; float y, f; if (which == 1) { y = d * z; f = q + d * c; } else { float y0 = 2 * q * z, f0 = q + 2 * q * c, c2 = Mth.cos(2 * up * RAD), z2 = Mth.sin(2 * up * RAD); y = y0 + d * z2; f = f0 + d * c2; } float x = e[0]; e[0] = x * cy + f * sy; e[1] = y; e[2] = -x * sy + f * cy; }
        int in = Glow.alpha(rgb, a * .35f), edge = Glow.alpha(0xFFFFFF, a * .9f), none = Glow.alpha(rgb, a * .5f); Glow.quad(p, v, k[0], k[1], k[2], k[3], in, none, in, none);
        for (int i = 0; i < 4; i++) { float[] m = k[i], n = k[(i + 1) % 4], o = k[(i + 2) % 4], r = k[(i + 3) % 4]; float w = .09f; float[] n2 = {n[0] + (o[0] - n[0]) * w, n[1] + (o[1] - n[1]) * w, n[2] + (o[2] - n[2]) * w}, m2 = {m[0] + (r[0] - m[0]) * w, m[1] + (r[1] - m[1]) * w, m[2] + (r[2] - m[2]) * w}; Glow.quad(p, v, m, n, n2, m2, edge, edge, none, none); }
    }
    private static void form(PropState s, Stage g, String name, boolean bright) {
        PoseStack ps = g.ps(); float t = s.ageInTicks; ps.pushPose(); boolean tile = TILE.contains(name); if (!tile) ps.scale(.95f, .95f, .95f);
        switch (name) {
            case "bird" -> { float hop = Math.max(0, wave(t, .13f, s.seed) - .6f), f = hop > 0 ? 50 * wave(t, 1.7f, 0) : -58 + 4 * wave(t, .1f, 0); ps.translate(0, hop * .2f, 0); turn(ps, 0, 18 * wave(t, .03f, s.seed), 0); g.piece(L + "bird", -1, bright); part(g, "bird_wing", -1, bright, () -> { to(ps, 4.9f, 9, 8); turn(ps, 0, 0, -f); }); part(g, "bird_wing_r", -1, bright, () -> { to(ps, 11.1f, 9, 8); turn(ps, 0, 0, f); }); }
            case "flame" -> { float j = 1 + .06f * wave(t, .8f, s.seed) + .04f * wave(t, 1.7f, 1); ps.translate(0, -.5f, 0); ps.scale(2 - j, j, 2 - j); ps.translate(0, .5f, 0); g.piece(L + name, -1, true); Glow.face(ps, g.cam()); g.light((p, v) -> Glow.disc(p, v, .6f, 0xFF8A2A, .22f)); }
            case "goblet" -> { g.piece(L + name, -1, bright); if (model(s.before).equals("bird") && s.kindSince < 34 && s.seed % 3 == 0) { float k = clamp((34 - s.kindSince) / 6); turn(ps, 0, 9 * wave(t, 1.1f, 0), 0); ps.scale(k, k, k); g.piece(L + "tail", -1, bright); } }      // a little of the bird is left for a moment
            default -> g.piece(L + name, -1, bright);
        }
        ps.popPose();
    }
    /** The cloth of the nine niches. 0 away, 1 falls over them, 2 is pulled aside. */
    private static void drape(PropState s, Stage g) {
        PoseStack ps = g.ps(); float n = s.since; if (s.state != 1 && (s.state == 0 || n > 9)) return;
        if (s.state == 1) { float k = clamp(n / 7), fall = k * k, swing = n > 7 ? Math.max(0, 1 - (n - 7) / 9) * wave(n, .9f, 0) : 0; ps.translate(0, 1.47f + 1.6f * (1 - fall), 0); ps.scale(1, .25f + .75f * fall + .03f * swing, 1); turn(ps, 5 * swing, 0, 0); ps.translate(0, -1.47f, 0); }
        else { float k = clamp(n / 8); k *= k; ps.translate(-2.6f * k, .5f * k, .2f * k); turn(ps, 0, 20 * k, 16 * k); ps.scale(1 - .7f * k, 1 - .25f * k, 1); }
        g.piece(L + "drape", -1, false);
    }
    private static void board(PropState s, Stage g) {
        PoseStack ps = g.ps(); ps.pushPose(); ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw)); float k = s.size * 16 / 6, in = over(s.ageInTicks / 14); ps.translate(0, .5f * k - .03f - (1 - in) * .3f, 0); ps.scale(k, k, k); g.piece(L + "chessboard", -1, false);
        for (int i = 0; i < 4; i++) { int q = i; part(g, "board_edge", -1, false, () -> { ps.rotate(Axis.YP.rotationDegrees(90 * q)); ps.translate(0, 0, 24.85f / 16); }); } ps.popPose();
    }

    // ---- Defence
    /** 0 closed, 1 rattles, 2 open, 3 slams. */
    private static void wardrobe(PropState s, Stage g) {
        PoseStack ps = g.ps(); float t = s.ageInTicks, n = s.since, a = 0, shake = 0, open = 0;
        switch (s.state) { case 1 -> { shake = 1; a = 9 * Math.abs(wave(t, 1.9f, 0)); } case 2 -> { open = over(n / 9); a = 118 * open; } case 3 -> { float k = clamp(n / 4); open = s.stateBefore == 2 ? 1 - k * k : 0; a = 118 * open; shake = n > 3 && n < 12 ? (12 - n) / 9 : 0; } default -> a = Math.max(0, wave(t, .07f, 0) - .93f) * 60; }
        float knock = shake; ps.translate(0, -.5f, 0); turn(ps, 0, 0, 1.3f * knock * wave(t, 2.3f, 0)); ps.translate(.02f * knock * wave(t, 3.1f, 1), .5f + .03f * knock * Math.abs(wave(t, 1.9f, 0)), 0); g.piece(L + "wardrobe", -1, false); float angle = a, o = open;
        ps.translate(0, -.5f, 0); turn(ps, 0, 0, -1.6f); ps.translate(0, .5f, 0);
        part(g, "wardrobe_door", -1, false, () -> { to(ps, 2.25f, 11.4f, 3.3f); turn(ps, 0, angle, 0); }); part(g, "wardrobe_door_r", -1, false, () -> { to(ps, 13.75f, 11.4f, 3.3f); turn(ps, 0, -angle * .93f, 0); });
        if (o > .05f) {
            ps.pushPose(); to(ps, 8, 14, 3); g.light((p, v) -> { for (int i = 0; i < 3; i++) { float w = .3f - i * .08f, h = .62f - i * .12f; int mid = Glow.alpha(0x8FB4FF, .22f * o), off = Glow.alpha(0x6A80D8, 0); Glow.quad(p, v, new float[]{0, -h, 0}, new float[]{w, 0, 0}, new float[]{0, h, 0}, new float[]{-w, 0, 0}, off, off, off, off); Glow.quad(p, v, new float[]{-w, -h, 0}, new float[]{0, -h, 0}, new float[]{0, h, 0}, new float[]{-w, h, 0}, off, mid, mid, off); Glow.quad(p, v, new float[]{0, -h, 0}, new float[]{w, -h, 0}, new float[]{w, h, 0}, new float[]{0, h, 0}, mid, off, off, mid); } }); ps.popPose();
            for (int i = 0; i < 6; i++) { float k = (t * .022f + i / 6f) % 1, r = (.22f + .42f * k) * (k > .8f ? (1 - k) * 5 : 1) * o; int q = i; part(g, "puff", 0x2A2436, false, () -> { to(ps, 8 + 5 * wave(q, 2.1f, 0) * (.5f + k), 4 + 3 * k, 3.5f - 9 * k); turn(ps, 0, q * 70 + t, 0); ps.scale(r, r * .7f, r); }); }
        }
    }

    // ---- Potions
    /** A pot at work: liquid, bubbles and smoke in the colour asked for. 1 and 2: the ladle goes round the way the pupil must turn. 3: done. */
    private static void brew(PropState s, Stage g) {
        PoseStack ps = g.ps(); float t = s.ageInTicks; boolean stir = s.state == 1 || s.state == 2, done = s.state == 3; int c = s.color, dir = s.state == 2 ? -1 : 1; float w = s.size; ps.pushPose(); ps.translate(0, -.44f, 0);
        part(g, "liquid", c, false, () -> { turn(ps, 0, stir ? -dir * t * 5 : t * .6f, 0); ps.translate(0, .012f * wave(t, .2f, 0), 0); ps.scale(1.05f * w, 1, 1.05f * w); });
        for (int i = 0; i < 5; i++) { float k = (t * (.028f + i * .003f) + i * .37f) % 1, a = i * 2.4f + Mth.floor(t * (.028f + i * .003f) + i * .37f) * 1.7f, r = .24f * w * Mth.sqrt((i * .37f + .2f) % 1), q = .17f * (k < .85f ? out(k / .85f) : 0); if (q > .01f) part(g, "bubble", c, false, () -> { ps.translate(r * Mth.cos(a), .02f + .03f * k, r * Mth.sin(a)); ps.scale(q, q, q); }); }
        if (!stir) for (int i = 0; i < 7; i++) { float k = (t * .012f + i / 7f) % 1, r = .62f * Mth.sqrt(w) * Mth.sin(Mth.PI * Math.min(1, k * 1.15f)) * (.6f + .5f * k); int q = i; if (r > .02f) part(g, "puff", c, true, () -> { ps.translate(.17f * w * wave(k * 4, 1, q * 2.1f) * (1 + .5f * k), .1f + k * 1.05f, .17f * w * wave(k * 4, 1, q * 1.3f + 1) * (1 + .5f * k)); turn(ps, 0, q * 77 + t * 1.5f, 0); ps.scale(r, r, r); }); }
        else {
            float a = dir * t * .13f, r = .2f * w;
            part(g, "ladle", -1, true, () -> { ps.translate(r * Mth.cos(a), -.06f, r * Mth.sin(a)); turn(ps, 0, -a / RAD, 0); turn(ps, 0, 0, -16); ps.translate(0, .5f, 0); });
            g.light((p, v) -> { int n = 16; for (int i = 0; i < n; i++) { float a0 = a - dir * i * .3f, a1 = a - dir * (i + 1) * .3f, f0 = .8f * (1 - i / (float) n), f1 = .8f * (1 - (i + 1) / (float) n); for (int q = 0; q < 2; q++) { float ri = r + .06f - q * .035f, ro = r + .22f + q * .03f, y = .1f; int c0 = Glow.alpha(q == 0 ? 0xFFF4D0 : 0xFFC94A, f0 * (q == 0 ? 1 : .5f)), c1 = Glow.alpha(q == 0 ? 0xFFF4D0 : 0xFFC94A, f1 * (q == 0 ? 1 : .5f)); Glow.quad(p, v, new float[]{ri * Mth.cos(a0), y, ri * Mth.sin(a0)}, new float[]{ro * Mth.cos(a0), y, ro * Mth.sin(a0)}, new float[]{ro * Mth.cos(a1), y, ro * Mth.sin(a1)}, new float[]{ri * Mth.cos(a1), y, ri * Mth.sin(a1)}, c0, c0, c1, c1); } } });
        }
        if (done) { ps.translate(0, .5f, 0); Glow.face(ps, g.cam()); g.light((p, v) -> { Glow.disc(p, v, .7f, 0xFFE9A0, .3f); Glow.star(p, v, .5f + .08f * wave(t, .2f, 0), 0xFFE9A0, .8f); }); }
        ps.popPose();
    }
    /** 0 sinking, 1 good, 2 too hot. */
    private static void fire(PropState s, Stage g) {
        PoseStack ps = g.ps(); float t = s.ageInTicks, k = s.size * (s.state == 0 ? .45f : s.state == 2 ? .85f : .65f), j = 1 + .07f * wave(t, .8f, 0) + .05f * wave(t, 1.9f, 1); int rgb = s.state == 0 ? 0x5A6A9A : s.state == 2 ? 0xFFF0B0 : 0xFF8A2A; ps.pushPose(); ps.pushPose(); ps.translate(0, .5f * k * j, 0); ps.scale(k * (2 - j), k * j, k * (2 - j)); g.piece(L + "flame", -1, true); ps.popPose();
        ps.translate(0, .3f * k, 0); Glow.face(ps, g.cam()); g.light((p, v) -> Glow.disc(p, v, (s.state == 2 ? 1.1f : .7f) * s.size, rgb, .4f)); ps.popPose();
    }

    // ---- Herbology
    private static final int ASLEEP = 0, CREAK = 1, AWAKE = 2;
    /** A tuft of arms, each a chain of six joints. Asleep they lie coiled and breathe; they creak and lift their tips towards whoever is near; awake they stand wide and lash. */
    private static void vine(PropState s, Stage g) {
        int now = vineMode(s.kind), was = s.before.contains("vine") ? vineMode(s.before) : now; float mix = clamp(s.kindSince / (now == AWAKE ? 4 : 10)); mix = mix * mix * (3 - 2 * mix); double far = g.far(s); int arms = far > 22 ? 3 : 5, joints = far > 30 ? 4 : 6; PoseStack ps = g.ps(); boolean wild = now == AWAKE;
        float near = (float) Math.toDegrees(Math.atan2(-(g.cam().pos.x - s.x), -(g.cam().pos.z - s.z)));
        for (int i = 0; i < arms; i++) {
            float own = s.seed % 90 + i * 360f / arms + 17 * Mth.sin(i * 5.1f + s.seed), aim = own + Mth.wrapDegrees(near - own) * .55f * (now == CREAK ? mix : was == CREAK ? 1 - mix : 0); ps.pushPose(); ps.rotate(Axis.YP.rotationDegrees(aim)); ps.translate(0, 0, -.1f);
            for (int j = 0; j < joints; j++) {
                float x = Mth.lerp(mix, bend(was, 0, i, j, s), bend(now, 0, i, j, s)), z = Mth.lerp(mix, bend(was, 1, i, j, s), bend(now, 1, i, j, s)); turn(ps, -x, 0, z); String m = L + "vine_" + (wild ? "wild_" : "") + (j >= joints - 1 ? 2 : j > joints / 2 - 1 ? 1 : 0);
                ps.pushPose(); ps.translate(0, .5f, 0); g.piece(m, -1, false); ps.popPose(); ps.translate(0, .24f, 0); ps.scale(.93f, .93f, .93f);
            }
            ps.popPose();
        }
    }
    private static int vineMode(String kind) { return kind.endsWith("creak") ? CREAK : kind.endsWith("awake") ? AWAKE : ASLEEP; }
    /** Degrees of one joint: axis 0 outwards, 1 sideways. */
    private static float bend(int mode, int axis, int arm, int j, PropState s) {
        float t = s.ageInTicks, p = s.seed + arm * 1.9f; int hand = arm % 2 == 0 ? 1 : -1;
        return switch (mode) {
            case ASLEEP -> axis == 0 ? (j == 0 ? 66 : 7 - j * 1.5f) + 2.2f * wave(t, .06f, p) : j == 0 ? 0 : hand * (26 + j * 7) + 1.5f * wave(t, .06f, p + j);
            case CREAK -> axis == 0 ? (j == 0 ? 52 : -13) + 1.6f * wave(t, 1.5f, p + j) : hand * 7 * Mth.sin(j * 1.3f) + 1.4f * wave(t, 1.9f, p - j);
            default -> axis == 0 ? (j == 0 ? 22 + arm % 2 * 20 : 9 * Mth.sin(j * 1.1f)) + 15 * wave(t, .32f, p - j * .75f) : 17 * wave(t, .27f, p * 1.7f - j * .8f);
        };
    }
    /** 5: picked; the empty sepals stay open. */
    private static void pod(PropState s, Stage g) {
        PoseStack ps = g.ps(); float t = s.ageInTicks, b = 1 + .025f * wave(t, .09f, s.seed), open = s.state == 5 ? over(s.since / 8) : 0; if (s.state != 5) { ps.pushPose(); ps.translate(0, -.5f, 0); ps.scale(b, 2 - b, b); ps.translate(0, .5f, 0); g.piece(L + "pod", -1, false); ps.popPose(); } else g.piece(L + "pod_cup", -1, false);
        for (int i = 0; i < 5; i++) { float a = i * 72 + 20, lean = 9 + 2 * wave(t, .09f, s.seed) + 52 * open + 8 * i % 3; part(g, "pod_sepal", -1, false, () -> { to(ps, 8, 1, 8); ps.rotate(Axis.YP.rotationDegrees(a)); ps.translate(0, 0, -2.2f / 16); turn(ps, -lean, 0, 0); ps.translate(0, .5f, 0); ps.scale(.98f, .98f, .98f); }); }
        if (s.state == 5 && s.since < 12) { float k = s.since / 12; ps.translate(0, -.2f + k * .7f, 0); Glow.face(ps, g.cam()); g.light((p, v) -> { Glow.disc(p, v, .5f, 0xF2A0C0, .6f * (1 - k)); Glow.star(p, v, .6f * (1 - k) + .1f, 0xFFD8E8, 1 - k); }); }
    }

    // ---- Astronomy
    static final int[] RING_PLANET = {0, 1, 2, 3, 4};
    /** The brass machine. state: number of rings (3 or 5), then three bits for the place of each, outermost first. The rings lean like a clock face towards the class. */
    private static void orrery(PropState s, Stage g) {
        PoseStack ps = g.ps(); int n = s.state & 7, was = s.stateBefore & 7; if (n != 3 && n != 5) return; float t = s.ageInTicks, go = was == n ? out(s.since / 9) : 1; boolean bright = true;
        for (int q : n == 3 ? new int[]{0} : new int[]{-3, 3}) {
            part(g, "orrery", -1, bright, () -> ps.translate(q, 0, 0)); float drop = n == 3 ? 4.3f : 6.2f, k = (drop - 1.3f) / 1.98f; part(g, "orrery_foot", -1, false, () -> { ps.translate(q, -drop + .5f * k, 0); ps.scale(k * .8f, k, k * .8f); });
            ps.pushPose(); ps.translate(q, 0, 0); Glow.face(ps, g.cam()); g.light((p, v) -> { Glow.disc(p, v, .9f + .05f * wave(t, .1f, q), 0xFFC860, .35f); }); ps.popPose();
        }
        for (int i = 0; i < n; i++) {
            int at = s.state >> 3 + i * 3 & 7, old = s.stateBefore >> 3 + i * 3 & 7; float from = was == n ? old : at, d = at - from; d -= 8 * Math.round(d / 8); float a = (from + d * go) * 45, x = n == 3 || i == 0 ? 0 : i < 3 ? 3 : -3, r = n == 3 ? new float[]{3, 2.1f, 1.2f}[i] : i == 0 ? 5.4f : i % 2 == 1 ? 2.1f : 1.2f; int thin = r > 2.5f ? 0 : r > 1.5f ? 1 : 2; ps.pushPose(); ps.translate(x, 0, 0);
            ps.pushPose(); turn(ps, 126.87f, 0, 0); ps.rotate(Axis.YP.rotationDegrees(a)); float k = r * 16 / 14.6f; ps.scale(k, k, k); g.piece(L + "orrery_ring" + thin, -1, true); ps.popPose();
            float ca = Mth.cos(a * RAD), sa = Mth.sin(a * RAD); ps.translate(-sa * r, ca * r * .8f, ca * r * .6f); ps.scale(.9f, .9f, .9f); turn(ps, 0, t * (1 + i * .3f) % 360, 0); g.piece(L + "planet" + RING_PLANET[i], -1, true); ps.popPose();
        }
    }
    /** state 8 and up: the place of the ring, 0 to 7; otherwise the hand rests. */
    private static void dial(PropState s, Stage g) {
        PoseStack ps = g.ps(); int at = s.state >= 8 ? s.state - 8 : 0, old = s.stateBefore >= 8 && s.stateBefore < 16 ? s.stateBefore - 8 : at; float d = at - old; d -= 8 * Math.round(d / 8); float a = (old + d * over(s.since / 7)) * 45; g.piece(L + "dial_foot", -1, false);
        to(ps, 8, 5, 8); turn(ps, -58, 0, 0); to(ps, 8, 11, 8); ps.rotate(Axis.YP.rotationDegrees(180)); g.piece(L + "dial", s.color, true); ps.rotate(Axis.YP.rotationDegrees(-a)); g.piece(L + "dial_hand", s.color, true);
    }

    // ---- Charms
    /** "ribbon/x,y,z;x,y,z;...": a line of light through the points, as far as it has been drawn (state). state 50: finished, shines and fades. */
    private static void ribbon(PropState s, Stage g) {
        float[][] p = points(s.kind); boolean all = s.state >= 50; int lit = all ? p.length : Math.min(s.state, p.length); if (lit == 0) return; float grow = all ? 1 : out(s.since / 7), fade = all ? clamp((26 - s.since) / 10) : 1, pulse = all ? 1 + .5f * Math.max(0, 1 - s.since / 10) : 1; if (fade <= 0) return; PoseStack ps = g.ps(); Vector3f eye = new Vector3f((float) (g.cam().pos.x - s.x), (float) (g.cam().pos.y - s.y), (float) (g.cam().pos.z - s.z)); int rgb = s.color;
        g.light((m, v) -> {
            for (int i = 1; i < lit; i++) {
                float k = i == lit - 1 ? grow : 1; float[] a = p[i - 1], b = p[i], c = {a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k}; int parts = 6; float[] q = a;
                for (int j = 1; j <= parts; j++) { float f = j / (float) parts, sag = .05f * Mth.sin(Mth.PI * f) * Mth.sin(s.ageInTicks * .12f + i); float[] r = {a[0] + (c[0] - a[0]) * f, a[1] + (c[1] - a[1]) * f + sag, a[2] + (c[2] - a[2]) * f}; strip(m, v, q, r, eye, .11f * pulse, rgb, .55f * fade); strip(m, v, q, r, eye, .035f * pulse, 0xFFFFFF, .95f * fade); q = r; }
            }
        });
        if (all) for (float[] q : p) { ps.pushPose(); ps.translate(q[0], q[1], q[2]); Glow.face(ps, g.cam()); g.light((m, v) -> Glow.star(m, v, .3f * pulse, rgb, fade)); ps.popPose(); }
    }
    static float[][] points(String kind) { String[] l = kind.substring(7).split(";"); float[][] p = new float[l.length][3]; for (int i = 0; i < l.length; i++) { String[] q = l[i].split(","); for (int j = 0; j < 3; j++) p[i][j] = Float.parseFloat(q[j]); } return p; }
    /** A soft line that always shows its broad side. */
    private static void strip(PoseStack.Pose m, com.mojang.blaze3d.vertex.VertexConsumer v, float[] a, float[] b, Vector3f eye, float w, int rgb, float alpha) {
        Vector3f d = new Vector3f(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = d.cross(eye.x - a[0], eye.y - a[1], eye.z - a[2], new Vector3f()); if (n.lengthSquared() < 1e-8f) return; n.normalize(w); int on = Glow.alpha(rgb, alpha), off = Glow.alpha(rgb, 0);
        for (int q = -1; q <= 1; q += 2) Glow.quad(m, v, a, b, new float[]{b[0] + n.x * q, b[1] + n.y * q, b[2] + n.z * q}, new float[]{a[0] + n.x * q, a[1] + n.y * q, a[2] + n.z * q}, on, on, off, off);
    }

    // ---- a new rank
    /** Sixty ticks: a great wax seal is pressed into the air, shines, cracks in two, and its light goes to the wand. The prop looks at the player (yaw). */
    static final int SEAL = 62;
    private static void seal(PropState s, Stage g, String subject) {
        PoseStack ps = g.ps(); float t = s.ageInTicks, press = clamp(t / 7), crack = clamp((t - 36) / 10), go = clamp((t - 42) / 14); int rgb = s.color; ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw));
        if (crack < 1) {
            float k = s.size * (t < 7 ? 2.1f - 1.1f * press * press : 1 + .08f * Math.max(0, 1 - (t - 7) / 5)), tilt = 10 * (1 - press), e = crack * crack; ps.pushPose(); turn(ps, tilt, 6 * wave(t, .09f, 0), 0); ps.scale(k, k, k); float shrink = 1 - .6f * e; if (crack == 0) g.piece(L + "mark_" + subject, -1, true); else if (crack < .6f) { ps.pushPose(); ps.translate(0, 0, -.25f * crack); ps.scale(1 + crack, 1 + crack, 1); g.piece(L + "mark_" + subject, -1, true); ps.popPose(); }
            part(g, "wax_a", rgb, true, () -> { ps.translate(-.55f * e, -.7f * e * e, 0); turn(ps, 0, -40 * e, 50 * e); ps.scale(shrink, shrink, shrink); }); part(g, "wax_b", rgb, true, () -> { ps.translate(.55f * e, -.55f * e * e, 0); turn(ps, 0, 40 * e, -50 * e); ps.scale(shrink, shrink, shrink); }); ps.popPose();
        }
        float glow = t < 7 ? 0 : t < 36 ? .35f + .1f * wave(t, .3f, 0) : 1 - .3f * go; if (glow <= 0 || t > 58) return;
        ps.pushPose(); ps.translate(-.25f * go, -.45f * go * go, -1.5f * go); Glow.face(ps, g.cam()); float r = s.size * (1 - .75f * go);
        g.light((p, v) -> { Glow.disc(p, v, 1.1f * r, rgb, .35f * glow); if (t >= 7 && t < 19) Glow.ring(p, v, .5f + (t - 7) * .12f, .1f, 0xFFF2CC, 1 - (t - 7) / 12); if (crack > 0) { for (int i = 0; i < 2; i++) Glow.star(p, v, (1.1f + .5f * crack) * r, i == 0 ? rgb : 0xFFF2CC, glow); Glow.disc(p, v, .35f * r, 0xFFFFFF, .9f * glow); } }); ps.popPose();
    }
}
