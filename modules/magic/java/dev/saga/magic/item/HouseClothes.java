package dev.saga.magic.item;

import dev.saga.core.api.*;
import dev.saga.magic.looks.Looks;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.equipment.Equippable;

/** Clothes that take the colours of whoever carries them: lining by house, trim by look, a hem band once a subject is mastered. */
public final class HouseClothes extends MagicItems.Noted {
    private final String id;
    public HouseClothes(Properties p, String id) { super(p); this.id = id; }
    static Equippable worn(String asset) { return Equippable.builder(EquipmentSlot.CHEST).setAsset(MagicItems.asset(asset)).setEquipOnInteract(false).setDamageOnHurt(false).build(); }
    private static int trim(String look) { return switch (look) { case "trim_kitchen" -> 1; case "trim_gems" -> 2; case "trim_jersey" -> 3; default -> 0; }; }
    @Override public void inventoryTick(ItemStack s, ServerLevel l, Entity e, EquipmentSlot slot) {
        if (!(e instanceof ServerPlayer p) || p.tickCount % 40 != 0) return; var h = SagaState.get(p).player(p).house(); int house = h == null ? 0 : h.ordinal() + 1, ranks = 0; boolean master = false; for (Subject x : Subject.values()) { int r = Skills.getRank(p, x); ranks += r; master |= r >= 4; }
        MagicItems.look(s, id.equals("house_scarf") ? house + (ranks >= 5 ? 5 : 0) : house);
        if (id.equals("house_scarf")) return; String asset = id.equals("dress_robe") ? "dress_robe_" + house : "school_robe_" + house + "_" + trim(Looks.worn(p, "trim")) + "_" + (master ? 1 : 0);
        Equippable now = s.get(DataComponents.EQUIPPABLE); if (now == null || !now.assetId().equals(java.util.Optional.of(MagicItems.asset(asset)))) s.set(DataComponents.EQUIPPABLE, worn(asset));
    }
}
