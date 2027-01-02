package dev.saga.story.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.core.api.Saga;
import dev.saga.story.Things;
import dev.saga.story.server.*;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.item.ItemModelResolver;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.util.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.DyedItemColor;
import net.minecraft.world.phys.*;

import java.util.*;

/** Things in scenes. Lights are drawn from quads, living things borrow the body of a creature, everything else is an item model of story/ or a real item. What can be used has a soft glint that shows from ten blocks, blue if it wants a spell. */
final class PropRenderer extends EntityRenderer<StoryProp, PropState> {
    private static final Map<String, ItemStack> STACKS = new HashMap<>();
    private final ItemModelResolver items;
    PropRenderer(EntityRendererProvider.Context c) { super(c); items = c.getItemModelResolver(); }

    private static ItemStack stack(String model, int color) {
        if (STACKS.size() > 300) STACKS.clear();
        return STACKS.computeIfAbsent(model + color, k -> {
            if (model.indexOf(':') > 0) { var i = BuiltInRegistries.ITEM.getOptional(Identifier.parse(model)); if (i.isPresent() && i.get() != Items.AIR) return new ItemStack(i.get()); }
            String m = model.indexOf(':') > 0 ? model.substring(model.indexOf(':') + 1) : model; ItemStack s = new ItemStack(Items.PAPER); s.set(DataComponents.ITEM_MODEL, Saga.id("story/" + m)); s.set(DataComponents.DYED_COLOR, new DyedItemColor(color & 0xFFFFFF)); return s;
        });
    }

    // ---- borrowed bodies
    /** type: whose body. scale: for a size of 1. mid: how far its middle is above its feet, 0 for those who stand. */
    private record Body(String type, float scale, float mid) {}
    private static final Map<String, Body> BODIES = Map.of("pixie", new Body("cornish_pixie", 1.7f, .35f), "grindylow", new Body("grindylow", 1.1f, .45f), "dementor", new Body("dementor", .75f, 1.5f), "shade", new Body("boggart", .66f, 0), "spider", new Body("aragog", .24f, 0), "niffler", new Body("person:niffler", 1.25f, 0), "cat_walks", new Body("minecraft:cat", 1.15f, 0));
    private static final Set<String> MISSING = new HashSet<>();
    /** A creature that is in no world: only its renderer and its animations are used. */
    private static Entity puppet(StoryProp e, Body b) {
        if (e.puppet != null && e.puppet.level() == e.level() || MISSING.contains(b.type)) return e.puppet; e.puppet = null;
        try {
            if (b.type.startsWith("person:")) { SagaNpc n = Things.PERSON.create(e.level(), EntitySpawnReason.EVENT); if (n != null) n.looksLike(b.type.substring(7)); e.puppet = n; }
            else { var t = BuiltInRegistries.ENTITY_TYPE.getOptional(b.type.indexOf(':') > 0 ? Identifier.parse(b.type) : Saga.id(b.type)).orElse(null); if (t != null) e.puppet = t.create(e.level(), EntitySpawnReason.EVENT); }
        } catch (RuntimeException x) { Saga.LOG.error("No body for {}", b.type, x); }
        if (e.puppet == null) MISSING.add(b.type); else e.puppet.setId(e.getId()); /* never in a world, so nobody else gives it a number, and the game stops without one */ return e.puppet;
    }

