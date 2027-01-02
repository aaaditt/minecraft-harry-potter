package dev.saga.vfx.client;

import dev.saga.core.api.Fx;
import dev.saga.core.api.Saga;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.vfx.Net;
import dev.saga.vfx.engine.V3;
import java.util.List;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** Shake and camera scenes. CameraMixin asks for the result once per frame. */
public final class CameraFx {
    private CameraFx() {}
    public interface Access { void saga$place(Vec3 pos, float yaw, float pitch, boolean detached); void saga$turn(float yaw, float pitch, float roll); }
    private static float trauma, rumble, blast, kick, lastKick; private static int age;
    private static int scene = -1, time, length; private static List<Fx.CamKey> path = List.of();

    /** strength 0..1; weaker with distance. Never more than 2.5 degrees for one kind. */
    static void shake(V3 at, float strength, float radius) { double d = at.sub(EntityBody.v(Minecraft.getInstance().gameRenderer.mainCamera().position())).len(); if (d < radius) { float s = strength * (float) (1 - d / radius * .8); if (radius >= 28) rumble = Math.min(1, rumble + s * .8f); else if (s >= .4f) blast = Math.min(1, blast + s); else trauma = Math.min(1, trauma + s); } }
    /** The player's own spell pushes the view up a little; it comes back by itself. */
    static void kick(float degrees) { kick = Math.min(2, kick + degrees * Settings.shake()); }
    static void reset() { trauma = rumble = blast = kick = lastKick = talk = lastTalk = 0; face = null; if (scene >= 0) stop(false); }

    static void start(Net.Scene m) {
        if (m.path().isEmpty()) { if (m.id() == scene) stop(false); return; }
        if (scene >= 0) stop(true); scene = m.id(); path = m.path(); time = 0; length = 0; for (Fx.CamKey k : path) length += Math.max(0, k.ticks()); ClientSaga.setCinematic(true);
        Minecraft mc = Minecraft.getInstance(); if (mc.gui.screen() == null) mc.gui.setScreen(new Scene());
    }
    private static void stop(boolean tell) {
        int id = scene; scene = -1; path = List.of(); ClientSaga.setCinematic(false); Minecraft mc = Minecraft.getInstance(); if (mc.gui.screen() instanceof Scene) mc.gui.setScreen(null);
        if (tell && mc.getConnection() != null && ClientPlayNetworking.canSend(Net.SceneOver.TYPE)) ClientPlayNetworking.send(new Net.SceneOver(id));
    }
    // ---- conversations: within half a second the view turns to the face of the one who speaks, its head in the upper third over the words, and goes back when they are over
    private static float talk, lastTalk; private static net.minecraft.world.entity.Entity face;
    private static void talking(Minecraft mc) {
        lastTalk = talk; var e = mc.level == null || ClientSaga.speaker() < 0 ? null : mc.level.getEntity(ClientSaga.speaker()); boolean on = e != null && e != mc.player && mc.player != null && mc.player.isAlive() && e.distanceTo(mc.player) < 12 && mc.options.getCameraType().isFirstPerson() && !Settings.calm() && scene < 0;
        if (on) { if (face != e && talk > 0) lastTalk = talk = .35f; face = e; } talk = Math.clamp(talk + (on ? .11f : -.14f), 0, 1); if (talk == 0) face = null;
    }
    /** The view narrows a little on the one who speaks: an eighth of the field of view at most, and none with the setting at 0. */
    public static float narrow(float fov, float pt) { float k = Mth.lerp(pt, lastTalk, talk); return k <= 0 || face == null ? fov : fov * (1 - .13f * k * k * (3 - 2 * k) * Settings.fov()); }
    private static float[] facing(Access c, float k, float yaw, float pitch, float pt) {
        Minecraft mc = Minecraft.getInstance(); if (face == null || face.isRemoved() || mc.player == null || mc.level == null) return new float[]{yaw, pitch}; Vec3 eye = mc.player.getEyePosition(pt), head = face.getEyePosition(pt), flat = new Vec3(eye.x - head.x, 0, eye.z - head.z); double near = flat.length(); if (near < .05) return new float[]{yaw, pitch};
        Vec3 at = eye; if (near < 2.3) { Vec3 want = new Vec3(head.x, eye.y, head.z).add(flat.scale(2.3 / near)); var hit = mc.level.clip(new net.minecraft.world.level.ClipContext(eye, want, net.minecraft.world.level.ClipContext.Block.VISUAL, net.minecraft.world.level.ClipContext.Fluid.NONE, mc.player)); double d = hit.getLocation().distanceTo(eye) - .25; if (d > 0) at = eye.add(want.subtract(eye).normalize().scale(Math.min(d, want.distanceTo(eye)))); }
        Vec3 pos = eye.lerp(at, k), to = head.subtract(pos); float y = (float) Math.toDegrees(Math.atan2(-to.x, to.z)), p = (float) -Math.toDegrees(Math.atan2(to.y, Math.hypot(to.x, to.z))) + mc.options.fov().get() * .17f; // lower than the face, so that the face is high
        yaw += Mth.wrapDegrees(y - yaw) * k; pitch = Mth.clamp(Mth.lerp(k, pitch, p), -80, 80); c.saga$place(pos, yaw, pitch, false); return new float[]{yaw, pitch};
    }
    static void tick(Minecraft mc) {
        talking(mc); age++; trauma = Math.max(0, trauma - .075f); blast = Math.max(0, blast - .05f); rumble = Math.max(0, rumble - .018f); lastKick = kick; kick *= .72f; if (kick < .01f) kick = 0; if (scene < 0) return;
        if (mc.player == null || !mc.player.isAlive()) { stop(true); return; }
        if (mc.gui.screen() == null) mc.gui.setScreen(new Scene());
        if (++time >= length) stop(true);
    }

