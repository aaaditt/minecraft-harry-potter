package dev.saga.core.world;

import dev.saga.core.api.Protection;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaTick;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.DoubleTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.ThreadedLevelLightEngine;
import net.minecraft.server.level.TicketType;
import net.minecraft.util.ProblemReporter;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityProcessor;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.storage.TagValueInput;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Builds Hogwarts once, chunk column by chunk column, in small slices of each server tick. The position is saved, so it goes on after a restart.
 * If a later version changed something in a column, the whole column is built again: what the new version no longer has goes away, chests with something in them
 * and the free plot stay.
 */
public final class MapPlacer {
    private MapPlacer() {}
    private static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SKIP_BLOCK_ENTITY_SIDEEFFECTS | Block.UPDATE_SKIP_ON_PLACE | Block.UPDATE_SUPPRESS_DROPS;
    private static final TicketType TICKET = Registry.register(BuiltInRegistries.TICKET_TYPE, Saga.id("map"), new TicketType(0, TicketType.FLAG_LOADING | TicketType.FLAG_KEEP_DIMENSION_ACTIVE));
    private static final long SLICE = Long.getLong("saga.map.millis", 25) * 1_000_000;
    private static final int AHEAD = Integer.getInteger("saga.map.ahead", 3);
    /** Entities placed by the map carry this tag, and TAG + "." + a number for their piece. */
    public static final String TAG = "saga_map";
    /** Built first, in this order: the first scenes, then the way into the castle. */
    private static final int[][] FIRST = {{0, 220, 40}, {80, 208, 40}, {90, 330, 40}, {60, 130, 48}, {170, 140, 40}, {0, 110, 40}, {0, 60, 48}, {40, -10, 40}};

    private static ExecutorService worker;
    private static boolean scanned, ready;
    private static Map<String, Long> sums = Map.of();
    private static List<MapIndex.Column> todo = List.of();
    private static int total;
    private static final Map<Long, CompletableFuture<List<Piece>>> reading = new HashMap<>();
    private static final Set<Long> held = new HashSet<>();
    private static MapIndex.Column now;
    private static int at;                               // piece of the current column
    private static boolean redo;                         // it was built before
    private static ServerBossEvent bar;
    private static final Map<UUID, BlockPos> wanted = new HashMap<>();
    private static long spentTicks, spentNanos, blocks;

    public static void init() { SagaTick.every("map", "building", 1, MapPlacer::tick); }

