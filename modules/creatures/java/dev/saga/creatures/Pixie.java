package dev.saga.creatures;

import net.minecraft.world.item.enchantment.EnchantmentEffectComponents;
import net.minecraft.world.item.enchantment.EnchantmentHelper;
import java.util.UUID;
import dev.saga.core.api.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Comes in fives, pulls hair and takes hats. A hat is always given back: when the pixie is frozen, hit, or bored of it after 40 seconds. */
public final class Pixie extends Creature {
    private ItemStack hat = ItemStack.EMPTY; private UUID from; private int keep, hung;
    public Pixie(EntityType<? extends Pixie> t, Level l) { super(t, l); pace = 0.26; }
    @Override protected boolean floats() { return true; }
    @Override protected String idle() { return "fly"; }
    @Override protected String walk(double v) { return "fly"; }
    @Override protected String[] acts() { return new String[]{"laugh"}; }
    @Override protected void think(ServerLevel l) {
        if (hung > 0) hung--; if (hung > 0 && hat.isEmpty()) base("hang"); else base(""); if (home == null) home = blockPosition();
        if (!hat.isEmpty()) { if (--keep <= 0) back(); else if (every(30)) to = around(5).add(0, 1.5, 0); return; }
        if (every(18)) {
            ServerPlayer p = near(foe() ? 20 : 9); if (p == null && hung > 0) return; hung = p == null && chance(12) ? 200 : 0; if (hung > 0) { to = null; return; }
            to = p != null && target(p) && chance(foe() ? 2 : 4) ? p.getEyePosition().add(random.nextGaussian() * 0.5, 0.4, random.nextGaussian() * 0.5) : around(5);
        }
        if (every(10)) {
            ServerPlayer p = near(1.7); if (p == null || !target(p) || Bosses.fightOf(p) != null || Skills.busy(p)) return;
            if (foe() && chance(3)) { p.hurtServer(l, damageSources().mobAttack(this), 1); act("laugh"); sound(CreatureSounds.PIXIE, 1, 1.1f); }
            else if (chance(5)) steal(l, p); else if (chance(3)) { act("laugh"); sound(CreatureSounds.PIXIE, 0.8f, 1.1f); }
        }
        if (every(60) && chance(2)) sound(CreatureSounds.PIXIE_BUZZ, 0.35f, 1);
    }
    private Vec3 around(int r) { return Vec3.atCenterOf(home).add(random.nextInt(2 * r + 1) - r, 1 + random.nextInt(3), random.nextInt(2 * r + 1) - r); }
    private void steal(ServerLevel l, ServerPlayer p) {
        ItemStack s = p.getItemBySlot(EquipmentSlot.HEAD); if (s.isEmpty() || Bonds.of(p).contains("hat") || EnchantmentHelper.has(s, EnchantmentEffectComponents.PREVENT_ARMOR_CHANGE) || !Bonds.ready(p, "hat", 2400) || !Bonds.keepHat(p, s)) return;
        hat = s.copy(); from = p.getUUID(); Bonds.HELD.add(from); keep = 800; p.setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY); setItemSlot(EquipmentSlot.HEAD, hat.copy()); setDropChance(EquipmentSlot.HEAD, 0); act("laugh"); sound(CreatureSounds.PIXIE, 1, 1.3f); Bonds.say(p, "cornish_pixie", "pixie.hat", "neutral", 90); to = around(5).add(0, 1.5, 0);
    }
    /** The real hat waits in the player's own data (Bonds), so neither a crash nor a logout can lose or double it. */
    private void back() {
        if (hat.isEmpty()) return; hat = ItemStack.EMPTY; setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY); Bonds.HELD.remove(from);
        if (((ServerLevel) level()).getServer().getPlayerList().getPlayer(from) instanceof ServerPlayer p) Bonds.giveHat(p);
    }
    @Override public void onRemoval(Entity.RemovalReason r) { if (!level().isClientSide()) back(); super.onRemoval(r); }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { back(); }
    @Override protected boolean spell(ServerPlayer by, String s) {
        if (scene()) return false; if (!s.equals("immobulus") && !s.equals("petrificus_totalus") && !s.equals("glacius")) { back(); return false; }
        // one word stops the whole swarm
        for (Pixie x : level().getEntitiesOfClass(Pixie.class, getBoundingBox().inflate(s.equals("immobulus") ? 6 : 0.1), e -> !e.scene())) { x.back(); x.freeze(200); x.base("frozen"); } return true;
    }
}