    private static float noise(float t, int seed) { return Mth.sin(t * 1.7f + seed * 12.9f) * .5f + Mth.sin(t * 2.9f + seed * 4.1f) * .3f + Mth.sin(t * 4.7f + seed * 7.7f) * .2f; }
    /** Called at the end of Camera.alignWithEntity. */
    public static void apply(Access c, float yaw, float pitch, float pt) {
        if (scene >= 0 && !path.isEmpty()) { Fx.CamKey k = at(Math.min(length, time + pt)); c.saga$place(k.pos(), k.yaw(), k.pitch(), true); yaw = k.yaw(); pitch = k.pitch(); }
        else if (talk > 0 || lastTalk > 0) { float k = Mth.lerp(pt, lastTalk, talk); k = k * k * (3 - 2 * k); float[] v = facing(c, k, yaw, pitch, pt); yaw = v[0]; pitch = v[1]; }
        // a thud is short and goes down, a blast throws the view about, a rumble is slow and lasts
        float q = Settings.shake(), a = trauma * trauma * q, b = blast * blast * q, r = rumble * rumble * q, t = age + pt, up = Mth.lerp(pt, lastKick, kick), drift = scene >= 0 && !Settings.calm() ? .2f : 0; if (a + b + r + up + drift < .001f) return;
        float y = noise(t * 1.5f, 1) * .9f * a + noise(t * .9f, 2) * 2.5f * b + noise(t * .28f, 3) * 1.1f * r + noise(t * .035f, 4) * drift, p = noise(t * 1.5f, 5) * 1.8f * a + noise(t * .9f, 6) * 2.5f * b + noise(t * .28f, 7) * 1.3f * r + noise(t * .03f, 8) * drift - up;
        c.saga$turn(yaw + y, Mth.clamp(pitch + p, -90, 90), (noise(t * .9f, 9) * 2.2f * b + noise(t * .24f, 10) * 1.2f * r) * Settings.roll());
    }
    /** Smooth curve through all keys; the angles take the short way round. */
    private static Fx.CamKey at(float t) {
        int i = 0; float left = t - Math.max(0, path.getFirst().ticks()); if (left < 0) return path.getFirst(); // the first key is held for its own time
        while (i + 1 < path.size() && left >= path.get(i + 1).ticks()) { left -= path.get(i + 1).ticks(); i++; }
        if (i + 1 >= path.size()) return path.getLast(); Fx.CamKey b = path.get(i), c = path.get(i + 1), a = path.get(Math.max(0, i - 1)), d = path.get(Math.min(path.size() - 1, i + 2)); float k = left / Math.max(1, c.ticks()); if (path.size() == 2 || i == 0 || i + 2 == path.size()) k = i == 0 && i + 2 == path.size() ? k * k * (3 - 2 * k) : i == 0 ? k * k * (2 - k) : 1 - (1 - k) * (1 - k) * (1 + k);
        float yb = b.yaw(), yc = yb + Mth.wrapDegrees(c.yaw() - yb), ya = yb + Mth.wrapDegrees(a.yaw() - yb), yd = yc + Mth.wrapDegrees(d.yaw() - c.yaw());
        return new Fx.CamKey(new Vec3(curve(a.pos().x, b.pos().x, c.pos().x, d.pos().x, k), curve(a.pos().y, b.pos().y, c.pos().y, d.pos().y, k), curve(a.pos().z, b.pos().z, c.pos().z, d.pos().z, k)), (float) curve(ya, yb, yc, yd, k), (float) Mth.clamp(curve(a.pitch(), b.pitch(), c.pitch(), d.pitch(), k), -90, 90), 0);
    }
    private static double curve(double a, double b, double c, double d, double t) { return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t); }

    /** Black bars and, after a second, how to skip. */
    static void bars(GuiGraphicsExtractor g, DeltaTracker d) {
        if (scene < 0) return; float t = time + d.getGameTimeDeltaPartialTick(false), k = Math.min(1, Math.min(t / 10, (length - t) / 6)); int h = Math.round(g.guiHeight() * .11f * Math.max(0, k)); g.fill(0, 0, g.guiWidth(), h, 0xFF000000); g.fill(0, g.guiHeight() - h, g.guiWidth(), g.guiHeight(), 0xFF000000);
        if (t > 20) { Minecraft mc = Minecraft.getInstance(); Component s = Component.translatable("vfx.hogwarts_saga.skip"); int w = mc.font.width(s); g.text(mc.font, s, g.guiWidth() - w - 8, 6, 0xFFB9AE97, false); }
    }
    static void hideHud() {
        for (Identifier id : List.of(VanillaHudElements.CROSSHAIR, VanillaHudElements.HOTBAR, VanillaHudElements.ARMOR_BAR, VanillaHudElements.HEALTH_BAR, VanillaHudElements.FOOD_BAR, VanillaHudElements.AIR_BAR, VanillaHudElements.MOUNT_HEALTH, VanillaHudElements.INFO_BAR, VanillaHudElements.INFO_BAR_FOREGROUND,
                VanillaHudElements.EXPERIENCE_LEVEL, VanillaHudElements.HELD_ITEM_TOOLTIP, VanillaHudElements.MOB_EFFECTS, VanillaHudElements.BOSS_BAR, VanillaHudElements.SCOREBOARD, VanillaHudElements.OVERLAY_MESSAGE)) HudElementRegistry.replaceElement(id, old -> (g, d) -> { if (scene < 0) old.extractRenderState(g, d); });
        HudElementRegistry.addFirst(Saga.id("vfx_bars"), CameraFx::bars);
    }
    /** Holds the keys and the mouse during a scene. The game goes on. */
    private static final class Scene extends Screen {
        Scene() { super(Component.translatable("vfx.hogwarts_saga.scene")); }
        @Override public boolean isPauseScreen() { return false; }
        @Override public void extractBackground(GuiGraphicsExtractor g, int x, int y, float pt) {}
        @Override public boolean keyPressed(KeyEvent e) { return skip(); }
        @Override public boolean mouseClicked(MouseButtonEvent e, boolean twice) { return skip(); }
        @Override public void onClose() { skip(); }
        /** The first half second is protected against keys that were still held. */
        private static boolean skip() { if (scene >= 0 && time > 10) stop(true); return true; }
    }
}
