package dev.saga.magic.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.core.api.*;
import dev.saga.core.api.client.SagaKeys;
import dev.saga.magic.client.ui.*;
import dev.saga.magic.quidditch.*;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** A match as the player sees it: scoreboard, arrows, charge, and stands full of people. */
final class Quidditch {
    private Quidditch() {}
    static HudView.Match now; private static int team, quaffle = -1, snitch = -1, mate = -1, ball = -1, charge = -1; private static int[] stands = {}, rings = {}, colors = {0, 0}, house = {0, 0}; private static boolean glow; private static long cheerTill; private static int cheerTeam; static long dazedTill;
    private static final int FULL = 16;
    private static SagaState.House house(int i) { return SagaState.House.values()[Math.clamp(i, 0, 3)]; }
    static void start(CompoundTag t) {
        now = new HudView.Match(); int a = house[0] = t.getIntOr("home", 0), b = house[1] = t.getIntOr("rival", 1); team = t.getIntOr("team", 0); now.home = house(a).id(); now.rival = house(b).id(); now.homeColor = colors[0] = house(a).color; now.rivalColor = colors[1] = house(b).color; rings = t.getIntArray("rings").orElse(new int[0]); stands = t.getIntArray("stands").orElse(new int[0]); glow = t.getBooleanOr("glow", false);
        var o = Minecraft.getInstance().options; now.keyUse = o.keyUse.getTranslatedKeyMessage().getString(); now.keyPass = SagaKeys.PING.getTranslatedKeyMessage().getString(); now.keyRole = SagaKeys.LOADOUT.getTranslatedKeyMessage().getString();
    }
    static void board(CompoundTag t) { if (now == null) return; now.a = t.getIntOr("a", 0); now.b = t.getIntOr("b", 0); now.left = t.getIntOr("left", 0); now.role = Math.clamp(t.getIntOr("role", 3), 0, 3); now.want = t.getIntOr("want", -1); now.mine = t.getBooleanOr("mine", false); ball = t.getIntOr("holder", -1); quaffle = t.getIntOr("quaffle", -1); snitch = t.getIntOr("snitch", -1); mate = t.getIntOr("mate", -1); now.out = t.getBooleanOr("out", false); now.caught = t.getFloatOr("catch", 0); now.extra = t.getBooleanOr("extra", false); now.pause = t.getIntOr("pause", 0); now.ours = ball == 0; now.theirs = ball == 1; }
    static void daze(int ticks) { LocalPlayer p = Minecraft.getInstance().player; if (p != null) dazedTill = p.level().getGameTime() + ticks; }
    static boolean dazed(Entity e) { return e == Minecraft.getInstance().player && e.level().getGameTime() < dazedTill; }
    static void cheer(int t) { cheerTeam = t; LocalPlayer p = Minecraft.getInstance().player; if (p != null) cheerTill = p.level().getGameTime() + 80; }
    static void clear() { now = null; charge = -1; dazedTill = 0; }
    static void keys(Minecraft mc) {
        if (now == null) return; while (mc.options.keyUse.consumeClick()) if (charge < 0) charge = 0; while (mc.options.keyAttack.consumeClick()) if (charge < 0) charge = 0; boolean down = mc.options.keyUse.isDown() || mc.options.keyAttack.isDown(); if (charge >= 0 && mc.gui.screen() == null) { if (down && now.mine) charge++; else { CompoundTag t = new CompoundTag(); t.putFloat("power", Math.min(1, charge / (float) FULL)); ViewScreen.send("q_use", t); charge = -1; } } else charge = -1;
        while (SagaKeys.PING.consumeClick()) ViewScreen.send("q_pass", new CompoundTag());
    }
    static void hud(HudView.State s, List<HudView.Arrow> out, LocalPlayer p, float pt) {
        s.match = now; if (now == null) return; now.charge = charge < 0 || !now.mine ? -1 : Math.min(1, (charge + pt) / FULL); var l = p.level();
        Entity q = l.getEntity(quaffle), g = l.getEntity(snitch), m = l.getEntity(mate); if (now.mine && m != null && !Hud.inView(p, m.position(), pt)) out.add(Hud.arrow(p, m.getPosition(pt), 0xFF9CE0A0, "", pt)); if (!now.mine && q != null && !now.out && !Hud.inView(p, q.position(), pt)) out.add(Hud.arrow(p, q.getPosition(pt), 0xFFE07A3C, "", pt));
        if (now.mine && rings.length == 18) { int k = team == 0 ? 9 : 0; Vec3 r = new Vec3(rings[k + 3] + 0.5, rings[k + 4], rings[k + 5] + 0.5); if (!Hud.inView(p, r, pt)) out.add(Hud.arrow(p, r, 0xFFF3E9D2, "", pt)); } if (now.out && g != null && g.distanceTo(p) < (glow ? 60 : 24) && !Hud.inView(p, g.position(), pt)) out.add(Hud.arrow(p, g.getPosition(pt), 0xFFFFD24A, "", pt));
        for (Entity e : l.getEntities(p, p.getBoundingBox().inflate(14), e -> e instanceof MatchBall b && b.kind() == MatchBall.BLUDGER)) if (!Hud.inView(p, e.position(), pt)) out.add(Hud.arrow(p, e.getPosition(pt), 0xFFC03030, "!", pt));
    }
    /** Five spectators at every seat marker, turned to the pitch; the half that supports the scoring side jumps and waves. Beyond 60 blocks three boxes each. */
    static void crowd(LevelRenderContext c, float pt) {
        if (now == null || rings.length != 18 || stands.length == 0) return; var mc = Minecraft.getInstance(); Vec3 cam = c.levelState().cameraRenderState.pos; double cx = (rings[3] + rings[12]) / 2.0 + 0.5, cz = (rings[5] + rings[14]) / 2.0 + 0.5; float t = mc.level.getGameTime() + pt; boolean jump = mc.level.getGameTime() < cheerTill; PoseStack ps = c.poseStack(); Mesh m = Mesh.get("crowd"); var look = mc.gameRenderer.mainCamera().forwardVector();
        for (int i = 0; i + 2 < stands.length; i += 3) {
            double x = stands[i] + 0.5, y = stands[i + 1], z = stands[i + 2] + 0.5, dx = cx - x, dz = cz - z, n = Math.hypot(dx, dz), far = cam.distanceToSqr(x, y, z); if (n < 1 || far > 140 * 140 || far > 36 && (x - cam.x) * look.x() + (y - cam.y) * look.y() + (z - cam.z) * look.z() < 0) continue;
            int side = (i / 3) % 2, light = Marks.light(net.minecraft.core.BlockPos.containing(x, y + 1, z)); boolean near = far < 60 * 60, happy = jump && side == cheerTeam; ps.pushPose(); ps.translate(x - cam.x, y - cam.y, z - cam.z); ps.rotate(com.mojang.math.Axis.YP.rotation((float) Math.atan2(-dx, -dz)));
            for (int k = -2; k <= 2; k++) {
                int who = Math.floorMod(i * 7 + k * 5, 8); float beat = t * 0.35f + k * 1.3f + i, idle = (float) Math.sin(t * 0.06 + k * 2 + i), up = happy ? Math.abs((float) Math.sin(beat)) : 0, wave = (float) Math.sin(t * 0.5 + k + i) * 22; Mesh.Pose p = m.pose(); String b = (near ? "p" : "q") + who; for (int j = 0; j < 8; j++) { if (j != who || !near) p.hide("p" + j); if (j != who || near) p.hide("q" + j); }
                if (near) { boolean flag = who == 3 || who == 0; p.turn(b + "r", happy ? 165 + up * 10 : flag ? 120 + idle * 20 : 8 + idle * 5, 0, happy ? 12 + wave : flag ? wave * 0.5f + 10 : 6).turn(b + "l", happy ? 165 + up * 10 : who == 0 ? 120 - idle * 16 : 8 - idle * 5, 0, happy ? -12 - wave : -6).turn(b, 0, idle * 8, happy ? wave * 0.15f : idle); }
                ps.pushPose(); ps.translate(k * 0.72f, up * 0.5f + idle * 0.01f, (k & 1) * 0.12f); ps.scale(0.94f, 0.94f + (who % 3) * 0.05f, 0.94f); p.submit(ps, c.submitNodeCollector(), "crowd_" + HOUSE[house[side]], light); ps.popPose();
            }
            ps.popPose();
        }
    }
    private static final String[] HOUSE = Arrays.stream(SagaState.House.values()).map(SagaState.House::id).toArray(String[]::new);
}
