package dev.sagatest;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** The way a walking player finds: one up, three down, two high, through doors, swimming and ladders included. */
final class Ways {
    private static List<Vec3> way = List.of(); private static BlockPos from, goal; private static int i, made = -999;
    /** Height of the floor under feet in this cell above its bottom, or -1 if nobody can stand here. */
    private static double stand(ServerLevel l, BlockPos b) {
        if (!free(l, b.above()) ) return -1; var s = l.getBlockState(b); double in = s.getCollisionShape(l, b).isEmpty() || door(s) ? 0 : s.getCollisionShape(l, b).max(net.minecraft.core.Direction.Axis.Y); if (in > .6) return -1; if (in > 0) return in;
        if (!s.getFluidState().isEmpty() || s.getBlock() instanceof LadderBlock) return 0; var u = l.getBlockState(b.below()); double y = u.getCollisionShape(l, b.below()).isEmpty() || door(u) ? 0 : u.getCollisionShape(l, b.below()).max(net.minecraft.core.Direction.Axis.Y); return y > .6 ? 0 : -1;
    }
    /** Doors of the mod open too: with a hand, a word or a rhythm (plan "doors" proves that). */
    private static boolean ours(BlockState s) { var k = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()); return k.getNamespace().equals("hogwarts_saga") && k.getPath().contains("door"); }
    private static boolean door(BlockState s) { return ours(s) || s.getBlock() instanceof DoorBlock || s.getBlock() instanceof FenceGateBlock || s.getBlock() instanceof TrapDoorBlock && s.getValue(TrapDoorBlock.OPEN); }
    private static boolean free(ServerLevel l, BlockPos b) { var s = l.getBlockState(b); return door(s) || s.getCollisionShape(l, b).isEmpty(); }
    private static boolean loaded(ServerLevel l, BlockPos b) { l.getChunk(b); return true; }
    /** Null if there is none within `most` cells. */
    static List<BlockPos> find(ServerLevel l, BlockPos a, BlockPos b, double near, int most) {
        record Node(BlockPos at, double f) {} var open = new PriorityQueue<Node>(Comparator.comparingDouble(Node::f)); Map<BlockPos, BlockPos> back = new HashMap<>(); Map<BlockPos, Integer> cost = new HashMap<>(); open.add(new Node(a, 0)); cost.put(a, 0); back.put(a, null); int n = 0;
        while (!open.isEmpty() && n++ < most) {
            BlockPos c = open.poll().at; if (Math.sqrt(c.distSqr(b)) <= near) { List<BlockPos> w = new ArrayList<>(); for (BlockPos x = c; x != null; x = back.get(x)) w.add(x); Collections.reverse(w); return w; }
            int g = cost.get(c) + 1; boolean climb = l.getBlockState(c).getBlock() instanceof LadderBlock || !l.getFluidState(c).isEmpty(); List<BlockPos> next = new ArrayList<>(); if (climb) { next.add(c.above()); next.add(c.below()); }
            for (var d : net.minecraft.core.Direction.Plane.HORIZONTAL) for (int y = 1; y >= -3; y--) { BlockPos x = c.relative(d).above(y); if (Math.abs(x.getX()) > 380 || Math.abs(x.getZ()) > 380 || !loaded(l, x)) continue; if (y == 1 && !free(l, c.above(2))) continue; if (y < 0) { boolean clear = true; for (int k = y + 1; k <= 1; k++) clear &= free(l, c.relative(d).above(k)); if (!clear) continue; } if (stand(l, x) >= 0) { next.add(x); break; } }
            for (BlockPos x : next) { if (x.getY() != c.getY() && climb && stand(l, x) < 0 && l.getFluidState(x).isEmpty() && !(l.getBlockState(x).getBlock() instanceof LadderBlock)) continue; if (g < cost.getOrDefault(x, 1 << 30)) { cost.put(x, g); back.put(x, c); open.add(new Node(x, g + Math.sqrt(x.distSqr(b)))); } }
        }
        return null;
    }
    /** Is a hop part of the way? Without a way: whenever something is in front. */
    static boolean up(ServerPlayer p) { return way.isEmpty() || i >= way.size() || way.get(i).y > p.getY() + .3; }
    static BlockPos ground(ServerLevel l, BlockPos b) { for (int r = 0; r < 4; r++) for (BlockPos x : BlockPos.betweenClosed(b.offset(-r, -2, -r), b.offset(r, 2, r))) if (stand(l, x) >= 0) return x.immutable(); return b; }
    /** Two cells further on the way. */
    static Vec3 beyond() { return way.isEmpty() ? null : way.get(Math.min(way.size() - 1, i + 1)); }
    static double high(ServerLevel l, BlockPos b) { return stand(l, b); }
    static String say() { return way.size() + " cells, at " + i + ", goal " + goal + (i < way.size() ? " next " + way.get(i) : ""); }
    static BlockPos feet(ServerPlayer p) { BlockPos b = BlockPos.containing(p.getX(), p.getY() + .2, p.getZ()); for (int y = 0; y > -4; y--) if (stand(p.level(), b.above(y)) >= 0) return b.above(y); for (BlockPos x : BlockPos.betweenClosed(b.offset(-1, -1, -1), b.offset(1, 1, 1))) if (stand(p.level(), x) >= 0) return x.immutable(); return b; }
    /** The next point on the way, or null: go straight. */
    static Vec3 next(ServerPlayer p, Vec3 to, int t) {
        BlockPos b = BlockPos.containing(to.x, to.y + .2, to.z); if (goal == null || goal.distSqr(b) > 2 || t - made > 200 || t < made) { goal = b; made = t; BlockPos a = feet(p); List<BlockPos> w = find(p.level(), a, b, 1.5, 60000); if (w == null) w = find(p.level(), a, b, 4, 20000); way = w == null ? List.of() : w.stream().map(Vec3::atBottomCenterOf).toList(); i = 0; }
        if (way.isEmpty()) return null; while (i < way.size() && Math.hypot(way.get(i).x - p.getX(), way.get(i).z - p.getZ()) < .35) i++; for (BlockPos d : List.of(p.blockPosition(), p.blockPosition().above())) if (p.level().getBlockState(d).getBlock() instanceof DoorBlock) break;
        if (i >= way.size()) return null; BlockPos n = BlockPos.containing(way.get(i)); BlockState s = p.level().getBlockState(n); if (s.getBlock() instanceof DoorBlock k && !s.getValue(DoorBlock.OPEN)) k.setOpen(p, p.level(), s, n, true); return way.get(i);
    }
}
