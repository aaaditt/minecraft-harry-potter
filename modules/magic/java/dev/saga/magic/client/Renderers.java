package dev.saga.magic.client;

import com.magicwizard.entity.BroomType;
import com.magicwizard.item.ModItems;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.core.api.Saga;
import dev.saga.magic.item.*;
import dev.saga.magic.patronus.*;
import dev.saga.magic.quidditch.*;
import dev.saga.magic.spell.*;
import net.fabricmc.fabric.api.client.rendering.v1.*;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;

import java.util.*;

/** Drawing of every entity of this module. The bodies are meshes on bones (gen/meshes.py); here they are only posed. */
final class Renderers {
    private Renderers() {}
    static final int BRIGHT = 15728880;
    static void init() {
        Hop.register();
        EntityRendererRegistry.register(MagicEntities.PATRONUS, Patronus::new); EntityRendererRegistry.register(MagicEntities.BALL, Ball::new); EntityRendererRegistry.register(MagicEntities.BOT, Rider::new); EntityRendererRegistry.register(MagicEntities.THROWN, Thrown::new); EntityRendererRegistry.register(MagicEntities.LIVELY, Alive::new);
        EntityRendererRegistry.register(MagicEntities.KNIGHT, c -> new Body<>(c, 1.06f, Renderers::knight)); EntityRendererRegistry.register(MagicEntities.SERPENT, c -> new Body<>(c, 0.9f, Renderers::serpent)); EntityRendererRegistry.register(MagicEntities.DECOY, c -> new Body<>(c, 0.62f, Renderers::decoy)); Worn.init();
    }
    static ItemStack model(String id) { ItemStack s = new ItemStack(Items.STICK); s.set(DataComponents.ITEM_MODEL, Saga.id(id)); return s; }
    private static void face(PoseStack ps, float yaw) { ps.rotate(Axis.YP.rotationDegrees(180 - yaw)); }
    private static float sin(float x) { return Mth.sin(x); }

    abstract static class Small<E extends Entity> extends EntityRenderer<E, SilverState> {
        final ItemModelResolver items; Small(EntityRendererProvider.Context c) { super(c); items = c.getItemModelResolver(); }
        @Override public SilverState createRenderState() { return new SilverState(); }
        @Override public void extractRenderState(E e, SilverState s, float pt) { super.extractRenderState(e, s, pt); read(e, s, pt); }
        @Override public void submit(SilverState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) { ps.pushPose(); draw(s, ps, c); ps.popPose(); super.submit(s, ps, c, cam); }
        abstract void read(E e, SilverState s, float pt); abstract void draw(SilverState s, PoseStack ps, SubmitNodeCollector c);
    }