    @Override public PropState createRenderState() { return new PropState(); }
    @Override public void extractRenderState(StoryProp e, PropState s, float pt) {
        super.extractRenderState(e, s, pt); s.model = e.model(); s.color = e.color(); s.size = e.size(); s.usable = e.has(StoryProp.USABLE); s.lit = e.has(StoryProp.LIT); s.spell = e.has(StoryProp.SPELL); s.kind = Props.kind(s.model);
        float cam = 0; if (s.kind == Props.Kind.LIGHT && entityRenderDispatcher.camera != null) { Vec3 to = entityRenderDispatcher.camera.position().subtract(e.getPosition(pt)); cam = (float) Math.toDegrees(Math.atan2(-to.x, to.z)); }
        s.time = e.level().getGameTime() % 72000 + pt; s.yaw = Props.yaw(s.kind, e.getYRot(pt), Mth.rotLerp(pt, e.bodyO, e.body), s.time, cam); s.touched = e.tickCount + pt - e.touchedAt; s.moved = e.tickCount + pt - e.movedAt;
        s.creature = null; s.item.clear(); Body b = BODIES.get(s.model);
        if (b != null) {
            Entity p = puppet(e, b); if (p == null) return; Vec3 at = e.getPosition(pt); p.setPos(at); p.xo = p.xOld = at.x; p.yo = p.yOld = at.y; p.zo = p.zOld = at.z; p.tickCount = e.tickCount; p.setYRot(s.yaw); p.yRotO = s.yaw;
            if (p instanceof LivingEntity l) { l.yBodyRot = l.yBodyRotO = s.yaw; l.yHeadRot = l.yHeadRotO = Mth.rotLerp(pt, e.headO, e.head); }
            s.creature = entityRenderDispatcher.extractEntity(p, pt); s.creature.nameTag = null; s.creature.shadowPieces.clear(); s.scale = b.scale * s.size; s.mid = b.mid; return;
        }
        if (s.kind == Props.Kind.LIGHT) return; items.updateForNonLiving(s.item, stack(s.model, s.color), ItemDisplayContext.NONE, e);
        if (s.model.equals("gate")) { s.swing = Mth.lerp(pt, e.swingO, e.swing); items.updateForNonLiving(s.leg, stack("gate_left", -1), ItemDisplayContext.NONE, e); items.updateForNonLiving(s.throat, stack("gate_right", -1), ItemDisplayContext.NONE, e); }
        if (s.model.equals("toad")) { items.updateForNonLiving(s.leg, stack("toad_leg", -1), ItemDisplayContext.NONE, e); items.updateForNonLiving(s.throat, stack("toad_throat", -1), ItemDisplayContext.NONE, e); }
    }
    /** Only the thing nearest to the cross in the middle of the screen says its name. */
    @Override protected boolean shouldShowName(StoryProp e, double d) {
        if (e.label().isEmpty() || d > 14) return false; var mc = net.minecraft.client.Minecraft.getInstance(); if (mc.gui.screen() != null || mc.getCameraEntity() != mc.player || mc.gui.hud.isHidden()) return false; if (e == entityRenderDispatcher.crosshairPickEntity) return true; double mine = aim(e); if (mine < .97 || entityRenderDispatcher.crosshairPickEntity instanceof StoryProp) return false;
        for (StoryProp o : e.level().getEntitiesOfClass(StoryProp.class, new AABB(entityRenderDispatcher.camera.position(), entityRenderDispatcher.camera.position()).inflate(10))) if (o != e && !o.label().isEmpty() && aim(o) > mine) return false;
        return true;
    }
    private double aim(StoryProp e) { var c = entityRenderDispatcher.camera; if (c == null) return -1; Vec3 to = e.getBoundingBox().getCenter().subtract(c.position()); return to.lengthSqr() < .01 ? 1 : to.normalize().dot(new Vec3(c.forwardVector())); }
    @Override protected Component getNameTag(StoryProp e) { return Component.translatable("story.hogwarts_saga.label." + e.label()); }
    @Override protected AABB getBoundingBoxForCulling(StoryProp e, float pt) { return super.getBoundingBoxForCulling(e, pt).inflate(1 + 1.5 * e.size()); }