    /** Reads the checksums of all pieces on a worker; then the list of work is known. Also after /reload. */
    public static void scan(MinecraftServer s) {
        stop(s);
        worker = Executors.newSingleThreadExecutor(r -> { Thread t = new Thread(r, "Hogwarts map reader"); t.setDaemon(true); t.setPriority(Thread.MIN_PRIORITY + 1); return t; });
        List<MapIndex.Column> all = List.copyOf(MapIndex.columns().values()); var files = s.getResourceManager();
        CompletableFuture.supplyAsync(() -> {
            Map<String, Long> m = new HashMap<>(); Map<Identifier, Long> seen = new HashMap<>();
            for (var c : all) for (var p : c.pieces()) {
                Long sum = seen.computeIfAbsent(p.template(), id -> { try { return checksum(bytes(files, id)); } catch (java.io.IOException e) { Saga.LOG.error("Map piece {} is missing: {}", id, e.toString()); return null; } });
                if (sum != null) m.put(p.key(), sum);
            }
            return m;
        }, worker).whenCompleteAsync((m, e) -> {
            if (e != null) { Saga.LOG.error("The map cannot be read", e); return; }
            sums = m; plan(s); scanned = true;
        }, s);
    }
    private static byte[] bytes(net.minecraft.server.packs.resources.ResourceManager files, Identifier id) throws java.io.IOException {
        try (var in = files.open(id.withPath(p -> "saga_map/" + p + ".nbt"))) { return in.readAllBytes(); }
    }
    /** The one gzip keeps at its end: it depends on the contents only, not on who compressed them. */
    private static long checksum(byte[] gz) { long v = 0; for (int i = 5; i <= 8; i++) v = v << 8 | gz[gz.length - i] & 0xFF; return v; }
    private static void plan(MinecraftServer s) {
        MapData d = MapData.of(s); List<MapIndex.Column> l = new ArrayList<>();
        Map<Long, List<String>> gone = new HashMap<>(); Set<String> keys = new HashSet<>();
        for (var c : MapIndex.columns().values()) for (var p : c.pieces()) keys.add(p.key());
        if (MapIndex.whole) for (String k : d.placed.keySet()) if (!keys.contains(k)) gone.computeIfAbsent(column(k).pack(), x -> new ArrayList<>()).add(k);
        for (var c : MapIndex.columns().values()) {
            long at = c.pos().pack(); boolean changed = gone.containsKey(at), missing = false;
            // the first time, pieces are placed in order; one that is there although an earlier one is not, or an old version of one, means a later version
            for (var p : c.pieces()) { if (!sums.containsKey(p.key())) continue; Long old = d.placed.get(p.key()); if (old == null) missing = true; else if (missing || !old.equals(sums.get(p.key()))) changed = true; }
            if (changed && d.redo.add(at)) { for (var p : c.pieces()) d.placed.computeIfPresent(p.key(), (k, v) -> -1L); if (column(d.piece) != null && column(d.piece).equals(c.pos())) { d.piece = ""; d.block = 0; } d.setDirty(); }
            if (open(d, c) || d.redo.contains(at)) l.add(c);
        }
        for (long at : gone.keySet()) if (!MapIndex.columns().containsKey(at)) { d.redo.add(at); d.setDirty(); l.add(new MapIndex.Column(ChunkPos.unpack(at), List.of())); }
        l.sort(java.util.Comparator.comparingInt(MapPlacer::rank));
        todo = l; total = Math.max(1, Math.max(l.size(), MapIndex.columns().size()));
    }
    /** The place in a piece's key, or null. */
    private static ChunkPos column(String key) {
        int i = key.lastIndexOf('@'); if (i < 0) return null;
        String[] n = key.substring(i + 1).split(","); return new ChunkPos(Integer.parseInt(n[0]) >> 4, Integer.parseInt(n[2]) >> 4);
    }
    private static boolean open(MapData d, MapIndex.Column c) { for (var p : c.pieces()) if (open(d, p)) return true; return false; }
    private static boolean open(MapData d, MapIndex.Piece p) { Long sum = sums.get(p.key()); return sum != null && !sum.equals(d.placed.get(p.key())); }
    private static int rank(MapIndex.Column c) {
        int x = c.pos().getMiddleBlockX(), z = c.pos().getMiddleBlockZ();
        for (int i = 0; i < FIRST.length; i++) { int far = Math.max(Math.abs(x - FIRST[i][0]), Math.abs(z - FIRST[i][1])); if (far <= FIRST[i][2]) return i * 1000 + far; }
        return 100_000 + (int) Math.hypot(x, z);
    }

    /** Starts building, once. Harmless if it runs already or is finished. */
    public static void start(MinecraftServer s) {
        MapData d = MapData.of(s);
        if (d.started) return;
        d.started = true; d.setDirty(); Saga.LOG.info("Building Hogwarts: {} columns", todo.size());
    }
    public static boolean complete() { return scanned && todo.isEmpty() && now == null; }
    /** 0 to 1. */
    public static float progress() { return !scanned ? 0 : 1 - (todo.size() + (now == null ? 0 : 1)) / (float) total; }
    /** True when everything within 40 blocks is built (or nothing is planned there). */
    public static boolean built(BlockPos p) {
        if (!scanned) return false;
        if (now != null && near(now, p, 40)) return false;
        for (var c : todo) if (near(c, p, 40)) return false;
        return true;
    }
    private static boolean near(MapIndex.Column c, BlockPos p, int r) { return Math.max(Math.abs(c.pos().getMiddleBlockX() - p.getX()), Math.abs(c.pos().getMiddleBlockZ() - p.getZ())) <= r; }
    /** The player waits for this place: it is built next. null ends the wish. */
    public static void want(ServerPlayer p, BlockPos pos) { if (pos == null) wanted.remove(p.getUUID()); else wanted.put(p.getUUID(), pos); }

