package dev.saga.vfx.client;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Saga;
import dev.saga.vfx.Net;
import dev.saga.vfx.engine.Colors;
import dev.saga.vfx.engine.DarkMark;
import dev.saga.vfx.engine.Field;
import dev.saga.vfx.engine.Heaven;
import dev.saga.vfx.engine.Impostor;
import dev.saga.vfx.engine.Mote;
import dev.saga.vfx.engine.Painter;
import dev.saga.vfx.engine.Sprites;
import dev.saga.vfx.engine.V3;
import java.util.Map;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.attribute.EnvironmentAttribute;
import net.minecraft.world.attribute.EnvironmentAttributeProbe;
import net.minecraft.world.attribute.EnvironmentAttributes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.LightLayer;
import org.joml.Vector3f;
import org.joml.Vector3fc;
import org.joml.Vector4f;
import org.joml.Vector4fc;

/** Sky moods: colour of sky, fog, clouds and light, what is in the air, the dark mark, and the far outline of the castle. */
public final class Mood {
    private Mood() {}
    /** night: the colours are meant as they are; otherwise they darken after sunset. light: share of tint in the sky light. */
    private record Look(int sky, int fog, float stars, float dark, float light, float own, float warm, float white) {
        Look(int sky, int fog, float stars, boolean night, float light) { this(sky, fog, stars, night ? 1 : 0, light, 1, night ? .1f : .5f, 0); }
        Look warmed() { return new Look(sky, fog, stars, dark, light, own, 1, white); }
        /** A state between two looks. The clear sky has no colour of its own, so it takes the other's and only gives up its share. */
        static Look between(Look a, Look b, float t) {
            if (t <= 0) return a; if (t >= 1) return b; Look x = a.own == 0 ? b : a, y = b.own == 0 ? a : b;
            return new Look(Colors.mix(x.sky, y.sky, t), Colors.mix(x.fog, y.fog, t), l(a.stars, b.stars, t), l(x.dark, y.dark, t), l(a.light, b.light, t), l(a.own, b.own, t), l(a.warm, b.warm, t), l(a.white, b.white, t));
        }
        private static float l(float a, float b, float t) { return a + (b - a) * t; }
    }
    private static final Look CLEAR = new Look(0, 0, 1, 0, 0, 0, 1, 0);
    private static final Map<String, Look> LOOKS = Map.ofEntries(Map.entry("clear", CLEAR), Map.entry("lamplight", new Look(0x141A3C, 0x1E2446, 1, true, .15f)), Map.entry("damp", new Look(0x5C6B62, 0x7C897C, .3f, false, .35f)), Map.entry("cold", new Look(0x8FA3B5, 0xB4C4D2, .5f, false, .3f)), Map.entry("festival", new Look(0x6FA0F0, 0xF0DCA8, 1, false, .3f).warmed()),
            Map.entry("grave", new Look(0x24352B, 0x3A5140, .1f, true, .5f)), Map.entry("decree", new Look(0xA9B4C0, 0xC9D0D6, .4f, false, .15f)), Map.entry("storm", new Look(0x2A3040, 0x3C4454, 0, true, .3f)), Map.entry("dark_mark", new Look(0x16241C, 0x20382A, 0, true, .7f)), Map.entry("rust", new Look(0x7A4A34, 0xA06A4C, .2f, false, .45f)),
            Map.entry("battle", new Look(0x2B1712, 0x5C2A1A, 0, true, .6f)), Map.entry("truce", new Look(0x1A1C24, 0x2A2D36, .6f, true, .2f)), Map.entry("white", new Look(0xFFFFFF, 0xFFFFFF, 0, 1, 0, 1, .1f, 1)), Map.entry("dawn", new Look(0xF2A27C, 0xFFD9B0, .2f, false, .5f).warmed()));

