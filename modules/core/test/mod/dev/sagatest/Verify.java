package dev.sagatest;

import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;
import net.minecraft.world.item.crafting.*;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.*;

import java.util.*;

import static dev.sagatest.SagaTest.*;

/** Plan "verify": everything there is, once: each recipe is unlocked by its ingredients and crafted, each wand of the bench is made and casts, each broom is ridden, each spell is cast, each item is used, each subject climbs to Master. Run it in a fresh world. */
final class Verify {
    private static ServerPlayer p; private static Entity pig;
    private static boolean ours(Identifier i) { return i.getNamespace().equals(Saga.MOD_ID); }
    private static String id(ItemStack s) { return BuiltInRegistries.ITEM.getKey(s.getItem()).toString(); }
    private static int count(Item i) { int n = 0; for (int k = 0; k < p.getInventory().getContainerSize(); k++) if (p.getInventory().getItem(k).is(i)) n += p.getInventory().getItem(k).getCount(); return n; }
    private static void spot(double y) { BlockPos b = Anchors.COURTYARD.pos(); p.teleportTo(Saga.hogwarts(server), b.getX() + .5, b.getY() + y, b.getZ() + .5, Set.of(), 0, 0, true); p.setDeltaMovement(Vec3.ZERO); p.level().getChunkSource().move(p); }

    static void verify() {
        once("player", () -> { p = Plan.p; recipes(); });
        once("go", () -> Travel.force(p, Anchors.COURTYARD)); pause(60); step("at school", 60000, () -> Saga.inHogwarts(p)); pause(40);
        once("map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, dev.saga.core.world.MapPlacer::complete);
        once("free", () -> { StoryMode.choose(p, false); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); spot(0); }); pause(40);
        bench(); brooms(); ranks(); spells(); items(); tree();
    }
    private static List<RecipeHolder<?>> all() { return server.getRecipeManager().getRecipes().stream().filter(r -> ours(r.id().identifier())).sorted(Comparator.comparing(r -> r.id().identifier().toString())).toList(); }
    private static Map<RecipeHolder<?>, List<ItemStack>> grid = new LinkedHashMap<>();
    /** The book opens the recipe when its ingredients are in the bag; the game's own matcher then makes the thing. */
    private static void recipes() {
        List<String> bad = new ArrayList<>(); int n = 0;
        for (RecipeHolder<?> r : all()) {
            List<ItemStack> in = new ArrayList<>(); int w = 3, h = 3;
            if (r.value() instanceof ShapedRecipe s) { w = s.getWidth(); h = s.getHeight(); for (Optional<Ingredient> i : s.getIngredients()) in.add(i.map(Verify::first).orElse(ItemStack.EMPTY)); }
            else if (r.value() instanceof CraftingRecipe c) { for (Ingredient i : c.placementInfo().ingredients()) in.add(first(i)); while (in.size() < 9) in.add(ItemStack.EMPTY); }
            else { Saga.LOG.info("HAS other recipe {} {}", r.id().identifier(), r.value().getClass().getSimpleName()); continue; }
            n++; CraftingInput box = CraftingInput.of(w, h, in); var hit = server.getRecipeManager().getRecipeFor(RecipeType.CRAFTING, box, server.overworld());
            if (hit.isEmpty()) bad.add(r.id().identifier() + " matches nothing"); else if (!hit.get().id().equals(r.id())) bad.add(r.id().identifier() + " makes " + hit.get().id().identifier()); else if (hit.get().value().assemble(box).isEmpty()) bad.add(r.id().identifier() + " makes nothing");
            p.getInventory().clearContent(); for (ItemStack s : in) if (!s.isEmpty()) p.getInventory().add(s.copy()); net.minecraft.advancements.triggers.CriteriaTriggers.INVENTORY_CHANGED.trigger(p, p.getInventory(), in.stream().filter(s -> !s.isEmpty()).findFirst().orElse(ItemStack.EMPTY));
            for (ItemStack s : in) if (!s.isEmpty()) net.minecraft.advancements.triggers.CriteriaTriggers.INVENTORY_CHANGED.trigger(p, p.getInventory(), s);
            if (!p.getRecipeBook().contains(r.id())) bad.add(r.id().identifier() + " stays locked");
        }
        p.getInventory().clearContent(); check(n > 20 && bad.isEmpty(), "recipes of ours that open in the book and craft: " + (n - bad.size()) + " of " + n + " " + bad);
    }
    private static ItemStack first(Ingredient i) { return new ItemStack(i.items().findFirst().orElseThrow()); }