    private static void tick(MinecraftServer s) {
        if (!scanned) return;
        MapData d = MapData.of(s); ServerLevel l = Saga.hogwarts(s);
        if (l == null || !d.started) return;
        if (todo.isEmpty() && now == null) {
            if (!ready) {
                ready = true; close();
                if (blocks > 0) Saga.LOG.info("Hogwarts is built: {} blocks, {} ticks of work, {} ms on average", blocks, spentTicks, String.format(java.util.Locale.ROOT, "%.1f", spentNanos / 1e6 / Math.max(1, spentTicks)));
                SagaEvents.MAP_READY.invoker().on(s);
            }
            return;
        }
        long from = System.nanoTime(), end = from + SLICE; long before = blocks;
        Protection.bypass(() -> { while (System.nanoTime() < end && step(s, l, d, end)); });
        if (blocks != before) { spentTicks++; spentNanos += System.nanoTime() - from; }
        if (s.getTickCount() % 10 == 0) showBar(s);
    }

    /** One bit of work. False: nothing to do until the next tick. */
    private static boolean step(MinecraftServer s, ServerLevel l, MapData d, long end) {
        if (now == null) {
            if (todo.isEmpty()) return false;
            choose(d); at = 0; redo = d.redo.contains(now.pos().pack()); swept = false;
        }
        look(s, l);
        long key = now.pos().pack();
        LevelChunk chunk = l.getChunkSource().getChunkNow(now.pos().x(), now.pos().z()); var read = reading.get(key);
        if (chunk == null || read == null || !read.isDone() || !l.areEntitiesLoaded(key)) return false;
        List<Piece> pieces;
        try { pieces = read.join(); }
        catch (RuntimeException e) {          // a broken file must not stop the rest
            Saga.LOG.error("Map column {} skipped", now.pos(), e);
            for (var p : now.pieces()) if (sums.containsKey(p.key())) d.placed.put(p.key(), sums.get(p.key()));
            done(l, d); return true;
        }
        if (redo && !swept) { sweep(l, now, pieces); swept = true; return true; }
        if (at >= now.pieces().size()) { done(l, d); return true; }
        MapIndex.Piece where = now.pieces().get(at); Piece piece = pieces.get(at);
        if (piece == null || !open(d, where)) { at++; return true; }
        if (!where.key().equals(d.piece)) { d.piece = where.key(); d.block = 0; }
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(); BlockPos corner = where.at(); int i = d.block, n = piece.pos.length;
        while (i < n) {
            for (int stop = Math.min(n, i + 256); i < stop; i++) {
                pos.set(corner.getX() + piece.x(i), corner.getY() + piece.y(i), corner.getZ() + piece.z(i));
                BlockState st = piece.palette[piece.state[i] & 0xFFFF];
                if (redo && keep(l, pos, st)) continue;
                l.setBlock(pos, st, FLAGS, 0);
            }
            if (System.nanoTime() >= end) break;
        }
        blocks += i - d.block; d.block = i; d.setDirty();
        if (i < n) return false;
        d.placed.put(where.key(), sums.get(where.key())); d.piece = ""; d.block = 0; d.setDirty();
        finish(l, where, piece, redo);
        at++;
        return true;
    }
    private static void choose(MapData d) {
        // first the column that was half done, then what somebody waits for, then the plan
        MapIndex.Column best = null;
        for (var c : todo) if (c.pieces().stream().anyMatch(p -> p.key().equals(d.piece))) { best = c; break; }
        if (best == null && !wanted.isEmpty()) search: for (BlockPos w : wanted.values()) for (var c : todo) if (near(c, w, 40)) { best = c; break search; }
        if (best == null) best = todo.getFirst();
        todo.remove(best); now = best;
    }
    /** Reads and loads the current column and the next few. */
    private static void look(MinecraftServer s, ServerLevel l) {
        prepare(s, l, now);
        for (int i = 0; i < Math.min(AHEAD, todo.size()); i++) prepare(s, l, todo.get(i));
    }
    private static void prepare(MinecraftServer s, ServerLevel l, MapIndex.Column c) {
        long key = c.pos().pack();
        if (held.add(key)) l.getChunkSource().addTicketWithRadius(TICKET, c.pos(), 0);
        if (!reading.containsKey(key)) {
            var files = s.getResourceManager();
            reading.put(key, CompletableFuture.supplyAsync(() -> {
                List<Piece> out = new ArrayList<>();
                for (var p : c.pieces()) try { out.add(sums.containsKey(p.key()) ? Piece.read(p.template(), bytes(files, p.template())) : null); } catch (java.io.IOException e) { throw new java.util.concurrent.CompletionException(p.key(), e); }
                return out;
            }, worker));
        }
    }
    private static String tag(MapIndex.Piece p) { return TAG + "." + Integer.toHexString(p.key().hashCode()); }
    private static AABB box(ChunkPos c) { return new AABB(c.getMinBlockX(), -64, c.getMinBlockZ(), c.getMaxBlockX() + 1, 320, c.getMaxBlockZ() + 1); }