    @Override public void submit(PropState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) {
        if (s.kind == Props.Kind.LIGHT) light(s, ps, c, cam); else thing(s, ps, c, cam);
        super.submit(s, ps, c, cam);
    }
    private void thing(PropState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) {
        float k = s.size, t = s.time; int light = s.lit || s.spell && s.kind != Props.Kind.ALIVE ? LightCoordsUtil.FULL_BRIGHT : s.lightCoords; boolean below = Props.fromBelow(s.model), relic = s.lit && s.kind == Props.Kind.TURN;
        if (s.creature != null) { ps.pushPose(); ps.scale(s.scale, s.scale, s.scale); entityRenderDispatcher.submit(s.creature, cam, 0, -s.mid, 0, ps, c); ps.popPose(); }
        else if (s.model.equals("toad")) toad(s, ps, c);
        else if (s.model.equals("gate")) gate(s, ps, c);
        else if (!s.item.isEmpty()) {
            ps.pushPose(); float beat = s.kind == Props.Kind.TURN || s.model.equals("box") || s.model.equals("bottle") ? .035f : s.model.equals("boat") ? .03f : 0; ps.translate(0, beat * Mth.sin(t * .08f + (float) s.x) + (below ? .5f * k : s.model.equals("boat") ? .42f : 0), 0);
            if (relic) ps.translate(Mth.sin(t * 2.7f) * .012f, Mth.sin(t * 3.3f) * .012f, Mth.sin(t * 2.1f) * .012f);                                    // it knows what is coming
            if (s.model.equals("boat")) ps.rotate(Axis.ZP.rotationDegrees(Mth.sin(t * .05f) * 1.5f));
            ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw));
            if (s.touched < 12) { float q = (12 - s.touched) / 12; ps.rotate(Axis.ZP.rotationDegrees(Mth.sin(s.touched * 1.6f) * 7 * q)); }
            if (s.model.equals("brick")) { float q = t % 70; if (q < 14) ps.rotate(Axis.ZP.rotationDegrees(Mth.sin(q * 1.8f) * 3 * (1 - q / 14))); }       // loose
            if (s.model.equals("quaffle")) ps.rotate(Axis.XP.rotationDegrees(t * 6 % 360)); if (s.lit && s.model.equals("bell")) ps.rotate(Axis.ZP.rotationDegrees(Mth.sin(t * .25f) * 16));
            ps.scale(k, k, k); s.item.submit(ps, c, light, OverlayTexture.NO_OVERLAY, s.outlineColor); ps.popPose();
        }
        if (relic) { ps.pushPose(); Glow.face(ps, cam); float b = .5f + .5f * Mth.sin(t * .3f); Glow.submit(ps, c, (p, v) -> Glow.disc(p, v, (.7f + .15f * b) * k, 0x8A1E3A, .35f)); ps.popPose(); }
        if (s.model.equals("brazier") && s.lit) for (int i = 0; i < 5; i++) { float q = (t * .05f + i * .2f) % 1; ps.pushPose(); ps.translate(Mth.sin(i * 2.4f) * .22f * k, (.64f + q * .8f) * k, Mth.cos(i * 2.4f) * .22f * k); Glow.face(ps, cam); float r = (.34f * (1 - q) + .05f) * k; Glow.submit(ps, c, (p, v) -> { Glow.disc(p, v, r * 1.3f, 0xFF8A2A, .5f); Glow.disc(p, v, r * .5f, 0xFFF3C0, .7f); }); ps.popPose(); }
        float near = s.usable && !s.lit ? Mth.clamp((10 - (float) Math.sqrt(s.distanceToCameraSq)) / 6, 0, 1) : 0;
        if (near > 0) {                                                                       // a glint that wanders over it
            int rgb = s.spell ? 0x9FD0FF : 0xFFE6B0; float h = below ? .5f * k * Props.tall(s.model) : 0, w = s.model.equals("gate") ? 1.5f : Mth.clamp(.4f * k, .16f, .8f); ps.pushPose(); ps.translate(0, h, 0); Glow.face(ps, cam); float soft = .55f + .45f * Mth.sin(t * .09f); Glow.submit(ps, c, (p, v) -> Glow.disc(p, v, w * 1.5f, rgb, .1f * near * soft)); ps.popPose();
            for (int i = 0; i < 2; i++) { float q = (t * .012f + i * .5f) % 1, a = (float) Math.sin(q * Math.PI) * near; int n = (int) (t * .012f + i * .5f); ps.pushPose(); ps.translate(0, h, 0); Glow.face(ps, cam); ps.translate(Mth.sin(n * 2.4f + i) * w, Mth.cos(n * 1.7f + i) * w * .8f, .3f * k); float r = (.07f + .1f * k) * (.6f + .4f * a); Glow.submit(ps, c, (p, v) -> Glow.star(p, v, r, rgb, .8f * a)); ps.popPose(); }
        }
    }
    /** The screen in the arch and its two leaves, which turn away from the front. The sizes are those of gen/props3d.py, where the models are measured in blocks. */
    private static final float GATE = 3, LEAF = 1.5f, LOW = 15.7f / 16 + .5f;
    private static void gate(PropState s, PoseStack ps, SubmitNodeCollector c) {
        int over = OverlayTexture.NO_OVERLAY, light = s.lightCoords; ps.pushPose(); ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw));
        ps.pushPose(); ps.translate(0, LOW * GATE, 0); ps.scale(GATE, GATE, GATE); s.item.submit(ps, c, light, over, s.outlineColor); ps.popPose();
        float knock = s.touched < 12 && s.swing < .05f ? Mth.sin(s.touched * 1.6f) * 2 * (12 - s.touched) / 12 : 0;
        for (int i = -1; i <= 1; i += 2) { ps.pushPose(); ps.translate(i * 2.06f, 0, 0); ps.rotate(Axis.YP.rotationDegrees(i * (s.swing * 96 + knock))); ps.translate(-i * 1.025f, LOW * LEAF, 0); ps.scale(LEAF, LEAF, LEAF); (i < 0 ? s.leg : s.throat).submit(ps, c, light, over, s.outlineColor); ps.popPose(); }
        ps.popPose();
    }
    /** Body, hind legs and throat: it breathes, blinks with its throat and hops when it moves. */
    private static void toad(PropState s, PoseStack ps, SubmitNodeCollector c) {
        float k = s.size, t = s.time, idle = (t + (float) s.x * 31) % 130, hop = s.moved < 9 ? s.moved / 9 : idle < 7 ? idle / 7 : 0, up = Mth.sin(hop * Mth.PI), high = s.moved < 9 ? .55f : .12f, breath = .5f + .5f * Mth.sin(t * .35f);
        ps.pushPose(); ps.translate(0, up * high * k, 0); ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw)); ps.scale(k, k, k); ps.translate(0, .5f, 0); ps.rotate(Axis.XP.rotationDegrees(up * 16)); s.item.submit(ps, c, s.lightCoords, OverlayTexture.NO_OVERLAY, s.outlineColor);
        ps.pushPose(); ps.translate(0, -.19f, -.25f); float q = .8f + .4f * breath; ps.scale(q, q, q); s.throat.submit(ps, c, s.lightCoords, OverlayTexture.NO_OVERLAY, s.outlineColor); ps.popPose();
        for (int i = -1; i <= 1; i += 2) { ps.pushPose(); ps.translate(i * .27f, -.3f, .2f); ps.rotate(Axis.YP.rotationDegrees(i * -14)); ps.rotate(Axis.XP.rotationDegrees(-up * 62)); s.leg.submit(ps, c, s.lightCoords, OverlayTexture.NO_OVERLAY, s.outlineColor); ps.popPose(); }
        ps.popPose();
    }
    private static void light(PropState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) {
        float t = s.ageInTicks, k = s.size, b = .5f + .5f * (float) Math.sin(t * .12f + s.x); int rgb = s.color & 0xFFFFFF; ps.pushPose();
        switch (s.model) {
            case "none" -> {}
            case "spark" -> { for (int i = 0; i < 4; i++) { float q = (t * .014f + i * .25f) % 1, a = Mth.sin(q * Mth.PI); int n = (int) (t * .014f + i * .25f) + i * 3; ps.pushPose(); ps.translate(Mth.sin(n * 2.4f) * .3f * k, (q - .5f) * .5f * k + Mth.cos(n * 1.7f) * .2f * k, Mth.cos(n * 2.4f) * .3f * k); Glow.face(ps, cam); Glow.submit(ps, c, (p, v) -> { Glow.star(p, v, .15f * k * a, rgb, .8f * a); Glow.disc(p, v, .1f * k, rgb, .25f * a); }); ps.popPose(); } }
            case "mark" -> { if (k >= 1) { ps.translate(0, .03f, 0); Glow.flat(ps); } else Glow.face(ps, cam); Glow.submit(ps, c, (p, v) -> { Glow.ring(p, v, k * .5f, .12f * k, rgb, .85f); Glow.ring(p, v, k * .5f * (.3f + .7f * (t * .03f % 1)), .05f, 0xFFFFFF, .4f); Glow.disc(p, v, k * .5f, rgb, .2f); }); }
            case "smoke" -> { for (int i = 0; i < 6; i++) { float q = (t * .02f + i / 6f) % 1; ps.pushPose(); ps.translate((float) Math.cos(i * 2.1) * (.1f + q * .25f) * k, q * 1.4f * k, (float) Math.sin(i * 2.1) * (.1f + q * .25f) * k); Glow.face(ps, cam); float r = (.16f + q * .34f) * k, a = (1 - q) * .45f; Glow.submit(ps, c, (p, v) -> Glow.disc(p, v, r, rgb, a)); ps.popPose(); } }
            case "mark_piece" -> { for (int i = 0; i < 5; i++) { ps.pushPose(); double a = i * 2.4 + t * .01; ps.translate((float) Math.cos(a) * .45f * k, (float) Math.sin(a * 1.7) * .2f * k, (float) Math.sin(a) * .45f * k); Glow.face(ps, cam); float r = (.42f + .06f * (float) Math.sin(t * .07 + i)) * k; Glow.submit(ps, c, (p, v) -> { Glow.disc(p, v, r, rgb, .32f); Glow.disc(p, v, r * .4f, 0xE8FFF0, .25f); }); ps.popPose(); } }
            case "way" -> { Glow.face(ps, cam); Glow.submit(ps, c, (p, v) -> { Glow.disc(p, v, .9f * k, rgb, .3f); Glow.ring(p, v, .5f * k, .07f, rgb, .7f + .3f * b); Glow.star(p, v, .42f * k * (1 + .08f * b), rgb, .9f); }); }
            case "eyes" -> { if (t % 90 < 4) break; ps.rotate(Axis.YP.rotationDegrees(180 - s.yaw)); for (int i = -1; i <= 1; i += 2) { ps.pushPose(); ps.translate(i * .22f * k, 0, -.05f); Glow.submit(ps, c, (p, v) -> { Glow.disc(p, v, .3f * k, rgb, .35f); Glow.disc(p, v, .13f * k, rgb, 1); Glow.disc(p, v, .05f * k, 0xFFFFFF, .9f); }); ps.popPose(); } }
            case "star" -> { Glow.face(ps, cam); float w = 1 + .14f * b; Glow.submit(ps, c, (p, v) -> { Glow.disc(p, v, .6f * k, rgb, .3f); Glow.star(p, v, .7f * k * w, rgb, 1); }); }
            case "thread" -> { for (int i = 0; i < 14; i++) { double a = i * .55 + t * .06; ps.pushPose(); ps.translate((float) Math.cos(a) * .22f * k, (i / 14f - .5f) * k, (float) Math.sin(a) * .22f * k); Glow.face(ps, cam); float r = (.11f - .004f * i) * k; Glow.submit(ps, c, (p, v) -> { Glow.disc(p, v, r * 1.8f, rgb, .3f); Glow.disc(p, v, r * .7f, 0xFFFFFF, .9f); }); ps.popPose(); } }
            case "ring" -> Glow.submit(ps, c, (p, v) -> { Glow.ring(p, v, k * .5f, .4f, rgb, .25f); Glow.ring(p, v, k * .5f, .14f, rgb, 1); Glow.ring(p, v, k * .5f, .05f, 0xFFFFFF, .9f); });
            default -> { Glow.face(ps, cam); Glow.submit(ps, c, (p, v) -> { Glow.disc(p, v, .55f * k, rgb, .28f + .1f * b); Glow.disc(p, v, .26f * k, rgb, .8f); Glow.disc(p, v, .11f * k, 0xFFFFFF, .95f); if (s.usable) Glow.ring(p, v, (.42f + .06f * b) * k, .04f, rgb, .6f); }); }
        }
        ps.popPose();
    }
}
