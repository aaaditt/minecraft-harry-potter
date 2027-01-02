package dev.saga.magic.spell;

import com.magicwizard.item.ModItems;
import dev.saga.magic.Mag;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;

/** FH's Expelliarmus throws the wand on the ground. On stairs, over water or with a full bag it would be gone for good, so a wand nobody has picked up comes back to its owner. */
public final class Disarmed {
    private Disarmed() {}
    static final int WAIT = 160;

    public static void init() {
        ServerEntityEvents.ENTITY_LOAD.register((e, l) -> {
            if (!(e instanceof ItemEntity i) || i.getOwner() != null || i.getAge() > 2 || !ModItems.isWand(i.getItem())) return;
            for (ServerPlayer p : l.players()) if (p.isAlive() && p.getMainHandItem().isEmpty() && p.distanceToSqr(i) < 4) { Mag.later(WAIT, () -> back(p, i)); return; }
        });
    }
    private static void back(ServerPlayer p, ItemEntity i) {
        if (i.isRemoved() || p.isRemoved() || !p.isAlive()) return;
        ItemStack wand = i.getItem().copy(), held = p.getMainHandItem(); int free = held.isEmpty() ? p.getInventory().getSelectedSlot() : p.getInventory().getFreeSlot(); i.discard();
        if (free >= 0) p.getInventory().setItem(free, wand); else { p.getInventory().setItem(p.getInventory().getSelectedSlot(), wand); p.level().addFreshEntity(new ItemEntity(p.level(), p.getX(), p.getY(), p.getZ(), held)); }
        Mag.sound(p.level(), "magic.silver", p.position(), .7f, 1.3f); Mag.say(p, "wand_back");
    }
}
