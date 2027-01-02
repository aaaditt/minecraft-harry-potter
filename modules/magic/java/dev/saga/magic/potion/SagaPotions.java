package dev.saga.magic.potion;

import com.magicwizard.item.BrewedPotionItem;
import com.magicwizard.potion.*;
import com.magicwizard.item.ModComponents;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.*;
import dev.saga.magic.mixin.PotionRecipesMixin;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.Consumables;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

import java.util.*;

/** Five more recipes for FH's cauldron, and brewing that knows who brewed. */
public final class SagaPotions {
    private SagaPotions() {}
    private record New(String id, int color, String stir, int rank, List<PotionRecipe.Ingredient> in, List<PotionRecipe.Effect> fx) {}
    private static PotionRecipe.Ingredient i(Item x, int n) { return new PotionRecipe.Ingredient(x, n); }
    private static final List<New> NEW = List.of(
            new New("draught_of_peace", 0xB8D8F0, "HHAA", 1, List.of(i(Items.ALLIUM, 2), i(Items.HONEYCOMB, 1), i(Items.GLOW_BERRIES, 1)), List.of(new PotionRecipe.Effect(MagicEffects.PEACE, 1200, 0))),
            new New("polyjuice_potion", 0x7A8A3C, "AAHAA", 2, List.of(i(Items.FERN, 2), i(Items.SLIME_BALL, 1), i(Items.STRING, 1), i(Items.LEATHER, 1)), List.of(new PotionRecipe.Effect(MagicEffects.POLYJUICE, 6000, 0))),
            new New("amortentia", 0xF08BB4, "HAHAH", 2, List.of(i(Items.POPPY, 2), i(Items.SWEET_BERRIES, 1), i(Items.PINK_PETALS, 1), i(Items.SUGAR, 1)), List.of(new PotionRecipe.Effect(MagicEffects.AMORTENTIA, 1200, 0))),
            new New("veritaserum", 0xD8E8F0, "HHHHH", 3, List.of(i(Items.GHAST_TEAR, 1), i(Items.GLOW_INK_SAC, 1), i(Items.WHITE_TULIP, 1)), List.of(new PotionRecipe.Effect(MagicEffects.TRUTH, 1200, 0))),
            new New("felix_felicis", 0xF0C040, "HAAHHAAH", 4, List.of(i(Items.GOLDEN_APPLE, 1), i(Items.GLOWSTONE_DUST, 2), i(Items.RABBIT_FOOT, 1), i(Items.HONEY_BOTTLE, 1)), List.of(new PotionRecipe.Effect(MagicEffects.FELIX, 3600, 0))));
    private static final Map<String, Item> ITEMS = new LinkedHashMap<>();
    static { for (New n : NEW) ITEMS.put(n.id, MagicItems.item(n.id, p -> new BrewedPotionItem(p.stacksTo(1).component(ModComponents.POTION_ID, n.id).component(DataComponents.CONSUMABLE, Consumables.defaultDrink().build()).usingConvertsTo(Items.GLASS_BOTTLE)))); }
    public static Collection<Item> items() { return ITEMS.values(); }
    public static boolean ours(String id) { return ITEMS.containsKey(id); }

    private record Brew(String recipe, int strikes) {}
    private static final Map<UUID, Brew> BREW = new HashMap<>(); private static final Map<GlobalKey, CompoundTag> POTS = new HashMap<>(); private record GlobalKey(Level l, BlockPos p) {}
    private static final int WRONG = 2, DONE = 3;

