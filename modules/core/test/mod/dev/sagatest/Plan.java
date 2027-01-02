package dev.sagatest;

import com.mojang.brigadier.exceptions.CommandSyntaxException;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;

import static dev.sagatest.SagaTest.*;

/** What core promises, checked in a running server. -Dsagatest.plan=all or one of the names below. */
final class Plan {
    static ServerPlayer p, q;
    static Vec3 home;
    static final boolean HPWW = net.fabricmc.loader.api.FabricLoader.getInstance().isModLoaded("mr_harry_potterwizardingworld");
    static ServerLevel school() { return Saga.hogwarts(server); }
    static int score(ServerPlayer x, String o) { var ob = server.getScoreboard().getObjective(o); var s = ob == null ? null : server.getScoreboard().getPlayerScoreInfo(x, ob); return s == null ? -99 : s.value(); }
    static int count(ServerPlayer x, Identifier model) { return (int) IntStream.range(0, x.getInventory().getContainerSize()).filter(i -> model.equals(x.getInventory().getItem(i).get(DataComponents.ITEM_MODEL))).count(); }
    static Identifier hp(String s) { return Identifier.parse(s); }
    static int has(ServerPlayer x, String id) { int n = 0; for (int i = 0; i < x.getInventory().getContainerSize(); i++) { ItemStack s = x.getInventory().getItem(i); if (BuiltInRegistries.ITEM.getKey(s.getItem()).toString().equals(id)) n += s.getCount(); } return n; }