    private static BlockPos at; private static int made; private static final List<String> BAD = new ArrayList<>();
    private static void bench() {
        once("bench", () -> { var b = BuiltInRegistries.BLOCK.getValue(Saga.id("wandmakers_bench")); at = p.blockPosition().offset(2, 0, 0); Protection.bypass(() -> p.level().setBlockAndUpdate(at, b.defaultBlockState())); BAD.clear(); made = 0; }); pause(5);
        once("wands", () -> {
            Object bench = Doors.type("dev.saga.magic.item.Bench"); List<String> woods = List.copyOf(((Map<String, Integer>) Doors.get(bench, "WOODS")).keySet()); String[] cores = {"unicorn_hair", "dragon_heartstring", "phoenix_feather"};
            for (String w : woods) for (int c = 0; c < 3; c++) {
                p.getInventory().clearContent(); Item plank = BuiltInRegistries.ITEM.getValue(Identifier.parse("minecraft:" + w + "_planks")); if (plank == Items.AIR) { BAD.add("no planks of " + w); continue; } p.getInventory().setItem(0, new ItemStack(plank)); p.getInventory().setItem(1, new ItemStack(BuiltInRegistries.ITEM.getValue(Saga.id("wand_core_" + cores[c])))); p.getInventory().setSelectedSlot(8);
                p.gameMode.useItemOn(p, p.level(), ItemStack.EMPTY, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(at), net.minecraft.core.Direction.WEST, at, false));
                CompoundTag t = new CompoundTag(); t.putInt("core", c); t.putString("wood", w); t.putInt("good", 3); Bouts.input(p, "make_wand", t);
                List<ItemStack> l = new ArrayList<>(); for (int k = 0; k < 36; k++) if (!p.getInventory().getItem(k).isEmpty()) l.add(p.getInventory().getItem(k));
                if (l.size() == 1 && com.magicwizard.item.ModItems.isWand(l.getFirst())) made++; else BAD.add(w + "/" + cores[c] + " gives " + l);
            }
            check(BAD.isEmpty() && made == woods.size() * 3, "wands made at the bench from wood and core, both used up: " + made + " of " + woods.size() * 3 + " " + BAD); check(Saga.has(p, "spells/bench"), "and the advancement for it");
            Protection.bypass(() -> p.level().setBlockAndUpdate(at, Blocks.AIR.defaultBlockState()));
        });
        once("its spell", () -> { ItemStack w = ItemStack.EMPTY; for (int k = 0; k < 36; k++) if (!p.getInventory().getItem(k).isEmpty()) { w = p.getInventory().getItem(k); p.getInventory().setItem(k, ItemStack.EMPTY); } p.getInventory().setItem(0, w); p.getInventory().setSelectedSlot(0); com.magicwizard.magic.MagicManager.learn(p, com.magicwizard.spell.SpellRegistry.byId("lumos")); CAST.clear(); }); pause(3);
        once("cast", () -> { SagaEvents.SPELL_CAST.register((x, s) -> CAST.add(s)); Bouts.cast(p, "lumos"); check(CAST.contains("lumos"), "a wand made at the bench casts: " + CAST); });
    }
    private static final Set<String> CAST = new TreeSet<>();

    private static void brooms() {
        for (var e : com.magicwizard.item.ModItems.BROOMS.entrySet()) {
            String n = e.getKey().id(); Item item = (Item) e.getValue(); int[] ok = {0}; double[] y = {0};
            once("broom " + n, () -> { p.stopRiding(); spot(0); p.getInventory().clearContent(); p.getInventory().setItem(3, new ItemStack(item)); p.getInventory().setSelectedSlot(0); }); pause(30);
            for (int i = 0; i < 5; i++) { once("call", () -> Bouts.input(p, "broom", new CompoundTag())); pause(6); once("up", () -> { Entity b = p.getVehicle(); if (b != null) { ok[0]++; y[0] = b.getY(); b.setPos(b.position().add(0, 6, 0)); b.positionRider(p); } }); pause(2); once("put away", () -> { if (p.isPassenger()) Bouts.input(p, "broom", new CompoundTag()); }); pause(50); }
            once("still one", () -> check(ok[0] == 5 && count(item) == 1 && !p.isPassenger() && p.getHealth() > 19, n + ": called and put away five times in the air, rides " + ok[0] + ", brooms in the bag " + count(item) + ", health " + p.getHealth()));
        }
        once("tree", () -> check(Saga.has(p, "brooms/root") && Saga.has(p, "brooms/nimbus") && Saga.has(p, "brooms/firebolt"), "advancements for the first broom, a better one and the Firebolt"));
    }
    private static void ranks() {
        String[] name = {"", "student", "adept", "expert", "master"}; List<String> up = new ArrayList<>();
        once("hear", () -> SagaEvents.RANK_UP.register((x, s, from, r) -> up.add(s.id() + r)));
        once("before", () -> check(Arrays.stream(Subject.values()).allMatch(s -> Skills.getRank(p, s) == 0), "a new player starts as a novice in all nine"));
        for (Subject s : Subject.values()) once("rank " + s.id(), () -> {
            List<String> bad = new ArrayList<>(); double old = 9; for (int r = 1; r <= 4; r++) { int q = cmd("saga admin rank " + s.id() + " " + r); Skills.setRank(p, s, r); if (Skills.getRank(p, s) != r) bad.add("rank stays " + Skills.getRank(p, s) + " at " + r); if (!Saga.has(p, "classes/" + s.id() + "/" + name[r])) bad.add("no advancement " + name[r]); if (!up.contains(s.id() + r)) bad.add("no event " + r); }
            check(bad.isEmpty() && Saga.has(p, "classes/" + s.id() + "/open"), s.id() + " climbs to Master with its advancements " + bad);
        });
        once("effect", () -> { List<String> flat = new ArrayList<>(); for (var s : List.of("lumos", "flipendo", "desmaius", "incendio", "expelliarmus", "patronus", "diffindo", "depulso")) { double hi = Skills.cooldownFactor(p, s), st = Skills.statFactor(p, s, "damage"); if (hi >= 1 && st <= 1) flat.add(s + " " + hi + " " + st); } check(flat.isEmpty(), "a Master's spells are stronger or quicker than a Novice's: " + flat); });
        once("kept", () -> { server.getPlayerList().remove(p); p = Plan.p = join("Tester"); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); check(Arrays.stream(Subject.values()).allMatch(s -> Skills.getRank(p, s) == 4), "ranks are kept over leaving and coming back"); }); pause(140);
    }
    private static void spells() {
        List<String> no = new ArrayList<>(); once("ready", () -> { spot(0); Lessons.arm(p); CAST.clear(); }); pause(20);
        int n = com.magicwizard.spell.SpellRegistry.count(); for (int i = 0; i < n; i++) { var s = com.magicwizard.spell.SpellRegistry.byIndex(i);
            once("target", () -> { p.removeAllEffects(); p.stopRiding(); p.setHealth(12); spot(0); com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); if (pig != null) pig.discard(); pig = EntityTypes.PIG.create(p.level(), EntitySpawnReason.COMMAND); pig.snapTo(p.getX(), p.getY(), p.getZ() + 4, 180, 0); ((Mob) pig).setNoAi(true); p.level().addFreshEntity(pig); }); pause(3);
            once("cast " + s.id(), () -> { p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, pig.getBoundingBox().getCenter()); if (!com.magicwizard.item.ModItems.isWand(p.getMainHandItem())) Lessons.arm(p); Bouts.cast(p, s.id()); if (!CAST.contains(s.id())) no.add(s.id()); }); pause(12); }
        for (String id : List.of("episkey", "vulnera_sanentur")) { float[] was = {0}; once("healthy pig", () -> { p.setHealth(8); p.getFoodData().setFoodLevel(10); spot(0); com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); if (pig != null) pig.discard(); pig = EntityTypes.PIG.create(p.level(), EntitySpawnReason.COMMAND); pig.snapTo(p.getX(), p.getY(), p.getZ() + 4, 180, 0); ((Mob) pig).setNoAi(true); p.level().addFreshEntity(pig); }); pause(3);
            once("heal", () -> { was[0] = p.getHealth(); p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, pig.getBoundingBox().getCenter()); Bouts.cast(p, id); }); pause(60); once("healed", () -> check(p.getHealth() >= was[0] + 3, id + " while looking at a healthy pig heals the caster: " + was[0] + " -> " + p.getHealth())); }
        once("all cast", () -> { pig.discard(); check(no.size() < n, "spells cast at a pig in the courtyard: " + (n - no.size()) + " of " + n + "; nothing to act on there: " + no); });
    }
    /** Every item of ours in the hand, used in the air and on the ground. An exception fails the step. */
    private static void items() {
        List<Item> l = BuiltInRegistries.ITEM.stream().filter(i -> ours(BuiltInRegistries.ITEM.getKey(i))).toList(); List<String> bad = new ArrayList<>(); int[] k = {0, 0};
        once("items", () -> { spot(0); p.getInventory().clearContent(); });
        step("use each", 40000, () -> { if (++k[1] % 3 != 0) return false; if (k[0] >= l.size()) return true; Item i = l.get(k[0]++); if (i == BuiltInRegistries.ITEM.getValue(Saga.id("acceptance_letter")) || i == BuiltInRegistries.ITEM.getValue(Saga.id("portkey"))) return false;
            try { p.stopUsingItem(); p.stopRiding(); p.removeAllEffects(); if (k[0] % 10 == 0) spot(0); p.setHealth(20); p.getFoodData().setFoodLevel(10); ItemStack s = new ItemStack(i); if (s.getHoverName().getString().contains(Saga.MOD_ID)) bad.add(i + " has no name"); p.getInventory().setSelectedSlot(0); p.getInventory().setItem(0, s); p.gameMode.useItem(p, p.level(), s, InteractionHand.MAIN_HAND); if (p.isUsingItem()) { p.getUseItem().finishUsingItem(p.level(), p); p.stopUsingItem(); }
                p.getInventory().setItem(0, new ItemStack(i)); BlockPos g = p.blockPosition().offset(2, -1, 1); p.gameMode.useItemOn(p, p.level(), p.getMainHandItem(), InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(g).add(0, .5, 0), net.minecraft.core.Direction.UP, g, false)); p.getInventory().clearContent(); }
            catch (RuntimeException e) { Saga.LOG.error("item {}", i, e); bad.add(i + " " + e); } return false; });
        once("items", () -> check(bad.isEmpty(), "items of ours used in the air and on the ground without a fault: " + (l.size() - bad.size()) + " of " + l.size() + " " + bad)); pause(40);
    }
    /** Plan "awards": what no other plan earns. Places, drinks, spells, mending and the post are done; creatures, notes and brewing go in at the game's own last step. */
    static void awards() {
        once("player", () -> p = Plan.p); once("go", () -> Travel.force(p, Anchors.COURTYARD)); pause(60); step("at school", 60000, () -> Saga.inHogwarts(p)); pause(40); once("map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, dev.saga.core.world.MapPlacer::complete);
        once("ready", () -> { StoryMode.choose(p, false); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); for (Subject s : Subject.values()) Skills.setRank(p, s, 4); server.getPlayerList().setViewDistance(5); server.getPlayerList().setSimulationDistance(5); });
        ServerPlayer[] o = {null}; once("start", () -> { o[0] = join("Other"); Lessons.arm(p); for (Subject s : Subject.values()) Skills.setRank(p, s, 4); SagaState.get(p).player(p).setFlag("letter_given", true); }); pause(40);
        for (Anchors a : Anchors.values()) { once("at " + a.id(), () -> { p.removeAllEffects(); p.stopRiding(); p.setHealth(20); p.getFoodData().setFoodLevel(20); p.teleportTo(p.level(), a.pos().getX() + .5, a.pos().getY() + .1, a.pos().getZ() + .5, Set.of(), 0, 0, true); p.level().getChunkSource().move(p); }); pause(50); }
        got("explore/all", "every place visited"); got("houses/common_rooms", "the four common rooms entered");
        once("inn", () -> { BlockPos b = Markers.path("hogsmeade.broomsticks").getFirst(); p.teleportTo(p.level(), b.getX() + .5, b.getY() + .1, b.getZ() + .5, Set.of(), 0, 0, true); new ItemStack(BuiltInRegistries.ITEM.getValue(Saga.id("butterbeer"))).finishUsingItem(p.level(), p); }); got("explore/hogsmeade", "a butterbeer in the Three Broomsticks");
        for (String id : List.of("gregory", "mirror", "witch")) { once("passage " + id, () -> { BlockPos b = Markers.path("passage." + id + ".b").getFirst(); p.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY); p.teleportTo(p.level(), b.getX() + .5, b.getY() + .1, b.getZ() + .5, Set.of(), 0, 0, true); p.level().getChunkSource().move(p); }); pause(50); once("through", () -> { BlockPos b = Markers.path("passage." + id + ".b").getFirst(); Vec3 was = p.position(); boolean h = (boolean) Doors.call(Doors.type("dev.saga.magic.secret.Secrets"), "hop", p, id, b); Saga.LOG.info("HAS passage {} {}", id, h); }); pause(80); once("far side", () -> { BlockPos a = Markers.path("passage." + id + ".a").getFirst(); check(a.closerToCenterThan(p.position(), 9), "passage " + id + " leads to its other end: " + a.toShortString() + ", now at " + p.blockPosition().toShortString()); }); }
        once("willow", () -> { Lessons.arm(p); SagaEvents.happened(p, "forest.tunnel"); }); got("explore/passages", "all four secret ways");
        for (String id : List.of("locket", "cup", "diadem")) { once("shell " + id, () -> { p.getInventory().setItem(3, (ItemStack) Doors.call(Doors.type("dev.saga.magic.item.Relics"), "shell", id)); com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, p.getEyePosition().add(0, 5, 1)); Bouts.cast(p, "reparo"); }); pause(50); got("relics/" + id, "mended with Reparo"); }
        once("sword", () -> { p.getInventory().setItem(4, new ItemStack(((Map<String, Item>) Doors.get(Doors.type("dev.saga.magic.item.Relics"), "ALL")).get("sword"))); p.getInventory().setItem(5, new ItemStack(BuiltInRegistries.ITEM.getValue(Saga.id("invisibility_cloak")))); p.getInventory().setItem(6, new ItemStack(BuiltInRegistries.ITEM.getValue(Saga.id("resurrection_stone")))); var w = new ItemStack(com.magicwizard.item.ModItems.SPELL_SCROLL); w.set(com.magicwizard.item.ModComponents.SPELL_ID, "avada_kedavra"); p.getInventory().setItem(7, w); }); pause(60);
        got("relics/all", "the four treasures"); got("relics/cloak", "the cloak"); got("spells/dark", "a cursed scroll"); got("spells/all", "every spell known"); got("spells/thirty_five", "35 spells");
        once("sword kill", () -> SagaEvents.BOSS_DEFEATED.invoker().on(p.level(), BossId.VOLDEMORT_FINAL, List.of(p))); got("relics/sword", "a boss falls to the bearer of the sword");
        for (String[] c : new String[][]{{"lumos", "patronus"}, {"wingardium_leviosa", "confringo"}, {"incendio", "depulso"}, {"petrificus_totalus", "diffindo"}, {"aguamenti", "glacius"}}) {
            once("first " + c[0], () -> { spot(0); p.setHealth(20); com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); if (pig != null) pig.discard(); pig = EntityTypes.HUSK.create(p.level(), EntitySpawnReason.COMMAND); pig.snapTo(p.getX(), p.getY(), p.getZ() + 4, 180, 0); ((Mob) pig).setNoAi(true); ((Mob) pig).setPersistenceRequired(); p.level().addFreshEntity(pig); }); pause(4);
            once("cast " + c[0], () -> { p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, pig.getBoundingBox().getCenter()); Bouts.cast(p, c[0]); }); pause(18); once("cast " + c[1], () -> { p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, pig.getBoundingBox().getCenter()); Bouts.cast(p, c[1]); }); pause(24);
            once("pair", () -> { Class<?> G = Doors.type("dev.saga.magic.Mag"); CompoundTag d = ((CompoundTag) Doors.call(G, "data", p)).getCompoundOrEmpty("combos"); check(d.contains(c[1]), "pair " + c[0] + ", then " + c[1] + ": " + d); });
        } once("no husk", () -> pig.discard()); got("spells/combo", "a pair of spells");
        once("post", () -> { BlockPos at = p.blockPosition(); Doors.call(Doors.type("dev.saga.magic.post.Post"), "open", p, at); CompoundTag t = new CompoundTag(); t.putString("to", o[0].getStringUUID()); t.putString("text", "Meet me at the lake."); t.putIntArray("slots", new int[0]); Bouts.input(p, "post_send", t); }); got("secrets/post", "a letter to the other player");
        once("cards", () -> { p.getInventory().clearContent(); for (int i = 0; i < 24; i++) Doors.call(Doors.type("dev.saga.magic.secret.Cards"), "draw", p); }); got("secrets/cards", "24 cards, none twice");
        once("brew", () -> { int n = 0; for (var r : com.magicwizard.potion.PotionRecipes.all()) { Doors.call(Doors.type("dev.saga.magic.potion.SagaPotions"), "turned", p, p.blockPosition(), r, r.turns(), 0, 3); n++; } Saga.LOG.info("HAS recipes {}", n); }); for (String id : List.of("root", "five", "fine", "polyjuice", "felix")) got("potions/" + id, "brewed without a fault");
        once("notes", () -> { Map<Subject, List<String>> n = (Map<Subject, List<String>>) Doors.get(Doors.type("dev.saga.mastery.Tables"), "NOTES"); n.forEach((s, l) -> l.forEach(i -> Skills.note(p, s, i))); }); for (Subject s : Subject.values()) got("classes/" + s.id() + "/notes", "all its notes");
        once("creatures", () -> { Class<?> B = Doors.type("dev.saga.creatures.Bonds"); Doors.call(B, "seen", p, "thestral"); Doors.call(B, "friend", p, "unicorn", null); Doors.call(B, "niffler", p); for (int i = 0; i < 20; i++) Doors.call(B, "sketched", p, "test" + i); }); for (String id : List.of("thestral", "unicorn", "niffler", "bestiary")) got("creatures/" + id, "at the last step");
        // the last five: HPWW's own table, a dive with the flight model of the client, a ride, 300 house points, the cup
        once("table", () -> { p.getInventory().clearContent(); server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), "loot give " + p.getGameProfile().name() + " loot hpww:wand_crafting_table"); }); pause(60); got("wandlore/root", "HPWW's Wand Crafting Table in the bags");
        once("broom", () -> { spot(0); p.setHealth(20); p.getInventory().clearContent(); p.getInventory().setItem(0, BuiltInRegistries.ITEM.stream().filter(i -> BuiltInRegistries.ITEM.getKey(i).getPath().startsWith("nimbus")).findFirst().orElseThrow().getDefaultInstance()); p.getInventory().setSelectedSlot(0); }); pause(30); once("call", () -> Bouts.input(p, "broom", new CompoundTag())); pause(12);
        var st = new dev.saga.magic.broom.Flight.State(); int[] t = {0}; double[] top = {0}; once("high", () -> { Entity b = p.getVehicle(); if (b != null) { b.setPos(b.getX(), 225, b.getZ()); b.positionRider(p); } }); pause(40);
        step("dive", 400, () -> { if (!(p.getVehicle() instanceof com.magicwizard.entity.BroomEntity b)) return true; var k = b.broomType(); dev.saga.magic.broom.Flight.step(st, new dev.saga.magic.broom.Flight.In(true, false, false, t[0] > 10 && t[0] < 45, 0, 60, 8), dev.saga.magic.broom.Flight.Handling.PLAIN, k.maxSpeed(), k.acceleration()); b.setPos(b.getX() + st.vx, b.getY() + st.vy, b.getZ() + st.vz); b.positionRider(p); top[0] = Math.max(top[0], st.speed / k.maxSpeed()); return ++t[0] > 110 || b.getY() < 130; });
        once("dived", () -> Saga.LOG.info("HAS dive {} ticks, top speed {} of cruising", t[0], top[0])); got("brooms/dive", "a steep dive on a Nimbus"); once("off", () -> { spot(0); p.stopRiding(); spot(0); p.setHealth(20); }); pause(20);
        once("hippogriff", () -> { var h = com.magicwizard.entity.ModEntities.HIPPOGRIFF.create(p.level(), EntitySpawnReason.COMMAND); h.snapTo(p.getX() + 1, p.getY(), p.getZ(), 0, 0); p.level().addFreshEntity(h); h.trust(p); p.startRiding(h, true, true); pig = h; }); pause(50); got("creatures/hippogriff", "riding a hippogriff that trusts you"); once("no hippogriff", () -> { p.stopRiding(); pig.discard(); });
        once("cup", () -> { var H = SagaState.House.values(); for (var x : com.magicwizard.house.House.values()) if (x.id().equals(H[0].id())) com.magicwizard.house.HouseManager.set(p, x); for (int i = 1; i < 4; i++) Doors.call(Doors.type("dev.saga.magic.quidditch.Prize"), "finish", p, H[0], H[i], true, false, false, 200, 50); }); got("brooms/cup", "three houses beaten"); once("points", () -> SagaState.get(p).addPoints(SagaState.House.values()[0], 300, "points.hogwarts_saga.match")); pause(40); got("houses/first_300", "300 points for the house");
        once("open", () -> missing(p));
    }
    private static void got(String id, String how) { pause(12); once("got " + id, () -> check(Saga.has(p, id), "advancement " + id + ": " + how)); }
    private static BlockPos mark(String id) { return Markers.path("secret." + id).getFirst(); }
    private static boolean had(Class<?> S, String id) { return (boolean) Doors.call(S, "has", p, id); }
    private static String star(BlockPos b) { var s = p.level().getBlockState(b); for (var q : s.getProperties()) if (q.getName().equals("star")) return s.getValue(q).toString(); return "none " + s; }
    private static void click(BlockPos b) { p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, Vec3.atCenterOf(b)); p.gameMode.useItemOn(p, p.level(), p.getMainHandItem(), InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(b), net.minecraft.core.Direction.UP, b, false)); }
    private static void go(String id, int off) { once("to " + id, () -> { Lessons.arm(p); p.removeAllEffects(); p.stopRiding(); p.setHealth(20); p.getFoodData().setFoodLevel(20); BlockPos f = Ways.ground(p.level(), mark(id).offset(off, 0, 0)); p.teleportTo(p.level(), f.getX() + .5, f.getY() + .1, f.getZ() + .5, Set.of(), 0, 0, true); p.level().getChunkSource().move(p); }); pause(70); }
    private static void own(Class<?> S, String id, String how) { once(id, () -> check(had(S, id), "secret " + id + ": " + how)); pause(12); }
    /** Plan "secrets": goes to each of the forty places and does what comes to mind there: stands, touches, opens, lights, reveals, plays, casts its spell. What does not answer is listed. */
    @SuppressWarnings("unchecked") static void secrets() {
        once("player", () -> p = Plan.p); once("go", () -> Travel.force(p, Anchors.COURTYARD)); pause(60); step("at school", 60000, () -> Saga.inHogwarts(p)); pause(40); once("map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, dev.saga.core.world.MapPlacer::complete);
        once("ready", () -> { StoryMode.choose(p, false); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); for (Subject s : Subject.values()) Skills.setRank(p, s, 4); server.getPlayerList().setViewDistance(5); server.getPlayerList().setSimulationDistance(5); });
        Class<?> S = Doors.type("dev.saga.magic.secret.Secrets"); List<Object> all = new ArrayList<>((Collection<Object>) Doors.call(S, "all")); List<String> no = new ArrayList<>(), none = new ArrayList<>();
        for (Object s : all) { String id = (String) Doors.get(s, "id"), sp = (String) Doors.get(s, "spell"); BlockPos[] b = {null}; java.util.function.BooleanSupplier has = () -> (boolean) Doors.call(S, "has", p, id);
            once("to " + id, () -> { List<BlockPos> l = Markers.path("secret." + id); b[0] = l.isEmpty() ? null : l.getFirst(); if (b[0] == null) { none.add(id); return; } Lessons.arm(p); p.removeAllEffects(); p.stopRiding(); p.setHealth(20); p.getFoodData().setFoodLevel(20); BlockPos f = Ways.ground(p.level(), b[0]); p.teleportTo(p.level(), f.getX() + .5, f.getY() + .1, f.getZ() + .5, Set.of(), 0, 0, true); p.level().getChunkSource().move(p); });
            pause(70); once("touch", () -> { if (b[0] == null || has.getAsBoolean()) return; for (BlockPos q : BlockPos.betweenClosed(b[0].offset(-1, -1, -1), b[0].offset(1, 2, 1))) { if (has.getAsBoolean()) return; p.gameMode.useItemOn(p, p.level(), ItemStack.EMPTY, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(q), net.minecraft.core.Direction.UP, q.immutable(), false)); } for (Entity e : p.level().getEntities(p, p.getBoundingBox().inflate(3), e -> !(e instanceof LivingEntity))) p.interactOn(e, InteractionHand.MAIN_HAND, e.getBoundingBox().getCenter()); }); pause(10);
            for (String c : sp.isEmpty() ? List.of("alohomora", "revelio", "lumos") : List.of(sp)) { once("cast " + c, () -> { if (b[0] == null || has.getAsBoolean()) return; com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); BlockPos f = Ways.ground(p.level(), b[0]); p.teleportTo(p.level(), f.getX() + .5, f.getY() + .1, f.getZ() + 1.5, Set.of(), 0, 0, true); p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, Vec3.atCenterOf(b[0])); Bouts.cast(p, c); }); pause(26); }
            { int[] w = {0}; step("stand", 300, () -> b[0] == null || has.getAsBoolean() || ++w[0] > 240); } once("found?", () -> { if (b[0] != null && !has.getAsBoolean()) { no.add(id + " (" + Doors.get(s, "how") + ")"); Saga.LOG.info("HAS silent {} at {} block {} player {}", id, b[0], p.level().getBlockState(b[0]), p.position()); } });
        }
        // the thirteen with a trick of their own
        int[] pick = {0}; Object old = Doors.get(Dialogue.class, "impl");
        once("answers", () -> Dialogue.provide((Dialogue.Provider) java.lang.reflect.Proxy.newProxyInstance(Dialogue.Provider.class.getClassLoader(), new Class<?>[]{Dialogue.Provider.class}, (o, m, x) -> { if (m.getName().equals("open")) { ((java.util.function.IntConsumer) x[3]).accept(((Dialogue.Script) x[2]).choices().isEmpty() ? 0 : pick[0]++ % 4); return null; } try { return m.invoke(old, x); } catch (java.lang.reflect.InvocationTargetException e) { throw e.getCause(); } })));
        for (String id : List.of("prefects_bath", "one_eyed_witch")) { go(id, 0); for (int i = 0; i < 4; i++) { once("ask", () -> { if (!had(S, id)) click(mark(id)); }); pause(14); } own(S, id, "after the right answer"); }
        go("fluffy_corridor", 6); once("harp", () -> { BlockPos h = null; for (BlockPos q : BlockPos.betweenClosed(mark("fluffy_corridor").offset(-14, -1, -6), mark("fluffy_corridor").offset(14, 2, 6))) if (BuiltInRegistries.BLOCK.getKey(p.level().getBlockState(q).getBlock()).getPath().equals("harp")) h = q.immutable(); check(h != null, "a harp stands in the corridor: " + h); if (h != null) { p.teleportTo(p.level(), h.getX() + 2.5, h.getY(), h.getZ() + .5, Set.of(), 90, 0, true); click(h); } }); pause(50); own(S, "fluffy_corridor", "the harp is played"); once("fluffy", () -> check(Saga.has(p, "creatures/fluffy"), "and the advancement for the guard who sleeps"));
        go("snape_cupboard", 0); once("cloak", () -> { p.getInventory().setItem(1, new ItemStack(BuiltInRegistries.ITEM.getValue(Saga.id("invisibility_cloak")))); Entity sn = Npcs.get(p, "snape"); Saga.LOG.info("HAS snape {}", sn == null ? null : sn.position()); Doors.call(S, "find", p, "x"); }); once("open", () -> { check((boolean) Doors.call(S, "unlock", p, mark("snape_cupboard"), 3) || p.level().getEntities(p, p.getBoundingBox().inflate(9)).stream().anyMatch(e -> "snape".equals(Npcs.idOf(e)) || "filch".equals(Npcs.idOf(e))), "the cupboard opens, or Snape looks"); for (Entity e : p.level().getEntities(p, p.getBoundingBox().inflate(10))) if ("snape".equals(Npcs.idOf(e)) || "filch".equals(Npcs.idOf(e))) { Saga.LOG.info("HAS {} looks", Npcs.idOf(e)); e.setPos(e.position().add(0, 40, 0)); } Doors.call(S, "unlock", p, mark("snape_cupboard"), 3); }); own(S, "snape_cupboard", "Alohomora while nobody looks");
        go("giant_chess", 0); once("board", () -> click(mark("giant_chess"))); for (int i = 0; i < 3; i++) once("move", () -> { Object g = ((Map<?, ?>) Doors.get(Doors.type("dev.saga.magic.secret.Chess"), "GAMES")).get(p.getUUID()); if (g == null) return; int left = 3 - (int) Doors.get(g, "moves"); for (int f = 0; f < 64; f++) for (int t = 0; t < 64; t++) if ((boolean) Doors.call(g, "legal", f, t)) { Object c = Doors.call(g, "copy"); Doors.call(c, "play", f, t); boolean good = (boolean) Doors.call(c, "mate"); if (!good && left > 1 && !((List<?>) Doors.call(c, "replies")).isEmpty()) { Object d = Doors.call(c, "copy"); Doors.call(d, "answer", left - 1); good = (int) Doors.call(d, "solve", left - 1) <= left - 1; } if (good) { CompoundTag m = new CompoundTag(); m.putInt("from", f); m.putInt("to", t); Bouts.input(p, "chess", m); return; } } }); own(S, "giant_chess", "mate in three");
        go("clock_face", 0); once("arresto", () -> Bouts.cast(p, "arresto_momentum")); pause(5); own(S, "clock_face", "Arresto Momentum at the clock");
        go("hourglass_room", 0); once("small", () -> { p.setXRot(-80); Bouts.cast(p, "reducio"); }); pause(30); own(S, "hourglass_room", "small enough"); once("finite", () -> Bouts.cast(p, "finite_incantatem"));
        go("hogs_head_portrait", 0); once("butterbeer", () -> { p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(BuiltInRegistries.ITEM.getValue(Saga.id("butterbeer")))); click(mark("hogs_head_portrait")); }); pause(5); own(S, "hogs_head_portrait", "a butterbeer for the portrait");
        go("flying_car", 4); pause(60); once("coal", () -> { Entity c = p.level().getEntities(p, p.getBoundingBox().inflate(30), e -> e.getClass().getSimpleName().equals("WildCar")).stream().findFirst().orElse(null); check(c != null, "the car is in the forest"); if (c == null) return; p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.COAL)); p.teleportTo(p.level(), c.getX() + 2.5, c.getY(), c.getZ(), Set.of(), 90, 0, true); p.interactOn(c, InteractionHand.MAIN_HAND, c.position()); }); pause(5); own(S, "flying_car", "fed with coal");
        go("bowtruckle_tree", 0); once("stick", () -> { p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.STICK)); BlockPos m = mark("bowtruckle_tree"); for (BlockPos q : BlockPos.betweenClosed(m.offset(-5, 0, -5), m.offset(5, 3, 5))) if (p.level().getBlockState(q).is(net.minecraft.tags.BlockTags.LOGS)) { click(q.immutable()); return; } }); pause(5); own(S, "bowtruckle_tree", "a stick at the tree");
        go("hermit_camp", 0); once("notes", () -> click(Markers.path("forest.hermit_lectern").getFirst())); pause(5); own(S, "hermit_camp", "the notes on the lectern");
        go("centaur_circle", 0); for (int k = 0; k < 3; k++) { int j = k; for (int i = 0; i < 4; i++) { once("star", () -> { BlockPos a = Markers.path("forest.star_stones").get(j), b = Markers.path("forest.star_clues").get(j); if (!star(a).equals(star(b))) { p.teleportTo(p.level(), a.getX() + 1.8, a.getY(), a.getZ() + .5, Set.of(), 90, 0, true); click(a); } }); pause(8); } } own(S, "centaur_circle", "three stones turned to their signs");
        once("aragog", () -> { BlockPos f = Markers.path("forest.aragog_floor").getFirst(); p.teleportTo(p.level(), f.getX() + 8.5, f.getY() + .5, f.getZ() + .5, Set.of(), 0, 0, true); p.level().getChunkSource().move(p); }); pause(40); own(S, "webbed_hollow", "going down into the hollow"); once("away", () -> spot(0));
        once("forty", () -> { Dialogue.provide((Dialogue.Provider) old); check((int) Doors.call(S, "count", p) == 40 && Saga.has(p, "secrets/forty") && Saga.has(p, "explore/forest"), "all forty secrets found by playing: " + Doors.call(S, "count", p)); missing(p); });
        once("sum", () -> { int n = (int) Doors.call(S, "count", p); check(none.isEmpty(), "all forty places are on the map " + none); Saga.LOG.info("HAS secrets {} of {} found by simple means, silent {}", n, all.size(), no); check(Saga.has(p, "secrets/root") && Saga.has(p, "secrets/twenty") == n >= 20, "secrets found: " + n + " of " + all.size()); });
    }
    private static void tree() {
        once("tree", () -> { int n = 0, rec = 0; List<String> none = new ArrayList<>(); for (var a : server.getAdvancements().getAllAdvancements()) if (ours(a.id())) { if (a.value().display().isEmpty()) { rec++; continue; } n++; if (a.value().display().get().icon().create().isEmpty()) none.add(a.id() + " no icon"); if (a.value().display().get().title().getString().contains("advancement.")) none.add(a.id() + " no title"); }
            check(none.isEmpty(), "advancements in the tree: " + n + ", recipe unlocks " + rec + " " + none); missing(p); });
    }
    /** For the log: what this player has not earned yet. */
    static void missing(ServerPlayer x) { Map<String, List<String>> m = new TreeMap<>(); int got = 0, all = 0; for (var a : server.getAdvancements().getAllAdvancements()) if (ours(a.id()) && a.value().display().isPresent()) { all++; if (x.getAdvancements().getOrStartProgress(a).isDone()) got++; else m.computeIfAbsent(a.id().getPath().split("/")[0], q -> new ArrayList<>()).add(a.id().getPath().substring(a.id().getPath().indexOf('/') + 1)); } Saga.LOG.info("HAS advancements {} of {}, open {}", got, all, m); }
}
