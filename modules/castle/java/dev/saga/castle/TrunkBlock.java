package dev.saga.castle;

import net.minecraft.core.BlockPos;
import net.minecraft.core.NonNullList;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.ItemContainerContents;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;

/** 27 slots that belong to the player, not to the block: every trunk shows your own things, and breaking one loses nothing. */
final class TrunkBlock extends FacingBlock {
    TrunkBlock(Properties p) { super(p, 1, 0, 2, 15, 14, 14); }
    @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player p, BlockHitResult hit) {
        if (p instanceof ServerPlayer sp) {
            sp.openMenu(new SimpleMenuProvider((id, inv, who) -> ChestMenu.threeRows(id, inv, new Store(sp, pos)), getName()));
            l.playSound(null, pos, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.trunk")), SoundSource.BLOCKS, 0.9f, 1);
        }
        return InteractionResult.SUCCESS;
    }
    private static final class Store extends SimpleContainer {
        private final ServerPlayer owner; private final BlockPos at; private final boolean ready;
        Store(ServerPlayer owner, BlockPos at) {
            super(27); this.owner = owner; this.at = at;
            ItemContainerContents c = owner.getAttached(SagaCastle.TRUNK_ITEMS);
            if (c != null) { NonNullList<ItemStack> l = NonNullList.withSize(27, ItemStack.EMPTY); c.copyInto(l); for (int i = 0; i < 27; i++) setItem(i, l.get(i)); }
            ready = true;
        }
        @Override public void setChanged() { super.setChanged(); if (ready) owner.setAttached(SagaCastle.TRUNK_ITEMS, ItemContainerContents.fromItems(getItems())); }
        @Override public boolean stillValid(Player p) { return p == owner && p.isAlive() && p.distanceToSqr(at.getX() + 0.5, at.getY() + 0.5, at.getZ() + 0.5) <= 64; }
    }
}