    private static String id = "clear", before = "clear"; private static int bolt = 99; private static long boltSeed; private static final java.util.List<int[]> THUNDER = new java.util.ArrayList<>(); private static Look from = CLEAR, to = CLEAR; private static int fade, fadeAge, markAge, ticks, flash, nextFlash = 200; private static float pieces = 1, pieceShown = 1, mark; private static float day = 1;
    private static final float[] SHOWN = new float[Impostor.CHUNKS];

    static String id() { return id; }
    static float daylight() { return day; }
    static void reset() { id = before = "clear"; bolt = 99; THUNDER.clear(); from = to = CLEAR; now = null; fade = fadeAge = markAge = flash = 0; pieces = pieceShown = 1; mark = 0; rainSet = -1; open = 1; java.util.Arrays.fill(SHOWN, 0); }
    static void set(Net.Sky m) {
        pieces = m.pieces(); if (m.mood().equals(id)) return; String was = id; Look l = LOOKS.get(m.mood()); if (l == null) { Saga.LOG.warn("vfx: unknown mood '{}'", m.mood()); l = CLEAR; }
        from = shown(); to = l; now = null; before = id; id = m.mood(); fade = m.fade(); fadeAge = 0; pieceShown = pieces; if (id.equals("dark_mark")) { markAge = m.age(); if (m.age() < 40 && !was.equals(id)) { V3 at = new V3(DarkMark.X, DarkMark.Y, DarkMark.Z); Speech.play("vfx.mark.rise", at, 14, 1); } }
    }
    private static float progress() { return fade <= 0 ? 1 : Math.min(1, fadeAge / (float) fade); }
    private static Look now; private static float nowAt = -1;
    /** What is on the screen at this moment; the mix is made once per tick. */
    private static Look shown() { float t = progress(); if (now == null || nowAt != t) { now = Look.between(from, to, t); nowAt = t; } return now; }

