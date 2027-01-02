package dev.saga.creatures;

import com.google.gson.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.*;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.Vec3;

import java.nio.file.*;
import java.util.*;

/** Reads the map the other modules generate and looks where our residents would stand and whether students can walk their rounds. Argument: the folder of all modules. */
final class MapCheck {
    /** The generated templates laid over a plain of stone up to y 63. */
    static final class World implements BlockGetter {
        record Piece(String id, BlockPos at) {}
        final Path root; final Map<Long, List<Piece>> grid = new HashMap<>(); final Map<String, List<BlockPos>> markers = new TreeMap<>(); final Map<Piece, Map<BlockPos, BlockState>> read = new HashMap<>(); final Set<String> strange = new TreeSet<>();
        World(Path root) throws Exception {
            this.root = root;
            for (String m : List.of("core", "castle", "grounds", "forest")) {
                Path p = root.resolve(m + "/data/hogwarts_saga/saga_map/" + m + ".json"); if (!Files.exists(p)) continue; JsonObject o = CreatureCheck.json(p);
                if (o.has("templates")) for (var e : o.getAsJsonArray("templates")) { var t = e.getAsJsonObject(); Piece q = new Piece(t.get("template").getAsString(), new BlockPos(t.get("x").getAsInt(), t.get("y").getAsInt(), t.get("z").getAsInt())); for (int x = 0; x <= 3; x++) for (int z = 0; z <= 3; z++) grid.computeIfAbsent(key((q.at.getX() >> 4) + x, (q.at.getZ() >> 4) + z), k -> new ArrayList<>()).add(q); }
                if (o.has("markers")) for (var e : o.getAsJsonObject("markers").entrySet()) { var a = e.getValue().getAsJsonArray(); List<BlockPos> l = new ArrayList<>(); if (a.get(0).isJsonArray()) for (var x : a) l.add(pos(x.getAsJsonArray())); else l.add(pos(a)); markers.put(e.getKey(), l); }
            }
        }
        static BlockPos pos(JsonArray a) { return new BlockPos(a.get(0).getAsInt(), a.get(1).getAsInt(), a.get(2).getAsInt()); }
        static long key(int x, int z) { return ((long) x << 32) ^ (z & 0xffffffffL); }
        Map<BlockPos, BlockState> piece(Piece p) {
            return read.computeIfAbsent(p, q -> { try {
                Identifier id = Identifier.parse(q.id); String rest = "/data/hogwarts_saga/structure/" + id.getPath() + ".nbt"; Path f = null; for (String m : List.of("castle", "grounds", "forest", "core")) if (Files.exists(root.resolve(m + rest))) f = root.resolve(m + rest); if (f == null) { strange.add("no file " + q.id); return Map.of(); }
                CompoundTag t = NbtIo.readCompressed(f, NbtAccounter.unlimitedHeap()); List<BlockState> pal = new ArrayList<>(); for (Tag x : t.getListOrEmpty("palette")) pal.add(state((CompoundTag) x));
                Map<BlockPos, BlockState> out = new HashMap<>(); for (Tag x : t.getListOrEmpty("blocks")) { var c = (CompoundTag) x; var at = c.getListOrEmpty("pos"); out.put(q.at.offset(at.getIntOr(0, 0), at.getIntOr(1, 0), at.getIntOr(2, 0)), pal.get(c.getIntOr("state", 0))); } return out;
            } catch (Exception e) { throw new RuntimeException(q.id, e); } });
        }
        BlockState state(CompoundTag c) {
            String id = c.getStringOr("id", ""); Block b = BuiltInRegistries.BLOCK.getOptional(Identifier.parse(id)).orElse(null); if (b == null) { strange.add(id); return Blocks.STONE.defaultBlockState(); }
            BlockState s = b.defaultBlockState(); CompoundTag p = c.getCompoundOrEmpty("properties"); for (String k : p.keySet()) { var q = b.getStateDefinition().getProperty(k); if (q != null) s = with(s, q, p.getStringOr(k, "")); } return s;
        }
        private static <T extends Comparable<T>> BlockState with(BlockState s, net.minecraft.world.level.block.state.properties.Property<T> p, String v) { return p.getValue(v).map(x -> s.setValue(p, x)).orElse(s); }
        @Override public BlockState getBlockState(BlockPos p) { BlockState s = null; for (Piece q : grid.getOrDefault(key(p.getX() >> 4, p.getZ() >> 4), List.of())) if (p.getY() >= q.at.getY() && p.getY() < q.at.getY() + 48) { BlockState x = piece(q).get(p); if (x != null) s = x; } return s != null ? s : p.getY() < 64 ? Blocks.STONE.defaultBlockState() : Blocks.AIR.defaultBlockState(); }
        @Override public FluidState getFluidState(BlockPos p) { return getBlockState(p).getFluidState(); }
        @Override public BlockEntity getBlockEntity(BlockPos p) { return null; }
        @Override public int getHeight() { return 384; } @Override public int getMinY() { return -64; }
        boolean solid(BlockPos p) { BlockState s = getBlockState(p); return !(s.getBlock() instanceof DoorBlock) && !(s.getBlock() instanceof FenceGateBlock) && !s.getCollisionShape(this, p).isEmpty() && s.getCollisionShape(this, p).max(Direction.Axis.Y) > 0.5; }
        boolean stand(BlockPos p) { return !solid(p) && !solid(p.above()) && (solid(p.below()) || !getBlockState(p).getCollisionShape(this, p).isEmpty() || !getBlockState(p.below()).getCollisionShape(this, p.below()).isEmpty()); }
        /** Steps on foot: one up, three down, through doors. -1 if there is no way within reach. */
        int walk(BlockPos a, BlockPos b, int most) {
            Map<BlockPos, Integer> seen = new HashMap<>(); ArrayDeque<BlockPos> q = new ArrayDeque<>(); seen.put(a, 0); q.add(a);
            while (!q.isEmpty() && seen.size() < 60000) { BlockPos p = q.poll(); int n = seen.get(p); if (p.distSqr(b) < 5) return n; if (n >= most) continue; for (Direction d : Direction.Plane.HORIZONTAL) for (int y = 1; y >= -3; y--) { BlockPos t = p.relative(d).above(y); if (seen.containsKey(t) || !stand(t) || y == 1 && solid(p.above(2)) || y < 0 && solid(p.relative(d).above())) continue; seen.put(t, n + 1); q.add(t); break; } }
            return -1;
        }
    }

