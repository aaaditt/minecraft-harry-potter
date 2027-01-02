package dev.saga.story.server;

import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.*;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/**
 * Blocks that a scene changes. What was there is written into the saved story before the first block moves, and a few hundred blocks are done per tick, so a
 * scene can always be taken back, also when the server stopped in the middle of it.
 */
final class Changes {
    private static final int PER_TICK = 400, FLAGS = 2 | 16;
    private record Job(String what, boolean on, long[] pos, List<BlockState> from, List<BlockState> to, int[] i) {}
    private final Stagehand w; private final ArrayDeque<Job> jobs = new ArrayDeque<>();
    Changes(Stagehand w) { this.w = w; }
    /** Shared by all stories, like the blocks themselves. */
    private CompoundTag data() {
        CompoundTag d = SagaState.get(w.server).data("story_blocks"), old = w.data(); if (!d.contains("changes") && old.contains("changes")) { d.put("changes", old.getCompoundOrEmpty("changes")); old.remove("changes"); } return d;
    }
    boolean on(String what) { return saved().getCompoundOrEmpty(what).getIntOr("on", 0) == 1; }
    boolean busy(String what) { return jobs.stream().anyMatch(j -> j.what.equals(what)); }
    private CompoundTag last;
    private CompoundTag saved() { rescue(); CompoundTag d = data(); if (!d.contains("changes")) d.put("changes", new CompoundTag()); return last = d.getCompoundOrEmpty("changes"); }
    /** /saga admin reset empties the saved story. The blocks that were changed are still in the world then, so what they were is put back into it and undone. */
    void rescue() {
        CompoundTag old = last; if (old == null || data().contains("changes")) return;
        data().put("changes", old); for (String k : List.copyOf(old.keySet())) { CompoundTag t = old.getCompoundOrEmpty(k); t.putInt("on", 0); queue(k, t, false); } SagaState.get(w.server).setDirty();
    }

    void set(String what, boolean on) {
        CompoundTag all = saved(); CompoundTag t = all.getCompoundOrEmpty(what); boolean is = t.getIntOr("on", 0) == 1;
        if (is == on) return;
        if (on) {
            if (all.contains(what)) { t.putInt("on", 1); SagaState.get(w.server).setDirty(); queue(what, t, true); return; }           // being taken back at this moment: turn round
            Map<BlockPos, BlockState> plan = plan(what); ServerLevel l = w.level(); if (plan.isEmpty()) return;
            t = new CompoundTag(); Map<BlockState, Integer> pal = new LinkedHashMap<>(); long[] pos = new long[plan.size()]; int[] a = new int[pos.length], b = new int[pos.length]; int n = 0;
            for (var e : plan.entrySet()) { pos[n] = e.getKey().asLong(); a[n] = pal.computeIfAbsent(l.getBlockState(e.getKey()), k -> pal.size()); b[n++] = pal.computeIfAbsent(e.getValue(), k -> pal.size()); }
            ListTag p = new ListTag(); for (BlockState s : pal.keySet()) p.add(NbtUtils.writeBlockState(s));
            t.put("palette", p); t.putLongArray("pos", pos); t.putIntArray("from", a); t.putIntArray("to", b); t.putInt("on", 1); all.put(what, t);
        } else t.putInt("on", 0);
        SagaState.get(w.server).setDirty(); queue(what, t, on);
    }
    /** After a start: everything is brought to the state it should have; what is in order already costs nothing. */
    void resume() { CompoundTag all = saved(); for (String k : List.copyOf(all.keySet())) { CompoundTag t = all.getCompoundOrEmpty(k); queue(k, t, t.getIntOr("on", 0) == 1); } }

