package dev.saga.magic.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.core.api.Saga;
import dev.saga.magic.item.MagicItems;
import net.fabricmc.fabric.api.client.rendering.v1.*;
import net.minecraft.client.model.*;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.entity.state.*;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.component.DataComponents;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.PlayerModelType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

import java.util.*;

/** Robes, coat and scarf as real cloth over the wearer: they follow the limbs, hang straight when he bends, and trail behind him. */
public final class Worn<S extends HumanoidRenderState, M extends HumanoidModel<S>> extends RenderLayer<S, M> {
    /** mesh, skin, trim (0 to 3), hem band; scarf skin or null. Sway: to the front, upwards, turning. */
    record Look(String mesh, String skin, int trim, boolean hem, String scarf, float ahead, float fall, float spin, boolean flies) {}
    private static final RenderStateDataKey<Look> LOOK = RenderStateDataKey.create(() -> "saga clothes"); private static final String[] HOUSE = {"none", "gryffindor", "hufflepuff", "ravenclaw", "slytherin"}; private static final int[] TRIM = {0, 0xD98A3D, 0x5FC0E0, 0xF4F0E6};
    private Worn(RenderLayerParent<S, M> p) { super(p); }
    @SuppressWarnings({"unchecked", "rawtypes"})
    static void init() { LivingEntityRenderLayerRegistrationCallback.EVENT.register((type, r, helper, ctx) -> { if (r.getModel() instanceof HumanoidModel) helper.register(new Worn(r)); }); }

    private static final class Sway { int tick = -1; float[] now = new float[3], was = new float[3], speed = new float[3]; }
    private static final Map<LivingEntity, Sway> SWAY = new WeakHashMap<>();
    /** Called for every living thing that is about to be drawn; cheap for those without our clothes. */
    public static void extract(LivingEntity e, LivingEntityRenderState s, float pt) {
        if (!(s instanceof HumanoidRenderState)) return; ItemStack chest = e.getItemBySlot(EquipmentSlot.CHEST), head = e.getItemBySlot(EquipmentSlot.HEAD); String mesh = null, skin = "", scarf = null; int trim = 0; boolean hem = false;
        if (!chest.isEmpty()) { var q = chest.get(DataComponents.EQUIPPABLE); var id = q == null ? null : q.assetId().orElse(null); if (id != null && id.identifier().getNamespace().equals("hogwarts_saga")) { String a = id.identifier().getPath(); if (a.equals("dragonhide")) mesh = "dragonhide_coat"; else for (String n : List.of("school_robe", "dress_robe")) if (a.startsWith(n + "_")) { String[] p = a.substring(n.length() + 1).split("_"); mesh = n; skin = "_" + HOUSE[number(p, 0, 4)]; trim = number(p, 1, 3); hem = number(p, 2, 1) == 1; } } }
        if (head.is(MagicItems.SCARF)) { var d = head.get(DataComponents.CUSTOM_MODEL_DATA); Float f = d == null ? null : d.getFloat(0); int i = f == null ? 0 : Math.clamp(f.intValue(), 0, 9); scarf = "_" + HOUSE[i % 5] + "_" + i / 5; }
        if (mesh == null && scarf == null) { s.setData(LOOK, null); return; }
        Sway w = SWAY.computeIfAbsent(e, k -> new Sway()); if (w.tick != e.tickCount) {
            Vec3 v = (e.getVehicle() == null ? e : e.getRootVehicle()).position().subtract(e.getVehicle() == null ? new Vec3(e.xo, e.yo, e.zo) : new Vec3(e.getRootVehicle().xo, e.getRootVehicle().yo, e.getRootVehicle().zo)); float a = e.yBodyRot * Mth.DEG_TO_RAD; float[] want = {Math.clamp((float) (-Mth.sin(a) * v.x + Mth.cos(a) * v.z) * 2.2f, -1, 1), Math.clamp((float) -v.y * 1.6f, -0.6f, 1), Math.clamp(Mth.wrapDegrees(e.yBodyRot - e.yBodyRotO) / 24, -1, 1)};
            if (w.tick < 0 || e.tickCount - w.tick > 20) { w.now = want.clone(); w.was = want.clone(); w.speed = new float[3]; } else for (int i = 0; i < 3; i++) { w.was[i] = w.now[i]; w.speed[i] = w.speed[i] * 0.72f + (want[i] - w.now[i]) * 0.14f; w.now[i] += w.speed[i]; } w.tick = e.tickCount;
        }
        s.setData(LOOK, new Look(mesh, skin, trim, hem, scarf, Mth.lerp(pt, w.was[0], w.now[0]), Mth.lerp(pt, w.was[1], w.now[1]), Mth.lerp(pt, w.was[2], w.now[2]), e.getVehicle() != null && !e.getVehicle().onGround() && e.getVehicle().isNoGravity()));
    }
    private static int number(String[] p, int i, int most) { try { return i < p.length ? Math.clamp(Integer.parseInt(p[i]), 0, most) : 0; } catch (NumberFormatException e) { return 0; } }