    static void plan(String which) {
        boolean all = which.equals("all");
        once("start", () -> { check(school() != null, "the dimension exists"); home = new Vec3(server.getRespawnData().pos().getX() + 3.25, 0, server.getRespawnData().pos().getZ() + 4.75); });
        pause(5);
        if (which.equals("net")) { net(); return; }
        once("join", () -> { p = join("Tester"); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); });
        pause(130);
        if (which.equals("resume")) { resume(); return; }
        if (which.equals("debug")) { once("debug", () -> { Saga.LOG.info("HAS joined {} wheel {} recipe {} known {}", score(p, "Joined"), score(p, "SpellWheelStatus"), cmd("recipe give Tester hpww:unicorn_hair"), p.getRecipeBook().contains(net.minecraft.resources.ResourceKey.create(Registries.RECIPE, hp("hpww:unicorn_hair")))); }); return; }
        if (all || which.equals("letter")) letter();
        if (all || which.equals("hpww")) { if (HPWW) hpww(); else Saga.LOG.info("HPWW is not installed: its part is skipped"); }
        if (all || which.equals("tab")) tab();
        if (all || which.equals("travel")) travel();
        if (all || which.equals("state")) state();
        if (all || which.equals("safety")) safety();
        if (which.equals("cut")) cut();
        if (which.equals("update")) update();
        if (which.equals("speed")) speed();
        if (which.equals("friends")) Friends.friends();
        if (which.equals("friends2")) Friends.friends2();
        if (which.equals("crowd")) Friends.crowd();
        if (which.equals("doors")) Doors.doors();
        if (which.startsWith("boss")) Bouts.bouts(which);
        if (which.startsWith("lessons")) Lessons.lessons(which);
        if (which.startsWith("story")) Tale.story(which);
        if (which.equals("deeds")) Deeds.deeds();
        if (which.equals("verify")) Verify.verify();
        if (which.equals("secrets")) Verify.secrets();
        if (which.equals("awards")) Verify.awards();
        if (which.startsWith("quests")) Tale.quests(which);
        once("advancements", () -> { if (p != null && server.getPlayerList().getPlayers().contains(p)) Verify.missing(p); });
    }

    static void letter() {
        once("letter", () -> {
            check(has(p, "hogwarts_saga:acceptance_letter") == 1, "one letter of ours after joining");
            check(count(p, hp("hpww:mail")) == 0, "HPWW's letter is gone");
            check(SagaState.get(p).player(p).flag("letter_given"), "letter_given is saved");
        });
        once("leave and come back", () -> { server.getPlayerList().remove(p); p = join("Tester"); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); });
        pause(130);
        once("letter again", () -> Saga.LOG.info("again: joined {} alive {} wheel {} pos {} items {}", score(p, "Joined"), p.isAlive(), score(p, "SpellWheelStatus"), p.position(), p.getInventory().getNonEquipmentItems().stream().filter(x -> !x.isEmpty()).toList()));
        once("letter again", () -> check(has(p, "hogwarts_saga:acceptance_letter") == 1, "no second letter after joining again: " + has(p, "hogwarts_saga:acceptance_letter")));
    }

    static void hpww() {
        once("hpww unlocked", () -> {
            for (String s : List.of("lumos", "levioso", "depulso", "expelliarmus")) { var a = server.getAdvancements().get(hp("hpww:spells/unlocked/" + s + "_unlocked")); check(a != null && p.getAdvancements().getOrStartProgress(a).isDone(), "HPWW spell unlocked for a late joiner: " + s); }
            for (String r : List.of("dragon_heartstring", "unicorn_hair", "phoenix_feather", "wand_crafting_table", "field_guide")) {
                var key = net.minecraft.resources.ResourceKey.create(Registries.RECIPE, hp("hpww:" + r));
                check(server.getRecipeManager().byKey(key).isPresent(), "HPWW recipe loads: " + r);
                check(p.getRecipeBook().contains(key), "HPWW recipe is in the recipe book: " + r);
            }
            Map<String, String> loot = Map.of("hpww:items/mail", "hpww:mail", "hpww:items/field_guide", "hpww_items:field_guide", "hpww:wand_crafting_table", "hpww_blocks:wand_crafting_table", "hpww:cores/unicorn_hair", "hpww:unicorn_hair", "hpww:cores/dragon_heart_string", "hpww:dragon_heartstring", "hpww:cores/phoenix_feather", "hpww:phoenix_feather");
            loot.forEach((t, model) -> { p.getInventory().clearContent(); cmd("loot give Tester loot " + t); check(count(p, hp(model)) == 1, "loot table gives the real item: " + t); });
            p.getInventory().clearContent();
        });
        once("every file of HPWW loads", () -> {
            var files = server.getResourceManager(); int[] n = new int[2]; List<String> lost = new ArrayList<>();
            java.util.function.BiConsumer<String, java.util.function.Predicate<Identifier>> look = (dir, there) -> files.listResources(dir, i -> i.getPath().endsWith(dir.equals("function") ? ".mcfunction" : ".json")).forEach((i, r) -> {
                if (!r.sourcePackId().equals("mr_harry_potterwizardingworld")) return;
                Identifier id = i.withPath(x -> x.substring(dir.length() + 1, x.lastIndexOf('.'))); n[0]++; if (!there.test(id)) lost.add(dir + " " + id);
            });
            look.accept("function", i -> server.getFunctions().get(i).isPresent());
            look.accept("advancement", i -> server.getAdvancements().get(i) != null);
            look.accept("recipe", i -> server.getRecipeManager().byKey(net.minecraft.resources.ResourceKey.create(Registries.RECIPE, i)).isPresent());
            for (var k : List.of(Registries.LOOT_TABLE, Registries.PREDICATE, Registries.ITEM_MODIFIER)) { var reg = server.reloadableRegistries().lookup().lookup(k); if (reg.isPresent()) look.accept(k.identifier().getPath(), i -> reg.get().listElementIds().anyMatch(e -> e.identifier().equals(i))); }
            check(lost.isEmpty(), "functions, advancements, recipes, loot tables, predicates of HPWW that load: " + (n[0] - lost.size()) + " of " + n[0] + " " + lost.stream().limit(12).toList());
        });
        // two of its spells, cast by its own functions
        Entity[] pig = new Entity[1]; Vec3[] was = new Vec3[1];
        once("spells", () -> {
            p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, wand("oak", "unicorn_hair"));
            p.teleportTo(p.level(), p.getX(), p.getY(), p.getZ(), java.util.Set.of(), 0, 10, true); double y = p.getY();
            pig[0] = EntityTypes.PIG.create(p.level(), net.minecraft.world.entity.EntitySpawnReason.COMMAND); pig[0].snapTo(p.getX(), y, p.getZ() + 5, 0, 0); p.level().addFreshEntity(pig[0]); was[0] = pig[0].position();
        });
        pause(10);
        once("depulso", () -> cmd("execute as Tester at @s run function hpww:main/spells/function/depulso/depulso_function"));
        pause(2); once("trail", () -> Saga.LOG.info("trail: {}", p.level().getEntities(EntityTypes.ARMOR_STAND, p.getBoundingBox().inflate(30), e -> true).stream().map(e -> e.position() + " " + e.entityTags()).toList()));
        step("pig flies", 100, () -> pig[0].position().distanceTo(was[0]) > 2.5);
        once("depulso", () -> { check(pig[0].position().distanceTo(was[0]) > 2.5, "Depulso pushes a pig: " + was[0] + " to " + pig[0].position()); pig[0].discard(); cmd("execute as Tester at @s run function hpww:main/spells/function/lumos/lumos_function"); });
        pause(10);
        once("lumos", () -> check(score(p, "lumos_activated") == 1 && BlockPos.betweenClosedStream(p.blockPosition().offset(-4, -2, -4), p.blockPosition().offset(4, 4, 4)).anyMatch(b -> p.level().getBlockState(b).is(Blocks.LIGHT)), "Lumos lights the place"));
        once("lumos off", () -> cmd("execute as Tester at @s run function hpww:main/spells/function/lumos/lumos_function"));
        // recipes: crafted by the game's own matcher
        once("craft table", () -> {
            var in = net.minecraft.world.item.crafting.CraftingInput.of(3, 3, List.of(ItemStack.EMPTY, new ItemStack(Items.DIAMOND), ItemStack.EMPTY, new ItemStack(Items.AMETHYST_SHARD), new ItemStack(Items.BOOK), new ItemStack(Items.AMETHYST_SHARD), new ItemStack(Items.OAK_PLANKS), new ItemStack(Items.OAK_PLANKS), new ItemStack(Items.OAK_PLANKS)));
            var r = server.getRecipeManager().getRecipeFor(net.minecraft.world.item.crafting.RecipeType.CRAFTING, in, server.overworld());
            ItemStack out = r.isEmpty() ? ItemStack.EMPTY : r.get().value().assemble(in);
            check(hp("hpww_blocks:wand_crafting_table").equals(out.get(DataComponents.ITEM_MODEL)), "crafting the Wand Crafting Table gives " + out);
            p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, out);
        });
        BlockPos[] at = new BlockPos[1];
        once("place table", () -> {
            ServerLevel l = p.level(); at[0] = l.getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, p.blockPosition().offset(3, 0, 0));
            p.teleportTo(at[0].getX() - 1.5, at[0].getY(), at[0].getZ() + 0.5);
            var s = p.getMainHandItem(); var hit = new net.minecraft.world.phys.BlockHitResult(Vec3.atBottomCenterOf(at[0]), net.minecraft.core.Direction.UP, at[0].below(), false);
            Saga.LOG.info("placing: {}", p.gameMode.useItemOn(p, l, s, net.minecraft.world.InteractionHand.MAIN_HAND, hit));
        });
        pause(10);
        once("table stands", () -> {
            check(p.level().getBlockState(at[0]).is(Blocks.OAK_PLANKS), "the placed table is a block: " + p.level().getBlockState(at[0]));
            check(!p.level().getEntities(EntityTypes.ITEM_DISPLAY, new AABB(at[0]).inflate(1), e -> true).isEmpty(), "with its model on it");
        });
        String[][] made = {{"stripped_oak_wood", "unicorn_hair", "wands:oak_wand"}, {"stripped_pale_oak_wood", "dragon_heart_string", "wands:pale_oak_wand"}, {"stripped_cherry_wood", "phoenix_feather", "wands:cherry_wand"}};
        for (String[] m : made) {
            once("drop " + m[0], () -> { Vec3 v = Vec3.atBottomCenterOf(at[0].above()); String c = v.x + " " + (v.y + 0.1) + " " + v.z; cmd("summon item " + c + " {Item:{id:\"" + m[0] + "\",count:1},PickupDelay:100}"); cmd("loot spawn " + c + " loot hpww:cores/" + m[1]); });
            step("wand " + m[2], 100, () -> !p.level().getEntities(EntityTypes.ITEM, new AABB(at[0]).inflate(3), e -> hp(m[2]).equals(e.getItem().get(DataComponents.ITEM_MODEL))).isEmpty());
            once("take", () -> { check(true, "the table makes " + m[2]); for (var e : p.level().getEntities(EntityTypes.ITEM, new AABB(at[0]).inflate(3), e -> true)) { if (m[2].equals("wands:oak_wand")) p.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND, e.getItem().copy()); e.discard(); } });
        }
        // wheel
        once("fill hotbar", () -> {
            ItemStack wand = p.getMainHandItem().copy(); p.getInventory().clearContent(); p.getInventory().setSelectedSlot(0); p.getInventory().setItem(0, wand);
            for (int i = 1; i < 9; i++) p.getInventory().setItem(i, new ItemStack(Items.DIAMOND, i * 5));
            check(count(p, hp("wands:oak_wand")) == 1, "wand in hand: " + wand);
            Saga.LOG.info("made wand  {}", wand.getComponentsPatch()); Saga.LOG.info("known wand {}", wand("oak", "unicorn_hair").getComponentsPatch());
        });
        openWheel();
        once("wheel is open", () -> { check(score(p, "SpellWheelStatus") == 1, "right-click opens the spell wheel"); check(has(p, "minecraft:diamond") == 0, "the hotbar is swapped"); });
        once("travel closes it", () -> Rewards.deliver(p, new ItemStack(Items.EMERALD)));
        pause(2);
        once("hotbar back", () -> hotbar("a reward"));
        openWheel();
        once("death", () -> p.hurtServer(p.level(), p.damageSources().genericKill(), 1000));
        pause(3);
        once("drops", () -> {
            int n = 0; for (var e : p.level().getEntities(EntityTypes.ITEM, p.getBoundingBox().inflate(8), e -> true)) if (e.getItem().is(Items.DIAMOND)) { n += e.getItem().getCount(); }
            check(n == 180, "dying with the wheel open drops the real hotbar: " + n + " of 180 diamonds");
            for (var e : p.level().getEntities(EntityTypes.ITEM, p.getBoundingBox().inflate(8), e -> true)) e.discard();
            p = server.getPlayerList().respawn(p, false, Entity.RemovalReason.KILLED); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL);
        });
        pause(10);
        once("fill again", () -> { cmd("loot give Tester loot hpww:cores/unicorn_hair"); p.getInventory().clearContent(); ItemStack w = wand("oak", "unicorn_hair"); p.getInventory().setSelectedSlot(0); p.getInventory().setItem(0, w); for (int i = 1; i < 9; i++) p.getInventory().setItem(i, new ItemStack(Items.DIAMOND, i * 5)); });
        openWheel();
        once("logout", () -> { check(score(p, "SpellWheelStatus") == 1, "wheel open before logout"); server.getPlayerList().remove(p); p = join("Tester"); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); });
        pause(10);
        once("after login", () -> hotbar("leaving the server"));
        once("clean", () -> p.getInventory().clearContent());
        once("reload", () -> { Saga.LOG.info("reloading"); cmd("reload"); });
        pause(100);
    }
    static ItemStack wand(String wood, String core) { return dev.saga.core.compat.HpwwItems.all(server.registryAccess()).stream().filter(s -> hp("wands:" + wood + "_wand").equals(s.get(DataComponents.ITEM_MODEL)) && s.toString() != null && s.get(DataComponents.CUSTOM_DATA).copyTag().getStringOr("wand_core", "").equals(core)).findFirst().orElse(ItemStack.EMPTY); }
    static void openWheel() {
        once("use wand", () -> { Saga.LOG.info("use: {}", p.gameMode.useItem(p, p.level(), p.getMainHandItem(), net.minecraft.world.InteractionHand.MAIN_HAND)); });
        pause(3);
        once("wheel state", () -> { var a = server.getAdvancements().get(hp("hpww:blocks/main_wand/right_click_main_wand")); Saga.LOG.info("wheel: using {} adv {} status {} levioso {} settings {} {} preset {} ground {} pos {}", p.isUsingItem(), a == null ? "none" : p.getAdvancements().getOrStartProgress(a).isDone(), score(p, "SpellWheelStatus"), score(p, "levioso_spell_active.timer"), score(p, "SettingsMenuStatus"), score(p, "SettingsMenu.page.spell_wheel"), score(p, "HasPreset"), p.onGround(), p.position()); });
        step("wheel", 60, () -> { if (!p.isUsingItem() && score(p, "SpellWheelStatus") != 1) p.gameMode.useItem(p, p.level(), p.getMainHandItem(), net.minecraft.world.InteractionHand.MAIN_HAND); return score(p, "SpellWheelStatus") == 1; });
        pause(5);
    }
    static void hotbar(String after) {
        boolean ok = hp("wands:oak_wand").equals(p.getInventory().getItem(0).get(DataComponents.ITEM_MODEL)); StringBuilder b = new StringBuilder();
        for (int i = 1; i < 9; i++) { var s = p.getInventory().getItem(i); ok &= s.is(Items.DIAMOND) && s.getCount() == i * 5; b.append(s).append(", "); }
        check(ok, "hotbar is back after " + after + " with the wheel open: " + b);
        check(score(p, "SpellWheelStatus") == 0, "and the wheel is closed");
    }

    static void tab() {
        once("creative tab", () -> {
            var l = dev.saga.core.CreativeTab.contents(server.registryAccess());
            var ids = l.stream().map(s -> BuiltInRegistries.ITEM.getKey(s.getItem()).toString()).toList();
            for (var i : BuiltInRegistries.ITEM) { String id = BuiltInRegistries.ITEM.getKey(i).toString(); if ((id.startsWith("four_houses:") || id.startsWith("hogwarts_saga:")) && !ids.contains(id)) check(false, "missing in the tab: " + id); }
            var models = l.stream().map(s -> s.get(DataComponents.ITEM_MODEL)).filter(java.util.Objects::nonNull).toList();
            if (HPWW) {
                for (String m : List.of("hpww:mail", "hpww_items:field_guide", "hpww_blocks:wand_crafting_table", "hpww:unicorn_hair", "hpww:dragon_heartstring", "hpww:phoenix_feather")) check(models.contains(hp(m)), "tab has " + m);
                check(models.stream().filter(m -> m.getNamespace().equals("wands")).count() == 27, "tab has 27 HPWW wands: " + models.stream().filter(m -> m.getNamespace().equals("wands")).count());
            }
            check(ids.stream().filter(i -> i.equals("four_houses:spell_scroll")).count() == com.magicwizard.spell.SpellRegistry.count(), "a scroll for each of " + com.magicwizard.spell.SpellRegistry.count() + " spells");
            Saga.LOG.info("tab: {} stacks", l.size());
        });
    }

    static void travel() {
        once("before", () -> { ServerLevel o = server.overworld(); double y = o.getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, BlockPos.containing(home)).getY(); home = new Vec3(home.x, y, home.z); p.teleportTo(o, home.x, home.y, home.z, java.util.Set.of(), 33.5f, 12.25f, true); });
        once("go", () -> check(cmd(p.createCommandSourceStack(), "hogwarts") == 1, "/hogwarts is accepted: alive " + p.isAlive() + " " + p.position() + " refusal " + Travel.refusal(p) + " busy " + Skills.busy(p)));
        step("arrive", 12000, () -> Saga.inHogwarts(p));
        once("arrived", () -> { check(Saga.inHogwarts(p), "arrived in Hogwarts at " + p.position()); check(dev.saga.core.world.Spots.standable(p.level(), p.blockPosition()), "on a place to stand"); });
        step("map", 60000, () -> dev.saga.core.world.MapPlacer.complete());
        once("map", () -> { Saga.LOG.info("map: {}", dev.saga.core.world.MapPlacer.status(server)); check(true, "the map is complete"); });
        for (Anchors a : List.of(Anchors.HOGSMEADE, Anchors.FOREST)) {
            once("unvisited " + a, () -> { if (!SagaState.get(p).player(p).unlocked().contains(a)) check(!Travel.to(p, a), "unvisited places are refused: " + a.id()); check(Travel.force(p, a), "story travel is accepted: " + a.id()); });
            step("at " + a, 600, () -> a.contains(p.position()));
            pause(15);
            once("there " + a, () -> { check(SagaState.get(p).player(p).unlocked().contains(a), a.id() + " is unlocked by being there"); });
        }
        once("biomes", () -> {
            check(p.level().getBiome(new BlockPos(-260, 70, 0)).is(Saga.id("forest_middle")), "forest biome: " + p.level().getBiome(new BlockPos(-260, 70, 0)).getRegisteredName());
            p.level().getChunk(-11, 0); check(p.level().getBiome(new BlockPos(-170, 70, 0)).is(Saga.id("forest_edge")), "forest edge biome: " + p.level().getBiome(new BlockPos(-170, 70, 0)).getRegisteredName());
        });
        once("back", () -> check(cmd(p.createCommandSourceStack(), "hogwarts") == 1, "/hogwarts back"));
        step("home", 600, () -> !Saga.inHogwarts(p));
        once("home", () -> check(p.position().distanceTo(home) < 1e-6 && p.getYRot() == 33.5f && p.getXRot() == 12.25f && p.level() == server.overworld(), "back at the exact place: " + p.position() + " " + p.getYRot() + " " + p.getXRot()));
    }

    static final List<String> LOG = new ArrayList<>();
    static void state() {
        once("state", () -> {
            SagaState st = SagaState.get(server);
            SagaEvents.STAGE_CHANGED.register((s, a, b) -> { LOG.add(a.id() + ">" + b.id()); if (b == Stage.C1_STATION) SagaState.get(s).setStage(Stage.C1_CROSSING); });
            st.setStage(Stage.C1_WAND); st.setStage(Stage.C1_STATION);
            check(LOG.toString().endsWith("c1_wand>c1_station, c1_station>c1_crossing]"), "setStage inside the event waits: " + LOG);
            st.setFlag("toad_found", true); st.setCounter("n", 7); st.data("test").putInt("x", 5); st.setDirty();
            st.completeGoal(Stage.C2_CLUES, "page"); check(st.goalDone(Stage.C2_CLUES, "page"), "goals are kept");
            st.addPoints(SagaState.House.RAVENCLAW, 30, "x"); st.addPoints(SagaState.House.RAVENCLAW, -50, "x"); check(st.points(SagaState.House.RAVENCLAW) == 0, "points never below 0");
            SagaState.get(p).player(p).setFavourite(Subject.CHARMS); SagaState.get(p).player(p).data("magic").putString("slot", "lumos");
        });
        once("full inventory", () -> {
            for (int i = 0; i < 36; i++) p.getInventory().setItem(i, new ItemStack(Items.DIRT, 64));
            Rewards.give(p, "item:minecraft:emerald*70"); check(has(p, "minecraft:emerald") == 0 && PostBox.list(server, p.getUUID()).size() == 2, "a reward without room waits in the post box: " + PostBox.list(server, p.getUUID()));
            p.getInventory().setItem(5, ItemStack.EMPTY); p.getInventory().setItem(6, ItemStack.EMPTY);
        });
        step("handed over", 220, () -> has(p, "minecraft:emerald") == 70);
        once("handed over", () -> { check(PostBox.list(server, p.getUUID()).isEmpty() && has(p, "minecraft:emerald") == 70, "and arrives, once, when there is room"); p.getInventory().clearContent(); });
        once("second player joins late", () -> { q = join("Friend"); q.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); });
        pause(20);
        once("story starts again while the friend is away", () -> {
            server.getPlayerList().remove(q); SagaState.get(p).player(p).setFlag("x", true); dev.saga.core.Admin.reset(server); check(!SagaState.get(p).player(p).flag("x"), "a reset clears who is online");
            q = join("Friend"); q.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); SagaState.get(q).player(q).setFlag("mine", true); server.getPlayerList().remove(q); dev.saga.core.Admin.reset(server);
            q = join("Friend"); q.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); check(!SagaState.get(q).player(q).flag("mine"), "and who was offline, at the next login");
            SagaState.get(q).player(q).setFlag("mine", true); server.getPlayerList().remove(q); q = join("Friend"); q.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); check(SagaState.get(q).player(q).flag("mine"), "but only once"); SagaState.get(server).setStage(Stage.C1_CROSSING);
        });
        pause(20);
        once("friend travels", () -> { check(Travel.force(q, Anchors.STATION), "friend travels"); Saga.LOG.info("friend at {} {} alive {} {}", q.level().dimension(), q.position(), q.isAlive(), q.connection.isAcceptingMessages()); });
        step("friend there", 4000, () -> Saga.inHogwarts(q));
        once("rewards", () -> {
            var d = SagaState.get(q).player(q); check(!d.rewarded("c1_station"), "a friend who has not chosen yet gets no story rewards");
            StoryMode.choose(q, false); check(!d.rewarded("c1_station") && !StoryMode.follows(q) && !StoryMode.followers(server).contains(q) && Saga.party(server).contains(q), "nor does one who explores, but he is there");
            SagaState.get(server).setStage(Stage.C1_SORTING); check(!d.rewarded("c1_crossing"), "a stage that ends meanwhile pays only who follows"); SagaState.get(server).setStage(Stage.C1_CROSSING);
            StoryMode.choose(q, true); check(d.rewarded("c1_station") && !d.rewarded("c1_crossing"), "a late friend gets the rewards of the stages before");
            int books = has(q, "four_houses:wizard_book"); SagaState.get(server).setStage(Stage.C1_WAND); SagaState.get(server).setStage(Stage.C1_CROSSING); check(has(q, "four_houses:wizard_book") == books && books >= 1, "going back pays nothing twice: " + books + " " + has(q, "four_houses:wizard_book"));
        });
    }

    static void safety() {
        once("go", () -> Travel.force(p, Anchors.COURTYARD));
        step("there", 6000, () -> Saga.inHogwarts(p));
        pause(5);
        once("selftest", () -> { for (String s : dev.saga.core.world.Protect.selftest(school())) check(s.startsWith("ok"), "protection: " + s); });
        once("plot", () -> {
            ServerLevel l = school(); BlockPos in = new BlockPos(-137, 70, 100), edge = new BlockPos(-147, 70, 100), low = new BlockPos(-137, 63, 100); l.getChunk(in); l.getChunk(edge);
            var hand = net.minecraft.world.InteractionHand.MAIN_HAND; Vec3 back = p.position();
            java.util.function.BiPredicate<BlockPos, net.minecraft.world.item.Item> put = (at, item) -> {
                Protection.bypass(() -> { l.setBlock(at.below(), Blocks.STONE.defaultBlockState(), 18); l.setBlock(at, Blocks.AIR.defaultBlockState(), 18); });
                p.teleportTo(at.getX() + 0.5, at.getY() + 2, at.getZ() + 2.5); var s = new ItemStack(item); p.setItemInHand(hand, s);
                p.gameMode.useItemOn(p, l, s, hand, new net.minecraft.world.phys.BlockHitResult(Vec3.atBottomCenterOf(at), net.minecraft.core.Direction.UP, at.below(), false)); return !l.getBlockState(at).isAir();
            };
            check(put.test(in, Items.OAK_PLANKS), "the free plot can be built on"); check(p.gameMode.destroyBlock(in), "and cleared again");
            check(!put.test(in, Items.TNT), "no explosives there"); check(!put.test(edge, Items.OAK_PLANKS), "but not one block beside it"); check(!p.gameMode.destroyBlock(low), "nor its ground dug up");
            Protection.bypass(() -> { for (BlockPos b : List.of(in, in.below(), edge, edge.below())) l.setBlock(b, Blocks.AIR.defaultBlockState(), 18); }); p.teleportTo(back.x, back.y, back.z); p.getInventory().clearContent();
        });
        once("deadly hit", () -> { p.getInventory().setItem(3, new ItemStack(Items.DIAMOND, 9)); p.giveExperienceLevels(5); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); p.setInvulnerableTime(0); p.hurtServer(p.level(), p.damageSources().genericKill(), 1000); });
        pause(5);
        once("alive", () -> { check(p.isAlive() && p.getHealth() == p.getMaxHealth() / 2 && Saga.inHogwarts(p), "a deadly hit wakes you up: " + p.getHealth() + " at " + p.position()); check(has(p, "minecraft:diamond") == 9 && p.experienceLevel == 5, "with items and experience"); });
        for (Anchors far : List.of(Anchors.QUIDDITCH, Anchors.DRAGON, Anchors.CHAMBER, Anchors.GRAVEYARD)) {
            once("far away", () -> Travel.force(p, far)); step("at " + far, 6000, () -> far.contains(p.position())); pause(200);
            once("die there", () -> { p.setInvulnerableTime(0); p.hurtServer(p.level(), p.damageSources().genericKill(), 1000); }); pause(3);
            once("woken", () -> check(p.isAlive() && p.getY() > 60 && dev.saga.core.world.Spots.standable(p.level(), BlockPos.containing(p.getX(), p.getY() + 0.1, p.getZ())), "dying at " + far.id() + " wakes you on solid ground: " + p.position()));
        }
        once("void", () -> { p.teleportTo(p.getX(), -120, p.getZ()); p.setInvulnerableTime(0); });
        step("saved from the void", 400, () -> p.getY() > 0);
        once("void", () -> check(p.isAlive() && p.getY() > 0, "falling out of the world is survived"));
        once("clock", () -> { long day = server.overworld().getOverworldClockTime(); SchoolTime.set(server, SchoolTime.NIGHT, 0); check(Math.abs(SchoolTime.get(server) - SchoolTime.NIGHT) < 3, "school time is set: " + SchoolTime.get(server)); SchoolTime.hold(server, true); check(Math.abs(server.overworld().getOverworldClockTime() - day) < 3, "the overworld keeps its time"); });
        pause(20);
        once("held", () -> { check(Math.abs(SchoolTime.get(server) - SchoolTime.NIGHT) < 3, "held during a scene"); SchoolTime.hold(server, false); SchoolTime.set(server, SchoolTime.DAWN, 40); });
        pause(45);
        once("faded", () -> check(Math.abs(SchoolTime.get(server) - SchoolTime.DAWN) < 60, "a fade ends at the right time: " + SchoolTime.get(server)));
        once("perf", () -> SagaTick.report().forEach(s -> Saga.LOG.info("perf {}", s)));
    }

    /** Two real clients over the network. They press the buttons themselves (ClientPlan.net); this side moves the story and looks at the result. */
    static void net() {
        once("listen", () -> { try { server.setUsesAuthentication(false); server.getConnection().startTcpServerListener(java.net.InetAddress.getLoopbackAddress(), 25599); } catch (java.io.IOException e) { check(false, e.toString()); } });
        java.util.function.Function<String, ServerPlayer> who = n -> server.getPlayerList().getPlayerByName(n);
        step("SagaOne joins", 6000, () -> who.apply("SagaOne") != null);
        once("one", () -> { p = who.apply("SagaOne"); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); check(true, "the first client joined"); });
        step("SagaOne signs and travels", 6000, () -> Saga.inHogwarts(who.apply("SagaOne")));
        once("signed", () -> { p = who.apply("SagaOne"); check(SagaState.get(p).stage() == Stage.C1_WAND, "signing moved the story on: " + SagaState.get(p).stage()); check(p.getZ() > 231, "the first scene starts in front of the brick wall: " + p.position()); });
        step("SagaTwo joins", 6000, () -> who.apply("SagaTwo") != null);
        once("two", () -> { q = who.apply("SagaTwo"); q.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); check(true, "the second client joined"); });
        step("SagaTwo signs and travels", 6000, () -> Saga.inHogwarts(who.apply("SagaTwo")));
        once("both", () -> { p = who.apply("SagaOne"); q = who.apply("SagaTwo"); check(Saga.party(server).size() == 2, "both are in Hogwarts"); check(!StoryMode.chosen(p) && !StoryMode.chosen(q), "nobody has chosen for them"); StoryMode.choose(p, true); StoryMode.choose(q, false);
            check(StoryMode.followers(server).equals(List.of(p)), "one follows the story, one explores"); SagaState.get(server).setStage(Stage.C1_SORTING); });
        net.minecraft.world.phys.Vec3[] stood = new net.minecraft.world.phys.Vec3[2]; once("where", () -> { stood[0] = p.position(); stood[1] = q.position(); }); pause(400);
        once("nobody is fetched", () -> { check(p.position().distanceTo(stood[0]) < 2 && q.position().distanceTo(stood[1]) < 2, "a new stage moves nobody: " + p.position() + " " + q.position()); check(SagaState.get(p).stage() == Stage.C1_SORTING, "and waits: " + SagaState.get(p).stage()); });
        for (Anchors a : List.of(Anchors.HOGSMEADE, Anchors.COURTYARD, Anchors.GREAT_HALL)) {
            once("go", () -> { Travel.force(p, a); Travel.force(q, a); }); step("at " + a, 6000, () -> a.contains(p.position()) && a.contains(q.position()));
            pause(20); once("face", () -> { p.teleportTo(p.level(), p.getX(), p.getY(), p.getZ(), java.util.Set.of(), 180, 0, true); q.teleportTo(p.level(), p.getX(), p.getY(), p.getZ() - 4, java.util.Set.of(), 0, 0, true); }); pause(260);
            once("still", () -> check(!p.hasDisconnected() && !q.hasDisconnected() && p.position().distanceTo(q.position()) < 8, "both stand in " + a.id() + ": " + p.position() + " " + q.position()));
        }
        once("no scene that catches the hit", () -> SagaState.get(server).setStage(Stage.C8_AFTER)); pause(40);
        once("deadly hit", () -> { p.setInvulnerableTime(0); p.hurtServer(p.level(), p.damageSources().genericKill(), 1000); }); pause(60);
        once("woken", () -> check(p.isAlive() && p.position().distanceTo(q.position()) > 8, "a real client wakes in the hospital wing: " + p.position()));
        once("home", () -> { cmd(p.createCommandSourceStack(), "hogwarts"); }); step("home", 2000, () -> !Saga.inHogwarts(p)); pause(100);
        once("home", () -> { check(p.level() == server.overworld(), "and goes home"); SagaTick.report().forEach(s -> Saga.LOG.info("perf {}", s)); });
        pause(100);
    }

    /** How long the building takes at 20 ticks a second: use with -Dsagatest.real=true and limits for memory and cores. */
    static void speed() {
        long[] from = new long[1];
        java.util.function.Consumer<String> say = what -> {
            var t = new ArrayList<>(SagaTest.TICKS); SagaTest.TICKS.clear(); t.sort(null); long used = Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory();
            Saga.LOG.info("HAS {} after {} s; ms per tick: middle {}, 99 of 100 below {}, longest {}; {} MB used", what, (System.nanoTime() - from[0]) / 1_000_000_000L, t.get(t.size() / 2) / 1000.0, t.get(t.size() * 99 / 100) / 1000.0, t.getLast() / 1000.0, used >> 20);
        };
        once("go", () -> { from[0] = System.nanoTime(); SagaTest.TICKS.clear(); cmd(p.createCommandSourceStack(), "hogwarts"); });
        step("first place", 60000, () -> Saga.inHogwarts(p)); once("", () -> say.accept("arrived in Diagon Alley"));
        once("early death", () -> { SagaState.get(server).setStage(Stage.C8_AFTER); p.teleportTo(p.level(), 0.5, 200, 60.5, java.util.Set.of(), 0, 0, true); check(!dev.saga.core.world.MapPlacer.built(Anchors.HOSPITAL.pos()), "the hospital wing is not built yet"); p.setInvulnerableTime(0); p.hurtServer(p.level(), p.damageSources().genericKill(), 1000); });
        step("wake", 6000, () -> p.position().distanceTo(Anchors.HOSPITAL.center()) < 8); once("woken", () -> { check(p.isAlive() && dev.saga.core.world.Spots.standable(p.level(), BlockPos.containing(p.getX(), p.getY() + 0.1, p.getZ())), "dying before it is built still ends in a finished hospital wing: " + p.position()); say.accept("woken in the hospital wing"); });
        for (Anchors a : List.of(Anchors.STATION, Anchors.LAKE, Anchors.GREAT_HALL)) { step("built", 60000, () -> dev.saga.core.world.MapPlacer.built(a.pos())); once("", () -> say.accept(a.id() + " built")); }
        step("all", 60000, () -> dev.saga.core.world.MapPlacer.complete()); once("", () -> { say.accept("whole map"); Saga.LOG.info("map: {}", dev.saga.core.world.MapPlacer.status(server)); });
    }

    /** A later version of the map: with --keep after a finished map, or on its own (then it builds first). */
    static void update() {
        BlockPos junk = new BlockPos(-300, 200, 100), hole = new BlockPos(-300, 40, 100), chest = new BlockPos(-301, 201, 101), built = new BlockPos(-137, 70, 100); int[] count = new int[1];
        once("go", () -> { Travel.force(p, Anchors.STATION); dev.saga.core.world.MapPlacer.start(server); });
        step("map", 60000, () -> dev.saga.core.world.MapPlacer.complete() && Saga.inHogwarts(p));
        once("mess", () -> {
            ServerLevel l = school(); l.getChunk(junk); l.getChunk(built); l.getChunk(new BlockPos(-600, 70, 8));
            Protection.bypass(() -> { l.setBlock(junk, Blocks.GOLD_BLOCK.defaultBlockState(), 18); l.setBlock(hole, Blocks.AIR.defaultBlockState(), 18); l.setBlock(chest, Blocks.CHEST.defaultBlockState(), 18); l.setBlock(built, Blocks.GOLD_BLOCK.defaultBlockState(), 18); l.setBlock(new BlockPos(-600, 70, 8), Blocks.GOLD_BLOCK.defaultBlockState(), 18); });
            if (l.getBlockEntity(chest) instanceof net.minecraft.world.Container c) c.setItem(0, new ItemStack(Items.DIAMOND, 5));
            count[0] = entities(l);
            try { // as if an older version had a piece where the new one has none
                var of = Class.forName("dev.saga.core.world.MapData").getDeclaredMethod("of", net.minecraft.server.MinecraftServer.class); of.setAccessible(true); Object d = of.invoke(null, server);
                var f = d.getClass().getDeclaredField("placed"); f.setAccessible(true); ((Map<String, Long>) f.get(d)).put("hogwarts_saga:forest/old@-608,64,0", 5L);
            } catch (ReflectiveOperationException e) { check(false, e.toString()); }
            dev.saga.core.world.MapPlacer.again(server, "");
        });
        step("again", 200, () -> !dev.saga.core.world.MapPlacer.complete());
        step("map again", 60000, () -> dev.saga.core.world.MapPlacer.complete());
        once("tidy", () -> {
            ServerLevel l = school(); for (BlockPos b : List.of(junk, built, new BlockPos(-600, 70, 8))) l.getChunk(b);
            check(l.getBlockState(junk).isAir(), "an update clears what the map no longer has: " + l.getBlockState(junk)); check(l.getBlockState(hole).is(Blocks.STONE), "and fills old holes: " + l.getBlockState(hole));
            check(l.getBlockState(new BlockPos(-600, 70, 8)).isAir(), "also where no piece is left: " + l.getBlockState(new BlockPos(-600, 70, 8)));
            check(l.getBlockEntity(chest) instanceof net.minecraft.world.Container c && c.getItem(0).getCount() == 5, "a chest with something in it stays"); check(l.getBlockState(built).is(Blocks.GOLD_BLOCK), "so does what stands on the free plot");
            SagaTick.report().forEach(x -> Saga.LOG.info("perf {}", x)); Saga.LOG.info("map: {}, entities before {} after {}", dev.saga.core.world.MapPlacer.status(server), count[0], entities(l));
            Protection.bypass(() -> { l.setBlock(chest, Blocks.AIR.defaultBlockState(), 18); l.setBlock(built, Blocks.AIR.defaultBlockState(), 18); }); MapCheck.run();
        });
    }
    private static int entities(ServerLevel l) { int n = 0; for (Entity e : l.getAllEntities()) if (e.entityTags().contains("saga_map")) n++; return n; }

    /** First half of the restart test: stop in the middle of the map. */
    static void cut() {
        once("state", () -> { SagaState st = SagaState.get(server); st.setStage(Stage.C1_CROSSING); st.setFlag("toad_found", true); SagaState.get(p).player(p).setFavourite(Subject.POTIONS); PostBox.add(server, p.getUUID(), new ItemStack(Items.EMERALD, 3), true, "Friend"); Travel.force(p, Anchors.STATION); dev.saga.core.world.MapPlacer.start(server); });
        step("some of it", 20000, () -> dev.saga.core.world.MapPlacer.progress() > 0.4f);
        once("cut", () -> check(!dev.saga.core.world.MapPlacer.complete(), "stopped in the middle: " + dev.saga.core.world.MapPlacer.status(server)));
    }
    /** Second half, with --keep. */
    static void resume() {
        once("state", () -> {
            SagaState st = SagaState.get(server); check(st.stage() == Stage.C1_CROSSING && st.flag("toad_found"), "stage and flags survive a restart: " + st.stage());
            check(SagaState.get(p).player(p).favourite() == Subject.POTIONS, "so does the personal part"); check(PostBox.list(server, p.getUUID()).size() == 1, "and the post box");
        });
        step("rest", 60000, () -> dev.saga.core.world.MapPlacer.complete());
        once("complete", () -> { Saga.LOG.info("map: {}", dev.saga.core.world.MapPlacer.status(server)); check(dev.saga.core.world.MapPlacer.complete(), "the map is finished after the restart"); MapCheck.run(); });
    }
}