    // ---- colours
    private static boolean mine(EnvironmentAttributeProbe p) { Minecraft mc = Minecraft.getInstance(); return mc.level != null && p == mc.gameRenderer.mainCamera().attributeProbe(); }
    /** Called by the mixin for every attribute the camera reads: first the sky, then what stands near. */
    public static <V> V change(EnvironmentAttributeProbe probe, EnvironmentAttribute<V> a, V v) { V r = sky(probe, a, v); return r == null || !Presence.tints() || !mine(probe) ? r : Presence.tint(a, r); }
    @SuppressWarnings("unchecked")
    private static <V> V sky(EnvironmentAttributeProbe probe, EnvironmentAttribute<V> a, V v) {
        if (a == (Object) EnvironmentAttributes.SKY_LIGHT_FACTOR && v instanceof Float f && mine(probe)) { day = Math.clamp((f - .24f) / .7f, 0, 1); }
        Look s; if (v == null || (s = shown()).own <= 0 && flash <= 0) return v;
        if (a == (Object) EnvironmentAttributes.SKY_COLOR && v instanceof Vector3fc c && mine(probe)) return (V) blend(s, c, true, 1);
        if (a == (Object) EnvironmentAttributes.FOG_COLOR && v instanceof Vector3fc c && mine(probe)) return (V) blend(s, c, false, probe.getValue(EnvironmentAttributes.FOG_END_DISTANCE, 1) < 64 && !id.equals("white") ? .35f : 1);
        if (a == (Object) EnvironmentAttributes.STAR_BRIGHTNESS && v instanceof Float f && mine(probe)) return (V) (Float) (f * s.stars);
        if (a == (Object) EnvironmentAttributes.CLOUD_COLOR && v instanceof Vector4fc c && mine(probe)) { Vector3f t = blend(s, new Vector3f(c.x(), c.y(), c.z()), false, .55f); return (V) new Vector4f(t.x, t.y, t.z, c.w()); }
        if (a == (Object) EnvironmentAttributes.SUNRISE_SUNSET_COLOR && v instanceof Vector4fc c && mine(probe)) return (V) new Vector4f(c.x(), c.y(), c.z(), c.w() * s.warm);
        if (a == (Object) EnvironmentAttributes.SKY_LIGHT_COLOR && v instanceof Vector3fc c && mine(probe)) return (V) new Vector3f(c).mul(tint(s));
        if (a == (Object) EnvironmentAttributes.SKY_LIGHT_FACTOR && v instanceof Float f && mine(probe)) { float x = f + (1 - f) * s.white; if (flash > 0) x += (1 - x) * .8f * Settings.flashes(); return (V) (Float) x; }
        return v;
    }
    // ---- with a shader pack
    /** A pack paints its own sky, fog and light and takes little of ours, so there the whole finished picture is graded (post_effect/fx_mood_&lt;name&gt;_1..4, by night _n1..4) and a storm is a real one. */
    private static final java.util.Set<String> GRADED = java.util.Set.of("lamplight", "damp", "cold", "festival", "grave", "decree", "storm", "dark_mark", "rust", "battle", "truce", "dawn"), NIGHT = java.util.Set.of("lamplight", "dark_mark", "battle", "truce", "storm", "grave");
    private static float open = 1, rainSet = -1, rainReal; private static boolean pack() { return IrisBridge.shaderPack(); }
    /** The grade that belongs on the picture now, or nothing. One at a time: the old one goes, then the new one comes. Under a roof most of it is taken back. */
    static net.minecraft.resources.Identifier grade(Minecraft mc) {
        if (mc.level == null || !pack()) return null; BlockPos eye = BlockPos.containing(mc.gameRenderer.mainCamera().position()); open += (Math.clamp(mc.level.getBrightness(LightLayer.SKY, eye) / 12f, .3f, 1) - open) * .06f;
        float t = progress(); String n = t < .5f ? before : id; if (!GRADED.contains(n)) return null; float k = (t < .5f ? 1 - t * 2 : t * 2 - 1) * open * (NIGHT.contains(n) ? 1 : .4f + .6f * day); int step = Math.min(4, Math.round(k * 4)); return step <= 0 ? null : Saga.id("fx_mood_" + n + (day < .35f ? "_n" : "_") + step);
    }
    /** The storm of the mood as weather, on this screen only; what the server says about rain is kept and given back. */
    private static void rain(ClientLevel l) {
        boolean want = id.equals("storm") && pack(); float is = l.getRainLevel(1); if (rainSet < 0 && !want) return; if (rainSet < 0 || Math.abs(is - rainSet) > .0001f) rainReal = is; float next = want ? Math.min(1, is + .02f) : Math.max(rainReal, is - .02f); l.setRainLevel(next); rainSet = l.getRainLevel(1); if (!want && rainSet <= rainReal + .0001f) { l.setRainLevel(rainReal); rainSet = -1; }
    }
    private static Vector3f tint(Look l) { Vector3f c = rgb(l.fog); float m = Math.max(.01f, Math.max(c.x, Math.max(c.y, c.z))); return new Vector3f(1).lerp(c.div(m), l.light); }
    private static Vector3f rgb(int c) { return new Vector3f((c >> 16 & 255) / 255f, (c >> 8 & 255) / 255f, (c & 255) / 255f); }
    private static Vector3f blend(Look l, Vector3fc vanilla, boolean sky, float weight) {
        Vector3f c = rgb(sky ? l.sky : l.fog).mul(l.dark + (1 - l.dark) * (.09f + .91f * day)), r = new Vector3f(vanilla).lerp(c, weight * l.own);
        if (flash > 0) r.lerp(new Vector3f(.75f, .8f, 1), .55f * Settings.flashes() * (flash / 4f)); return r;
    }

