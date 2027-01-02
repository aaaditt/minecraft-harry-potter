package dev.saga.vfx.client;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Saga;
import dev.saga.vfx.Sounds;
import dev.saga.vfx.engine.Field;
import dev.saga.vfx.engine.V3;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.attribute.EnvironmentAttributes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.biome.Biome;

/** Background sound at Hogwarts: one loop for the place, one for the mood, and single far sounds now and then. */
final class Ambience {
    private Ambience() {}
    private static final class Loop extends AbstractTickableSoundInstance {
        float goal; final float speed; final int follow; int layer; private int age;
        @Override public net.minecraft.client.sounds.WeighedSoundEvents getSoundEvent() { return age > 15 ? null : super.getSoundEvent(); }
        Loop(String e, float goal, int follow) { super(Sounds.event(e), Sounds.source(e), SoundInstance.createUnseededRandom()); looping = true; delay = 0; volume = .001f; this.goal = goal; this.follow = follow; speed = follow < 0 ? .012f : .15f; relative = follow < 0; attenuation = follow < 0 ? Attenuation.NONE : Attenuation.LINEAR; }
        boolean loud() { return volume > .01f; }
        @Override public boolean canStartSilent() { return true; }
        @Override public void tick() {
            age++; if (follow >= 0) { ClientLevel l = Minecraft.getInstance().level; Entity e = l == null ? null : l.getEntity(follow); if (e == null || !Effects.struggling(follow)) goal = 0; else { x = e.getX(); y = e.getEyeY(); z = e.getZ(); float b = Effects.balance(follow), w = Math.clamp((b - .5f) * 2.6f, 0, 1), s = Math.clamp((.5f - b) * 2.6f, 0, 1); goal = layer == 0 ? 1 - .35f * (w + s) : layer == 1 ? w : s; pitch = layer == 0 ? 1 + .1f * (w - s) : layer == 1 ? .9f + .35f * w : 1 - .18f * s; } }
            volume = goal > volume ? Math.min(goal, volume + speed) : Math.max(goal, volume - speed); if (volume <= .0005f && goal <= 0 && (follow < 0 || !Effects.struggling(follow))) stop();
        }
    }
    private static final Map<String, Loop> LOOPS = new HashMap<>(); private static int ticks, hour = -1;
    static void reset() { LOOPS.values().forEach(l -> l.goal = 0); LOOPS.clear(); hour = -1; }
    /** Three voices for the one who began it: the knot itself, a clear chord that climbs when he wins, a groan when he gives way. */
    static void struggle(int player) { String[] e = {"loop", "win", "lose"}; for (int i = 0; i < 3; i++) { Loop l = new Loop("vfx.struggle." + e[i], i == 0 ? 1 : 0, player); l.layer = i; Minecraft.getInstance().getSoundManager().play(l); } }