    /** Light in the shape of an animal: a solid body and a larger, fainter one around it. */
    static final class Patronus extends Small<SagaPatronus> {
        Patronus(EntityRendererProvider.Context c) { super(c); }
        @Override void read(SagaPatronus e, SilverState s, float pt) { s.kind = e.kind(); s.yaw = Mth.rotLerp(pt, e.yRotO, e.getYRot()); s.alpha = Math.clamp((e.tickCount + pt) / 8, 0, 1) * Math.clamp((99 - e.age - pt) / 12 + 0.1f, 0, 1); }
        @Override void draw(SilverState s, PoseStack ps, SubmitNodeCollector c) {
            Mesh.Pose p = animal(s.kind, s.ageInTicks); String skin = "patronus_" + s.kind; float grow = 0.6f + 0.4f * s.alpha; face(ps, s.yaw); ps.scale(grow, grow, grow);
            // the body is lit, only the thin shell glows: a body that glows is one white glare with shader packs
            p.submit(ps, c, RenderTypes.entityTranslucent(Mesh.skin(skin)), BRIGHT, OverlayTexture.NO_OVERLAY, (int) (215 * s.alpha) << 24 | 0xEEF5FF); ps.translate(0, -0.03f, 0); ps.scale(1.07f, 1.05f, 1.05f);
            p.submit(ps, c.order(1), RenderTypes.entityTranslucentEmissive(Mesh.skin(skin)), BRIGHT, OverlayTexture.NO_OVERLAY, (int) (62 * s.alpha) << 24 | 0x9CC4FF);
        }
    }
    /** How each of the sixteen runs, flies, swims or crawls. */
    static Mesh.Pose animal(String kind, float t) {
        Mesh m = Mesh.get("patronus_" + kind); Mesh.Pose p = m.pose(); boolean bird = m.has("wing0"), fish = kind.equals("dolphin"), snake = kind.equals("serpent"); String[] tail = {"tail", "tail2", "tail3"};
        if (snake) { for (int i = 0; i < 9; i++) p.turn("tail" + (i == 0 ? "" : i + 1), 0, sin(t * 0.4f - i * 0.8f) * 26, 0); return p.turn("body", 0, sin(t * 0.4f + 0.8f) * 12, 0).turn("neck", sin(t * 0.15f) * 6, sin(t * 0.4f + 1.6f) * -10, 0).turn("head", 0, sin(t * 0.3f) * 10, 0); }
        if (fish) { p.turn("body", sin(t * 0.22f) * 14, 0, sin(t * 0.11f) * 8).move("body", 0, sin(t * 0.22f + 1.2f) * 3, 0); for (int i = 0; i < 3; i++) p.turn(tail[i], sin(t * 0.44f - i * 0.7f) * 16, 0, 0); return p.turn("finr", 0, 0, sin(t * 0.3f) * 12).turn("finl", 0, 0, -sin(t * 0.3f) * 12); }
        if (bird) { float f = t * (kind.equals("swan") ? 0.3f : 0.38f), a = sin(f), b = sin(f - 1); p.move("body", 0, -a * 1.5f + (kind.equals("swan") ? 4 : 0), 0).turn("wing0", 0, 0, 8 + a * 34).turn("wing1", 0, 0, -8 - a * 34).turn("tip0", 0, 0, b * 30 - 6).turn("tip1", 0, 0, -b * 30 + 6).turn("leg0", -66, 0, 0).turn("leg1", -66, 0, 0).turn("shin0", -14, 0, 0).turn("shin1", -14, 0, 0).turn("neck", a * 3, 0, 0).turn("head", -a * 3, sin(t * 0.07f) * 8, 0); for (int i = 0; i < 3; i++) p.turn(tail[i], sin(f - 1.4f - i * 0.8f) * 9, sin(t * 0.14f - i * 0.7f) * 7, 0); return p; }
        boolean low = kind.equals("badger") || kind.equals("otter") || kind.equals("bear") || kind.equals("cat"), hop = kind.equals("hare"); float w = t * (low ? 0.55f : 0.62f), reach = low ? 30 : 40;
        for (int i = 0; i < 4; i++) { float ph = low ? (i == 0 || i == 3 ? 0 : (float) Math.PI) : (i < 2 ? 0 : 2.3f) + (hop ? 0 : i % 2 * 0.6f), a = sin(w + ph), lift = Math.max(0, Mth.cos(w + ph)); p.turn("leg" + i, a * reach + (i < 2 ? 4 : -2), 0, 0).turn("shin" + i, i < 2 ? -lift * 62 : lift * -46 + 8, 0, 0); }   // the shin folds while the leg swings to the front
        float leap = low ? sin(w * 2) * 0.35f : Math.max(-0.2f, sin(w + 2.6f)) * (hop ? 4.5f : 2); for (int i = 0; i < 4; i++) p.move("leg" + i, 0, leap, 0); p.move("body", 0, leap, 0).turn("body", low ? 0 : sin(w + 1) * 4, low ? sin(w) * 2 : 0, 0).turn("neck", sin(w + 2) * 5, 0, 0).turn("head", -sin(w + 2) * 4, sin(t * 0.07f) * 8, 0); for (int i = 0; i < 3; i++) p.turn(tail[i], sin(w - i) * 5, sin(t * 0.3f - i * 0.8f) * 12, 0); return p;
    }