    private static boolean swept;
    /** Building again: the free plot belongs to the players, and a chest with something in it is never replaced by another block. */
    private static boolean keep(ServerLevel l, BlockPos p, BlockState next) {
        if (Protect.plot(l, p)) return true;
        BlockState old = l.getBlockState(p);
        return old.hasBlockEntity() && !old.is(next.getBlock()) && l.getBlockEntity(p) instanceof net.minecraft.world.Container c
                && !(c instanceof net.minecraft.world.RandomizableContainer r && r.getLootTable() != null) && !c.isEmpty();
    }
    /** Building again: everything that no piece of the new version covers becomes bare ground again, and entities of pieces that are gone go too. */
    private static void sweep(ServerLevel l, MapIndex.Column c, List<Piece> pieces) {
        if (!(l.getChunkSource().getGenerator() instanceof net.minecraft.world.level.levelgen.FlatLevelSource flat)) return;
        List<BlockState> layers = flat.settings().getLayers(); int low = l.getMinY(), high = l.getMaxY() + 1; java.util.BitSet covered = new java.util.BitSet((high - low) * 256);
        Set<String> tags = new HashSet<>();
        for (int k = 0; k < pieces.size(); k++) {
            tags.add(tag(c.pieces().get(k))); Piece p = pieces.get(k); if (p == null) continue; BlockPos o = c.pieces().get(k).at();
            for (int i = 0; i < p.pos.length; i++) covered.set((o.getY() + p.y(i) - low) * 256 + (o.getZ() + p.z(i) & 15) * 16 + (o.getX() + p.x(i) & 15));
        }
        LevelChunk chunk = l.getChunk(c.pos().x(), c.pos().z()); BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos(); BlockState air = net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
        for (int y = low; y < high; y++) {
            BlockState bare = y - low < layers.size() && layers.get(y - low) != null ? layers.get(y - low) : air;
            if (bare.isAir() && chunk.getSection(chunk.getSectionIndex(y)).hasOnlyAir()) { y |= 15; continue; }
            for (int i = covered.nextClearBit((y - low) * 256), end = (y - low + 1) * 256; i < end; i = covered.nextClearBit(i + 1)) {
                pos.set(c.pos().getMinBlockX() + (i & 15), y, c.pos().getMinBlockZ() + (i >> 4 & 15));
                if (chunk.getBlockState(pos) != bare && !keep(l, pos, bare)) l.setBlock(pos, bare, FLAGS, 0);
            }
        }
        for (Entity old : l.getEntities((Entity) null, box(c.pos()), e -> e.entityTags().contains(TAG) && e.entityTags().stream().noneMatch(tags::contains))) old.discard();
    }
    /** Contents of blocks and entities, in the tick in which the piece was marked as done. */
    private static void finish(ServerLevel l, MapIndex.Piece where, Piece piece, boolean again) {
        BlockPos corner = where.at();
        for (var x : piece.data) {
            int i = x.block(); BlockPos p = corner.offset(piece.x(i), piece.y(i), piece.z(i));
            BlockEntity be = l.getBlockEntity(p);
            if (be == null || again && be instanceof net.minecraft.world.Container) continue;       // an update never refills or empties a chest
            try (var problems = new ProblemReporter.ScopedCollector(Saga.LOG)) { be.loadWithComponents(TagValueInput.create(problems, l.registryAccess(), x.tag())); }
            be.setChanged(); l.sendBlockUpdated(p, be.getBlockState(), be.getBlockState(), Block.UPDATE_CLIENTS);
        }
        String tag = tag(where);
        for (Entity old : l.getEntities((Entity) null, box(ChunkPos.containing(corner)), e -> e.entityTags().contains(tag))) old.discard();
        int n = 0;
        for (var x : piece.living) {
            CompoundTag t = x.tag().copy(); Vec3 p = x.pos().add(corner.getX(), corner.getY(), corner.getZ());
            ListTag pos = new ListTag(); pos.add(DoubleTag.valueOf(p.x)); pos.add(DoubleTag.valueOf(p.y)); pos.add(DoubleTag.valueOf(p.z));
            t.put("Pos", pos); t.remove("UUID");
            if (t.contains("block_pos")) t.store("block_pos", BlockPos.CODEC, x.block().offset(corner));
            Entity e = EntityType.loadEntityRecursive(t, l, new net.minecraft.world.entity.EntitySpawnRequest(EntitySpawnReason.STRUCTURE, true), EntityProcessor.NOP);
            if (e == null) { Saga.LOG.error("Map entity of {} cannot be created: {}", where.key(), t.getStringOr("id", "?")); continue; }
            e.setUUID(UUID.nameUUIDFromBytes((where.key() + "#" + n++).getBytes(StandardCharsets.UTF_8)));     // the same every time, so it cannot exist twice
            e.addTag(TAG); e.addTag(tag);
            l.addFreshEntityWithPassengers(e);
        }
    }
    private static void done(ServerLevel l, MapData d) {
        long key = now.pos().pack(); ChunkPos c = now.pos();
        if (d.redo.remove(key)) d.placed.keySet().removeIf(k -> c.equals(column(k)) && now.pieces().stream().noneMatch(p -> p.key().equals(k)));
        reading.remove(key); d.setDirty(); now = null;
        // let the light settle before the chunk may go
        ((ThreadedLevelLightEngine) l.getLightEngine()).waitForPendingTasks(c.x(), c.z()).thenRunAsync(() -> { if (held.remove(key)) l.getChunkSource().removeTicketWithRadius(TICKET, c, 0); }, l.getServer());
    }