    static void tick(Minecraft mc) {
        if (mc.level == null || mc.player == null || mc.level.dimension() != Saga.HOGWARTS) { if (!LOOPS.isEmpty()) reset(); return; }
        ticks++; V3 c = EntityBody.v(mc.gameRenderer.mainCamera().position()); BlockPos b = BlockPos.containing(c.x(), c.y(), c.z()); boolean open = mc.level.canSeeSky(b);
        if (ticks % 20 == 0) {
            Map<String, Float> want = new HashMap<>(); String place = place(mc.level, c, b), mood = Mood.id(); boolean deep = place.equals("chamber") || place.equals("dungeon"); float quiet = mood.equals("truce") || mood.equals("white") ? .15f : mood.equals("grave") ? .4f : 1;
            if (!place.isEmpty()) want.put("vfx.place." + place, .5f * quiet);
            switch (mood) { case "cold", "rust", "storm", "battle" -> { if (!deep) want.put("vfx.mood.wind", open ? .45f : .12f); } case "dark_mark" -> want.put("vfx.mood.choir", open ? .6f : .3f); case "decree" -> { if (!open && !deep) want.put("vfx.mood.clock", .5f); } case "festival" -> { if (!deep) want.put("vfx.mood.crowd", open ? .22f : .12f); } case "white" -> want.put("vfx.mood.note", .3f); default -> { } }
            Set<String> all = new HashSet<>(want.keySet()); all.addAll(LOOPS.keySet());
            for (String s : all) { float g = want.getOrDefault(s, 0f); Loop l = LOOPS.get(s); if (l != null && (l.isStopped() || g > 0 && !mc.getSoundManager().isActive(l) && l.loud())) { LOOPS.remove(s); l = null; } if (l != null) l.goal = g; else if (g > 0) { l = new Loop(s, g, -1); LOOPS.put(s, l); mc.getSoundManager().play(l); } }
        }
        single(mc, c, open); if (ticks % 20 == 13) local(mc, c, place(mc.level, c, b)); clock(mc);
    }
    private static String place(ClientLevel l, V3 c, BlockPos b) {
        if (near(c, Anchors.CHAMBER, 80) && c.y() < 58) return "chamber"; Holder<Biome> h = l.getBiome(b); String biome = h.unwrapKey().map(k -> k.identifier().getPath()).orElse("");
        if (biome.startsWith("forest")) return "forest"; if (biome.equals("village") || near(c, Anchors.HOGSMEADE, 70)) return "village"; if (biome.equals("white")) return ""; if (Math.hypot(c.x(), c.z()) < 130 && c.y() < 78 && !l.canSeeSky(b)) return "dungeon";
        if (near(c, Anchors.LAKE, 80)) return "lake"; if (Math.hypot(c.x(), c.z()) < 130 && c.y() > 76) return "castle"; return "";
    }
    private static boolean near(V3 c, Anchors a, double r) { return Math.hypot(c.x() - a.x, c.z() - a.z) < r; }
    /** What a place does by itself: about every 20 to 40 seconds, seldom twice the same. */
    private static void local(Minecraft mc, V3 c, String place) {
        Field f = Effects.FIELD; if (place.isEmpty() || f.rnd.nextDouble() > .036 || Mood.id().equals("white") || Mood.id().equals("truce")) return; double r = f.rnd.nextDouble(); boolean fight = Mood.id().equals("battle");
        String s = switch (place) { case "castle" -> fight ? "stone" : r < .3 ? "stairs" : r < .62 ? "portraits" : r < .88 ? "step" : "choir"; case "dungeon" -> r < .5 ? "step" : "stone"; case "chamber" -> "stone"; case "forest" -> "twig"; case "lake" -> "lap"; case "village" -> r < .5 ? "door" : "step"; default -> null; };
        if (s == null) return; V3 at = c.add(Field.circle(f.range(0, 6.28), f.range(8, 15))).add(0, s.equals("lap") ? -1 : f.range(-1, 4), 0); mc.level.playLocalSound(at.x(), at.y(), at.z(), Sounds.event("vfx.place." + s), SoundSource.AMBIENT, s.equals("choir") ? .35f : .5f, (float) f.range(.94, 1.06), false);
    }
    private static void single(Minecraft mc, V3 c, boolean open) {
        Field f = Effects.FIELD; if (ticks % 20 != 7) return; double r = f.rnd.nextDouble(); boolean day = Mood.daylight() > .5f; String s = null; float v = .6f;
        switch (Mood.id()) {
            case "clear", "festival" -> { if (open && day && r < .16) s = "birds"; else if (open && !day && r < .03) s = "owl"; } case "lamplight" -> { if (r < .035) { s = "owl"; v = open ? .7f : .25f; } }
            case "damp" -> { if (!open && r < .12) s = "drip"; } case "grave" -> { if (r < .02) s = "crow"; } case "rust" -> { if (open && r < .04) s = "shutter"; } case "battle" -> { if (r < .14) { s = "far_impact"; v = 1; } } case "dawn" -> { if (r < .2) s = "birds"; } default -> { }
        }
        if (s == null) return; V3 at = c.add(Field.circle(f.range(0, 6.28), f.range(9, 14))).add(0, f.range(2, 7), 0); mc.level.playLocalSound(at.x(), at.y(), at.z(), Sounds.event("vfx.mood." + s), SoundSource.AMBIENT, v, (float) f.range(.92, 1.08), false);
        if (s.equals("far_impact") && f.rnd.nextInt(3) == 0) CameraFx.shake(c, .16f, 4);
    }
    /** The tower bell at every full hour of the school day, 6 to 21. */
    private static void clock(Minecraft mc) {
        if (ticks % 10 != 3) return; float sun = mc.gameRenderer.mainCamera().attributeProbe().getValue(EnvironmentAttributes.SUN_ANGLE, 1); int now = Math.floorMod((int) Math.floor(sun / 15) + 12, 24), old = hour; hour = now;
        if (old >= 0 && now == (old + 1) % 24 && now >= 6 && now <= 21 && (Mood.id().equals("clear") || Mood.id().equals("festival") || Mood.id().equals("lamplight"))) mc.level.playLocalSound(0, 132, 24, Sounds.event("vfx.mood.bell"), SoundSource.AMBIENT, 5, 1, false);
    }
}