    // ---- air
    static void tick(Minecraft mc) {
        if (mc.level == null) return; ticks++; fadeAge++; rain(mc.level); pieceShown += (pieces - pieceShown) * .1f; if (Math.abs(pieces - pieceShown) < .002f) pieceShown = pieces;
        boolean on = id.equals("dark_mark"); mark = Math.clamp(mark + (on ? 1 : -.02f), 0, 1); if (on) markAge++; if (ticks % 20 == 0) parapet(mc.level, on && pieceShown > .1f && markAge > 60); if (flash > 0) flash--; bolt++; thunder();
        if (mc.level.dimension() == Saga.HOGWARTS && ticks % 10 == 0) loaded(mc.level); air(mc.level, mc);
    }
    /** Sound needs its time: the thunder follows its lightning by one to five seconds, and comes from there. */
    private static void thunder() { for (int i = THUNDER.size() - 1; i >= 0; i--) { int[] q = THUNDER.get(i); if (--q[0] > 0) continue; THUNDER.remove(i); if (id.equals("storm")) Speech.play("vfx.mood.thunder", EntityBody.v(Minecraft.getInstance().gameRenderer.mainCamera().position()).add(Math.cos(q[1]) * 60, 30, Math.sin(q[1]) * 60), 4, .8f + q[1] % 5 * .06f); } }
    private static V3 near(Field f, V3 c, double r, double lo, double hi) { double a = f.range(0, 6.283), d = Math.sqrt(f.rnd.nextDouble()) * r; return c.add(Math.cos(a) * d, f.range(lo, hi), Math.sin(a) * d); }
    private static boolean outside(ClientLevel l, V3 p) { return l.canSeeSky(BlockPos.containing(p.x(), p.y(), p.z())); }
    private static void air(ClientLevel l, Minecraft mc) {
        Field f = Effects.FIELD; V3 c = EntityBody.v(mc.gameRenderer.mainCamera().position()); int n = f.rnd.nextFloat() < f.amount ? 1 : 0; if (n == 0) return;
        switch (id) {
            case "lamplight" -> { for (int i = 0; i < 5; i++) { V3 p = near(f, c, 14, -4, 5); BlockPos b = BlockPos.containing(p.x(), p.y(), p.z()); int q = l.getBrightness(LightLayer.BLOCK, b); if (q > 6 && q < 13 && l.isEmptyBlock(b) && outside(l, p)) f.mote(Painter.GLOW, Sprites.GLOW, p).vel(f.dir().mul(.015)).drag(1).sway(.0025).twinkle().in(.25).size(.06, .03).color(0xFFF3FF9A, 0xFFB8D040).life((int) f.range(60, 120)); } }
            case "damp" -> mist(f, l, c, 0xFFA9B8AC, .22f, 4); case "grave" -> mist(f, l, c, 0xFF6E9C78, .34f, 2);
            case "cold" -> { boolean village = c.sub(new V3(Anchors.HOGSMEADE.x, c.y(), Anchors.HOGSMEADE.z)).len() < 90; double gust = Math.pow(Math.max(0, Math.sin(ticks * .011) * Math.sin(ticks * .0047 + 1)), 2); for (int i = f.n((village ? 10 : 2) + (int) (gust * 10)); i > 0; i--) { V3 p = near(f, c, i % 4 == 0 ? 6 : 17, 1, 9); if (outside(l, p)) f.mote(Painter.SOFT, i % 3 == 0 ? Sprites.SNOW : Sprites.DOT, p).vel(f.range(-.02, .02) + gust * .34, -.055 - gust * .03, f.range(-.02, .02) + gust * .12).drag(1).sway(.0015).lit().in(.15).size(i % 4 == 0 ? .07 : i % 3 == 0 ? .05 : .032, .028).color(0xE0FFFFFF).life(110); }
                if (ticks % 50 == 0) for (Entity e : l.players()) if (e.distanceToSqr(c.x(), c.y(), c.z()) < 900 && outside(l, EntityBody.v(e.getEyePosition()))) breath(f, e); }
            case "festival" -> { if (ticks % 3 == 0) { V3 p = near(f, c, 14, 3, 9); int[] col = {0xFFE8B23A, 0xFFB3202C, 0xFF274C8F, 0xFF1F6B45, 0xFFF3EBDC}; if (outside(l, p)) f.mote(Painter.SOFT, Sprites.CONFETTI, p).vel(f.range(-.03, .03), -.03, f.range(-.03, .03)).drag(1).sway(.003).tumble().lit().in(.12).size(.06, .05).color(col[f.rnd.nextInt(5)]).life(150); } }
            case "decree" -> { dust(f, l, c, 0xFFFFFDF2, .35f); dust(f, l, c, 0xFFFFFDF2, .35f); } case "dawn" -> { for (int i = 0; i < 3; i++) dust(f, l, c, 0xFFFFD9A0, .7f); }
            case "storm" -> { for (int i = pack() ? 0 : f.n(16); i > 0; i--) { V3 p = near(f, c, 13, 2, 10); if (!outside(l, p)) continue; double g = f.env.floor(p.x(), c.y() + 2, p.z()); f.mote(Painter.SOFT, Sprites.STREAK, p).vel(.07, -1.05, .03).drag(1).streak(.8).in(.02).lit().size(.011, .011).color(0x90B8C8E0).life(Double.isNaN(g) ? 14 : (int) Math.clamp((p.y() - g) / 1.05, 2, 16)); }
                if (--nextFlash <= 0) { nextFlash = 160 + f.rnd.nextInt(400); flash = 4; bolt = 0; boltSeed = f.rnd.nextInt(100000); THUNDER.add(new int[]{24 + f.rnd.nextInt(70), (int) boltSeed}); } }
            case "dark_mark" -> { if (ticks % 4 == 0) { V3 p = near(f, c, 14, -1, 7); if (outside(l, p)) f.mote(Painter.SOFT, Sprites.SMOKE0 + f.rnd.nextInt(4), p).vel(.02, -.01, 0).drag(1).lit().in(.3).size(.15, .3).color(0x502A5A3C, 0x20204030).life(80); } }
            case "rust" -> ash(f, l, c, 1, -.03, 0xFF6E5A50); case "truce" -> ash(f, l, c, 1, -.016, 0xFF9A9AA0);
            case "battle" -> { ash(f, l, c, 1, -.03, 0xFF4A3A34); if (ticks % 2 == 0) { V3 p = near(f, c, 16, -2, 5); if (outside(l, p)) f.mote(Painter.GLOW, Sprites.DOT, p).vel(f.range(-.02, .05), f.range(.01, .05), f.range(-.03, .03)).drag(1).sway(.004).twinkle().size(.035, .01).color(0xFFFFC060, 0xFFFF4A10).life(70); }
                if (ticks % 8 == 0 && l.dimension() == Saga.HOGWARTS) { int[][] fires = {{0, 125}, {-60, 95}, {70, 90}, {30, 135}}; int[] q = fires[ticks / 8 % 4]; double dx = q[0] - c.x(), dz = q[1] - c.z(), d = Math.hypot(dx, dz); if (d > 24 && d < 150) f.mote(Painter.SOFT, Sprites.SMOKE0 + f.rnd.nextInt(4), new V3(q[0] + f.range(-1, 1), 84, q[1] + f.range(-1, 1))).vel(.04, .22, .01).drag(.996).in(.15).size(2, 6).color(0xD0302624, 0x50453834).life(150); } }
            default -> { }
        }
        if (Minecraft.getInstance().level.dimension() == Saga.HOGWARTS) ceiling(f, l, c);
    }
    /** The enchanted ceiling of the Great Hall: small flames and flakes that are gone 4 blocks above the tables. */
    private static void ceiling(Field f, ClientLevel l, V3 c) {
        Anchors h = Anchors.GREAT_HALL; if (Math.abs(c.x() - h.x) > 26 || Math.abs(c.z() - h.z) > 34 || c.y() < h.y - 2 || c.y() > h.y + 24 || ticks % 2 != 0) return;
        V3 p = new V3(h.x + f.range(-12, 12), h.y + f.range(9, 15), h.z + f.range(-20, 20)); if (!l.isEmptyBlock(BlockPos.containing(p.x(), p.y(), p.z()))) return;
        if (ticks % 6 == 0) f.mote(Painter.GLOW, Sprites.FLAME, p).vel(0, 0, 0).drag(1).sway(.0006).rot(0).in(.2).size(.12, .08).color(0xFFFFE6A0, 0xFFFFB040).life(90);
        else { double fall = .035, end = h.y + 5; f.mote(Painter.SOFT, Sprites.SNOW, p).vel(0, -fall, 0).drag(1).sway(.0008).in(.2).size(.06, .02).color(0xC0FFFFFF, 0x40FFFFFF).life((int) Math.max(10, (p.y() - end) / fall)); }
    }
    static void breath(Field f, Entity e) { V3 d = EntityBody.v(e.getViewVector(1)), p = EntityBody.v(e.getEyePosition()).add(0, -.12, 0).add(d.mul(e == Minecraft.getInstance().getCameraEntity() ? .9 : .4)); for (int i = 0; i < 3; i++) f.mote(Painter.SOFT, Sprites.MIST, p).vel(d.mul(.02 + i * .008).add(0, .004, 0)).rot(0).in(.3).delay(i * 2).size(.05, .2).color(0x48FFFFFF).life(24); }
    private static void mist(Field f, ClientLevel l, V3 c, int col, float a, int every) { if (ticks % every != 0) return; V3 p = near(f, c, 18, 0, 0); double g = f.env.floor(p.x(), c.y() + 1, p.z()); if (Double.isNaN(g)) return; V3 q = new V3(p.x(), g + .3, p.z()); if (q.sub(c).len() > 3 && outside(l, q)) f.mote(Painter.SOFT, Sprites.MIST, q).vel(f.range(-.012, .012), .001, f.range(-.012, .012)).drag(1).rot(0).lit().in(.35).size(1.1, 1.7).color(Colors.alpha(col, a)).life(130); }
    private static void ash(Field f, ClientLevel l, V3 c, int n, double fall, int col) { for (int i = 0; i < 2; i++) { V3 p = near(f, c, i == 0 ? 15 : 6, 1, 8); if (outside(l, p)) f.mote(Painter.SOFT, Sprites.DOT, p).vel(f.range(-.015, .02), fall, f.range(-.015, .015)).drag(1).sway(.0025).lit().in(.15).size(i == 0 ? .03 : .05, .02).color(col).life(150); } }
    private static void dust(Field f, ClientLevel l, V3 c, int col, float a) { V3 p = near(f, c, 9, -2, 4); BlockPos b = BlockPos.containing(p.x(), p.y(), p.z()); if (l.getBrightness(LightLayer.SKY, b) > 4 && l.isEmptyBlock(b)) f.mote(Painter.GLOW, Sprites.DOT, p).vel(f.range(-.006, .006), -.004, f.range(-.006, .006)).drag(1).sway(.0008).in(.35).size(.016, .012).color(Colors.alpha(col, a * day)).life(120); }

