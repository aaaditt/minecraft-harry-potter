package dev.saga.story.server;

import com.magicwizard.entity.*;
import com.magicwizard.item.ModItems;
import com.magicwizard.magic.*;
import dev.saga.core.api.*;
import dev.saga.story.script.Hero;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.*;
import net.minecraft.world.phys.Vec3;

import java.util.UUID;

/** A player as the scripts see one. Asks the game each time and keeps nothing itself. */
final class Player1 implements Hero {
    ServerPlayer p;
    Player1(ServerPlayer p) { this.p = p; }
    private SagaState.Player st() { return SagaState.get(p).player(p); }
    public UUID id() { return p.getUUID(); }
    public String name() { return p.getGameProfile().name(); }
    public Vec3 pos() { return p.position(); }
    public Vec3 eye() { return p.getEyePosition(); }
    public Vec3 look() { return p.getLookAngle(); }
    public boolean sneaking() { return p.isShiftKeyDown(); }
    public boolean sprinting() { return p.isSprinting(); }
    public boolean unseen() { return p.isInvisible(); }
    public boolean flying() { return p.getVehicle() instanceof BroomEntity || p.getVehicle() instanceof HippogriffEntity || p.getAbilities().flying || p.isFallFlying(); }
    public SagaState.House house() { return st().house(); }
    public boolean busy() { return !Saga.inHogwarts(p) || p.isSpectator() || !p.isAlive() || Skills.busy(p) || Bosses.fightOf(p) != null; }
    public boolean flag(String n) { return st().flag(n); }
    public void flag(String n, boolean on) { st().setFlag(n, on); st().setDirty(); }
    public int stat(String n) { return st().stat(n); }
    public void stat(String n, int v) { st().addStat(n, v - st().stat(n)); st().setDirty(); }
    public void give(String reward) { Rewards.give(p, reward); }
    static Item item(String id) { return BuiltInRegistries.ITEM.getValue(Identifier.parse(id)); }
    int count(String id) { Item i = item(id); int n = 0; for (int k = 0; k < p.getInventory().getContainerSize(); k++) { ItemStack s = p.getInventory().getItem(k); if (s.is(i)) n += s.getCount(); } return n; }
    public void take(String id, int count) { Item i = item(id); if (i != Items.AIR) p.getInventory().clearOrCountMatchingItems(s -> s.is(i), false, count, p.inventoryMenu.getCraftSlots()); }
    public boolean has(String what) {
        if (what.equals("wand")) return p.getInventory().contains((ItemStack s) -> ModItems.isWand(s));
        if (what.equals("house")) return house() != null;
        if (what.equals("broom")) return p.getInventory().contains((ItemStack s) -> ModItems.BROOMS.containsValue(s.getItem()));
        if (what.startsWith("spell:")) { MagicData d = p.getAttached(ModAttachments.MAGIC); return d != null && d.knows(what.substring(6)); }
        if (what.startsWith("item:")) return count(what.substring(5)) > 0;
        if (what.endsWith(":any")) { int need = what.startsWith("adept") ? Skills.ADEPT : Skills.EXPERT; for (Subject s : Subject.values()) if (Skills.getRank(p, s) >= need) return true; }
        return false;
    }
}
