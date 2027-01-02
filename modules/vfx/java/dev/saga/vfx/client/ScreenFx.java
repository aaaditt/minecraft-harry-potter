package dev.saga.vfx.client;

import dev.saga.core.api.Saga;
import dev.saga.vfx.Net;
import dev.saga.vfx.engine.Screens;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.resources.Identifier;

/** Full-screen effects: a post effect in three strengths where the picture itself changes, and overlays in the HUD. Nothing outlives death, a change of world or its own time. */
final class ScreenFx {
    private ScreenFx() {}
    private static final class Run { int age, life; double side; float p(float pt) { return Math.clamp((age + pt) / life, 0, 1); } float in(float pt, float a, float b) { return Math.clamp(Math.min((age + pt) / a, (life - age - pt) / b), 0, 1); } }
    private static final Map<String, Run> RUN = new HashMap<>();
    private static final Set<String> NAMES = Set.of("cold", "petrify", "vision", "dream", "hurt_magic", "victory", "fade", "low_light", "shock", "felix", "frost_edge", "mirror_break", "memory", "omen", "hush", "green_light");
    /** Effects that have shaders: post_effect/fx_&lt;name&gt;_1..3. */
    private static final Set<String> POST = Set.of("cold", "petrify", "vision", "dream", "memory", "low_light"), BLURRY = Set.of("vision", "dream", "memory");
    static final Identifier EDGE = Saga.id("textures/fx/edge.png");
    private static final Set<String> LOGGED = new HashSet<>();

    static void set(Net.ScreenFx m) {
        if (!NAMES.contains(m.effect())) { if (LOGGED.add(m.effect())) Saga.LOG.warn("vfx: unknown screen effect '{}'", m.effect()); return; }
        switch (m.effect()) { case "omen" -> { if (m.ticks() > 0) Presence.omen(); return; } case "hush" -> { Presence.hush(m.ticks()); return; } case "green_light" -> { if (m.ticks() > 0) Presence.green(m.ticks()); return; } default -> { } } // these belong to Presence
        Run r = RUN.get(m.effect()); if (m.ticks() <= 0) { if (r != null) r.life = Math.min(r.life, r.age + 10); return; }
        boolean steady = r != null && r.age > 8 && r.age < r.life - 10; if (steady) { r.life = Math.max(r.life, r.age + m.ticks()); return; } // called again while it runs: goes on without a jump
        Run n = new Run(); n.life = m.ticks(); n.side = side(); RUN.put(m.effect(), n); switch (m.effect()) { case "shock" -> { Speech.here("vfx.screen.shock", .9f, 1); CameraFx.shake(EntityBody.v(Minecraft.getInstance().gameRenderer.mainCamera().position()), .6f, 9); } case "vision", "memory" -> Speech.here("vfx.screen.vision", .7f, m.effect().equals("vision") ? 1 : 1.15f); case "mirror_break" -> Speech.here("vfx.screen.mirror_break", 1, 1); default -> { } }
    }
    static void clear() { RUN.clear(); LocalPlayer p = Minecraft.getInstance().player; if (p != null) post(p); }
    static void tick(Minecraft mc) { if (mc.player == null) return; if (!mc.player.isAlive()) RUN.clear(); RUN.values().removeIf(r -> ++r.age >= r.life); post(mc.player); }
    /** Keeps the effects of others in the list and swaps only ours. */
    private static void post(LocalPlayer p) {
        List<Identifier> now = p.getActivePostEffects(), want = new ArrayList<>(); for (Identifier i : now) if (!(i.getNamespace().equals(Saga.MOD_ID) && i.getPath().startsWith("fx_"))) want.add(i);
        for (Map.Entry<String, Run> e : RUN.entrySet()) if (POST.contains(e.getKey())) { float k = e.getValue().in(0, 12, 12); if (BLURRY.contains(e.getKey())) k *= .34f + .66f * Settings.blur(); int step = Math.min(3, (int) Math.ceil(k * 3 - .05f)); if (step > 0) want.add(Saga.id("fx_" + e.getKey() + "_" + step)); }
        Identifier grade = Mood.grade(Minecraft.getInstance()); if (grade != null) want.add(grade);
        if (Presence.post() > 0) want.add(Saga.id("fx_dread_" + Presence.post()));
        if (!want.equals(now)) p.setActivePostEffects(want);
    }