    /** One message to the brewer: status as in FH's payload. Strikes are counted here because FH forgets them after a right turn. */
    public static void turned(ServerPlayer p, BlockPos pos, PotionRecipe r, int done, int fault, int status) {
        if (r == null) return; Brew b = BREW.get(p.getUUID()); if (b == null || !b.recipe.equals(r.id()) || done == 0 && fault == 0) b = new Brew(r.id(), 0); if (fault > 0) b = new Brew(r.id(), b.strikes + 1); BREW.put(p.getUUID(), b);
        if (done < r.turns()) return; BREW.remove(p.getUUID()); int rank = Skills.getRank(p, Subject.POTIONS); boolean fine = b.strikes == 0 && rank >= 2;
        CompoundTag t = new CompoundTag(); t.putBoolean("fine", fine); t.putInt("rank", rank); t.putDouble("time", Skills.statFactor(p, "potion", "time") * (fine ? 1.25 : 1)); t.putDouble("heal", Skills.statFactor(p, "potion", "heal") * (fine ? 1.15 : 1)); t.putInt("extra", (int) Math.round(Math.max(0, Skills.statFactor(p, "potion", "bottles") - 1) * 3)); POTS.put(new GlobalKey(p.level(), pos.immutable()), t);
        SagaEvents.POTION_BREWED.invoker().on(p, r.id(), b.strikes); if (fine) { SagaEvents.happened(p, "potion.fine"); Saga.advance(p, "potions/fine"); } Saga.advance(p, "potions/root"); CompoundTag k = Mag.sub(Mag.data(p), "brewed"); k.putBoolean(r.id(), true); Mag.dirty(p); if (k.size() >= 5) Saga.advance(p, "potions/five"); if (r.id().equals("polyjuice_potion")) Saga.advance(p, "potions/polyjuice"); if (r.id().equals("felix_felicis")) Saga.advance(p, "potions/felix");
    }
    public static boolean mayBrew(ServerPlayer p, String id) { for (New n : NEW) if (n.id.equals(id) && Skills.getRank(p, Subject.POTIONS) < n.rank && !p.hasInfiniteMaterials() && !(id.equals("polyjuice_potion") && SagaState.get(p).stage() == Stage.C6_RELICS)) { Mag.say(p, "brew_rank", Component.translatable("magic.hogwarts_saga.rank." + n.rank)); return false; } return true; }
    /** FH fills a bottle from the pot. The first one of an Expert's brew brings the extra bottle. */
    public static ItemStack bottled(Player who, Level l, BlockPos pos, BlockState s, PotionRecipe r, ItemStack bottle) {
        if (l.isClientSide()) return bottle; GlobalKey k = new GlobalKey(l, pos.immutable()); CompoundTag t = POTS.get(k); if (t == null) return bottle; CompoundTag c = t.copy(); c.remove("extra"); if (bottle.getMaxStackSize() == 1 || t.getBooleanOr("fine", false)) mark(bottle, c);
        int extra = t.getIntOr("extra", 0); if (extra > 0 && who instanceof ServerPlayer p) { t.putInt("extra", 0); for (int i = 0; i < extra; i++) Rewards.deliver(p, bottle.copy()); Mag.say(p, "extra_bottle"); }
        if (s.getValue(com.magicwizard.block.CauldronBlock.LEVEL) <= 1) POTS.remove(k); return bottle;
    }
    private static void mark(ItemStack s, CompoundTag c) { s.set(MagicItems.INFO, c); if (c.getBooleanOr("fine", false)) { s.set(DataComponents.ENCHANTMENT_GLINT_OVERRIDE, true); s.set(DataComponents.LORE, new net.minecraft.world.item.component.ItemLore(List.of(Component.translatable("magic.hogwarts_saga.fine")))); } }
    /** Instead of PotionRecipe.apply. */
    public static void drink(PotionRecipe r, LivingEntity who, ItemStack s) {
        if (who instanceof ServerPlayer p && !SagaEvents.ALLOW_DRINK.invoker().on(p, s)) return; CompoundTag t = s.getOrDefault(MagicItems.INFO, new CompoundTag()); double time = t.getDoubleOr("time", 1), heal = t.getDoubleOr("heal", 1);
        boolean poison = who.hasEffect(MobEffects.POISON); if (r.heal() > 0) who.heal((float) (r.heal() * heal)); r.cures().forEach(who::removeEffect); for (var e : r.effects()) who.addEffect(new MobEffectInstance(e.effect(), (int) (e.duration() * time), e.amplifier()));
        if (!(who instanceof ServerPlayer p)) return; if (poison && !who.hasEffect(MobEffects.POISON) && p.getLastDamageSource() != null && p.tickCount - p.getLastHurtByMobTimestamp() < 200) Skills.note(p, Subject.POTIONS, "cure_fight");
        switch (r.id()) { case "polyjuice_potion" -> Disguise.choose(p); case "amortentia" -> { Mag.say(p, "smell." + Math.floorMod(p.getUUID().hashCode(), 8)); } case "felix_felicis" -> { Fx.screen(p, "felix", 100); Mag.say(p, "felix"); } case "veritaserum" -> Mag.say(p, "truth_ready"); case "draught_of_peace" -> { p.removeEffect(MobEffects.DARKNESS); p.removeEffect(MobEffects.SLOWNESS); } default -> {} }
        if (r.id().equals("polyjuice_potion")) Saga.advance(p, "potions/polyjuice");
    }
    /** A healing bottle given to somebody else: use it on them. */
    private static net.minecraft.world.InteractionResult give(ServerPlayer p, LivingEntity t, ItemStack s) {
        PotionRecipe r = PotionRecipes.of(s); if (r == null || r.thrown() || r.heal() <= 0 && r.cures().isEmpty() || !Mag.friend(t, p) || t.getHealth() >= t.getMaxHealth()) return net.minecraft.world.InteractionResult.PASS; float before = t.getHealth(); drink(r, t, s); if (t.getHealth() > before) Skills.note(p, Subject.POTIONS, "heal_friend"); Mag.spend(p, s); Rewards.deliver(p, new ItemStack(Items.GLASS_BOTTLE)); Fx.burst(p.level(), "heal", Mag.mid(t), r.color() | 0xFF000000, 1); return net.minecraft.world.InteractionResult.SUCCESS_SERVER;
    }
    private static final Map<UUID, long[]> BLAST = new HashMap<>();
    public static void init() {
        Map<String, Item> items = PotionRecipesMixin.saga$items(); List<PotionRecipe> all = new ArrayList<>(PotionRecipesMixin.saga$builtIn()); for (New n : NEW) { items.put(n.id, ITEMS.get(n.id)); all.add(new PotionRecipe(n.id, false, n.color, n.stir, n.in, 0, List.of(), n.fx, 0)); } PotionRecipesMixin.saga$setBuiltIn(List.copyOf(all)); PotionRecipesMixin.saga$setRecipes(List.copyOf(all));
        Disguise.init();
        SagaTick.every("magic", "potions", 10, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) { boolean love = p.hasEffect(MagicEffects.AMORTENTIA), calm = p.hasEffect(MagicEffects.PEACE); if (!love && !calm) continue; for (LivingEntity e : Mag.near(p.level(), p.position(), love ? 14 : 10, e -> e instanceof Mob && !Mag.boss(e) && Npcs.idOf(e) == null)) { Mob m = (Mob) e; if (m.getTarget() == p) m.setTarget(null); if (love && m.distanceTo(p) > 2.5) m.getNavigation().moveTo(p, 1.1); } } });
        dev.saga.magic.spell.Guards.shield((p, src, amount) -> {
            if (p.hasEffect(MagicEffects.FELIX) && amount >= p.getHealth()) { p.removeEffect(MagicEffects.FELIX); Fx.screen(p, "felix", 60); Mag.say(p, "felix_saved"); return 0; }
            if (p.hasEffect(MagicEffects.WARMTH) || p.hasEffect(MagicEffects.PEACE)) { if (Mag.nearest(p.level(), p.position(), 12, e -> e instanceof com.magicwizard.entity.DementorEntity) != null && src.is(net.minecraft.world.damagesource.DamageTypes.MAGIC)) return 0.5f; } return 1; });
        net.fabricmc.fabric.api.event.player.UseEntityCallback.EVENT.register((pl, l, h, e, hit) -> pl instanceof ServerPlayer p && e instanceof LivingEntity t && pl.getItemInHand(h).has(ModComponents.POTION_ID) ? give(p, t, pl.getItemInHand(h)) : net.minecraft.world.InteractionResult.PASS);
        SagaEvents.NPC_TALK.register(SagaEvents.STATE, (p, id, npc) -> { if (!p.hasEffect(MagicEffects.TRUTH)) return false; p.removeEffect(MagicEffects.TRUTH); String k = "truth.hogwarts_saga." + (TRUTHS.contains(id) ? id : "other." + p.getRandom().nextInt(4)); Dialogue.open(p, npc, Dialogue.Script.of(List.of(new Dialogue.Line(npc.getDisplayName(), Component.translatable(k), "warm"))), i -> {}); return true; });
        net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents.AFTER_DAMAGE.register((e, src, base, taken, blocked) -> { if (src.getEntity() instanceof ServerPlayer p && src.getDirectEntity() instanceof com.magicwizard.entity.PotionFlaskEntity && e != p) { long now = p.level().getGameTime(); long[] b = BLAST.get(p.getUUID()); if (b != null && b[0] == now && b[1] != e.getId()) Skills.note(p, Subject.POTIONS, "double_blast"); BLAST.put(p.getUUID(), new long[]{now, e.getId()}); } });
    }
    public static final Set<String> TRUTHS = Set.of("dumbledore", "mcgonagall", "snape", "hagrid", "flitwick", "sprout", "hooch", "filch", "luna", "caspian", "ottilie", "crane", "ollivander", "rosmerta", "fred", "george", "lupin", "pomfrey", "sinistra", "umbridge");
    public static void clear() { BREW.clear(); POTS.clear(); BLAST.clear(); }
}
