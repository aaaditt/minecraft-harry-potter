package dev.sagatest.client;

import dev.saga.core.api.Npcs;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SchoolTime;
import dev.saga.core.api.Stage;
import dev.saga.core.api.StoryMode;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.Screens;
import dev.saga.core.world.MapPlacer;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;

import java.util.Set;
import java.util.function.Consumer;

import static dev.sagatest.client.SagaTestClient.*;

/** The short test before a release. --plan play: letter, arrival, whole map, a tour, people, creatures, save, load again. --plan again --keep: the same world once more, tour only (for shader packs). */
final class PlayPlan {
    private static void server(String name, Consumer<ServerPlayer> run) { once(name, () -> { var s = mc.getSingleplayerServer(); s.executeBlocking(() -> run.accept(s.getPlayerList().getPlayers().getFirst())); }); }
    private static void cmd(String line) { server(line, p -> p.level().getServer().getCommands().performPrefixedCommand(p.level().getServer().createCommandSourceStack(), line)); }
    private static void hud(boolean on) { once("hud", () -> { if (mc.gui.hud.isHidden() == on) mc.gui.hud.toggle(); }); }
    private static int find(String item) { for (int i = 0; i < 36; i++) if (BuiltInRegistries.ITEM.getKey(mc.player.getInventory().getItem(i).getItem()).toString().equals(item)) return i; return -1; }
    private static boolean press() { for (var c : mc.gui.screen().children()) if (c instanceof Button b && b.active) { b.onPress(new net.minecraft.client.input.KeyEvent(257, 0, 0)); return true; } return false; }
    private static void drawn() { int[] n = {0}; step("chunks drawn", 400, () -> ++n[0] > 50 && (mc.levelRenderer.hasRenderedAllSections() || n[0] > 300)); pause(20); }
    private static void stand(double x, double y, double z, float yaw, float pitch) { server("stand", p -> { p.teleportTo(Saga.hogwarts(p.level().getServer()), x, y, z, Set.of(), yaw, pitch, false); p.getAbilities().flying = true; p.onUpdateAbilities(); }); }
    private static void time(int t) { server("time " + t, p -> { SchoolTime.set(p.level().getServer(), t, 0); SchoolTime.hold(p.level().getServer(), true); }); }
    /** Closes what is open the way a player does: Escape, and the first answer if something asks. */
    private static void quiet() {
        int[] n = {0, 0};
        step("close screens", 400, () -> { n[0]++; if (mc.gui.screen() == null) return ++n[1] > 30; n[1] = 0; if (n[0] % 10 == 0) key(n[0] % 30 == 0 ? com.mojang.blaze3d.platform.InputConstants.KEY_1 : com.mojang.blaze3d.platform.InputConstants.KEY_ESCAPE); return n[0] > 380; });
        once("quiet", () -> check(mc.gui.screen() == null, "conversations close with Escape"));
    }
    private static void view(String name, double x, double y, double z, float yaw, float pitch) { stand(x, y, z, yaw, pitch); drawn(); once("fps", () -> Saga.LOG.info("HAS fps {} {}", name, mc.getFps())); once("no screen", () -> mc.gui.setScreen(null)); pause(5); shot(name); }

