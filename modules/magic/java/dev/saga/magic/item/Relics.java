package dev.saga.magic.item;

import com.magicwizard.item.ModItems;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.spell.Guards;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** The four founders' treasures, broken and mended, and the three Hallows. */
public final class Relics {
    private Relics() {}
    public static final Map<String, Item> ALL = new LinkedHashMap<>();
    static { ALL.put("sword", ModItems.GODRIC_SWORD); ALL.put("locket", ModItems.SLYTHERIN_LOCKET); ALL.put("cup", ModItems.HUFFLEPUFF_CUP); ALL.put("diadem", ModItems.RAVENCLAW_DIADEM); }
    private static final Map<UUID, Integer> LOCKET = new HashMap<>();
    private static CompoundTag data(ServerPlayer p) { return Mag.sub(Mag.data(p), "relics"); }
    public static boolean broken(ItemStack s) { return s.getOrDefault(MagicItems.VARIANT, 0) == 9; }
    /** What is left after the piece in it is gone: a dead thing that Reparo can mend. */
    public static ItemStack shell(String id) {
        ItemStack s = new ItemStack(ALL.get(id)); s.set(MagicItems.VARIANT, 9); s.set(DataComponents.ITEM_NAME, Component.translatable("magic.hogwarts_saga.broken_relic", new ItemStack(ALL.get(id)).getHoverName())); s.set(DataComponents.LORE, new net.minecraft.world.item.component.ItemLore(List.of(Component.translatable("magic.hogwarts_saga.broken_relic.tip")))); return s;
    }
    private static ItemStack worn(ServerPlayer p, String id, EquipmentSlot slot) { ItemStack s = p.getItemBySlot(slot); return s.is(ALL.get(id)) && !broken(s) ? s : ItemStack.EMPTY; }
    public static double cooldown(ServerPlayer p) { return worn(p, "diadem", EquipmentSlot.HEAD).isEmpty() ? 1 : 0.9; }
    /** Reparo: the first broken treasure in the bags. */
    public static boolean mend(ServerPlayer p) {
        for (int i = 0; i < p.getInventory().getContainerSize(); i++) { ItemStack s = p.getInventory().getItem(i); if (!broken(s)) continue; for (var e : ALL.entrySet()) if (s.is(e.getValue())) {
            p.getInventory().setItem(i, new ItemStack(e.getValue())); Fx.burst(p.level(), "runes", Mag.mid(p), SpellPalette.of("reparo").main(), 1); SagaEvents.happened(p, "relic." + e.getKey() + ".mended"); if (!e.getKey().equals("sword")) Saga.advance(p, "relics/" + e.getKey()); Dialogue.card(List.of(p), Component.translatable("magic.hogwarts_saga.mended"), e.getValue().getName(new ItemStack(e.getValue()))); own(p); return true; } }
        return false;
    }
    static void init() {
        SagaEvents.GOAL_DONE.register(SagaEvents.REWARD, (s, stage, goal) -> { if (stage == Stage.C6_RELICS) for (ServerPlayer p : StoryMode.followers(s)) owed(p); });
        SagaEvents.ENTERED.register(SagaEvents.REWARD, (p, login) -> { if (StoryMode.chosen(p) && StoryMode.follows(p)) owed(p); });
        SagaEvents.MODE_CHANGED.register(SagaEvents.REWARD, (p, follows, first) -> { if (follows && Saga.inHogwarts(p)) owed(p); });
        SagaEvents.BOSS_DEFEATED.register((l, boss, players) -> { for (ServerPlayer p : players) { CompoundTag k = Mag.sub(data(p), "bosses"); boolean carries = p.getInventory().contains(st -> st.is(ALL.get("sword"))); int before = k.size(); k.putBoolean(boss.name(), true); Mag.dirty(p); if (carries && k.size() > before) { Saga.advance(p, "relics/sword"); if (k.size() <= 5) Mag.say(p, "sword_grows", Math.min(5, k.size())); } } });
        SagaEvents.STAGE_CHANGED.register(SagaEvents.REWARD, (s, a, b) -> { if (a.ordinal() < b.ordinal()) for (ServerPlayer p : StoryMode.followers(s)) owed(p); });
        SagaEvents.SPELL_CAST.register(SagaEvents.REWARD, (p, id) -> { if (id.equals("revelio")) treasure(p, true); });
        SagaEvents.BOSS_DEFEATED.register((l, boss, players) -> { if (boss == BossId.VOLDEMORT_FINAL) for (ServerPlayer p : players) if (!StoryMode.follows(p)) Saga.advance(p, "relics/hallows", "wand"); });
        SagaTick.every("magic", "relics", 40, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) treasure(p, false); for (ServerPlayer p : s.getPlayerList().getPlayers()) own(p); });
        net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents.AFTER_DAMAGE.register((e, src, base, taken, blocked) -> { if (src.getEntity() instanceof ServerPlayer p && src.getDirectEntity() == p && taken > 0 && p.getMainHandItem().is(ALL.get("sword")) && e.isAlive()) { int n = Math.min(5, Mag.sub(data(p), "bosses").size()); if (n > 0 && !src.is(net.minecraft.tags.DamageTypeTags.WITCH_RESISTANT_TO)) Mag.hurt(p.level(), e, p, n * p.getAttackStrengthScale(0.5f)); } });
        Guards.shield((p, src, amount) -> { if (worn(p, "locket", EquipmentSlot.CHEST).isEmpty() || amount < 1 || Mag.now() < LOCKET.getOrDefault(p.getUUID(), 0)) return 1; LOCKET.put(p.getUUID(), Mag.now() + 1200); Fx.burst(p.level(), "hex_flash", Mag.mid(p), 0xFF3F8F4A, 0.8f); return 0.5f; });
        Guards.shield((p, src, amount) -> p.getItemBySlot(EquipmentSlot.CHEST).is(MagicItems.COAT) && Bosses.fightOf(p) == null && (src.is(net.minecraft.tags.DamageTypeTags.IS_FIRE) || src.is(net.minecraft.tags.DamageTypeTags.WITCH_RESISTANT_TO) || src.getEntity() != null && EntityType.getKey(src.getEntity().getType()).getPath().contains("dragon")) ? 0.8f : 1);
        net.fabricmc.fabric.api.event.player.UseItemCallback.EVENT.register((pl, l, h) -> {
            ItemStack c = pl.getItemInHand(h); if (!c.is(ALL.get("cup"))) return InteractionResult.PASS; if (broken(c)) return InteractionResult.FAIL; if (!(pl instanceof ServerPlayer p)) return InteractionResult.PASS; long day = p.level().getServer().overworld().getGameTime() / 24000;
            if (data(p).getLongOr("cup_day", -1) == day) { Mag.say(p, "cup_empty"); return InteractionResult.FAIL; } if (p.getHealth() >= p.getMaxHealth()) { Mag.say(p, "not_hurt"); return InteractionResult.FAIL; }
            data(p).putLong("cup_day", day); Mag.dirty(p); p.heal(10); Fx.burst(p.level(), "heal", Mag.mid(p), 0xFFE3B33B, 1); Mag.sound(p.level(), net.minecraft.sounds.SoundEvents.GENERIC_DRINK.value(), p.position(), 1, 1); return InteractionResult.SUCCESS_SERVER;
        });
        net.fabricmc.fabric.api.event.player.UseBlockCallback.EVENT.register((pl, l, h, hit) -> broken(pl.getItemInHand(h)) ? InteractionResult.FAIL : InteractionResult.PASS);   // a broken cup is not placed: the block would forget it
    }
    /** Where the treasures lie for somebody who explores: at the places of the story, which he may never play. */
    private static final Map<String, String> LIE = Map.of("sword", "story.still_pool", "locket", "story.relic_locket", "cup", "story.relic_cup", "diadem", "story.relic_diadem", "stone", "story.clearing_landing");
    /** A glimmer when an explorer is near, and Revelio brings it out, once for each player. The story gives none of them a second time. */
    private static void treasure(ServerPlayer p, boolean revelio) {
        if (!Saga.inHogwarts(p) || p.isSpectator() || StoryMode.follows(p) || Bosses.fightOf(p) != null) return; CompoundTag d = data(p);
        for (var e : LIE.entrySet()) {
            if (!Markers.has(e.getValue()) || d.getBooleanOr("got_" + e.getKey(), false)) continue; BlockPos at = Markers.path(e.getValue()).getFirst(); if (!at.closerToCenterThan(p.position(), revelio ? 9 : 12) || StoryMode.sceneAt(p.level().getServer(), at, 24)) continue;
            Vec3 v = Vec3.atBottomCenterOf(at).add(0, 1, 0); if (!revelio) { Fx.burst(p.level(), "sparkle", v, 0xFFFFD27A, 0.7f); if (first(p, d, "near_" + e.getKey())) Mag.say(p, "treasure_near"); continue; }
            first(p, d, "got_" + e.getKey()); Fx.burst(p.level(), "sun", v, 0xFFFFD27A, 1.4f); Mag.sound(p.level(), net.minecraft.sounds.SoundEvents.AMETHYST_BLOCK_CHIME, p.position(), 1, 0.8f);
            switch (e.getKey()) { case "stone" -> Rewards.give(p, "item:hogwarts_saga:resurrection_stone"); case "sword" -> Rewards.deliver(p, new ItemStack(ALL.get("sword"))); default -> { Rewards.deliver(p, shell(e.getKey())); Mag.say(p, "relic_shell"); } } own(p); return;
        }
    }
    /** What the story has given to those who follow it, once for each: also to somebody who was away, or joins later. */
    private static void owed(ServerPlayer p) {
        SagaState st = SagaState.get(p); int now = st.stage().ordinal(); CompoundTag d = data(p);
        for (String goal : ALL.keySet()) if (!goal.equals("sword") && (st.goalDone(Stage.C6_RELICS, goal) || now > Stage.C6_RELICS.ordinal()) && first(p, d, "got_" + goal)) { Rewards.deliver(p, shell(goal)); Mag.say(p, "relic_shell"); }
        if (now > Stage.C7_FOREST.ordinal()) Saga.advance(p, "relics/hallows", "stone"); if (now > Stage.C7_FINAL.ordinal()) Saga.advance(p, "relics/hallows", "wand");
    }
    private static void own(ServerPlayer p) {
        CompoundTag d = data(p); for (int i = 0; i < p.getInventory().getContainerSize(); i++) {
            ItemStack s = p.getInventory().getItem(i); if (s.isEmpty()) continue; if (s.is(MagicItems.CLOAK) && first(p, d, "cloak")) { Saga.advance(p, "relics/cloak"); Saga.advance(p, "relics/hallows", "cloak"); }
            if (s.is(ModItems.SPELL_SCROLL) && dev.saga.magic.spell.SagaSpells.DARK.contains(s.getOrDefault(com.magicwizard.item.ModComponents.SPELL_ID, "")) && first(p, d, "dark")) Saga.advance(p, "spells/dark");
            if (net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(s.getItem()).equals(Saga.id("resurrection_stone")) && first(p, d, "stone")) Saga.advance(p, "relics/hallows", "stone");
            if (!d.getBooleanOr("table", false) && net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(s.getItem()).getNamespace().equals("minecraft") && s.get(DataComponents.ITEM_MODEL) instanceof net.minecraft.resources.Identifier m && m.getNamespace().startsWith("hpww") && m.getPath().equals("wand_crafting_table") && p.level().getServer().getAdvancements().get(Saga.id("wandlore/root")) != null && first(p, d, "table")) Saga.advance(p, "wandlore/root");
            for (var e : ALL.entrySet()) if (s.is(e.getValue()) && !broken(s) && first(p, d, "own_" + e.getKey())) { Saga.advance(p, "relics/all", e.getKey()); if (e.getKey().equals("sword")) Saga.advance(p, "relics/root"); } }
    }
    private static boolean first(ServerPlayer p, CompoundTag d, String key) { if (d.getBooleanOr(key, false)) return false; d.putBoolean(key, true); Mag.dirty(p); return true; }
}