    private static int a(float f, int rgb) { return Math.round(Math.clamp(f, 0, 1) * 255) << 24 | rgb & 0xFFFFFF; }
    static void edge(GuiGraphicsExtractor g, Identifier t, int argb) { if (argb >>> 24 > 2) g.blit(RenderPipelines.GUI_TEXTURED, t, 0, 0, 0, 0, g.guiWidth(), g.guiHeight(), 256, 256, 256, 256, argb); }
    static void draw(GuiGraphicsExtractor g, DeltaTracker d) {
        Presence.draw(g, d); if (RUN.isEmpty()) return; float pt = d.getGameTimeDeltaPartialTick(false); int w = g.guiWidth(), h = g.guiHeight(); float flash = Settings.flashes(); Hud pen = new Hud(g);
        for (Map.Entry<String, Run> e : RUN.entrySet()) { Run r = e.getValue(); float k = r.p(pt), t = r.age + pt;
            switch (e.getKey()) {
                case "cold" -> { edge(g, EDGE, a(r.in(pt, 14, 14) * .55f, 0x0A1828)); Screens.frost(pen, w, h, r.in(pt, 40, 20) * .75f); }
                case "frost_edge" -> Screens.frost(pen, w, h, r.in(pt, 16, 20));
                case "petrify" -> { edge(g, EDGE, a(r.in(pt, 6, 10) * .8f, 0x2A2A2E)); }
                case "vision" -> edge(g, EDGE, a(r.in(pt, 10, 10) * (.75f + .15f * (float) Math.sin(t * .2)), 0x06140C));
                case "dream" -> { edge(g, EDGE, a(r.in(pt, 20, 20) * .45f, 0xF4EEFF)); Screens.lights(pen, w, h, t, r.in(pt, 20, 20)); }
                case "memory" -> { edge(g, EDGE, a(r.in(pt, 16, 16) * .5f, 0x141820)); Screens.ink(pen, w, h, t, r.in(pt, 30, 24)); }
                case "low_light" -> edge(g, EDGE, a(r.in(pt, 20, 20) * .8f, 0x000000)); case "hurt_magic" -> { edge(g, EDGE, a((1 - k) * (.3f + .3f * flash), 0x8E1040)); Screens.wound(pen, w, h, r.side, t, (1 - k) * (.55f + .45f * flash)); }
                case "victory" -> { edge(g, EDGE, a(r.in(pt, 8, 30) * .55f, 0xE8B84A)); g.fill(0, 0, w, h, a((1 - Math.min(1, t / 14)) * .4f * flash, 0xFFF2CC)); }
                case "felix" -> { edge(g, EDGE, a(r.in(pt, 20, 30) * (.24f + .06f * (float) Math.sin(t * .1)), 0xF0C040)); Screens.gold(pen, w, h, t, r.in(pt, 20, 30)); }
                case "fade" -> { float half = r.life * .5f, q = t < half ? t / (half * .7f) : (r.life - t) / (half * .8f); g.fill(0, 0, w, h, a(q, 0)); }
                case "shock" -> { g.fill(0, 0, w, h, a((1 - Math.min(1, t / 7)) * .7f * flash, 0xFFFFFF)); edge(g, EDGE, a((1 - k) * .8f, 0x100818)); }
                case "mirror_break" -> Screens.mirror(pen, w, h, t, r.life, flash, Settings.calm());
                default -> { }
            }
        }
    }
    private static final Identifier ATLAS = Saga.id("textures/fx/atlas.png");
    /** The HUD as the drawings of the engine want it. Large pictures of the sheet are 64 pixels wide, small ones 32. */
    record Hud(GuiGraphicsExtractor g) implements Screens.Pen {
        @Override public void fill(int x0, int y0, int x1, int y1, int argb) { if (argb >>> 24 > 2 && x1 > x0 && y1 > y0) g.fill(x0, y0, x1, y1, argb); }
        @Override public void push(float x, float y, float turn) { g.pose().pushMatrix(); g.pose().translate(x, y); if (turn != 0) g.pose().rotate(turn); }
        @Override public void pop() { g.pose().popMatrix(); }
        @Override public void image(int s, float x, float y, float w, float h, float turn, int argb) { if (argb >>> 24 <= 2) return; boolean big = s >= 128; int c = big ? 64 : 32, u = big ? (s & 7) * 64 : (s & 15) * 32, v = big ? 256 + (s - 128 >> 3) * 64 : (s >> 4) * 32; push(x, y, turn); g.pose().scale(w / c, h / c); g.blit(RenderPipelines.GUI_TEXTURED, ATLAS, -c / 2, -c / 2, u, v, c, c, c, c, 512, 512, argb); g.pose().popMatrix(); }
    }
    /** Where the last blow came from, as seen on the screen: 0 = right, a quarter turn = below (from behind). */
    private static double side() { LocalPlayer p = Minecraft.getInstance().player; return p == null ? Math.PI / 2 : Math.toRadians(p.getHurtDir() + 180); }
}