    private void queue(String what, CompoundTag t, boolean on) {
        jobs.removeIf(j -> j.what.equals(what)); long[] pos = t.getLongArray("pos").orElse(new long[0]); int[] a = t.getIntArray("from").orElse(new int[0]), b = t.getIntArray("to").orElse(new int[0]);
        if (pos.length != a.length || pos.length != b.length) return;
        List<BlockState> pal = new ArrayList<>(); for (Tag x : t.getListOrEmpty("palette")) pal.add(NbtUtils.readBlockState(BuiltInRegistries.BLOCK, (CompoundTag) x));
        List<BlockState> from = new ArrayList<>(), to = new ArrayList<>(); for (int k = 0; k < pos.length; k++) { from.add(pal.get(a[k])); to.add(pal.get(b[k])); }
        jobs.add(new Job(what, on, pos, from, to, new int[1]));
    }
    void tick() {
        rescue(); Job j = jobs.peek(); if (j == null) return; ServerLevel l = w.level();
        Protection.bypass(() -> { for (int n = 0; n < PER_TICK && j.i[0] < j.pos.length; n++, j.i[0]++) { int k = j.on ? j.i[0] : j.pos.length - 1 - j.i[0]; BlockPos p = BlockPos.of(j.pos[k]); BlockState s = (j.on ? j.to : j.from).get(k); if (l.getBlockState(p) != s) l.setBlock(p, s, FLAGS); } });
        if (j.i[0] < j.pos.length) return;
        jobs.poll(); if (j.on) free(l, j); if (!j.on) { saved().remove(j.what); SagaState.get(w.server).setDirty(); }
    }

    /** Whoever stood where something has grown comes out beside it. */
    private void free(ServerLevel l, Job j) {
        Set<BlockPos> full = new HashSet<>(); for (int k = 0; k < j.pos.length; k++) if (!j.to.get(k).isAir()) full.add(BlockPos.of(j.pos[k]));
        for (var p : l.players()) if (!p.isSpectator() && (full.contains(p.blockPosition()) || full.contains(p.blockPosition().above()))) { Vec3 v = w.ground(p.position()); if (!v.equals(p.position())) p.teleportTo(v.x, v.y, v.z); }
    }