    /** Snitch, Quaffle, Bludger; the quick ones leave a picture of themselves behind. */
    static final class Ball extends Small<MatchBall> {
        private ItemStack[] looks; private ItemStack wing;   // filled on first use: item components do not exist yet while renderers are being created
        Ball(EntityRendererProvider.Context c) { super(c); }
        @Override void read(MatchBall e, SilverState s, float pt) { if (looks == null) { looks = new ItemStack[] {new ItemStack(MagicItems.QUAFFLE), model("bludger"), model("snitch_body")}; wing = model("snitch_wing"); } s.look = Math.clamp(e.kind(), 0, 2); s.back = new net.minecraft.world.phys.Vec3(e.xo - e.getX(), e.yo - e.getY(), e.zo - e.getZ()); s.yaw = s.back.horizontalDistanceSqr() < 1e-4 ? s.ageInTicks * 3 : (float) Math.toDegrees(Math.atan2(s.back.x, -s.back.z)); items.updateForNonLiving(s.item, looks[s.look], ItemDisplayContext.NONE, e); if (s.look == 2) items.updateForNonLiving(s.extra, wing, ItemDisplayContext.NONE, e); }
        @Override void draw(SilverState s, PoseStack ps, SubmitNodeCollector c) {
            ps.translate(0, 0.25f, 0); float far = (float) Math.sqrt(s.distanceToCameraSq), k = s.look == 2 ? Math.max(0.55f, far * 0.03f) : Math.max(0.9f, far * 0.02f), v = (float) s.back.length(); if (s.look > 0 && v > 0.12f) trail(s, ps, c, k, v); ps.scale(k, k, k); int light = s.look == 2 ? BRIGHT : s.lightCoords;
            if (s.look == 2) face(ps, s.yaw); else { ps.rotate(Axis.YP.rotationDegrees(s.ageInTicks * 11)); ps.rotate(Axis.XP.rotationDegrees(s.ageInTicks * 7)); } s.item.submit(ps, c, light, OverlayTexture.NO_OVERLAY, s.look == 2 ? 0xFFFFD24A : 0);
            if (s.look == 2) for (int i = 0; i < 2; i++) { ps.pushPose(); if (i == 1) ps.scale(-1, 1, 1); ps.translate(0.15f, 0.03f, 0.02f); ps.rotate(Axis.ZP.rotationDegrees(22 + 48 * sin(s.ageInTicks * 2.6f))); ps.rotate(Axis.YP.rotationDegrees(-14)); s.extra.submit(ps, c, BRIGHT, OverlayTexture.NO_OVERLAY, 0); ps.popPose(); }
        }
        /** A ribbon of gold or of heat along the way it came. */
        private static void trail(SilverState s, PoseStack ps, SubmitNodeCollector c, float k, float v) {
            float l = Math.min(2.6f, v * (s.look == 2 ? 3.4f : 2.2f)) / v, x = (float) s.back.x * l, y = (float) s.back.y * l, z = (float) s.back.z * l, w = s.look == 2 ? 0.07f * k : 0.24f * k; int col = s.look == 2 ? 0xFFD24A : 0xC02A10, a = s.look == 2 ? 150 : 110; float n = Math.max(1e-3f, (float) Math.hypot(x, z)), sx = -z / n * w, sz = x / n * w;
            c.submitCustomGeometry(ps, RenderTypes.lightning(), (p, o) -> { for (int i = 0; i < 2; i++) { float dx = i == 0 ? sx : 0, dy = i == 0 ? 0 : w, dz = i == 0 ? sz : 0; int from = a << 24 | col; for (int side = -1; side <= 1; side += 2) { o.addVertex(p, dx * side, dy * side, dz * side).setColor(from); o.addVertex(p, x, y, z).setColor(col); o.addVertex(p, x, y, z).setColor(col); o.addVertex(p, -dx * side, -dy * side, -dz * side).setColor(from); } } });
        }
    }
    /** A player on a broom: leans into the turn, cape behind, one arm free for the bat. */
    static final class Rider extends Small<MatchBot> {
        private static final int[] SKIN = {0xE8BE98, 0x8E5E3C, 0xF0CDB0, 0x6A4430, 0xE2B48C, 0xD8A57C, 0xF2D4BC, 0xB98058, 0xEBC4A0, 0xA06C48}, HAIR = {0xB0602E, 0x33262A, 0xD8B866, 0x2C2024, 0x6A442C, 0x483028, 0xA04A28, 0x4A3428, 0x80643E, 0x5A3222}, CUT = {0, 1, 2, 3, 0, 2, 1, 3, 0, 1};
        private final Map<Integer, Float> banks = new HashMap<>(); Rider(EntityRendererProvider.Context c) { super(c); }
        @Override void read(MatchBot e, SilverState s, float pt) { s.look = Math.floorMod(e.look(), 10); s.skinHouse(e.house().id()); s.yaw = e.getYRot(pt); s.pitch = e.getXRot(pt); s.flag = e.dazed(); s.size = (float) Math.hypot(e.getX() - e.xo, e.getZ() - e.zo); s.bat = e.role() == Game.Role.BEATER; float want = Math.clamp(-Mth.wrapDegrees(e.getYRot() - e.yRotO) * 4.7f, -42, 42), b = banks.getOrDefault(e.getId(), 0f); b += (want - b) * 0.12f; if (banks.size() > 64) banks.clear(); banks.put(e.getId(), b); s.bank = b; items.updateForNonLiving(s.item, new ItemStack(ModItems.BROOMS.get(BroomType.NIMBUS_2000)), ItemDisplayContext.FIXED, e); items.updateForNonLiving(s.extra, s.bat ? model("beater_bat") : ItemStack.EMPTY, ItemDisplayContext.NONE, e); }
        @Override void draw(SilverState s, PoseStack ps, SubmitNodeCollector c) {
            ps.translate(0, 0.25f, 0); ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw + (s.flag ? s.ageInTicks * 24 : 0))); ps.rotate(Axis.XP.rotationDegrees(-s.pitch)); ps.rotate(Axis.ZP.rotationDegrees(s.bank)); s.item.submit(ps, c, s.lightCoords, OverlayTexture.NO_OVERLAY, 0);
            ps.scale(0.92f, 0.92f, 0.92f); ps.translate(0, -0.5f, 0.06f); Mesh.Pose p = rider(s); p.submit(ps, c, "rider_" + s.house, s.lightCoords); if (s.bat) { ps.mulPose(p.at("fore_r")); ps.translate(5.9f / 16, 11.4f / 16, -0.02f); ps.rotate(Axis.XP.rotationDegrees(-82)); ps.scale(0.95f, 0.95f, 0.95f); ps.translate(-0.0f, 0.28f, 0); s.extra.submit(ps, c, s.lightCoords, OverlayTexture.NO_OVERLAY, 0); }
        }
        static Mesh.Pose rider(SilverState s) {
            Mesh.Pose p = Mesh.get("rider").pose().tint(1, SKIN[s.look]).tint(2, HAIR[s.look]); for (int i = 0; i < 4; i++) if (i != CUT[s.look]) p.hide("hair" + i); if (s.look % 3 != 0 && !s.bat) p.hide("goggles"); int number = s.look % 7 + 1; for (int i = 1; i <= 7; i++) if (i != number) p.hide("n" + i);
            float fast = Math.min(1, s.size * 1.6f), lean = 16 + fast * 26, flap = sin(s.ageInTicks * (0.3f + fast)) * (3 + fast * 5), t = s.ageInTicks; p.turn("body", -lean, 0, s.bank * 0.25f).turn("head", lean * 0.86f - s.pitch * 0.3f, s.bank * -0.4f, 0).turn("leg_r", 50, 0, 13).turn("leg_l", 50, 0, -13).turn("shin_r", -72 - fast * 14, 0, 0).turn("shin_l", -72 - fast * 14, 0, 0);
            p.turn("arm_l", 62 - lean * 0.1f, 0, 14).turn("fore_l", 22, 0, 8); if (s.bat) p.turn("arm_r", -22 + sin(t * 0.13f) * 12, 0, 96).turn("fore_r", -16, 0, 34); else p.turn("arm_r", 62 - lean * 0.1f, 0, -14).turn("fore_r", 22, 0, -8); if (s.flag) p.turn("head", -30, sin(t * 0.5f) * 30, 0).turn("arm_l", 60, 0, -40);
            return p.turn("cape", lean - 12 - fast * 52 + flap * 0.4f, 0, -s.bank * 0.2f).turn("cape2", -fast * 10 + flap, 0, 0).turn("cape3", fast * 8 + flap * 1.3f, 0, 0);
        }
    }
    interface Poser { void pose(SilverState s, PoseStack ps, SubmitNodeCollector c, int overlay); }
    static final class Body<T extends LivingEntity> extends Small<T> {
        private final float size; private final Poser how;
        Body(EntityRendererProvider.Context c, float size, Poser how) { super(c); this.size = size; this.how = how; shadowRadius = 0.4f * size; }
        @Override void read(T e, SilverState s, float pt) { s.yaw = Mth.rotLerp(pt, e.yBodyRotO, e.yBodyRot); s.turn = Mth.wrapDegrees(Mth.rotLerp(pt, e.yHeadRotO, e.yHeadRot) - s.yaw); s.pitch = e.walkAnimation.position(pt); s.bank = Math.min(1, e.walkAnimation.speed(pt)); s.alpha = e.getSwingAnimation(pt); s.flag = e.hurtTime > 0; s.size = Math.min(1, (e.tickCount + pt) / 14); }
        @Override void draw(SilverState s, PoseStack ps, SubmitNodeCollector c) { ps.scale(size, size, size); face(ps, s.yaw); how.pose(s, ps, c, OverlayTexture.pack(0, s.flag)); }
    }
    private static void put(Mesh.Pose p, String skin, SilverState s, PoseStack ps, SubmitNodeCollector c, int over) { p.submit(ps, c, RenderTypes.entityCutout(Mesh.skin(skin)), s.lightCoords, over, -1); }
    /** Heavy steps; the blow comes from above the shoulder. */
    private static void knight(SilverState s, PoseStack ps, SubmitNodeCollector c, int over) {
        float w = s.pitch * 0.66f, k = s.bank, a = sin(w + 1.57f) * 34 * k, hit = s.alpha <= 0 ? 0 : sin(Math.min(1, s.alpha * 1.25f) * (float) Math.PI), breath = sin(s.ageInTicks * 0.06f); ps.translate(0, Math.abs(sin(w)) * 0.05f * k - (1 - s.size) * 0.4f, 0);
        Mesh.Pose p = Mesh.get("knight").pose().turn("hips", 0, sin(w) * 5 * k, 0).turn("leg_r", -a, 0, 2).turn("leg_l", a, 0, -2).turn("shin_r", -Math.max(0, sin(w) * 42 * k), 0, 0).turn("shin_l", -Math.max(0, -sin(w) * 42 * k), 0, 0).turn("chest", -4 * k - hit * 14, -sin(w) * 8 * k + hit * 22, 0).turn("head", breath * 2, s.turn * 0.8f, 0);
        p.turn("arm_r", a * 0.5f + 14 + breath * 2 + (s.alpha > 0 ? 150 * (1 - s.alpha) : 0), 0, 8).turn("fore_r", 24 + hit * 20, 0, 0).turn("arm_l", 30 - a * 0.25f, 0, -6).turn("fore_l", 30, 0, 0).turn("tabard", Math.abs(a) * 0.9f + 2, 0, 0).turn("tabard_b", -Math.abs(a) * 0.9f - 2, 0, 0); put(p, "knight", s, ps, c, over);
    }
    /** An S that runs through the whole body; the neck stands and strikes. */
    private static void serpent(SilverState s, PoseStack ps, SubmitNodeCollector c, int over) {
        float t = s.pitch * 0.8f + s.ageInTicks * 0.05f, k = 15 + 17 * s.bank, hit = sin(s.alpha * (float) Math.PI), up = 1 - 0.45f * s.bank - hit * 0.8f; Mesh.Pose p = Mesh.get("serpent").pose(); for (int i = 1; i <= 10; i++) p.turn("t" + i, 0, sin(t - i * 0.8f) * k, 0); float y = sin(t) * k * 0.5f + s.turn * 0.25f; ps.scale(s.size, s.size, s.size);
        p.turn("n1", 30 * up, y, 0).turn("n2", 30 * up, y, 0).turn("n3", -6 * up, s.turn * 0.2f, 0).turn("n4", -30 * up, s.turn * 0.2f, 0).turn("head", -24 * up + hit * 8, s.turn * 0.25f, 0).move("head", 0, 0, -hit * 3).turn("jaw", -6 - hit * 42, 0, 0); float lick = Math.max(0, sin(s.ageInTicks * 0.16f) * 4 - 3); p.size("tongue", 1, 1, 0.15f + lick + hit * 0.4f).turn("tongue", sin(s.ageInTicks * 1.7f) * 12 * lick, 0, 0); put(p, "serpent", s, ps, c, over);
    }
    private static void decoy(SilverState s, PoseStack ps, SubmitNodeCollector c, int over) {
        float w = s.pitch * 1.5f, k = Math.min(1, s.bank * 1.4f), blow = Math.max(0, sin(s.ageInTicks * (float) Math.PI / 10)); ps.translate(0, Math.abs(sin(w)) * 0.1f * k, 0); ps.rotate(Axis.ZP.rotationDegrees(sin(w) * 9 * k));
        put(Mesh.get("decoy").pose().turn("leg_r", sin(w) * 62 * k, 0, 0).turn("leg_l", -sin(w) * 62 * k, 0, 0).turn("foot_r", -Math.max(0, -sin(w)) * 40 * k, 0, 0).turn("foot_l", -Math.max(0, sin(w)) * 40 * k, 0, 0).size("bulb", 1 - blow * 0.16f, 1 - blow * 0.2f, 1 + blow * 0.1f).turn("eye_r", sin(s.ageInTicks * 0.5f) * 14, sin(s.ageInTicks * 0.31f) * 24, 0).turn("eye_l", -sin(s.ageInTicks * 0.5f) * 14, -sin(s.ageInTicks * 0.37f) * 24, 0), "decoy", s, ps, c, over);
    }
    /** What was thrown tumbles as the thing it is. */
    static final class Thrown extends Small<ThrownThing> {
        Thrown(EntityRendererProvider.Context c) { super(c); }
        @Override void read(ThrownThing e, SilverState s, float pt) { s.yaw = e.getYRot(pt); items.updateForNonLiving(s.item, e.getItem(), ItemDisplayContext.NONE, e); }
        @Override void draw(SilverState s, PoseStack ps, SubmitNodeCollector c) { ps.translate(0, 0.13f, 0); ps.scale(0.42f, 0.42f, 0.42f); ps.rotate(Axis.YP.rotationDegrees(s.yaw)); ps.rotate(Axis.XP.rotationDegrees(s.ageInTicks * 31)); ps.rotate(Axis.ZP.rotationDegrees(s.ageInTicks * 13)); s.item.submit(ps, c, s.lightCoords, OverlayTexture.NO_OVERLAY, 0); }
    }
    static final class Alive extends Small<Lively> {
        Alive(EntityRendererProvider.Context c) { super(c); shadowRadius = 0.18f; }
        @Override void read(Lively e, SilverState s, float pt) { s.look = e.kind(); s.yaw = Mth.rotLerp(pt, e.yRotO, e.getYRot()); s.pitch = Mth.lerp(pt, e.leapO, e.leap); s.bank = Mth.lerp(pt, e.squashO, e.squash); s.alpha = e.time(); s.size = (float) e.getDeltaMovement().y; }
        @Override void draw(SilverState s, PoseStack ps, SubmitNodeCollector c) { face(ps, s.yaw); if (s.look == Lively.FROG) frog(s).submit(ps, c, "frog", s.lightCoords); else howler(s, ps).submit(ps, c, "howler", s.ageInTicks > Lively.RISE ? BRIGHT : s.lightCoords); }
        /** Sits and croaks, looks about, crouches, leaps long, lands flat. */
        static Mesh.Pose frog(SilverState s) {
            float t = s.ageInTicks, l = s.pitch, q = s.bank, crouch = s.alpha <= Lively.CROUCH ? 1 - s.alpha / Lively.CROUCH : 0, flat = Math.max(q, crouch * 0.55f), croak = Math.max(0, sin(t * 0.21f)) * (1 - l); Mesh.Pose p = Mesh.get("frog").pose();
            p.size("body", 1 + flat * 0.2f, 1 - flat * 0.34f, 1 + flat * 0.1f + l * 0.12f).turn("body", l * (10 + Math.clamp(s.size * 110, -34, 34)), 0, 0).size("throat", 1 + croak * 0.12f, 1 + croak * 0.7f, 1 + croak * 0.18f).turn("head", crouch * -14 - l * 12, (1 - l) * sin(t * 0.06f) * 26 * Math.max(0, sin(t * 0.023f)), 0);
            for (int i = 0; i < 2; i++) { int d = i == 0 ? 1 : -1; String n = i == 0 ? "r" : "l"; p.turn("thigh_" + n, 0, -96 * l * d, 0).turn("shin_" + n, 0, 148 * l * d, 0).turn("foot_" + n, 0, -146 * l * d, 0).turn("arm_" + n, l * 58, 0, 0); } return p;
        }
        /** Trembles in the hand, rises, tears itself open, shouts, burns to strips of ash. */
        static Mesh.Pose howler(SilverState s, PoseStack ps) {
            float t = s.ageInTicks, all = s.alpha, rise = Math.clamp((t - 12) / 14, 0, 1), open = Math.clamp((t - 16) / 8, 0, 1), burn = Math.clamp((t - Lively.RISE - all) / Lively.BURN, 0, 1), talk = open * (1 - burn), jaw = Math.abs(sin(t * 0.9f)) * 0.6f + Math.abs(sin(t * 0.37f)) * 0.4f, shake = (rise < 1 ? 3 + t * 0.25f : 2 + jaw * 5) * (1 - burn); float k = 0.42f + 0.2f * rise; ps.translate(0, -0.1f, 0); ps.scale(k, k, k);
            Mesh.Pose p = Mesh.get("howler").pose().turn("body", sin(t * 2.3f) * shake * 0.5f - jaw * talk * 8, sin(t * 3.1f) * shake * 0.4f, sin(t * 2.7f) * shake).size("body", 1 + talk * jaw * 0.08f, 1 + talk * jaw * 0.12f, 1).turn("flap", open * (52 + jaw * 34), 0, 0).turn("jaw", -open * (34 + jaw * 52), 0, 0).turn("tongue", -open * 8 + sin(t * 0.7f) * 9 * talk, sin(t * 0.5f) * 14 * talk, 0).turn("tongue2", -sin(t * 0.7f + 1) * 24 * talk - open * 14, 0, 0).turn("brow_r", 0, 0, jaw * 10 * talk).turn("brow_l", 0, 0, -jaw * 10 * talk).turn("wing_r", 0, 0, sin(t * 1.3f) * 26 * talk - 8).turn("wing_l", 0, 0, -sin(t * 1.3f) * 26 * talk + 8);
            if (open > 0.5f) p.hide("seal"); if (open < 0.12f) p.hide("teeth_u").hide("teeth_l").hide("tongue"); if (burn > 0) { float g = 1 - burn; p.tint(1, 0xFFFFFF); for (String n : new String[] {"flap", "jaw", "wing_r", "wing_l", "brow_r", "brow_l"}) p.size(n, Math.max(0, g * 1.6f - 0.6f), Math.max(0, g * 1.6f - 0.6f), 1); for (int i = 0; i < 5; i++) { float u = Math.clamp(burn * 1.9f - i * 0.18f, 0, 1); p.size("strip" + i, 1 - u, 1 - u * 0.9f, 1 - u).move("strip" + i, sin(t * 0.3f + i) * 6 * u, u * 9, 0).turn("strip" + i, 0, 0, u * 50 * (i % 2 == 0 ? 1 : -1)); } } return p;
        }
    }
}
