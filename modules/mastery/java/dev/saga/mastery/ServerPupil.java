package dev.saga.mastery;

import com.magicwizard.block.*;
import com.magicwizard.entity.*;
import com.magicwizard.potion.*;
import dev.saga.core.api.*;
import dev.saga.mastery.lesson.*;
import dev.saga.mastery.lesson.Arena.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.state.BlockState;

import java.util.*;

final class ServerPupil implements Pupil {
    final ServerPlayer player; final Session session; private Entity lentBroom; private int soon;
    /** Watching for somebody who has gone to make tea. */
    V lastPos = V.ZERO, lastLook = V.ZERO; int idle;
    ServerPupil(ServerPlayer p, Session s) { player = p; session = s; }

    public V pos() { return Sessions.v(player.isPassenger() ? player.getVehicle().position() : player.position()); }
    public V eye() { return Sessions.v(player.getEyePosition()); }
    public V look() { return Sessions.v(player.getLookAngle()); }
    public boolean sneaking() { return player.isShiftKeyDown(); }
    public boolean sprinting() { return player.isSprinting(); }
    public boolean landed() { Entity v = player.getVehicle(); if (v == null) return player.onGround(); return !player.level().noCollision(v, v.getBoundingBox().inflate(0.1, 0, 0.1).expandTowards(0, -1.2, 0)); }
    public boolean mounted() { return player.isPassenger(); }
    public boolean mount(String what, Prop animal) {
        if (player.isPassenger() || player.level().getServer().getTickCount() < soon) return false; soon = player.level().getServer().getTickCount() + 20; ServerLevel l = player.level(); Entity e;
        if (what.equals("hippogriff")) {
            HippogriffEntity h = animal instanceof ServerArena.SProp s && s.entity instanceof HippogriffEntity x ? x : null;
            if (h == null) { h = ModEntities.HIPPOGRIFF.create(l, EntitySpawnReason.EVENT); if (h == null) return false; ServerArena.mark(h); h.setPermanentlyInvulnerable(true); h.snapTo(player.getX(), player.getY(), player.getZ(), player.getYRot(), 0); l.addFreshEntity(h); drop(); lentBroom = h; }
            h.setNoAi(false); h.trust(player); e = h;
        } else {
            BroomType t = BroomType.SHOOTING_STAR; BroomEntity b = new BroomEntity(ModEntities.BROOMS.get(t), l, t); b.setPos(player.getX(), player.getY() + 0.3, player.getZ()); b.setYRot(player.getYRot()); ServerArena.mark(b); l.addFreshEntity(b); drop(); lentBroom = b; e = b;
        }
        if (player.startRiding(e)) return true; if (e == lentBroom) drop(); return false;
    }
    private void drop() { if (lentBroom != null && !lentBroom.isRemoved()) lentBroom.discard(); lentBroom = null; }
    public void dismount() {
        Entity v = player.getVehicle(); if (v != null) { player.stopRiding(); player.resetFallDistance(); if (!player.onGround()) player.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOW_FALLING, 200, 0, false, false)); if (v instanceof BroomEntity && v.entityTags().contains(ServerArena.TAG)) v.discard(); }
    }
    public void warp(V at, double yaw) { if (player.isPassenger()) dismount(); player.teleportTo(player.level(), at.x(), at.y() + 0.02, at.z(), Set.of(), (float) yaw, player.getXRot(), true); player.resetFallDistance(); }
    public void say(String key, Object... a) { boolean brief = key.startsWith("miss.") || key.startsWith("fail."); Dialogue.subtitle(List.of(player), new Dialogue.Line(session.teacher, Component.translatable("lesson.hogwarts_saga." + key, a), brief ? "stern" : "neutral"), brief ? 45 : key.endsWith(".intro") ? 130 : 80); }
    public void learn(String spell) { SkillsImpl.teach(player, spell); }
    public int bowTicks() { return (int) Math.round(HippogriffEntity.BOW_TICKS * Xp.bow(Skills.getRank(player, Subject.CREATURES))); }

    // ---- lent things
    static ItemStack lent(Item i, int n) { ItemStack s = new ItemStack(i, n); s.set(Things.LENT, true); return s; }
    static boolean isLent(ItemStack s) { return s.has(Things.LENT); }
    static int takeBack(ServerPlayer p) { int n = 0; var inv = p.getInventory(); for (int i = 0; i < inv.getContainerSize(); i++) if (isLent(inv.getItem(i))) { n += inv.getItem(i).getCount(); inv.setItem(i, ItemStack.EMPTY); } ItemStack c = p.containerMenu.getCarried(); if (isLent(c)) { n += c.getCount(); p.containerMenu.setCarried(ItemStack.EMPTY); } return n; }
    private boolean holds;
    public boolean hold(String model, int color, String label) {
        ItemStack now = player.getOffhandItem(); if (holds && isLent(now) && now.is(Items.PAPER)) player.setItemSlot(EquipmentSlot.OFFHAND, ItemStack.EMPTY); else if (holds) for (int i = 0; i < player.getInventory().getContainerSize(); i++) { ItemStack s = player.getInventory().getItem(i); if (isLent(s) && s.is(Items.PAPER)) player.getInventory().setItem(i, ItemStack.EMPTY); }
        holds = false; if (model == null || !player.getOffhandItem().isEmpty()) return model == null;
        ItemStack s = lent(Items.PAPER, 1); s.set(net.minecraft.core.component.DataComponents.ITEM_MODEL, Saga.id("lesson/" + model)); if (label != null) s.set(net.minecraft.core.component.DataComponents.ITEM_NAME, Component.translatable("lesson.hogwarts_saga." + label)); if (color != -1) s.set(net.minecraft.core.component.DataComponents.DYED_COLOR, new net.minecraft.world.item.component.DyedItemColor(color & 0xFFFFFF));
        player.setItemSlot(EquipmentSlot.OFFHAND, s); return holds = true;
    }
    public void lend(String item) {
        Item i = BuiltInRegistries.ITEM.getValue(Saga.id(item)); if (i == Items.AIR || player.getInventory().contains(new ItemStack(i))) return;
        for (int k = 0; k < player.getInventory().getContainerSize(); k++) if (isLent(player.getInventory().getItem(k)) && player.getInventory().getItem(k).is(i)) return;
        if (i == Things.EARMUFFS && player.getItemBySlot(EquipmentSlot.HEAD).isEmpty()) player.setItemSlot(EquipmentSlot.HEAD, lent(i, 1)); else if (player.getInventory().getFreeSlot() >= 0) player.getInventory().add(lent(i, 1));
    }

    // ---- the real cauldron
    private BlockPos pot; private BlockState potBefore; private PotionRecipe recipe;
    private int lentLeft(Item i) { int n = 0; var inv = player.getInventory(); for (int k = 0; k < inv.getContainerSize(); k++) if (inv.getItem(k).is(i) && isLent(inv.getItem(k))) n += inv.getItem(k).getCount(); return n; }
    public int brew(String id, V at) {
        ServerLevel l = player.level();
        if (pot == null) {
            recipe = PotionRecipes.byId(id); if (recipe == null) return -1; BlockPos c = BlockPos.containing(at.x(), at.y(), at.z());
            for (BlockPos b : BlockPos.betweenClosed(c.offset(-1, -1, -1), c.offset(1, 1, 1))) if (l.getBlockState(b).is(ModBlocks.CAULDRON) && l.getBlockEntity(b) instanceof CauldronBlockEntity) pot = b.immutable();
            // The castle has vanilla cauldrons; for this lesson one of them becomes a real one and is put back in end().
            boolean swap = pot == null; if (swap) for (BlockPos b : BlockPos.betweenClosed(c.offset(-1, -1, -1), c.offset(1, 1, 1))) if (l.getBlockState(b).is(BlockTags.CAULDRONS)) pot = b.immutable();
            if (pot == null) return -1; int free = 0; for (int k = 0; k < 36; k++) if (player.getInventory().getItem(k).isEmpty()) free++;
            if (free < recipe.ingredients().size()) { pot = null; say("real.full"); return -1; }
            potBefore = l.getBlockState(pot); if (swap) Protection.bypass(() -> l.setBlockAndUpdate(pot, ModBlocks.CAULDRON.defaultBlockState())); prepare(l); return 0;
        }
        if (!(l.getBlockEntity(pot) instanceof CauldronBlockEntity e)) { pot = null; return -1; }
        BlockState s = l.getBlockState(pot);
        if (e.potion() != null) { settle(true); Protection.bypass(() -> { e.setPotion(null); l.setBlockAndUpdate(pot, potBefore); }); pot = null; for (int i = 0; i < 3; i++) Rewards.deliver(player, recipe.createStack()); return 1; }
        if (s.getValue(CauldronBlock.LEVEL) == 0) { settle(true); prepare(l); return 2; }
        if (!s.getValue(CauldronBlock.LIT)) prepareFire(l);
        return 0;
    }
    private void prepareFire(ServerLevel l) { Protection.bypass(() -> { if (l.getBlockEntity(pot) instanceof CauldronBlockEntity e) e.addFuel(new ItemStack(Items.COAL), 1); l.setBlockAndUpdate(pot, l.getBlockState(pot).setValue(CauldronBlock.LEVEL, 3).setValue(CauldronBlock.LIT, true)); }); }
    private void prepare(ServerLevel l) {
        if (l.getBlockEntity(pot) instanceof CauldronBlockEntity e) e.setPotion(null); prepareFire(l);
        for (var i : recipe.ingredients()) player.getInventory().add(lent(i.item(), i.count()));
    }
    /** Lent herbs go back. The cauldron takes as many as it lent, so as many lent ones as are left over, so many of his own it took: those are replaced. Nothing else that left his bag is. */
    private void settle(boolean brewed) {
        Map<Item, Integer> owed = new HashMap<>(); if (brewed) for (var i : recipe.ingredients()) owed.merge(i.item(), Math.min(i.count(), lentLeft(i.item())), Integer::sum);
        takeBack(player); owed.forEach((i, n) -> { if (n > 0) Rewards.deliver(player, new ItemStack(i, n)); });
    }
    void end() {
        if (pot != null) { ServerLevel l = player.level(); CauldronService.cancel(player); settle(l.getBlockEntity(pot) instanceof CauldronBlockEntity e && e.potion() != null || l.getBlockState(pot).is(ModBlocks.CAULDRON) && l.getBlockState(pot).getValue(CauldronBlock.LEVEL) == 0); BlockPos b = pot; BlockState s = potBefore; pot = null; if (l.getBlockState(b).is(ModBlocks.CAULDRON)) Protection.bypass(() -> { if (l.getBlockEntity(b) instanceof CauldronBlockEntity e) { e.setPotion(null); e.takeFuel(); } l.setBlockAndUpdate(b, s); }); }
        takeBack(player); if (player.getVehicle() != null && player.getVehicle().entityTags().contains(ServerArena.TAG)) dismount(); drop();
    }
}