    // ---- what each scene changes
    private Map<BlockPos, BlockState> plan(String what) {
        Map<BlockPos, BlockState> m = new LinkedHashMap<>(); ServerLevel l = w.level();
        switch (what) {
            case "brick_wall" -> box(w.path("story.brick_wall.opening"), p -> { if (!l.getBlockState(p).isAir()) m.put(p, air()); });
            case "pipe" -> { BlockPos c = foot("story.pipe_top").below(); for (int x = -2; x <= 2; x++) for (int z = -2; z <= 2; z++) { BlockPos p = c.offset(x, 0, z); int r = Math.max(Math.abs(x), Math.abs(z)); if (solid(l, p) && Math.abs(x) + Math.abs(z) < 4) m.put(p, block(r < 2 ? "black_concrete" : "oxidized_cut_copper")); } }
            case "street_all" -> lamps(m, 0, 99);
            case "street_1", "street_2", "street_3" -> { int n = what.charAt(7) - '1', all = w.path("story.street_lamps").size(); lamps(m, n * all / 3, (n + 1) * all / 3); }
            case "ball" -> ball(m, l);
            case "maze" -> maze(m, l);
            case "memorial" -> { BlockPos c = foot("story.memorial"); BlockPos s = null; for (int[] d : new int[][]{{0, -2}, {2, 0}, {-2, 0}, {0, 2}}) if (s == null && free(l, c.offset(d[0], 0, d[1]))) s = c.offset(d[0], 0, d[1]); if (s == null) return m;
                boolean ns = s.getX() == c.getX(); for (int i = -1; i <= 1; i++) { BlockPos p = ns ? s.offset(i, 0, 0) : s.offset(0, 0, i); if (!free(l, p)) continue; m.put(p, block(i == 0 ? "chiseled_deepslate" : "polished_deepslate")); m.put(p.above(), i == 0 ? block("polished_deepslate") : block("white_candle").setValue(BlockStateProperties.LIT, true).setValue(BlockStateProperties.CANDLES, 3)); } }
            case "memory_room" -> memory(m, l);
            case "pool_frozen" -> { BlockPos c = foot("story.still_pool"); for (int x = -9; x <= 9; x++) for (int z = -9; z <= 9; z++) if (x * x + z * z < 84) for (int y = 8; y >= -2; y--) { BlockPos p = c.offset(x, y, z); if (l.getBlockState(p).is(Blocks.WATER) && l.getBlockState(p.above()).isAir()) { m.put(p, Blocks.PACKED_ICE.defaultBlockState()); break; } } }
            case "room_door" -> { BlockPos c = foot("story.blank_wall"); int z = 0; while (z < 5 && !solid(l, c.offset(0, 1, -z))) z++; if (z == 5) return m; doorway(m, l, c, -z); }
            default -> Saga.LOG.error("No scene change is called {}", what);
        }
        return m;
    }
    /** A real doorway into the Room of Requirement, the same that castle's three walks open for a moment (MovingCastle.doorway): frame, pointed top, two leaves folded back. */
    private static void doorway(Map<BlockPos, BlockState> m, ServerLevel l, BlockPos c, int front) {
        var side = BlockStateProperties.HORIZONTAL_FACING;
        for (int z = front; z > front - 4; z--) for (int x = -2; x <= 2; x++) for (int y = 0; y < 5; y++) {
            BlockPos q = c.offset(x, y, z); if (l.getBlockState(q).isAir() || z != front && (Math.abs(x) == 2 || y == 4)) continue;
            m.put(q, Math.abs(x) == 2 || y == 4 ? block("polished_blackstone_bricks") : y == 3 && x != 0 ? block("polished_blackstone_brick_stairs").setValue(BlockStateProperties.HALF, net.minecraft.world.level.block.state.properties.Half.TOP).setValue(side, x < 0 ? net.minecraft.core.Direction.WEST : net.minecraft.core.Direction.EAST) : air());
        }
        for (int x = -1; x <= 1; x += 2) for (int y = 0; y < 2; y++) { BlockPos q = c.offset(x, y, front); if (m.containsKey(q)) m.put(q, block("dark_oak_door").setValue(side, net.minecraft.core.Direction.NORTH).setValue(BlockStateProperties.DOOR_HINGE, x < 0 ? net.minecraft.world.level.block.state.properties.DoorHingeSide.LEFT : net.minecraft.world.level.block.state.properties.DoorHingeSide.RIGHT).setValue(BlockStateProperties.OPEN, true).setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, y == 0 ? net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER : net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER)); }
    }
    /** Worlds of before 2 January have a door of solid planks there that nobody could open. It is taken back, and the next look builds the doorway. */
    boolean walled() { if (!on("room_door")) return false; for (Tag x : saved().getCompoundOrEmpty("room_door").getListOrEmpty("palette")) if (((CompoundTag) x).toString().contains("tripwire_hook")) return true; return false; }
    private static BlockState air() { return Blocks.AIR.defaultBlockState(); }
    private static BlockState block(String id) { return BuiltInRegistries.BLOCK.getValue(Identifier.withDefaultNamespace(id)).defaultBlockState(); }
    private BlockPos foot(String marker) { return BlockPos.containing(w.at0(marker)); }
    private static boolean solid(ServerLevel l, BlockPos p) { return l.getBlockState(p).isCollisionShapeFullBlock(l, p) && !l.getBlockState(p).hasBlockEntity(); }
    private static boolean free(ServerLevel l, BlockPos p) { return l.getBlockState(p).isAir() && l.getBlockState(p.above()).isAir() && solid(l, p.below()); }
    private static void box(List<Vec3> c, java.util.function.Consumer<BlockPos> each) { if (c.size() < 2) return; for (BlockPos p : BlockPos.betweenClosed(BlockPos.containing(c.get(0)), BlockPos.containing(c.get(1)))) each.accept(p.immutable()); }
    /** Everything that shines around the lamps goes out; what hangs or stands there stays as a dark shape. */
    private void lamps(Map<BlockPos, BlockState> m, int from, int to) {
        ServerLevel l = w.level(); List<Vec3> all = w.path("story.street_lamps");
        for (int i = from; i < Math.min(to, all.size()); i++) for (BlockPos q : BlockPos.betweenClosed(BlockPos.containing(all.get(i)).offset(-1, -2, -1), BlockPos.containing(all.get(i)).offset(1, 2, 1))) {
            BlockState s = l.getBlockState(q); if (s.getLightEmission() == 0) continue; BlockPos p = q.immutable();
            if (s.hasProperty(BlockStateProperties.LIT)) m.put(p, s.setValue(BlockStateProperties.LIT, false)); else m.put(p, s.isCollisionShapeFullBlock(l, p) ? block("black_stained_glass") : block("gray_candle"));
        }
    }
    private void ball(Map<BlockPos, BlockState> m, ServerLevel l) {
        BlockPos c = foot("story.ball_floor"); Random r = new Random(4);
        for (int x = -8; x <= 8; x++) for (int z = -8; z <= 8; z++) { double d = Math.sqrt(x * x + z * z); if (d > 8.2) continue; BlockPos p = c.offset(x, -1, z); if (solid(l, p) && !solid(l, p.above())) m.put(p, block(d > 7.2 ? "light_blue_concrete" : (x + z & 1) == 0 ? "snow_block" : "calcite")); }
        for (int[] q : new int[][]{{-9, -9}, {9, -9}, {-9, 9}, {9, 9}}) { BlockPos t = c.offset(q[0], 0, q[1]); if (!free(l, t)) continue; m.put(t, block("spruce_log")); for (int y = 1; y < 5; y++) { int k = y < 3 ? 1 : 0; for (int x = -k; x <= k; x++) for (int z = -k; z <= k; z++) { BlockPos p = t.offset(x, y, z); if (l.getBlockState(p).isAir()) m.put(p, block("spruce_leaves").setValue(BlockStateProperties.PERSISTENT, true)); } } if (l.getBlockState(t.above(5)).isAir()) m.put(t.above(5), block("lantern")); }
    }
    /** Hedges on the pitch: cells of three blocks, one way between any two, and the points of path.maze stand in the open. */
    private void maze(Map<BlockPos, BlockState> m, ServerLevel l) {
        List<Vec3> way = w.path("path.maze"); double x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (Vec3 v : way) { x0 = Math.min(x0, v.x); x1 = Math.max(x1, v.x); z0 = Math.min(z0, v.z); z1 = Math.max(z1, v.z); }
        int left = (int) Math.floor(x0) - 9, top = (int) Math.floor(z0) - 5, y = BlockPos.containing(way.getFirst()).getY(), nx = (int) Math.ceil((x1 - x0 + 18) / 4), nz = (int) Math.ceil((z1 - z0 + 10) / 4);
        boolean[][] open = Hedges.grow(nx, nz, 1994);
        for (int x = 0; x <= nx * 4; x++) for (int z = 0; z <= nz * 4; z++) {
            if (open[x][z]) continue; int gx = left + x, gz = top + z; boolean clear = false; for (Vec3 v : way) if (Math.abs(v.x - .5 - gx) <= 1.5 && Math.abs(v.z - .5 - gz) <= 1.5) clear = true; if (clear) continue;
            for (int h = 0; h < 5; h++) { BlockPos p = new BlockPos(gx, y + h, gz); if (l.getBlockState(p).isAir() || l.getBlockState(p).canBeReplaced()) m.put(p, block((gx * 31 + gz * 17 + h * 7) % 11 == 0 ? "flowering_azalea_leaves" : "dark_oak_leaves").setValue(BlockStateProperties.PERSISTENT, true)); }
        }
    }
    /** A bare dormitory: boards, a grey wall to window height, two beds and a trunk, inside the box the map keeps for memories. */
    private void memory(Map<BlockPos, BlockState> m, ServerLevel l) {
        BlockPos c = foot("story.memory");
        for (int x = -6; x <= 6; x++) for (int z = -7; z <= 4; z++) {
            BlockPos f = c.offset(x, -1, z); if (solid(l, f)) m.put(f, block((z & 1) == 0 ? "stripped_dark_oak_log" : "dark_oak_planks")); boolean wall = Math.abs(x) == 6 || z == -7; if (!wall) continue;
            for (int y = 0; y < 5; y++) { BlockPos p = c.offset(x, y, z); if (!l.getBlockState(p).isAir()) continue; boolean window = z == -7 && Math.abs(x) % 4 == 2 && y > 0 && y < 4; m.put(p, window ? block("light_gray_stained_glass") : block(y == 0 ? "dark_oak_planks" : "light_gray_concrete")); }
        }
        for (int x : new int[]{-4, 4}) for (int z = -5; z <= -3; z++) if (free(l, c.offset(x, 0, z))) m.put(c.offset(x, 0, z), z == -5 ? block("white_wool") : block("gray_wool"));
        if (free(l, c.offset(0, 0, -5))) m.put(c.offset(0, 0, -5), block("barrel"));
    }
}
