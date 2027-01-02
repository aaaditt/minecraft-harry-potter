package dev.saga.castle;

import com.mojang.math.Transformation;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Quaternionf;
import org.joml.Vector3f;

import java.util.*;

/**
 * Things that move in one piece: the orrery, the silver instruments, cushions in the air, the shaking wardrobe, the lion's head, a swinging flight of stairs, the gargoyle and the house doors.
 * They are block displays at the map's castle.mover.* markers. They exist only while a player is near and are never saved.
 */
final class Movers {
    private Movers() {}
    private static final int STEP = 10, MOST = 90;
    /** Never written to disk, so a stopped server leaves nothing behind. */
    private static final class Part extends Display.BlockDisplay {
        Part(Level l) { super(EntityTypes.BLOCK_DISPLAY, l); }
        @Override public boolean shouldBeSaved() { return false; }
    }
    static final class Piece {
        final Display.BlockDisplay d; final float scale; final Vector3f pivot;
        Piece(ServerLevel l, Vec3 at, BlockState s, float scale, Vector3f pivot) {
            this.scale = scale; this.pivot = pivot; d = new Part(l); d.setBlockState(s); d.snapTo(at); d.setViewRange(0.7f); move(new Vector3f(), new Quaternionf(), 0); l.addFreshEntity(d);
        }
        /** Turns about the pivot (in block units of the model) and shifts, gliding there over `ticks`. */
        void move(Vector3f shift, Quaternionf turn, int ticks) {
            Vector3f p = turn.transform(new Vector3f(pivot).mul(scale)).negate().add(new Vector3f(pivot).mul(scale)).add(shift);
            d.setTransformationInterpolationDuration(ticks); d.setTransformation(new Transformation(p, new Quaternionf(turn), new Vector3f(scale), new Quaternionf())); d.setTransformationInterpolationDelay(0);
        }
    }
    private static final Map<BlockPos, List<Piece>> LIVE = new HashMap<>();
    private static BlockState prop(String id, int look, Direction f) { return ((PropBlock) SagaCastle.PROPS.get(id)).look(look).setValue(FacingBlock.FACING, f); }
    private static Quaternionf y(double deg) { return new Quaternionf().rotateY((float) Math.toRadians(deg % 360)); }
    private static final Vector3f MID = new Vector3f(0.5f, 0.5f, 0.5f), NO = new Vector3f();

    private static List<Piece> make(ServerLevel l, String kind, BlockPos p, int n) {
        Vec3 v = Vec3.atLowerCornerOf(p); List<Piece> r = new ArrayList<>(); Direction N = Direction.NORTH;
        switch (kind) {
            case "orrery" -> { for (int i = 0; i < 4; i++) r.add(new Piece(l, v.add(0.5 - 1.25, 0.5 - 1.25, 0.5 - 1.25), prop("orrery", i, N), 2.5f, MID)); }
            case "small_orrery" -> { for (int i = 0; i < 4; i++) r.add(new Piece(l, v, prop("orrery", i, N), 1, MID)); }
            case "instrument" -> r.add(new Piece(l, v, prop("silver_instrument", n % 3, N), 1, MID));
            case "cushion" -> r.add(new Piece(l, v, prop("cushion", n % 8, N), 1, MID));
            case "book" -> r.add(new Piece(l, v, prop(n % 3 == 2 ? "book_pile" : "open_book", n % 3, N), 1, MID));
            case "great_orrery" -> { for (int i = 0; i < 4; i++) r.add(new Piece(l, v.add(0.5 - 1.8, 0.5 - 1.8, 0.5 - 1.8), prop("orrery", i, N), 3.6f, MID)); }
            case "wardrobe" -> r.add(new Piece(l, v, prop("wardrobe", 1, face(p)), 1, new Vector3f(0.5f, 0, 0.5f)));
            case "lion" -> r.add(new Piece(l, v, prop("lion_rug", 1, Direction.SOUTH), 1, new Vector3f(0.5f, 0.2f, 0.4f)));
            case "gargoyle" -> r.add(new Piece(l, v, prop("stone_gargoyle", 0, Direction.SOUTH), 1.2f, new Vector3f(0.5f, 0, 0.5f)));
            case "flight" -> { for (int i = 0; i < 7; i++) { r.add(new Piece(l, v, Blocks.POLISHED_TUFF_STAIRS.defaultBlockState().setValue(net.minecraft.world.level.block.StairBlock.FACING, Direction.EAST), 1, new Vector3f(0.5f, 0, 0.5f))); r.add(new Piece(l, v, prop("balustrade", 0, N), 1, new Vector3f(0.5f, 0, 0.5f))); } }
            default -> {}
        }
        return r;
    }
    /** The side of the room a thing at p faces: away from the wall behind it. Only the wardrobe asks. */
    private static Direction face(BlockPos p) { return p.getZ() < 14 ? Direction.SOUTH : p.getX() < -45 ? Direction.EAST : Direction.WEST; }
    private static final Map<String, Integer> SIGHT = Map.ofEntries(Map.entry("great_orrery", 40), Map.entry("book", 24), Map.entry("orrery", 30), Map.entry("small_orrery", 20), Map.entry("instrument", 16), Map.entry("cushion", 24), Map.entry("wardrobe", 16), Map.entry("lion", 14), Map.entry("gargoyle", 26), Map.entry("flight", 26));
    private static final List<String> KINDS = List.of("gargoyle", "great_orrery", "orrery", "wardrobe", "lion", "flight", "instrument", "cushion", "book");

