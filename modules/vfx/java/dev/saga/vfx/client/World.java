package dev.saga.vfx.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.vfx.engine.Body;
import dev.saga.vfx.engine.Field;
import dev.saga.vfx.engine.V3;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.item.ItemStackRenderState;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/** What effects may ask about the world around them, and the few things they may do to it. Only on this client. */
final class World implements Field.Env {
    private static ClientLevel level() { return Minecraft.getInstance().level; }
    @Override public double room(V3 at, V3 eye, double r) {
        ClientLevel l = level(); double dx = at.x() - eye.x(), dz = at.z() - eye.z(), n = Math.hypot(dx, dz); if (l == null || n < .01) return r; BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (double d = .5; d < r; d += .5) for (int s = -1; s <= 1; s += 2) { p.set(at.x() - dz / n * d * s, at.y(), at.z() + dx / n * d * s); if (l.getBlockState(p).isSolidRender()) return Math.max(1, d); }
        return r;
    }
    @Override public double floor(double x, double y, double z) {
        ClientLevel l = level(); if (l == null) return Double.NaN; BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        for (int i = 0; i < 7; i++) { p.set(x, y + .3 - i, z); BlockState s = l.getBlockState(p); if (s.isAir()) continue; if (!s.getFluidState().isEmpty()) return p.getY() + s.getFluidState().getHeight(l, p); double top = s.getCollisionShape(l, p).max(Direction.Axis.Y); if (top > 0 && p.getY() + top <= y + .6) return p.getY() + top; }
        return Double.NaN;
    }
    @Override public List<V3> people(V3 at, double r) { ClientLevel l = level(); if (l == null) return List.of(); return l.players().stream().filter(q -> !q.isSpectator() && q.isAlive() && !q.isInvisible()).map(q -> EntityBody.v(q.getEyePosition())).filter(e -> e.sub(at).len() < r).sorted(Comparator.comparingDouble(e -> e.sub(at).len())).limit(8).toList(); }
    @Override public float light(double x, double y, double z) { ClientLevel l = level(); if (l == null) return 1; BlockPos p = BlockPos.containing(x, y, z); return .3f + .7f * Math.max(l.getBrightness(LightLayer.BLOCK, p), l.getBrightness(LightLayer.SKY, p) * Mood.daylight()) / 15f; }
    @Override public Body body(V3 at, double r) {
        ClientLevel l = level(); if (l == null) return null; LivingEntity best = null; double near = r;
        for (LivingEntity e : l.getEntitiesOfClass(LivingEntity.class, new AABB(at.x() - r, at.y() - r, at.z() - r, at.x() + r, at.y() + r, at.z() + r), q -> !q.isSpectator() && !q.isInvisible())) { AABB b = e.getBoundingBox(); double x = Math.max(0, Math.max(b.minX - at.x(), at.x() - b.maxX)), y = Math.max(0, Math.max(b.minY - at.y(), at.y() - b.maxY)), z = Math.max(0, Math.max(b.minZ - at.z(), at.z() - b.maxZ)), d = Math.sqrt(x * x + y * y + z * z) + .01 * e.getBoundingBox().getCenter().distanceTo(new net.minecraft.world.phys.Vec3(at.x(), at.y(), at.z())); if (d < near) { near = d; best = e; } }
        return best == null ? null : new EntityBody(best);
    }
    @Override public int matter(double x, double y, double z) {
        ClientLevel l = level(); if (l == null) return 0; BlockPos p = BlockPos.containing(x, y, z);
        for (BlockPos q : new BlockPos[]{p, p.below()}) { BlockState s = l.getBlockState(q); if (s.isAir() || !s.getFluidState().isEmpty()) continue; int c = s.getMapColor(l, q).col; if (c != 0) return 0xFF000000 | c; } return 0;
    }
    @Override public boolean web(V3 at) { ClientLevel l = level(); return l != null && l.getBlockState(BlockPos.containing(at.x(), at.y(), at.z())).is(Blocks.COBWEB); }
    @Override public V3 door(V3 at) {
        ClientLevel l = level(); if (l == null) return null; BlockPos p = BlockPos.containing(at.x(), at.y(), at.z()); BlockState best = null; double near = 9;
        for (BlockPos q : BlockPos.betweenClosed(p.offset(-1, -1, -1), p.offset(1, 1, 1))) { BlockState s = l.getBlockState(q); if (!(s.getBlock() instanceof DoorBlock)) continue; double d = q.distToCenterSqr(at.x(), at.y(), at.z()); if (d < near) { near = d; best = s; } }
        if (best == null) return null; Direction d = best.getValue(DoorBlock.FACING); return new V3(d.getStepX(), 0, d.getStepZ());
    }
    @Override public void shine(V3 at, int light, int ticks) { ClientLevel l = level(); if (l != null && Settings.flashes() > .2f) Phantoms.shine(l, BlockPos.containing(at.x(), at.y(), at.z()), light, ticks); }

    // ---- what Expelliarmus knocks out of a hand
    private static final class Toss { ItemStackRenderState item; V3 a, b; int age, ticks; }
    private static final List<Toss> TOSSED = new ArrayList<>();
    @Override public boolean disarm(Body b, V3 from, V3 to, int ticks) {
        ClientLevel l = level(); if (l == null || !(b instanceof EntityBody e) || !(e.e() instanceof LivingEntity m) || TOSSED.size() > 7) return false; ItemStack s = m.getMainHandItem(); if (s.isEmpty()) return false;
        Toss t = new Toss(); t.item = new ItemStackRenderState(); Minecraft.getInstance().getItemModelResolver().updateForTopItem(t.item, s, ItemDisplayContext.FIXED, l, null, m.getId()); if (t.item.isEmpty()) return false; t.a = from; t.b = to; t.ticks = ticks; TOSSED.add(t); return true;
    }
    static void clear() { TOSSED.clear(); }
    static void tick() { TOSSED.removeIf(t -> ++t.age > t.ticks + 8); }
    static void draw(LevelRenderContext c, V3 cam, float pt) {
        for (Toss t : TOSSED) {
            double u = Math.min(1, (t.age + pt) / t.ticks); V3 m = t.a.lerp(t.b, u).add(0, 4 * 1.25 * u * (1 - u), 0), o = m.sub(cam); PoseStack p = c.poseStack(); float s = .62f * (t.age < t.ticks ? 1 : Math.max(.02f, 1 - (t.age + pt - t.ticks) / 8)), spin = (float) Math.min(t.age + pt, t.ticks);
            p.pushPose(); p.translate(o.x(), o.y(), o.z()); p.rotate(Axis.YP.rotationDegrees(spin * 21)); p.rotate(Axis.ZP.rotationDegrees(spin * 33)); p.scale(s, s, s); t.item.submit(p, c.submitNodeCollector(), LightCoordsUtil.getLightCoords(level(), BlockPos.containing(m.x(), m.y(), m.z())), OverlayTexture.NO_OVERLAY, 0); p.popPose();
        }
    }
}