    private static void showBar(MinecraftServer s) {
        if (bar == null) bar = new ServerBossEvent(UUID.nameUUIDFromBytes("hogwarts_saga:map".getBytes(StandardCharsets.UTF_8)), Component.translatable("hogwarts_saga.core.map.building"), BossEvent.BossBarColor.YELLOW, BossEvent.BossBarOverlay.PROGRESS);
        bar.setProgress(progress());
        // nobody in the sealed places below the ground needs to know
        for (ServerPlayer p : s.getPlayerList().getPlayers()) if (Saga.inHogwarts(p) ? p.getY() > 40 : wanted.containsKey(p.getUUID())) bar.addPlayer(p); else bar.removePlayer(p);
    }
    private static void close() { if (bar != null) { bar.removeAllPlayers(); bar = null; } }

    /** Admin: place every piece again (generators changed, or something was broken). Chests keep their contents. */
    public static void again(MinecraftServer s, String part) {
        MapData d = MapData.of(s); d.started = true;
        d.placed.replaceAll((k, v) -> part.isEmpty() || k.startsWith("hogwarts_saga:" + part) ? -1L : v); d.setDirty();
        ready = false; scan(s);
    }
    public static String status(MinecraftServer s) {
        MapData d = MapData.of(s);
        return String.format(java.util.Locale.ROOT, "%s, %d of %d columns left, %d blocks this session, %.1f ms per working tick", !d.started ? "not started" : complete() ? "complete" : "building", todo.size() + (now == null ? 0 : 1), MapIndex.columns().size(), blocks, spentNanos / 1e6 / Math.max(1, spentTicks));
    }
    static void stop(MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s);
        if (l != null) for (long k : held) l.getChunkSource().removeTicketWithRadius(TICKET, ChunkPos.unpack(k), 0);
        if (worker != null) worker.shutdownNow();
        close(); worker = null; scanned = false; ready = false; todo = List.of(); now = null; reading.clear(); held.clear(); wanted.clear(); sums = Map.of();
    }
}