    private static ServerPlayer nearest(ServerLevel l, BlockPos p, double r) {
        ServerPlayer best = null; double d = r * r; for (ServerPlayer q : l.players()) { double e = q.position().distanceToSqr(Vec3.atCenterOf(p)); if (!q.isSpectator() && e < d) { d = e; best = q; } } return best;
    }
    /** Twice a second. */
    static void tick(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); if (l == null) return; long now = l.getGameTime();
        if (l.players().isEmpty()) { clear(); return; }
        int left = MOST;
        for (String kind : KINDS) {
            List<BlockPos> at = Markers.path("castle.mover." + kind);
            for (int n = 0; n < at.size(); n++) {
                BlockPos p = at.get(n); ServerPlayer q = nearest(l, p, SIGHT.get(kind)); List<Piece> parts = LIVE.get(p);
                if (q == null || left <= 0 || !l.isLoaded(p)) { if (parts != null) { parts.forEach(x -> x.d.discard()); LIVE.remove(p); if (kind.equals("gargoyle")) block(l, p, true); } continue; }
                if (parts == null || parts.stream().anyMatch(x -> x.d.isRemoved())) { if (parts != null) parts.forEach(x -> x.d.discard()); parts = make(l, kind, p, n); LIVE.put(p, parts); }
                left -= parts.size(); double t = now + n * 37;
                switch (kind) {
                    case "orrery", "great_orrery", "small_orrery" -> { double[] w = {0.6, 3.1, 1.9, 1.1}; for (int i = 0; i < 4; i++) parts.get(i).move(NO, y(-t * w[i]), STEP); }
                    case "instrument" -> parts.get(0).move(new Vector3f(0, (float) (0.02 * Math.sin(t / 9)), 0), y(t * (n % 2 == 0 ? 4.5 : -3.2)), STEP);
                    case "cushion", "book" -> parts.get(0).move(new Vector3f(0, (float) (0.35 * Math.sin(t / 26)), 0), y(t * 0.9), STEP);
                    case "wardrobe" -> { boolean shake = (now / 10 + n) % 16 < 5; parts.get(0).move(NO, shake ? new Quaternionf().rotateZ((now / 10 % 2 == 0 ? 0.045f : -0.045f)).rotateX(0.02f) : new Quaternionf(), shake ? 4 : 6); if (shake && now / 10 % 2 == 0) l.playSound(null, p, SoundEvents.CHEST_LOCKED, SoundSource.BLOCKS, 0.4f, 0.6f); }
                    case "lion" -> { double a = Math.toDegrees(Math.atan2(q.getX() - p.getX() - 0.5, q.getZ() - p.getZ() - 0.5)); parts.get(0).move(NO, y(Math.clamp(a, -55, 55)), STEP); }
                    case "flight" -> { double a = 90 * Math.clamp(1.6 * Math.sin(now / 140.0), -1, 1); for (int i = 0; i < 7; i++) { Vector3f o = y(a).transform(new Vector3f(1.0f + i, 0, 0)).add(0, i, 0); parts.get(2 * i).move(o, y(a), STEP); parts.get(2 * i + 1).move(new Vector3f(o).add(y(a).transform(new Vector3f(0, 1, -0.4f))), y(a), STEP); } }
                    case "gargoyle" -> gargoyle(l, p, parts.get(0), now);
                    default -> {}
                }
            }
        }
    }
    // ---- the gargoyle: barrier blocks stop people while it stands in the way; it steps aside for anybody who comes close
    private static long aside; private static boolean open;
    private static final Set<UUID> TOLD = new HashSet<>();
    private static void block(ServerLevel l, BlockPos p, boolean shut) {
        Block b = shut ? Blocks.BARRIER : Blocks.AIR; Protection.bypass(() -> { for (int x = -1; x <= 1; x++) for (int y = -1; y <= 2; y++) { BlockPos q = p.offset(x, y, 0); BlockState s = l.getBlockState(q); if (s.isAir() || s.is(Blocks.BARRIER)) if (!s.is(b)) l.setBlock(q, b.defaultBlockState(), 2 | 16); } }); open = !shut;
    }
    private static void gargoyle(ServerLevel l, BlockPos p, Piece g, long now) {
        ServerPlayer q = nearest(l, p, 5.5);
        if (q != null) {
            if (now > aside) { l.playSound(null, p, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.gargoyle")), SoundSource.BLOCKS, 0.9f, 1); if (TOLD.add(q.getUUID())) Dialogue.subtitle(List.of(q), new Dialogue.Line(Component.translatable("castle.hogwarts_saga.gargoyle"), Component.translatable("castle.hogwarts_saga.gargoyle." + q.getRandom().nextInt(3)), "neutral"), 60); }
            aside = now + 60;
        }
        boolean want = now <= aside || !l.getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class, new AABB(p).inflate(1.6, 2, 1.2)).isEmpty();
        g.move(want ? new Vector3f(-2.6f, 0, 0.5f) : NO, y(want ? 38 : 0), 16); if (want != open) block(l, p, !want);
    }
    static void left(UUID p) { TOLD.remove(p); }
    static void clear() { LIVE.values().forEach(v -> v.forEach(x -> x.d.discard())); LIVE.clear(); DOORS.values().forEach(v -> v.forEach(x -> x.d.discard())); DOORS.clear(); }

    // ---- house doors: twelve pieces that swing on one hinge, or stones that sink into the wall
    private static final Map<BlockPos, List<Piece>> DOORS = new HashMap<>();
    /** Called with the closed pieces' states, just before their blocks are emptied. */
    static void openDoor(ServerLevel l, BlockPos corner, Direction facing, BlockState closed) {
        gone(corner); Direction right = facing.getCounterClockWise(); List<Piece> r = new ArrayList<>(); boolean stone = HouseDoorBlock.house(closed) == SagaState.House.SLYTHERIN;
        Vec3 hinge = Vec3.atCenterOf(corner).subtract(right.getStepX() * 0.5, 0.5, right.getStepZ() * 0.5).add(facing.getStepX() * 0.3, 0, facing.getStepZ() * 0.3);
        for (int i = 0; i < 12; i++) { BlockPos q = corner.relative(right, i % 3).above(i / 3); Vec3 v = Vec3.atLowerCornerOf(q), h = hinge.subtract(v); r.add(new Piece(l, v, closed.setValue(HouseDoorBlock.PART, i), 1, new Vector3f((float) h.x, 0, (float) h.z))); }
        if (stone) { r.add(new Piece(l, Vec3.atLowerCornerOf(corner.relative(right, 1).above(1)), prop("serpent_sign", 0, facing), 1, MID)); }
        DOORS.put(corner.immutable(), r); PENDING.add(new Swing(corner.immutable(), facing, stone, l.getGameTime() + (stone ? 14 : 2), true));
    }
    /** Swings it back; the blocks return when it arrives. */
    static void closeDoor(ServerLevel l, BlockPos corner, Direction facing, boolean stone) { if (DOORS.containsKey(corner)) { PENDING.add(new Swing(corner.immutable(), facing, stone, l.getGameTime(), false)); } }
    static void gone(BlockPos corner) { List<Piece> r = DOORS.remove(corner); if (r != null) r.forEach(x -> x.d.discard()); PENDING.removeIf(s -> s.at.equals(corner)); }
    private record Swing(BlockPos at, Direction facing, boolean stone, long when, boolean open) {}
    private static final List<Swing> PENDING = new ArrayList<>();
    static void doors(MinecraftServer server) {
        if (PENDING.isEmpty()) return; ServerLevel l = Saga.hogwarts(server); if (l == null) { PENDING.clear(); return; }
        for (Iterator<Swing> it = PENDING.iterator(); it.hasNext(); ) {
            Swing s = it.next(); if (l.getGameTime() < s.when) continue; it.remove(); List<Piece> r = DOORS.get(s.at); if (r == null) continue; Direction right = s.facing.getCounterClockWise();
            for (int i = 0; i < r.size(); i++) {
                if (!s.stone) r.get(i).move(NO, y(s.open ? 100 : 0), 16);                                                  // the hinge is on the viewer's left and the door comes towards him
                else { int col = i % 3; float d = i == 12 ? 0 : col == 0 ? -1.02f : 1.02f * (3 - col); Vector3f in = new Vector3f(right.getStepX() * d - s.facing.getStepX() * 0.35f, 0, right.getStepZ() * d - s.facing.getStepZ() * 0.35f); r.get(i).move(!s.open ? NO : i == 12 ? new Vector3f(-s.facing.getStepX() * 1.4f, 0, -s.facing.getStepZ() * 1.4f) : in, new Quaternionf(), 14 + (i / 3) * 3); }
            }
        }
    }
}
