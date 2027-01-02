package dev.saga.magic.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.magic.client.ui.MapView;
import dev.saga.magic.item.MagicItems;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.RenderStateDataKey;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.*;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;

import java.util.*;

/** The Marauder's Map in the hands: both lift it, it opens leaf by leaf, then the sheet fills the screen; and back again. Others see the reader hold it. */
public final class MapHands {
    private MapHands() {}
    public static final RenderStateDataKey<Float> OPEN = RenderStateDataKey.create(() -> "saga map"); private static final int TIME = 16;
    private static final Map<Integer, float[]> READERS = new HashMap<>();   // entity: now, one tick ago, wanted
    private static CompoundTag waiting; private static float now, was; private static boolean up;
    static void init() { ClientTickEvents.END_CLIENT_TICK.register(mc -> tick(mc.player)); }
    static void clear() { READERS.clear(); waiting = null; now = was = 0; up = false; }
    private static boolean holds(Player p) { return p.getMainHandItem().is(MagicItems.MAP) || p.getOffhandItem().is(MagicItems.MAP); }
    /** The server has opened the map for us. From the key, without the map in the hand, the sheet comes at once. */
    static void open(CompoundTag t) { LocalPlayer p = Minecraft.getInstance().player; if (p == null || !holds(p) || ViewScreen.open(MapView.class) != null) { ViewScreen.show(new MapView(t)); return; } waiting = t; up = true; }
    static void reader(CompoundTag t) { float[] f = READERS.computeIfAbsent(t.getIntOr("id", -1), k -> new float[3]); f[2] = t.getBooleanOr("on", false) ? 1 : 0; }
    private static void tick(LocalPlayer p) {
        READERS.values().removeIf(f -> { f[1] = f[0]; f[0] = Math.clamp(f[0] + (f[2] > 0 ? 1f : -1f) / TIME, 0, 1); return f[2] == 0 && f[0] == 0 && f[1] == 0; }); was = now; if (p == null) return;
        if (now > 0 || up) if (!holds(p) || Animagi.hands()) { if (waiting != null) ViewScreen.send("map_close", new CompoundTag()); waiting = null; up = false; now = was = 0; return; }
        now = Math.clamp(now + (up ? 1f : -1f) / TIME, 0, 1); if (up && now == 1) { if (waiting != null) { if (Minecraft.getInstance().gui.screen() == null) { waiting.putBoolean("hands", true); ViewScreen.show(new MapView(waiting)); } else ViewScreen.send("map_close", new CompoundTag()); waiting = null; } else if (ViewScreen.open(MapView.class) == null) { up = false; ViewScreen.play("minecraft:item.book.page_turn", 0.8f); } }
    }
    private static float part(float f, float from, float to) { f = Math.clamp((f - from) / (to - from), 0, 1); return f * f * (3 - 2 * f); }
    /** First the sides open, then the lids. 0 a packet, 1 flat. */
    static Mesh.Pose pose(float f, float time) {
        Mesh.Pose p = Mesh.get("map").pose(); float a = 1 - part(f, 0.25f, 0.62f), b = 1 - part(f, 0.42f, 0.8f), d = 1 - part(f, 0.6f, 1), w = Mth.sin(time * 0.07f) * 1.5f; p.turn("l1", 0, -174 * a - 5 - w, 0).turn("r1", 0, 166 * a + 5 + w, 0).turn("l2", 0, 170 * b + 7, 0).turn("r2", 0, -170 * b - 7, 0);
        for (String x : new String[] {"-8", "-5", "-2", "2", "5"}) p.turn("top" + x, -172 * d + 3, 0, 0).turn("low" + x, 172 * d - 3, 0, 0); return p;
    }
    public static float shown(float pt) { return Mth.lerp(pt, was, now); }
    public interface Hand { void draw(boolean right); }
    /** The place is that of the big maps of the game, so the arms fit. */
    public static void first(float f, float pt, PoseStack ps, SubmitNodeCollector c, AvatarRenderState s, Hand hand) {
        float rise = part(f, 0, 0.4f), in = 1 - part(f, 0.25f, 0.8f); ps.pushPose(); ps.translate(0, 0.04f - 0.62f * (1 - rise), -0.72f); ps.rotate(Axis.XP.rotationDegrees(-70 * (1 - rise) - 6));
        if (!s.isInvisible) for (int i = 0; i < 2; i++) { ps.pushPose(); ps.translate((i == 0 ? -1 : 1) * 0.2f * in, 0, 0); ps.rotate(Axis.YP.rotationDegrees(90)); hand.draw(i == 0); ps.popPose(); }
        ps.translate(0, -0.19f * (1 - part(f, 0.6f, 1)), 0); ps.scale(0.8f, 0.8f, 0.8f); ps.rotate(Axis.YP.rotationDegrees(180)); pose(f, s.ageInTicks).submit(ps, c, "map", s.lightCoords); ps.popPose();
    }
    static void extract(Player p, AvatarRenderState s, float pt) { float[] f = READERS.get(p.getId()); if (f == null || !holds(p)) { s.setData(OPEN, null); return; } s.setData(OPEN, Mth.lerp(pt, f[1], f[0])); if (p.getMainHandItem().is(MagicItems.MAP)) s.getMainHandItemState().clear(); else (s.mainArm == net.minecraft.world.entity.HumanoidArm.RIGHT ? s.leftHandItemState : s.rightHandItemState).clear(); }
    /** After the game has posed the arms: both hold the sheet before the chest. */
    public static void arms(HumanoidModel<?> m, AvatarRenderState s) { Float f = s.getData(OPEN); if (f != null) arms(m, f); }
    static void arms(HumanoidModel<?> m, float f) { float k = part(f, 0, 0.4f), in = 0.5f - 0.28f * part(f, 0.25f, 0.8f); m.rightArm.xRot = Mth.lerp(k, m.rightArm.xRot, -1.12f); m.leftArm.xRot = Mth.lerp(k, m.leftArm.xRot, -1.12f); m.rightArm.yRot = Mth.lerp(k, m.rightArm.yRot, -in); m.leftArm.yRot = Mth.lerp(k, m.leftArm.yRot, in); m.rightArm.zRot = Mth.lerp(k, m.rightArm.zRot, 0); m.leftArm.zRot = Mth.lerp(k, m.leftArm.zRot, 0); m.head.xRot = Mth.lerp(k, m.head.xRot, 0.42f); }
    static void third(PoseStack ps, SubmitNodeCollector c, AvatarRenderState s, HumanoidModel<?> m, int light) { Float f = s.getData(OPEN); if (f != null) third(ps, c, f, s.ageInTicks, m, light); }
    static void third(PoseStack ps, SubmitNodeCollector c, float f, float time, HumanoidModel<?> m, int light) {
        ps.pushPose(); m.body.translateAndRotate(ps); ps.scale(-1, -1, 1); ps.translate(0, -0.27f, -0.66f); ps.rotate(Axis.XP.rotationDegrees(-38)); ps.scale(0.72f, 0.72f, 0.72f); ps.rotate(Axis.YP.rotationDegrees(180)); pose(f, time).submit(ps, c, "map", light); ps.popPose();
    }
}