    private static void person(String id, String marker, double far) {
        server("near " + id, p -> { var m = dev.saga.core.api.Markers.pos(marker, dev.saga.core.api.Anchors.COURTYARD); p.teleportTo(Saga.hogwarts(p.level().getServer()), m.getX() + .5, m.getY() + 1, m.getZ() + 2.5, Set.of(), 180, 5, false); });
        pause(90);
        server("face " + id, p -> { Entity e = Npcs.get(p, id); check(e != null, "person is there: " + id); if (e == null) return; Vec3 d = Vec3.directionFromRotation(0, e.getYHeadRot()).scale(far); p.teleportTo(p.level(), e.getX() + d.x, e.getY() + e.getEyeHeight() - p.getEyeHeight() + .05, e.getZ() + d.z, Set.of(), e.getYHeadRot() + 180, 4, false); });
        once("no screen", () -> mc.gui.setScreen(null)); pause(12); shot("p_" + id);
    }
    private static void creature(String id, double far) {
        server("spawn " + id, p -> { Entity e = BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.parse(id)).create(p.level(), EntitySpawnReason.COMMAND); Vec3 at = new Vec3(.5, 81, 60.5 - far); if (e instanceof Mob m) m.setNoAi(true); e.snapTo(at.x, at.y, at.z, 30, 0); e.setYHeadRot(30); e.addTag("playtest"); check(p.level().addFreshEntity(e), "creature can be placed: " + id); });
        once("no screen", () -> mc.gui.setScreen(null)); pause(25); shot("c_" + id.replace(':', '_')); server("away", p -> p.level().getEntities((Entity) null, p.getBoundingBox().inflate(30), e -> e.entityTags().contains("playtest")).forEach(Entity::discard)); pause(3);
    }

    private static void key(int k) { if (mc.gui.screen() != null) mc.gui.screen().keyPressed(new net.minecraft.client.input.KeyEvent(k, 0, 0)); }
    /** A very simple player for the first chapter: goes to where the task line points, uses what is near and answers whatever asks. It takes pictures of every new stage and screen. */
    /** Stages only: no lessons (the story waits while one runs) and no side quests. */
    private static boolean scenes;
    private static void bot(String until, int ticks) {
        int[] n = {0, 0}; Set<String> seen = new java.util.HashSet<>(); String[] stage = {""};
        step("bot until " + until, ticks + 20, () -> {
            if (++n[0] % 10 != 0) return n[0] > ticks; if (mc.player == null) return false;
            String now = ClientSaga.get().stage().id(); if (!now.equals(stage[0])) { stage[0] = now; Saga.LOG.info("HAS stage {} after {} ticks", now, n[0]); pic("g_" + now); } if (now.equals(until)) return true;
            var scr = mc.gui.screen();
            if (scr != null) {
                if (scr.getClass().getSimpleName().equals("LetterScreen")) { mc.gui.setScreen(null); return false; }
                String c = scr.getClass().getSimpleName() + "_" + scr.getTitle().getString().replaceAll("[^A-Za-z]", ""); if (seen.add(c)) { Saga.LOG.info("HAS screen {}", c); pic("g_screen_" + c); }
                if (n[0] % 40 == 0 && scr.children().stream().filter(x -> x instanceof net.minecraft.client.gui.components.AbstractWidget w && w.active).findFirst().orElse(null) instanceof net.minecraft.client.gui.components.AbstractWidget w) {
                    scr.mouseClicked(new net.minecraft.client.input.MouseButtonEvent(w.getX() + w.getWidth() / 2., w.getY() + w.getHeight() / 2., new net.minecraft.client.input.MouseButtonInfo(0, 0)), false); return false; }
                key(n[0] % 20 == 0 ? com.mojang.blaze3d.platform.InputConstants.KEY_1 : com.mojang.blaze3d.platform.InputConstants.KEY_SPACE); return false;
            }
            var inv = mc.player.getInventory(); int slot = 8; for (int i = 0; i < 9; i++) if (inv.getItem(i).getHoverName().getString().toLowerCase().contains("wand")) slot = i; if (inv.getSelectedSlot() != slot) inv.setSelectedSlot(slot);
            if (scenes && n[0] % 20 == 0) server0(p -> { if (dev.saga.core.api.Skills.busy(p)) dev.sagatest.Doors.call(dev.sagatest.Doors.type("dev.saga.mastery.Sessions"), "leave", p, ""); });
            if (n[0] % 250 == 120) { net.minecraft.client.KeyMapping.click(dev.saga.core.api.client.SagaKeys.PING.getDefaultKey()); return n[0] > ticks; } // yes, take me there
            if (n[0] % 100 == 0) server0(p -> { var l = dev.saga.core.api.Objectives.get(p); for (var o : scenes && !l.isEmpty() ? l.subList(0, 1) : l) if (o.target() != null && (o.goal() == 0 || o.done() < o.goal())) { if (n[1]++ % 6 == 0) Saga.LOG.info("HAS task '{}' {}/{} at {}", o.text().getString(), o.done(), o.goal(), o.target().toShortString()); if (o.target().distSqr(p.blockPosition()) > 6) p.teleportTo(p.level(), o.target().getX() + .5, o.target().getY(), o.target().getZ() + 1.8, Set.of(), 180, 10, false); break; } });
            else if (n[0] % 20 == 0) { var l = mc.level.getEntities(mc.player, mc.player.getBoundingBox().inflate(4.5), e -> !(e instanceof net.minecraft.world.entity.player.Player)); l.sort(java.util.Comparator.comparingDouble(e -> e.distanceToSqr(mc.player))); l.removeIf(e -> e instanceof net.minecraft.world.entity.Display); if (!l.isEmpty()) { Entity e = l.get(n[0] / 20 % l.size()); mc.gameMode.interact(mc.player, e, new net.minecraft.world.phys.EntityHitResult(e), InteractionHand.MAIN_HAND); } }
            else if (n[0] % 50 == 10 || n[0] % 50 == 30) { var l = mc.level.getEntities(mc.player, mc.player.getBoundingBox().inflate(12), e -> e.isPickable() && BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getNamespace().equals("hogwarts_saga")); l.sort(java.util.Comparator.comparingDouble(e -> e.distanceToSqr(mc.player)));
                if (!l.isEmpty()) { Entity e = l.get(n[0] / 50 % l.size()); mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, e.getBoundingBox().getCenter()); net.minecraft.client.KeyMapping.click(mc.options.keyAttack.getDefaultKey()); } }
            else if (n[0] % 30 == 0) mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND);
            return n[0] > ticks;
        });
        once("bot result", () -> Saga.LOG.info("HAS bot ended at {} after {} ticks", ClientSaga.get().stage().id(), n[0]));
    }
    private static void server0(Consumer<ServerPlayer> run) { var s = mc.getSingleplayerServer(); s.executeBlocking(() -> run.accept(s.getPlayerList().getPlayers().getFirst())); }
    private static void pic(String n) { net.minecraft.client.Screenshot.grab(mc.gameDirectory, n + ".png", mc.gameRenderer.mainRenderTarget(), 1, c -> {}); }

    /** How one leaves the yard for the platform: uses the light the task line points to, three times, and reports everything near it. */
    private static void door() {
        quiet(); cmd("gamemode survival @a"); server("yard", p -> { StoryMode.choose(p, true); p.teleportTo(Saga.hogwarts(p.level().getServer()), .5, 12, 234, Set.of(), 0, 0, false); }); pause(20); cmd("saga admin setstage c1_station"); hud(true); pause(160); shot("d_yard");
        for (int i = 0; i < 4; i++) {
            int k = i; quiet();
            server("task", p -> { var l = dev.saga.core.api.Objectives.get(p); Saga.LOG.info("HAS at {} tasks {}", p.blockPosition().toShortString(), l.stream().map(o -> o.text().getString() + " @ " + o.target()).toList()); if (!l.isEmpty() && l.getFirst().target() != null) { var t = l.getFirst().target(); p.teleportTo(p.level(), t.getX() + .5, t.getY() - 1, t.getZ() - 1.2, Set.of(), 0, 10, false); } }); pause(30);
            once("use", () -> { var l = mc.level.getEntities(mc.player, mc.player.getBoundingBox().inflate(4), e -> !(e instanceof net.minecraft.world.entity.player.Player)); for (Entity e : l) Saga.LOG.info("HAS near {} {} {} pick {}", BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()), e.getName().getString(), e.blockPosition().toShortString(), e.isPickable());
                l.removeIf(e -> !e.isPickable()); l.sort(java.util.Comparator.comparingDouble(e -> e.distanceToSqr(mc.player))); if (!l.isEmpty()) { Entity e = l.getFirst(); mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, e.getBoundingBox().getCenter()); Saga.LOG.info("HAS use {} -> {}", e, mc.gameMode.interact(mc.player, e, new net.minecraft.world.phys.EntityHitResult(e), InteractionHand.MAIN_HAND)); } });
            pause(60); server("now", p -> Saga.LOG.info("HAS now {} {}", p.blockPosition().toShortString(), SagaState.get(p).stage().id())); shot("d_" + k);
        }
    }
    private static void slow(String n, double x, double y, double z, float yaw, float pitch) { stand(x, y, z, yaw, pitch); pause(260); quiet(); shot(n); }
    private static void gallery() {
        quiet(); cmd("gamemode creative @a"); server("explore", p -> StoryMode.choose(p, false)); hud(false); time(SchoolTime.MORNING); pause(60);
        once("far", () -> { mc.options.renderDistance().set(16); mc.options.broadcastOptions(); }); slow("x_01_headland", 84, 66, 150, 157, -14); slow("x_03_air", -40, 150, 190, 195, 18); slow("x_04_courtyard", 0, 84, 86, 180, -12); slow("x_20_pitch", 230, 100, 60, 180, 20); slow("x_23_hogsmeade_noon", 34, 65.5, 300.5, 90, -2); slow("x_25_greenhouse", -85, 83, 70, 180, 0); slow("x_05_great_hall", 40, 83, 2, 180, -10); slow("x_08_gryffindor", 70, 113, -52, 180, 5);
    }
    private static void tour(String s) {
        once("no screen", () -> mc.gui.setScreen(null)); cmd("gamemode creative @a"); server("explore", p -> StoryMode.choose(p, false)); once("far", () -> mc.options.renderDistance().set(16)); hud(false); pause(20);
        time(SchoolTime.DUSK);
        view(s + "01_headland", 84, 66, 150, 157, -14); view(s + "02_bridge", 0, 84, 128, 180, -14); view(s + "03_air", -40, 150, 190, 195, 18); view(s + "04_courtyard", 0, 84, 86, 180, -12);
        view(s + "05_great_hall", 40, 83, 8, 180, -10); view(s + "06_great_hall_dais", 40, 84, -26, 0, -5); view(s + "07_entrance", 0, 83, 34, 180, -8); view(s + "08_gryffindor", 70, 113, -52, 180, 5); view(s + "09_slytherin", -70, 68, 8, 180, 0);
        view(s + "10_library", 45, 99, 50, 180, 25); view(s + "11_potions", -40, 73, -22, 180, 0); view(s + "12_headmaster", 0, 123, -60, 180, 5); view(s + "13_chamber", 0, 33, 2, 180, -8); view(s + "14_astronomy", 90, 143, 10, 180, 0);
        view(s + "15_hogsmeade", -50, 66, 300, 270, -2); view(s + "16_willow", -128, 66, -94, 140, -12); view(s + "17_graveyard", -236, 67, 262, 90, 0); view(s + "18_shack", 150, 70, 236, 0, -10);
        time(SchoolTime.NOON); view(s + "19_lake_noon", 190, 75, 160, 140, -4); view(s + "20_pitch", 230, 100, 60, 180, 20); view(s + "21_forest", -260, 66, 10, 200, -5); view(s + "22_hagrid", -152, 68, 52, -30, 2); view(s + "23_hogsmeade_noon", 34, 65.5, 300.5, 90, -2); view(s + "24_station", 108, 68, 330, 75, 3); view(s + "25_greenhouse", -85, 83, 70, 180, 0);
        time(SchoolTime.NIGHT); view(s + "26_headland_night", 84, 66, 150, 157, -14); view(s + "27_diagon", 0, 13, 226, 180, -3); view(s + "28_forest_deep", -300, 66, 20, 90, -8);
    }
    private static void people() { quiet();
        time(SchoolTime.NOON); person("flitwick", "npc.flitwick.1", 2.2); person("mcgonagall", "npc.mcgonagall.1", 2.4); person("snape", "npc.snape.1", 2.4); person("dumbledore", "npc.dumbledore.1", 2.6); person("hagrid", "npc.hagrid.1", 3.6); person("rosmerta", "npc.rosmerta.1", 2.2);
        stand(.5, 81, 60.5, 180, 4); pause(40);
        for (String c : new String[]{"unicorn", "centaur", "thestral", "owl", "phoenix", "house_elf", "student", "cornish_pixie"}) creature("hogwarts_saga:" + c, c.equals("owl") || c.equals("phoenix") || c.equals("cornish_pixie") || c.equals("house_elf") ? 2.2 : 4.5);
        creature("four_houses:hippogriff", 4.5);
    }
    private static void status() { server("map", p -> Saga.LOG.info("HAS map {}", MapPlacer.status(p.level().getServer()))); }

    /** What was changed last, close up: the sleepwalker's door, the wall on the seventh floor, rooms, village, pitch board, a conversation. */
    private static void look() {
        server("go", p -> { dev.sagatest.Doors.p = p; dev.saga.core.api.Travel.force(p, dev.saga.core.api.Anchors.GREAT_HALL); StoryMode.choose(p, false); MapPlacer.start(p.level().getServer()); }); step("Hogwarts", 3000, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS); step("whole map", 16000, MapPlacer::complete); quiet(); time(SchoolTime.NOON);
        cmd("gamemode survival @a"); server("no wand", p -> p.getInventory().clearContent()); int[] d = new int[3];
        server("stand", p -> { BlockPos b = dev.saga.core.api.Markers.pos("door.ravenclaw", dev.saga.core.api.Anchors.COURTYARD); d[0] = b.getX(); d[1] = b.getY(); d[2] = b.getZ(); p.teleportTo(Saga.hogwarts(p.level().getServer()), b.getX() + 18.5, b.getY(), b.getZ() - .5, Set.of(), 0, 0, false); }); pause(100); quiet();
        server("quest", p -> dev.sagatest.Doors.begin(p, "sleepwalker")); pause(80); quiet();
        server("before the door", p -> { Entity e = dev.sagatest.Doors.prop(p, "gate"); check(e != null, "the quest door is there"); if (e != null) { Saga.LOG.info("HAS gate {} yaw {}", e.position(), e.getYRot()); Vec3 v = Vec3.directionFromRotation(0, e.getYRot()).scale(4.5); p.teleportTo(p.level(), e.getX() + v.x, e.getY(), e.getZ() + v.z, Set.of(), e.getYRot() + 180, 2, false); } }); pause(60); hud(true); shot("l_01_quest_door");
        once("click", () -> { Entity e = mc.level.getEntities(mc.player, mc.player.getBoundingBox().inflate(6), x -> x.getClass().getSimpleName().equals("StoryProp") && dev.sagatest.Doors.call(x, "model").equals("gate")).stream().findFirst().orElse(null); check(e != null, "the client sees the door"); if (e != null) { mc.player.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, e.getBoundingBox().getCenter()); mc.gameMode.interact(mc.player, e, new net.minecraft.world.phys.EntityHitResult(e), InteractionHand.MAIN_HAND); } });
        pause(8); shot("l_02_quest_door_opening"); pause(50); shot("l_03_quest_door_open"); server("bucket", p -> { Entity e = dev.sagatest.Doors.prop(p, "bucket"); if (e != null) p.teleportTo(p.level(), e.getX(), e.getY(), e.getZ() + 3, Set.of(), 180, 22, false); }); pause(40); shot("l_04_bucket");
        server("cat", p -> { Entity e = dev.sagatest.Doors.prop(p, "cat"); if (e != null) p.teleportTo(p.level(), e.getX(), e.getY(), e.getZ() + 3, Set.of(), 180, 22, false); }); pause(40); shot("l_05_cat");
        cmd("gamemode creative @a"); quiet(); view("l_06_wall_shut", 0, 101, -53, 0, 0); server("side", p -> dev.sagatest.Doors.side(p, 1)); for (int i = 0; i < 3; i++) { int k = i; pause(16); server("side", p -> dev.sagatest.Doors.side(p, k % 2 == 0 ? -1 : 1)); } pause(20); server("open", p -> check(dev.sagatest.Doors.way() >= 7, "three passes open the wall")); stand(0, 101, -53, 0, 0); pause(30); shot("l_07_wall_open");
        view("l_08_blue_dormitory", -70, 121, -51, 180, 12); view("l_09_lake_windows", -60, 68, 0, 90, 4); view("l_10_serpents", 0, 33, -4, 180, -6); view("l_11_chamber", 0, 39, -40, 0, 20); view("l_12_courtyard", 0, 84, 86, 180, 6);
        view("l_13_forest_middle", -260, 66, 10, 200, -5); view("l_14_forest_deep", -300, 66, 20, 90, -8); view("l_15_abbey", -288, 66, 155, 90, -8); view("l_16_street", 34, 65.5, 300.5, 90, -4); view("l_17_pitch_board", 230, 66, -48, 180, -8);
        server("match", p -> { var h = SagaState.House.values(); Object r = dev.sagatest.Doors.call(dev.sagatest.Doors.type("dev.saga.magic.quidditch.Match"), "start", p.level(), h[0], h[1], false, false, 1., new java.util.ArrayList<>(java.util.List.of(seat(p)))); check(r == null, "a match starts: " + r); }); pause(300); shot("l_18_match"); server("score", p -> { }); pause(200); shot("l_19_match");
        server("watch", p -> { p.stopRiding(); dev.sagatest.Doors.call(dev.sagatest.Doors.type("dev.saga.magic.quidditch.Match"), "tally", p.level().getServer()); p.teleportTo(p.level(), 230, 66, -48, Set.of(), 180, -8, false); }); pause(25); shot("l_20_board_in_match"); pause(200);
        time(SchoolTime.NIGHT); view("l_21_street_night", 34, 65.5, 300.5, 90, -4); view("l_22_forest_night", -260, 66, 10, 200, -5); hud(true); time(SchoolTime.NOON); person("flitwick", "npc.flitwick.1", 1.3);
        server("talk", p -> dev.saga.core.api.Dialogue.open(p, Npcs.get(p, "flitwick"), new dev.saga.core.api.Dialogue.Script(java.util.List.of(new dev.saga.core.api.Dialogue.Line(net.minecraft.network.chat.Component.literal("Filius Flitwick"), net.minecraft.network.chat.Component.literal("A test of the view."), "warm")), java.util.List.of()), i -> { })); pause(40); shot("l_23_conversation"); quiet(); pause(30); shot("l_24_after");
    }
    /** Everything that only a client draws: each prop of the story, each of our bodies and each Animagus. A body the renderer cannot handle stops the game here instead of in a scene. */
    private static void bodies() {
        server("go", p -> { dev.sagatest.Doors.p = p; dev.saga.core.api.Travel.force(p, dev.saga.core.api.Anchors.GREAT_HALL); StoryMode.choose(p, false); MapPlacer.start(p.level().getServer()); }); step("Hogwarts", 3000, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS); cmd("gamemode creative @a");
        java.util.List<String> all = new java.util.ArrayList<>(java.util.List.of("pixie", "grindylow", "dementor", "shade", "spider", "niffler", "cat_walks", "gate", "doorlamp"));
        try (var f = java.nio.file.Files.list(java.nio.file.Path.of(System.getProperty("sagatest.modules"), "story/assets/hogwarts_saga/items/story"))) { f.forEach(x -> all.add(x.getFileName().toString().replace(".json", ""))); } catch (java.io.IOException e) { throw new java.io.UncheckedIOException(e); }
        java.util.List<Entity> out = new java.util.ArrayList<>(); int[] drawn = {0};
        view("n_00", 0, 250, 0, 0, 0); server("fly", p -> { p.getAbilities().flying = true; p.onUpdateAbilities(); });
        for (int i = 0; i < all.size(); i += 12) { var part = all.subList(i, Math.min(all.size(), i + 12)); String name = "n_" + (100 + i);
            server("props", p -> { out.forEach(Entity::discard); out.clear(); for (int k = 0; k < part.size(); k++) { Entity e = ((net.minecraft.world.entity.EntityType<?>) BuiltInRegistries.ENTITY_TYPE.getValue(Saga.id("story_prop"))).create(p.level(), net.minecraft.world.entity.EntitySpawnReason.EVENT); dev.sagatest.Doors.call(e, "show", part.get(k), part.get(k), -1, 1f, 1); e.snapTo(p.getX() - 5 + k % 6 * 2, p.getY() + (k < 6 ? 0 : 2.4), p.getZ() + 6, 180, 0); p.level().addFreshEntity(e); out.add(e); } });
            pause(24); once("seen", () -> { int n = mc.level.getEntities(mc.player, mc.player.getBoundingBox().inflate(14), e -> e.getClass().getSimpleName().equals("StoryProp")).size(); drawn[0] += n; if (n != part.size()) Saga.LOG.info("HAS only {} of {}", n, part); }); shot(name); }
        once("props", () -> check(drawn[0] == all.size(), "props of the story drawn: " + drawn[0] + " of " + all.size()));
        for (var t : BuiltInRegistries.ENTITY_TYPE) { var id = BuiltInRegistries.ENTITY_TYPE.getKey(t); if (!id.getNamespace().equals("hogwarts_saga")) continue; server(id.toString(), p -> { out.forEach(Entity::discard); out.clear(); Entity e = t.create(p.level(), net.minecraft.world.entity.EntitySpawnReason.EVENT); if (e == null) { Saga.LOG.info("HAS no body {}", id); return; } e.setNoGravity(true); e.snapTo(p.getX(), p.getY(), p.getZ() + 6, 180, 0); p.level().addFreshEntity(e); out.add(e); Saga.LOG.info("HAS body {}", id); }); pause(12); }
        server("none", p -> { out.forEach(Entity::discard); out.clear(); }); once("behind", () -> mc.options.setCameraType(net.minecraft.client.CameraType.THIRD_PERSON_BACK));
        for (String f : new String[]{"cat", "dog", "hare", "owl", "beetle"}) { server("form", p -> ((net.fabricmc.fabric.api.attachment.v1.AttachmentTarget) p).setAttached(dev.saga.magic.animagus.Animagus.FORM, f)); pause(30); shot("n_form_" + f); }
        server("back", p -> ((net.fabricmc.fabric.api.attachment.v1.AttachmentTarget) p).removeAttached(dev.saga.magic.animagus.Animagus.FORM)); once("alive", () -> { mc.options.setCameraType(net.minecraft.client.CameraType.FIRST_PERSON); check(mc.level != null, "every body and every Animagus was drawn"); });
    }
    /** People on seats: the boy on the bench and the girl in the train. */
    private static void seats() {
        server("go", p -> { dev.sagatest.Doors.p = p; dev.saga.core.api.Travel.force(p, dev.saga.core.api.Anchors.GREAT_HALL); MapPlacer.start(p.level().getServer()); }); step("Hogwarts", 3000, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS); step("whole map", 16000, MapPlacer::complete); cmd("gamemode creative @a"); quiet(); hud(false);
        Object[][] who = {{"bram", new Vec3(90.5, 12, 326.5), null, 90.5, 329.5, 180f, "q_bench"}, {"ottilie", new Vec3(70.5, 12, 209.5), new Vec3(67.5, 12, 209.5), 67.5, 209.5, -90f, "q_train"}};
        for (Object[] a : who) { server("stand", p -> p.teleportTo(p.level(), (double) a[3], 12, (double) a[4], Set.of(), (float) a[5], 15, false)); pause(40); server("sit", p -> { Object h = dev.sagatest.Doors.hand(p); dev.sagatest.Doors.call(h, "place", a[0], a[1], a[2]); dev.sagatest.Doors.call(h, "pose", a[0], 1); }); pause(50); once("no screen", () -> mc.gui.setScreen(null)); shot((String) a[6]); server("where", p -> { Vec3 v = (Vec3) dev.sagatest.Doors.call(dev.sagatest.Doors.hand(p), "where", a[0]); check(v.y > 12.3 && v.y < 13, a[0] + " sits on the seat, at " + v); }); }
    }
    /** Opens each stage of the whole story in a real client and plays a little of it. */
    private static void stages() {
        server("go", p -> { dev.sagatest.Doors.p = p; dev.saga.core.api.Travel.force(p, dev.saga.core.api.Anchors.GREAT_HALL); MapPlacer.start(p.level().getServer()); }); step("Hogwarts", 3000, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS); step("whole map", 16000, MapPlacer::complete); server("follow", p -> { p.getInventory().add(dev.sagatest.Doors.wand()); com.magicwizard.house.HouseManager.set(p, com.magicwizard.house.House.values()[0]); StoryMode.choose(p, true); }); int[] n = {0};
        once("scenes", () -> scenes = true); int from = Integer.getInteger("sagatest.from", 0), all = Stage.values().length - from, seen[] = {0};
        for (Stage s : java.util.List.of(Stage.values()).subList(from, from + all)) { cmd("effect give @a minecraft:resistance 600 4 true"); cmd("saga admin setstage " + s.id()); pause(20); once("stage", () -> { Saga.LOG.info("HAS open {}", s.id()); mc.gui.setScreen(null); }); bot("-", 620); server("what", p -> { var near = p.level().getEntities(p, p.getBoundingBox().inflate(24), e -> e.broadcastToPlayer(p) && BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getNamespace().equals("hogwarts_saga")); boolean busy = dev.saga.core.api.Skills.busy(p); String first = dev.saga.core.api.Objectives.get(p).stream().limit(1).map(o -> o.text().getString()).findFirst().orElse("-"); if (!busy && !near.isEmpty() && !first.contains("no wand") && !first.contains("no house") && !first.contains("Wolfsbane")) seen[0]++; Saga.LOG.info("HAS scene {} now {} at {} lesson {} tasks {} near {}", s.id(), SagaState.get(p).stage().id(), p.blockPosition().toShortString(), busy, dev.saga.core.api.Objectives.get(p).stream().limit(1).map(o -> o.text().getString()).toList(), near.stream().map(e -> BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).getPath()).distinct().toList()); }); once("lived", () -> { if (mc.level != null && mc.player != null) n[0]++; pic("s_" + s.id()); }); }
        once("all", () -> { scenes = false; check(n[0] == all, "stages opened in a real client: " + n[0] + " of " + all); check(seen[0] == all, "with the story running and our people or things in sight: " + seen[0] + " of " + all); });
    }
    /** The wall from in front and the board with a score; with --keep in the world of "look". */
    private static void look2() {
        server("go", p -> { dev.sagatest.Doors.p = p; StoryMode.choose(p, false); }); step("whole map", 16000, MapPlacer::complete); cmd("gamemode creative @a"); quiet(); hud(false); time(SchoolTime.NOON);
        int[] m = new int[3]; server("mid", p -> { BlockPos b = dev.sagatest.Doors.mid(); p.teleportTo(Saga.hogwarts(p.level().getServer()), b.getX() + .5, b.getY(), b.getZ() + 4.5, Set.of(), 180, 0, false); }); drawn(); shot("m_01_wall_shut");
        server("side", p -> dev.sagatest.Doors.side(p, 1)); for (int i = 0; i < 3; i++) { int k = i; pause(16); server("side", p -> dev.sagatest.Doors.side(p, k % 2 == 0 ? -1 : 1)); } pause(6);
        server("front", p -> { BlockPos b = dev.sagatest.Doors.mid(); p.teleportTo(p.level(), b.getX() + .5, b.getY(), b.getZ() + 4.5, Set.of(), 180, 0, false); }); pause(6); shot("m_02_wall_opening"); pause(40); shot("m_03_wall_open"); server("open", p -> check(dev.sagatest.Doors.way() >= 7, "three passes open the wall"));
        view("m_04_serpents", 0, 32, -4, 180, 0); view("m_05_chamber", 0, 31, 6, 180, 2);
        server("match", p -> dev.sagatest.Doors.call(dev.sagatest.Doors.type("dev.saga.magic.quidditch.Match"), "start", p.level(), SagaState.House.values()[0], SagaState.House.values()[3], false, false, 1., new java.util.ArrayList<>(java.util.List.of(seat(p))))); pause(100);
        server("watch", p -> { p.stopRiding(); p.teleportTo(p.level(), 230.5, 76, -50, Set.of(), 180, 0, false); }); pause(40); once("no screen", () -> mc.gui.setScreen(null)); shot("m_06_board");
    }
    private static Object seat(ServerPlayer p) { try { var c = Class.forName("dev.saga.magic.quidditch.Match$Seat").getDeclaredConstructors()[0]; c.setAccessible(true); Object chaser = Class.forName("dev.saga.magic.quidditch.Game$Role").getEnumConstants()[0]; return c.newInstance(p, 0, chaser); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } }

    static void plan(String which) {
        if (which.equals("bodies")) { pause(100); bodies(); return; } if (which.equals("seats")) { pause(100); seats(); return; } if (which.equals("stages")) { pause(100); stages(); return; }
        if (which.equals("look2")) { pause(100); look2(); return; } if (which.equals("look")) { pause(100); look(); return; }
        pause(100);
        if (which.equals("again")) { step("map", 12000, MapPlacer::complete); gallery(); return; }
        step("letter in the bag", 400, () -> find("hogwarts_saga:acceptance_letter") >= 0);
        once("hold", () -> { int i = find("hogwarts_saga:acceptance_letter"); check(i >= 0, "the letter arrived"); if (i >= 0 && i < 9) mc.player.getInventory().setSelectedSlot(i); }); pause(20); shot("a1_letter_hand");
        once("open", () -> mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND)); step("letter screen", 60, () -> mc.gui.screen() != null); pause(15); shot("a2_letter");
        once("sign", () -> check(mc.gui.screen() != null && press(), "the letter can be signed"));
        step("Hogwarts", 3000, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS); once("there", () -> check(mc.level.dimension() == Saga.HOGWARTS, "signing takes you to Hogwarts, " + mc.player.position()));
        pause(60); shot("a3_arrived"); once("screen", () -> Saga.LOG.info("HAS screen {}", mc.gui.screen())); pause(100); shot("a4_first_scene");
        once("menu", () -> Screens.open("menu", "")); pause(10); shot("a5_menu"); once("skills", () -> Screens.open("skills", "")); pause(10); shot("a6_skills"); once("travel", () -> Screens.open("map", "")); pause(10); shot("a7_travel"); once("close", () -> mc.gui.setScreen(null));
        boolean chapter = which.equals("chapter"); bot(chapter ? "c1_charms" : "c1_mirror", chapter ? 12000 : 6000); if (chapter) { once("chapter 1", () -> check(ClientSaga.get().stage().id().equals("c1_charms"), "the bot plays chapter 1 up to the first lesson, it is at " + ClientSaga.get().stage().id())); return; } hud(true); status(); step("whole map", 16000, MapPlacer::complete); status(); once("complete", () -> check(MapPlacer.complete(), "the whole map is built"));
        quiet(); tour("t_"); people();
        cmd("saga admin setstage c1_charms"); cmd("gamemode survival @a"); hud(true); server("follow", p -> { StoryMode.choose(p, true); dev.saga.core.api.Travel.force(p, dev.saga.core.api.Anchors.GREAT_HALL); SchoolTime.hold(p.level().getServer(), false); }); pause(100); shot("a8_story_hud");
        String[] before = new String[2]; server("remember", p -> { before[0] = SagaState.get(p).stage().id(); before[1] = p.blockPosition().toShortString(); Saga.LOG.info("HAS before {} {}", before[0], before[1]); }); cmd("saga admin perf");
        once("save and leave", () -> mc.disconnect(new TitleScreen(), false)); step("title again", 1200, () -> mc.level == null && mc.getSingleplayerServer() == null); pause(40); shot("b1_title");
        once("load", () -> mc.createWorldOpenFlows().openWorld("SagaTest", () -> Saga.LOG.error("FAIL world did not open")));
        step("in again", 2400, () -> mc.player != null && mc.level != null && mc.gui.screen() == null); pause(100); shot("b2_loaded_again");
        server("same", p -> { check(SagaState.get(p).stage().id().equals(before[0]), "stage after loading: " + SagaState.get(p).stage().id()); check(p.level().dimension() == Saga.HOGWARTS, "still at Hogwarts at " + p.blockPosition().toShortString() + ", before " + before[1]); check(MapPlacer.complete(), "the map is still complete"); });
        pause(60);
    }
}