    // ---- dark mark and far castle
    private static void parapet(ClientLevel l, boolean on) { for (int i = 0; i < 8; i++) { double a = i * Math.PI / 4; BlockPos p = new BlockPos((int) Math.round(90 + Math.cos(a) * 17), 143, (int) Math.round(Math.sin(a) * 17)); if (on) Phantoms.put(l, p, 7); else Phantoms.take(l, p); } }
    /** The game draws a chunk only when its neighbours are there too. */
    private static boolean drawable(ClientLevel l, int x, int z) { for (int a = -1; a < 2; a++) for (int b = -1; b < 2; b++) if (!l.getChunkSource().hasChunk(x + a, z + b)) return false; return true; }
    /** The client keeps about three chunks more than it draws, so a loaded chunk is not enough. Towards the end of the view Impostor itself dissolves the real walls into the far ones. */
    private static void loaded(ClientLevel l) {
        for (int i = 0; i < SHOWN.length; i++) { int x = i % 16 - 8, z = i / 16 - 8; boolean real = drawable(l, x, z); SHOWN[i] = Math.clamp(SHOWN[i] + (real ? -.25f : .25f), 0, 1); }
    }
    /** Daylight on far walls: dark blue at night, and the colour of the mood. */
    private static int sunlight() { Vector3f t = tint(shown()); int c = Colors.mix(0xFF303C5A, 0xFFFFFFFF, day); return 0xFF000000 | Math.round((c >> 16 & 255) * t.x) << 16 | Math.round((c >> 8 & 255) * t.y) << 8 | Math.round((c & 255) * t.z); }
    /** Where the sky turns the sun or the moon to: east, over the top, west. */
    private static V3 turned(float degrees) { double a = Math.toRadians(degrees); return new V3(-Math.sin(a), Math.cos(a), 0); }
    private static boolean tried;
    private static void castle(Minecraft mc) { if (tried) return; tried = true; try (var in = Impostor.class.getResourceAsStream("/assets/hogwarts_saga/fx/castle.bin")) { Impostor.load(in); } catch (java.io.IOException | RuntimeException e) { Saga.LOG.warn("vfx: the far castle cannot be read", e); } }
    private static Impostor.Water water(ClientLevel l) { BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos(); return (x, z) -> l.getFluidState(q.set(x, 62.5, z)).isSource() && l.isEmptyBlock(q.set(x, 63.5, z)); }
    static void draw(Painter p, LevelRenderContext c, float pt) {
        Minecraft mc = Minecraft.getInstance(); castle(mc); if (mc.level == null) return; float view = mc.options.getEffectiveRenderDistance() * 16;
        if (p.cy > 50 && mc.level.dimension() != net.minecraft.world.level.Level.NETHER) { float t = progress(), at = ticks + pt; var probe = mc.gameRenderer.mainCamera().attributeProbe(); V3 sun = turned(probe.getValue(EnvironmentAttributes.SUN_ANGLE, pt)), moon = turned(probe.getValue(EnvironmentAttributes.MOON_ANGLE, pt)); float lit = bolt < 12 ? (bolt < 3 ? 1 - bolt * .25f : bolt < 5 ? .15f : 1 - (bolt - 5) / 7f) * Settings.flashes() : 0;
            if (t < 1 && !before.equals(id)) Heaven.draw(p, new Heaven.Air(before, 1 - t, at, day, view, sun, moon, 0, 0)); Heaven.draw(p, new Heaven.Air(id, t, at, day, view, sun, moon, lit, boltSeed)); }
        if (mc.level.dimension() == Saga.HOGWARTS && p.cy > 50) {
            float all = 0; for (float a : SHOWN) all = Math.max(all, a); double d = Math.hypot(p.cx, p.cz);
            if ((all > 0 || d > view * .66 - 180) && d < 700) { var fog = c.levelState().cameraRenderState.fogData; int sky = 0xFF000000 | Math.round(fog.color.x * 255) << 16 | Math.round(fog.color.y * 255) << 8 | Math.round(fog.color.z * 255); Impostor.draw(p, SHOWN, sunlight(), sky, 1 - day * .85f, view, pack() ? .76f : 1); }
        }
        if (mc.level.dimension() == Saga.HOGWARTS && day < .8f && Math.hypot(p.cx, p.cz) < 330) Impostor.glints(p, 1 - day / .8f, ticks + pt, water(mc.level));
        if (mark > 0 && pieceShown > .001f) { double d = Math.sqrt(Math.pow(p.cx - DarkMark.X, 2) + Math.pow(p.cy - DarkMark.Y, 2) + Math.pow(p.cz - DarkMark.Z, 2)); p.pull = (float) Math.min(1, view * .75 / Math.max(1, d + 40)); DarkMark.draw(p, markAge + pt, pieceShown, mark); p.pull = 1; if (mc.level.dimension() == Saga.HOGWARTS && Math.hypot(p.cx, p.cz) < 330) DarkMark.mirror(p, markAge + pt, pieceShown, mark, water(mc.level)); }
    }
}
