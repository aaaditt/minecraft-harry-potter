package dev.saga.bosses.fight;

import dev.saga.core.api.BossId;
import dev.saga.core.api.Protection;
import dev.saga.core.api.SagaState;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;

/** Every block a fight changes is written down with the world first, so it comes back even if the server stops in the middle. */
public final class Ledger {
    private Ledger() {}
    private static CompoundTag data(ServerLevel l) { return SagaState.get(l.getServer()).data("bosses"); }
    static void change(ServerLevel l, BossId id, BlockPos p, BlockState to) {
        CompoundTag all = data(l), blocks = all.getCompoundOrEmpty("blocks"), mine = blocks.getCompoundOrEmpty(id.id()); String k = Long.toString(p.asLong());
        if (!mine.contains(k)) { mine.put(k, NbtUtils.writeBlockState(l.getBlockState(p))); blocks.put(id.id(), mine); all.put("blocks", blocks); SagaState.get(l.getServer()).setDirty(); }
        Protection.bypass(() -> l.setBlock(p, to, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS));
    }
    static void restore(ServerLevel l, BossId id) {
        CompoundTag blocks = data(l).getCompoundOrEmpty("blocks"); if (!blocks.contains(id.id())) return; CompoundTag mine = blocks.getCompoundOrEmpty(id.id()); var get = l.registryAccess().lookupOrThrow(Registries.BLOCK);
        Protection.bypass(() -> { for (String k : mine.keySet()) l.setBlock(BlockPos.of(Long.parseLong(k)), NbtUtils.readBlockState(get, mine.getCompoundOrEmpty(k)), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS); });
        blocks.remove(id.id()); SagaState.get(l.getServer()).setDirty();
    }
    /** Before a fight: leftovers, but nothing of a fight that is going on elsewhere. */
    public static void restoreIdle(ServerLevel l) { for (BossId id : BossId.values()) if (dev.saga.core.api.Bosses.running(id) == null) restore(l, id); }
    /** At server start: whatever a fight left behind when the server went down. */
    public static void restoreAll(ServerLevel l) { for (BossId id : BossId.values()) restore(l, id); }
}
