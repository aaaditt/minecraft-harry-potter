package dev.saga.magic.spell;

import dev.saga.core.api.*;
import dev.saga.magic.Mag;
import net.minecraft.core.*;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.*;
import net.minecraft.resources.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;

import java.util.*;

/** Blocks a spell changed for a while. What was there before is saved with the world, so a restart or a crash cannot leave a mark. */
public final class TempBlocks {
    private TempBlocks() {}
    private record Key(ResourceKey<Level> level, BlockPos pos) {}
    private static final class Entry { BlockState before, now; long until; String kind; }
    private static final Map<Key, Entry> ALL = new LinkedHashMap<>();

    /** Puts a block for some ticks. A place that is already changed keeps its first "before". False if a block entity stands there. */
    public static boolean put(ServerLevel l, BlockPos pos, BlockState state, int ticks, String kind) {
        if (!l.isInWorldBounds(pos) || !l.isLoaded(pos) || l.getBlockEntity(pos) != null) return false;
        Key k = new Key(l.dimension(), pos.immutable()); Entry e = ALL.get(k);
        if (e == null) { e = new Entry(); e.before = l.getBlockState(pos); ALL.put(k, e); }
        e.now = state; e.until = l.getServer().overworld().getGameTime() + ticks; e.kind = kind;
        Protection.bypass(() -> l.setBlock(pos, state, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE));
        unsaved = true; return true;
    }
    private static boolean unsaved;
    /** Dug up by hand: what was there before comes back whole, and nothing falls out of a conjured block. False if this is an ordinary block. */
    static boolean dug(ServerLevel l, BlockPos pos) { return restore(l, pos); }
    public static boolean is(ServerLevel l, BlockPos pos, String kind) { Entry e = ALL.get(new Key(l.dimension(), pos)); return e != null && (kind == null || kind.equals(e.kind)); }
    /** Puts back what was there. */
    public static boolean restore(ServerLevel l, BlockPos pos) { Key k = new Key(l.dimension(), pos.immutable()); Entry e = ALL.remove(k); if (e == null) return false; back(l, k, e); unsaved = true; return true; }
    public static int restore(ServerLevel l, BlockPos at, int r, String kind) {
        List<Key> hit = ALL.entrySet().stream().filter(e -> e.getKey().level == l.dimension() && e.getKey().pos.closerThan(at, r + 0.5) && (kind == null || kind.equals(e.getValue().kind))).map(Map.Entry::getKey).toList();
        for (Key k : hit) back(l, k, ALL.remove(k)); if (!hit.isEmpty()) unsaved = true; return hit.size();
    }
    private static void back(ServerLevel l, Key k, Entry e) {
        BlockState is = l.getBlockState(k.pos);
        // someone else changed it meanwhile: leave that alone, except for what our block turned into by itself
        if (is.isAir() && !e.now.isAir() && !e.before.isAir()) { Protection.bypass(() -> l.setBlock(k.pos, e.before, Block.UPDATE_ALL)); return; }     // blown up: the real block was never hit
        if (!is.is(e.now.getBlock()) && !(e.now.is(Blocks.FROSTED_ICE) && is.is(Blocks.WATER))) return;
        Protection.bypass(() -> l.setBlock(k.pos, e.before, Block.UPDATE_ALL));
    }
    static void tick(MinecraftServer s) {
        if (unsaved) save(s); if (ALL.isEmpty()) return; long now = s.overworld().getGameTime(); boolean any = false;
        for (var it = ALL.entrySet().iterator(); it.hasNext(); ) {
            var x = it.next(); if (x.getValue().until > now) continue; ServerLevel l = s.getLevel(x.getKey().level);
            if (l == null) { it.remove(); any = true; continue; } if (!l.isLoaded(x.getKey().pos)) continue;
            back(l, x.getKey(), x.getValue()); it.remove(); any = true;
        }
        if (any) save(s);
    }
    static void save(MinecraftServer s) {
        unsaved = false;
        ListTag list = new ListTag();
        ALL.forEach((k, e) -> { CompoundTag t = new CompoundTag(); t.putString("level", k.level.identifier().toString()); t.putLong("pos", k.pos.asLong()); t.put("before", NbtUtils.writeBlockState(e.before)); t.put("now", NbtUtils.writeBlockState(e.now)); t.putLong("until", e.until); t.putString("kind", e.kind); list.add(t); });
        Mag.world(s).put("temp_blocks", list); SagaState.get(s).setDirty();
    }
    static void load(MinecraftServer s) {
        ALL.clear(); var blocks = s.registryAccess().lookupOrThrow(Registries.BLOCK);
        for (Tag x : Mag.world(s).getListOrEmpty("temp_blocks")) if (x instanceof CompoundTag t) {
            Entry e = new Entry(); e.before = NbtUtils.readBlockState(blocks, t.getCompoundOrEmpty("before")); e.now = NbtUtils.readBlockState(blocks, t.getCompoundOrEmpty("now")); e.until = t.getLongOr("until", 0); e.kind = t.getStringOr("kind", "");
            ALL.put(new Key(ResourceKey.create(Registries.DIMENSION, Identifier.parse(t.getStringOr("level", "minecraft:overworld"))), BlockPos.of(t.getLongOr("pos", 0))), e);
        }
    }
    static void clear() { ALL.clear(); unsaved = false; }
}