    static void run(Path modules) throws Exception {
        World w = new World(modules); if (w.markers.isEmpty()) { System.out.println("no map to look at"); return; }
        Markers.provide(new Markers.Provider() { @Override public List<BlockPos> path(String n) { return w.markers.getOrDefault(n, List.of()); } @Override public Set<String> names() { return w.markers.keySet(); } });
        int moved = 0; for (var p : Residents.PLACES) {
            BlockPos at = p.at();
            if (p.wet) { int wet = 0; for (BlockPos b : BlockPos.betweenClosed(at.offset(-4, -1, -4), at.offset(4, 4, 4))) if (w.getFluidState(b).isSource() && w.getFluidState(b.above()).isSource()) wet++; CreatureCheck.ok(wet > 50, p.key + ": only " + wet + " wet blocks round " + at.toShortString()); continue; }
            boolean fits = Spot.fits(w, p.type.getDimensions().makeBoundingBox(Vec3.atBottomCenterOf(at))); Vec3 v = Spot.near(w, p.type.getDimensions(), at, p.wants()); CreatureCheck.ok(v != null, p.key + ": no room near " + at.toShortString()); if (v == null) continue;
            BlockPos b = BlockPos.containing(v); CreatureCheck.ok(Spot.fits(w, p.type.getDimensions().makeBoundingBox(v)), p.key + " inside something");
            if (!v.equals(Vec3.atBottomCenterOf(at)) || p.wants() == Spot.Wants.PERCH) { moved++; System.out.println("  " + p.key + (fits ? "" : " (blocked)") + ": " + at.toShortString() + " -> " + v + " on " + BuiltInRegistries.BLOCK.getKey(w.getBlockState(b.below()).getBlock()).getPath()); }
        }
        System.out.println(moved + " of " + Residents.PLACES.size() + " places moved to a better spot");
        int legs = 0, far = 0; for (String s : new String[]{"morning", "noon", "evening", "gallery"}) { List<BlockPos> l = w.markers.getOrDefault("npc.student." + s, List.of()); CreatureCheck.ok(l.size() > 1, "no round " + s);
            for (int i = 0; i < l.size(); i++) { CreatureCheck.ok(w.stand(l.get(i)), "student cannot stand at " + s + " " + i + " " + l.get(i).toShortString()); if (i == 0) continue; int n = w.walk(l.get(i - 1), l.get(i), 200); legs++; far = Math.max(far, n); if (n < 0 || n > 40) System.out.println("  round " + s + ", leg " + i + ": " + l.get(i - 1).toShortString() + " to " + l.get(i).toShortString() + (n < 0 ? " no way on foot" : " takes " + n + " steps")); } }
        System.out.println(legs + " legs of student rounds, longest " + far + " steps; blocks not known here: " + w.strange);
    }
}
