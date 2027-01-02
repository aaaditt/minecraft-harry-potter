package dev.saga.castle;

import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.*;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** The parts of the building that do not stay put: the Odd Stair, the wall of the Room of Requirement and the house hourglasses. Each looks only when a player is near. */
final class MovingCastle {
    private MovingCastle() {}
    private static Component t(String k) { return Component.translatable("castle.hogwarts_saga." + k); }
    private static boolean near(ServerLevel l, BlockPos c, double r) { for (ServerPlayer p : l.players()) if (!p.isSpectator() && p.position().distanceToSqr(Vec3.atCenterOf(c)) < r * r) return true; return false; }
    private static void put(ServerLevel l, BlockPos p, BlockState s) { if (l.getBlockState(p) != s) l.setBlock(p, s, 2 | 16); }

    // ---- the Odd Stair: four rooms on one stair, and only one doorway open at a time
    private static final int STAY = 12;                                    // seconds at each landing
    private static int landing, clock;
    /** Once a second. A doorway never shuts on somebody and never while somebody is in its room, so the stair cannot lock anyone in. */
    static void oddStair(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); List<BlockPos> at = Markers.path("path.odd_stair");
        if (l == null || at.size() < 4 || !near(l, at.get(1), 34)) return;
        boolean turn = ++clock >= STAY; if (turn) { clock = 0; landing = (landing + 1) % at.size(); }
        for (int i = 0; i < at.size(); i++) {
            BlockPos c = at.get(i); AABB room = new AABB(c.getX() - 13, c.getY() - 3.5, c.getZ() - 5, c.getX() - 0.5, c.getY() + 6, c.getZ() + 6);
            boolean busy = false; for (ServerPlayer p : l.players()) busy |= room.contains(p.position());
            boolean open = i == landing || busy, was = l.getBlockState(c.offset(-2, 0, 0)).getCollisionShape(l, c.offset(-2, 0, 0)).isEmpty();
            if (open == was) continue;
            Protection.bypass(() -> { for (int y = 0; y < 3; y++) for (int z = -1; z <= 1; z++) put(l, c.offset(-2, y, z), open ? Blocks.AIR.defaultBlockState() : (y + z & 1) == 0 ? Blocks.STONE_BRICKS.defaultBlockState() : Blocks.CRACKED_STONE_BRICKS.defaultBlockState()); });
            l.playSound(null, c, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.stair_moves")), SoundSource.BLOCKS, 0.8f, open ? 1.04f : 0.94f);
            if (open) for (ServerPlayer p : l.players()) if (p.position().distanceToSqr(Vec3.atCenterOf(c)) < 144) Dialogue.subtitle(List.of(p), new Dialogue.Line(t("odd_stair"), t("odd_stair." + i), "neutral"), 50);
        }
    }