    /** From the space of a model part of the game to ours: it has y down and its origin 24 up. */
    private static Matrix4f on(ModelPart part, float px, float py, float pz) { PoseStack ps = new PoseStack(); part.translateAndRotate(ps); return new Matrix4f(ps.last().pose()).scale(-1, -1, 1).translate(-px / 16, -py / 16, -pz / 16); }
    @Override public void submit(PoseStack ps, SubmitNodeCollector c, int light, S s, float yaw, float pitch) { if (s instanceof AvatarRenderState a && !s.isInvisible) MapHands.third(ps, c, a, getParentModel(), light); Look k = s.getData(LOOK); if (k != null && !s.isInvisible) dress(ps, c, light, s, k, getParentModel(), LivingEntityRenderer.getOverlayCoords(s, 0)); }
    static void dress(PoseStack ps, SubmitNodeCollector c, int light, HumanoidRenderState s, Look k, HumanoidModel<?> m, int over) {
        float deg = Mth.RAD_TO_DEG, bend = m.body.xRot * deg; boolean slim = s instanceof AvatarRenderState a && a.skin.model() == PlayerModelType.SLIM;
        float time = s.ageInTicks, air = k.flies ? 1 : Math.abs(k.ahead);
        if (k.mesh != null) {
            Mesh x = Mesh.get(k.mesh); Mesh.Pose p = x.pose().lay("body", on(m.body, 0, 24, 0)); Matrix4f r = on(m.rightArm, 5, 22, 0), l = on(m.leftArm, -5, 22, 0); if (slim) { r.translate(4f / 16, 0, 0).scale(0.84f, 1, 1).translate(-4f / 16, 0, 0); l.translate(-4f / 16, 0, 0).scale(0.84f, 1, 1).translate(4f / 16, 0, 0); } p.lay("arm_r", r).lay("arm_l", l);
            if (k.trim == 0) p.hide("trim_b").hide("trim_r").hide("trim_l"); else p.tint(1, TRIM[k.trim]); int n = 0; while (x.has("skirt" + n)) n++; float right = -m.rightLeg.xRot * deg, left = -m.leftLeg.xRot * deg;
            for (int i = 0; i < n; i++) {
                if (!k.hem) p.hide("hem" + i); var o = x.pivot[x.index("skirt" + i)]; float a = (float) Mth.atan2(o.x, -o.z * 1.7f), front = Mth.cos(a), side = Mth.sin(a), leg = Mth.lerp(Math.clamp(side * 0.9f + 0.5f, 0, 1), left, right), wave = Mth.sin(time * (0.09f + air * 0.5f) + i * 1.7f) * (1 + air * 5);
                float bx, bz, low; if (s.isPassenger) { boolean fwd = front > -0.2f; bx = fwd ? leg * (0.62f + 0.34f * Math.max(0, front)) : -8 - k.ahead * 42 - (k.flies ? 30 : 0); bz = side * (fwd ? 14 : 20); low = fwd ? -Math.max(0, leg * 0.75f) * Math.max(0.3f, front) : -12 * air; }
                else { boolean pushed = leg * front > 0; bx = leg * (pushed ? 0.46f + 0.56f * Math.abs(front) : 0.24f); bx -= Math.max(0, k.ahead) * (front > 0.3f ? 8 : 34) + Math.min(0, k.ahead) * (front < -0.3f ? 6 : 26); bx += k.fall * 46 * front; bz = k.fall * 46 * side + Math.abs(leg) * 0.12f * side; low = -Math.max(0, k.ahead) * 16 + k.fall * 20 * front - (pushed ? leg * 0.35f : 0); }
                if (s.isCrouching) p.move("skirt" + i, 0, 0, front > 0 ? -2.2f * front : 0); p.turn("skirt" + i, bx + bend + wave * 0.6f, 0, bz - k.spin * 16 * front).turn("skirt" + i + "b", low + wave, 0, -k.spin * 10 * front);
            }
            p.submit(ps, c, RenderTypes.entityCutout(Mesh.skin(k.mesh + k.skin)), light, over, -1);
        }
        if (k.scarf != null) {
            float flap = Mth.sin(time * (0.1f + air * 0.9f)) * (1.5f + air * 9); Mesh.Pose p = Mesh.get("scarf").pose().lay("body", on(m.body, 0, 24, 0));
            p.turn("tail_f", bend * 0.9f + Math.max(0, k.fall) * 70 - Math.max(0, k.ahead) * 4 + (s.isPassenger ? 6 : 0) + flap * 0.3f, 0, -k.spin * 22 + (k.flies ? 24 : 0)).turn("tail_f2", Math.max(0, k.fall) * 30 + flap * 0.6f, 0, -k.spin * 14); p.turn("tail_b", bend - 4 - Math.max(0, k.ahead) * 62 - (k.flies ? 55 : 0) - Math.max(0, k.fall) * 60 + flap, 0, -k.spin * 24).turn("tail_b2", -Math.max(0, k.ahead) * 16 + flap * 1.6f, 0, -k.spin * 16);
            p.submit(ps, c, RenderTypes.entityCutout(Mesh.skin("scarf" + k.scarf)), light, over, -1);
        }
    }
}
