package dev.saga.bosses;

import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;

/** Things that are only borrowed for a fight: the Sword in the Chamber, Hooch's broom. They go back when the fight is over, however it ends. */
public final class Lent {
    private Lent() {}
    private static final String KEY = "saga_lent";
    public static ItemStack of(ItemStack s) { CustomData.update(DataComponents.CUSTOM_DATA, s, t -> t.putBoolean(KEY, true)); return s; }
    public static boolean is(ItemStack s) { CustomData d = s.get(DataComponents.CUSTOM_DATA); if (d == null) return false; CompoundTag t = d.copyTag(); return t.getBooleanOr(KEY, false); }
    /** Goes to the hand if there is room, never onto the ground. */
    public static boolean give(ServerPlayer p, ItemStack s) { return p.getInventory().add(of(s)); }
    public static boolean has(ServerPlayer p) { var v = p.getInventory(); for (int i = 0; i < v.getContainerSize(); i++) if (is(v.getItem(i))) return true; return false; }
    public static void take(ServerPlayer p) { var v = p.getInventory(); for (int i = 0; i < v.getContainerSize(); i++) if (is(v.getItem(i))) v.setItem(i, ItemStack.EMPTY); if (is(p.containerMenu.getCarried())) p.containerMenu.setCarried(ItemStack.EMPTY); }
}