    // ---- three walks past a bare wall
    private static final class Walk { int side, passes; long since; }
    /** When each player was last told that there is something about this wall. */
    private static final Map<UUID, Long> HINTED = new HashMap<>();
    private static final Map<UUID, Walk> WALKS = new HashMap<>();
    private static final Map<BlockPos, BlockState> WALL = new LinkedHashMap<>();
    private static long wallUntil;
    /** Four times a second. Whoever finds the trick may use it at any time; only while the story plays its own scene at the door the wall keeps still. */
    static void blankWall(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); List<BlockPos> m = Markers.path("story.blank_wall"); if (l == null || m.size() < 3) return;
        long now = l.getGameTime(); BlockPos c = m.get(1);
        if (!looked) { looked = true; recall(server); }
        if (!WALL.isEmpty()) { if (now > wallUntil && !near(l, c.offset(0, 1, -3), 5)) { closeWall(server); Fx.sound(l, "score.castle.wall_shuts", Vec3.atCenterOf(c).add(0, 1, -2), 0.9f, 1); } return; }
        if (StoryMode.playing(server, Stage.C5_ROOM, Stage.C5_ROOM.next()) && StoryMode.sceneAt(server, c, 24)) return;
        if (l.isLoaded(c) && l.getBlockState(c.offset(0, 0, -2)).getCollisionShape(l, c.offset(0, 0, -2)).isEmpty()) return;                // the story has left its door here: one just walks in
        for (ServerPlayer p : l.players()) {
            double dx = p.getX() - c.getX() - 0.5, dz = p.getZ() - c.getZ();
            if (p.isSpectator() || Math.abs(p.getY() - c.getY()) > 2 || Math.abs(dz - 2) > 5 || Math.abs(dx) > 14) { WALKS.remove(p.getUUID()); continue; }
            int side = dx > 4 ? 1 : dx < -4 ? -1 : 0;
            if (Math.abs(dx) < 3 && now - HINTED.getOrDefault(p.getUUID(), -12000L) >= 12000 && (!WALKS.containsKey(p.getUUID()) || WALKS.get(p.getUUID()).passes == 0)) { HINTED.put(p.getUUID(), now); Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.empty(), t("wall.hint"), "neutral"), 90); }
            if (side == 0) continue;
            Walk w = WALKS.computeIfAbsent(p.getUUID(), u -> new Walk());
            if (w.side == 0 || now - w.since > 600) { w.side = side; w.passes = 0; w.since = now; continue; }
            if (w.side == side) continue;
            w.side = side; w.since = now; w.passes++;
            if (w.passes < 3) { Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.empty(), t("wall." + w.passes), "neutral"), 40); l.playSound(null, c.above(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.wall_wakes")), SoundSource.BLOCKS, 0.9f, 0.9f + 0.1f * w.passes); }
            else { WALKS.remove(p.getUUID()); openWall(l, c, p); return; }
        }
    }
    /** What the open wall was before, kept in the saved game: after a crash it is put back as well. */
    private static boolean looked;
    private static void keep(MinecraftServer server) {
        CompoundTag d = SagaState.get(server).data("castle_wall"); for (String k : List.copyOf(d.keySet())) d.remove(k);
        WALL.forEach((q, s) -> d.put(Long.toString(q.asLong()), NbtUtils.writeBlockState(s))); SagaState.get(server).setDirty();
    }
    private static void recall(MinecraftServer server) { CompoundTag d = SagaState.get(server).data("castle_wall"); for (String k : d.keySet()) WALL.put(BlockPos.of(Long.parseLong(k)), NbtUtils.readBlockState(BuiltInRegistries.BLOCK, d.getCompoundOrEmpty(k))); wallUntil = 0; }
    private static void openWall(ServerLevel l, BlockPos c, ServerPlayer p) {
        Map<BlockPos, BlockState> to = doorway(l, c); to.keySet().forEach(q -> WALL.put(q, l.getBlockState(q))); keep(l.getServer()); Protection.bypass(() -> to.forEach((q, s) -> l.setBlock(q, s, 2 | 16)));
        wallUntil = l.getGameTime() + 400;
        Vec3 v = Vec3.atCenterOf(c).add(0, 1, -2); Fx.burst(l, "runes", v, 0xFFFFD98A, 3); Fx.sound(l, "score.castle.wall_opens", v, 1, 1);
        Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.empty(), t("wall.3"), "neutral"), 60);
    }
    /** A pointed doorway with its two leaves folded back: a frame of dark stone five wide and five high, three wide to walk through, as deep as the wall. The story builds the same one (Changes, room_door). */
    private static Map<BlockPos, BlockState> doorway(ServerLevel l, BlockPos c) {
        Map<BlockPos, BlockState> m = new LinkedHashMap<>(); BlockState frame = Blocks.POLISHED_BLACKSTONE_BRICKS.defaultBlockState(), air = Blocks.AIR.defaultBlockState(), stair = Blocks.POLISHED_BLACKSTONE_BRICK_STAIRS.defaultBlockState().setValue(BlockStateProperties.HALF, Half.TOP);
        int front = -1; while (front > -5 && l.getBlockState(c.offset(0, 1, front)).getCollisionShape(l, c.offset(0, 1, front)).isEmpty()) front--;
        for (int z = front; z > front - 4; z--) for (int x = -2; x <= 2; x++) for (int y = 0; y < 5; y++) {
            BlockPos q = c.offset(x, y, z); BlockState s = l.getBlockState(q); boolean first = z == front; if (s.isAir() || !first && (Math.abs(x) == 2 || y == 4)) continue;
            m.put(q, Math.abs(x) == 2 || y == 4 ? frame : y == 3 && x != 0 ? stair.setValue(BlockStateProperties.HORIZONTAL_FACING, x < 0 ? Direction.WEST : Direction.EAST) : air);
        }
        for (int x = -1; x <= 1; x += 2) for (int y = 0; y < 2; y++) { BlockPos q = c.offset(x, y, front); if (m.containsKey(q)) m.put(q, Blocks.DARK_OAK_DOOR.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, Direction.NORTH).setValue(BlockStateProperties.DOOR_HINGE, x < 0 ? DoorHingeSide.LEFT : DoorHingeSide.RIGHT).setValue(BlockStateProperties.OPEN, true).setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, y == 0 ? DoubleBlockHalf.LOWER : DoubleBlockHalf.UPPER)); }
        return m;
    }
    /** Also called when the server stops, so the wall is never saved with a hole in it. */
    static void closeWall(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); if (l != null && !WALL.isEmpty()) Protection.bypass(() -> WALL.forEach((q, s) -> l.setBlock(q, s, 2 | 16)));
        if (!WALL.isEmpty()) { WALL.clear(); keep(server); }
    }
    static void left(UUID p) { WALKS.remove(p); HINTED.remove(p); }
    static void reset() { WALL.clear(); WALKS.clear(); HINTED.clear(); looked = false; landing = clock = 0; }

    // ---- hourglasses in the entrance hall
    private static final int HIGH = 6;
    private static final List<SagaState.House> LOOK = List.of(SagaState.House.GRYFFINDOR, SagaState.House.HUFFLEPUFF, SagaState.House.RAVENCLAW, SagaState.House.SLYTHERIN);
    /** Every other second near the hall: rubies, yellow diamonds, sapphires and emeralds stand as high as the houses' points. */
    static void hourglasses(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); if (l == null) return;
        int top = 300; SagaState st = SagaState.get(server); for (SagaState.House h : SagaState.House.values()) top = Math.max(top, st.points(h));
        for (SagaState.House h : SagaState.House.values()) {
            List<BlockPos> m = Markers.path("castle.hourglass." + h.id()); if (m.isEmpty() || !near(l, m.get(0), 40)) return;
            int n = st.points(h) <= 0 ? 0 : Math.clamp((long) Math.ceil(HIGH * (double) st.points(h) / top), 1, HIGH);
            int look = LOOK.indexOf(h) * 7 + n;                             // four stones, seven heights
            Protection.bypass(() -> { for (int part = 0; part < 2; part++) { BlockPos q = m.get(0).above(part * 3); BlockState s = l.getBlockState(q); if (s.getBlock() instanceof PropBlock b && s.is(SagaCastle.PROPS.get(part == 0 ? "house_hourglass" : "house_hourglass_top"))) put(l, q, b.look(s, look)); } });
        }
    }
}
