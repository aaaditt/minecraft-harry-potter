package dev.saga.creatures;

import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

/** Finds room for a body close to a marker, so a wall or a chair moved by the map never ends up around an animal. Asked once, when somebody appears. */
final class Spot {
    private Spot() {}
    /** GROUND stands, AIR hovers, PERCH likes the top of furniture better than the floor. */
    enum Wants { GROUND, AIR, PERCH }
    private static final List<BlockPos> ROUND = new ArrayList<>();
    static { for (int x = -4; x <= 4; x++) for (int y = -3; y <= 3; y++) for (int z = -4; z <= 4; z++) ROUND.add(new BlockPos(x, y, z)); ROUND.sort(Comparator.comparingDouble(Spot::far)); }
    private static double far(BlockPos o) { return Math.sqrt(o.getX() * o.getX() + o.getZ() * o.getZ()) + Math.abs(o.getY()) * 1.2; }

    /** Feet of the best place within four blocks, or null if there is none. Never on the other side of a wall. */
    static Vec3 near(BlockGetter l, EntityDimensions d, BlockPos at, Wants w) {
        Vec3 best = null; double least = 1e9; boolean open = open(l, Vec3.atCenterOf(at));
        for (BlockPos o : ROUND) {
            double far = far(o); if (far - (w == Wants.PERCH ? 3 : 0) >= least) break;
            BlockPos b = at.offset(o); double y = w == Wants.AIR ? b.getY() : top(l, b, w); if (Double.isNaN(y)) continue;
            Vec3 v = new Vec3(b.getX() + 0.5, y, b.getZ() + 0.5); if (!fits(l, d.makeBoundingBox(v)) || open && !clear(l, Vec3.atCenterOf(at), v.add(0, 0.5, 0))) continue;
            double cost = far - (w == Wants.PERCH && raised(l, b) ? 3 : 0); if (cost < least) { least = cost; best = v; }
        }
        return best;
    }
    private static VoxelShape shape(BlockGetter l, BlockPos b) { return l.getBlockState(b).getCollisionShape(l, b); }
    /** Where feet in this block would stand: on what is below it, or on a slab or carpet in it. */
    private static double top(BlockGetter l, BlockPos b, Wants w) {
        VoxelShape in = shape(l, b), under = shape(l, b.below()); if (!l.getFluidState(b).isEmpty()) return Double.NaN;
        if (!in.isEmpty()) { double t = in.max(net.minecraft.core.Direction.Axis.Y); return w == Wants.GROUND && t <= 0.5 ? b.getY() + t : Double.NaN; }
        for (AABB c : under.toAabbs()) if (c.maxY == 1 && c.minX < 0.4 && c.maxX > 0.6 && c.minZ < 0.4 && c.maxZ > 0.6) return b.getY(); return Double.NaN;       // not the edge of a ladder
    }
    static boolean fits(BlockGetter l, AABB box) {
        AABB a = box.deflate(1e-4);
        for (BlockPos b : BlockPos.betweenClosed(Mth.floor(a.minX), Mth.floor(a.minY) - 1, Mth.floor(a.minZ), Mth.floor(a.maxX), Mth.floor(a.maxY), Mth.floor(a.maxZ))) { VoxelShape s = shape(l, b); if (!s.isEmpty()) for (AABB c : s.toAabbs()) if (c.move(b).intersects(a)) return false; }
        return true;
    }
    private static boolean open(BlockGetter l, Vec3 p) { BlockPos b = BlockPos.containing(p); VoxelShape s = shape(l, b); if (s.isEmpty()) return true; Vec3 q = p.subtract(b.getX(), b.getY(), b.getZ()); for (AABB c : s.toAabbs()) if (c.contains(q)) return false; return true; }
    private static boolean clear(BlockGetter l, Vec3 a, Vec3 b) { int n = 1 + (int) (a.distanceTo(b) * 3); for (int i = 1; i <= n; i++) if (!open(l, a.lerp(b, i / (double) n))) return false; return true; }
    /** Furniture: something with at least two open sides, on a floor. */
    private static boolean raised(BlockGetter l, BlockPos b) { int n = 0; for (var s : net.minecraft.core.Direction.Plane.HORIZONTAL) if (shape(l, b.below().relative(s)).isEmpty()) n++; return n >= 2; }
}
