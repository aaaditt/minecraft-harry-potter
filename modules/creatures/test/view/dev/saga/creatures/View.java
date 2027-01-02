package dev.saga.creatures;

import com.geckolib.animatable.GeoEntity;
import dev.saga.core.api.*;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;

import java.util.*;
import java.util.function.*;

/** Puts our creatures before the camera of a real client. Run by test/view.py. */
public final class View {
    private record Step(String name, int limit, BooleanSupplier run) {}
    private static final Deque<Step> STEPS = new ArrayDeque<>(); private static final Minecraft mc = Minecraft.getInstance();
    private static int waited, passed, failed, started; private static final String PLAN = System.getProperty("sagatest.plan", "all");
    public static void initClient() { ClientTickEvents.END_CLIENT_TICK.register(m -> tick()); }
    private static void step(String n, int limit, BooleanSupplier r) { STEPS.add(new Step(n, limit, r)); }
    private static void once(String n, Runnable r) { step(n, 1, () -> { r.run(); return true; }); }
    private static void pause(int t) { int[] n = {0}; step("pause", t + 2, () -> ++n[0] > t); }
    private static void check(boolean ok, String w) { if (ok) { passed++; Saga.LOG.info("PASS {}", w); } else { failed++; Saga.LOG.error("FAIL {}", w); } }
    private static void shot(String n) { once(n, () -> Screenshot.grab(mc.gameDirectory, n + ".png", mc.gameRenderer.mainRenderTarget(), 1, c -> {})); pause(2); }
    private static void server(Consumer<ServerPlayer> r) { once("server", () -> { var s = mc.getSingleplayerServer(); s.executeBlocking(() -> r.accept(s.getPlayerList().getPlayers().getFirst())); }); }
    private static void cmd(String... lines) { server(p -> { for (String l : lines) p.level().getServer().getCommands().performPrefixedCommand(p.createCommandSourceStack().withPermission(net.minecraft.server.permissions.LevelBasedPermissionSet.OWNER).withSuppressedOutput(), l); }); }
    private static String put(String id, double x, double y, double z, float yaw, int look, String more) { return "summon hogwarts_saga:%s %s %s %s {Tags:[\"saga_scene\"%s],saga_look:%d,Rotation:[%sf,0f]}".formatted(id, x, y, z, more, look, yaw); }
    private static void cam(double x, double y, double z, float yaw, float pitch) { cmd("tp @s %s %s %s %s %s".formatted(x, y, z, yaw, pitch)); }
    private static final int Y = -60;
    private static void clear() { server(p -> { List<net.minecraft.world.entity.Entity> l = new ArrayList<>(); p.level().getAllEntities().forEach(l::add); for (var e : l) if (e != null && !(e instanceof ServerPlayer)) e.discard(); }); pause(4); }
    private static boolean want(String n) { return PLAN.equals("all") || Arrays.asList(PLAN.split(",")).contains(n); }

    private static void tick() {
        if (started == 0) {
            if (!(mc.gui.screen() instanceof TitleScreen) || mc.gui.overlay() != null) { if (mc.gui.screen() != null && mc.gui.overlay() == null && ++waited > 200) { waited = 0; mc.gui.setScreen(new TitleScreen()); } return; }
            started = 1; waited = 0; pause(20);
            step("world", 2400, () -> { if (started == 1) { started = 2; mc.createWorldOpenFlows().createFreshLevel("View", new LevelSettings("View", GameType.CREATIVE, LevelSettings.DifficultySettings.DEFAULT, true, WorldDataConfiguration.DEFAULT), new WorldOptions(42, false, false), r -> r.lookupOrThrow(net.minecraft.core.registries.Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(), mc.gui.screen()); } return mc.player != null && mc.level != null && mc.gui.screen() == null; });
            plan();
        }
        Step st = STEPS.peek(); if (st == null) { if (started != 9) { started = 9; Saga.LOG.info("SAGATEST passed {} failed {}", passed, failed); mc.stop(); } return; }
        try { if (st.run.getAsBoolean()) { STEPS.poll(); waited = 0; } else if (++waited > st.limit) { check(false, st.name + ": not finished after " + st.limit + " ticks"); STEPS.poll(); waited = 0; } }
        catch (Throwable e) { Saga.LOG.error("step {}", st.name, e); check(false, st.name + ": " + e); STEPS.poll(); waited = 0; }
    }
    private static void plan() {
        pause(40); cmd("gamemode spectator @s", "time set 6000", "weather clear 1000000", "gamerule advance_time false", "gamerule spawn_mobs false", "gamerule send_command_feedback false"); once("clean picture", () -> { if (!mc.gui.hud.isHidden()) mc.gui.hud.toggle(); });
        // nobody grants ranks here, the module for lessons is not loaded: an adept, who may draw and sees thestrals
        server(p -> Skills.provide((Skills.Provider) java.lang.reflect.Proxy.newProxyInstance(Skills.Provider.class.getClassLoader(), new Class<?>[]{Skills.Provider.class}, (o, m, x) -> m.getReturnType() == int.class ? 2 : m.getReturnType() == boolean.class ? false : m.getReturnType() == double.class ? 1.0 : null)));
        // a bit of a place: a wall of stone with lamps to the south, grass all around
        cmd("fill -24 %d 8 24 %d 8 stone_bricks".formatted(Y, Y + 8)); clear();
        if (want("row")) {
            String[][] rows = {{"thestral", "unicorn", "fluffy"}, {"centaur:0", "centaur:1", "centaur:2"}, {"house_elf:0", "house_elf:1", "house_elf:2", "bowtruckle", "cornish_pixie", "peeves"}, {"owl:0", "owl:1", "owl:2", "phoenix", "fang", "fire_crab"}, {"merperson", "grindylow", "boggart", "blast_ended_skrewt"}, {"student:0", "student:1", "student:2", "student:3", "student:4", "student:5"}, {"aragog"}, {"giant_squid"}, {"student:6", "student:7", "student:8", "student:9", "student:10", "student:11"}, {"four_houses:niffler", "fang", "four_houses:hippogriff", "unicorn"}};
            double[] gap = {4, 3, 1.3, 1.4, 2.4, 1.2, 4, 4, 1.2, 2.6}, near = {7, 5, 3, 3.2, 4.5, 3.6, 7, 9, 3.6, 5};
            for (int r = 0; r < rows.length; r++) {
                String[] row = rows[r]; List<String> c = new ArrayList<>(); for (int i = 0; i < row.length; i++) { boolean fh = row[i].startsWith("four"); String[] n = fh ? new String[]{row[i]} : row[i].split(":"); boolean up = n[0].equals("owl") || n[0].equals("giant_squid"); c.add(fh ? "summon %s %s %d 5 {NoAI:1b,Rotation:[180f,0f]}".formatted(n[0], (i - (row.length - 1) / 2.0) * gap[r], Y) : put(n[0], (i - (row.length - 1) / 2.0) * gap[r], Y + (up ? 0.4 : 0), 5, 180 + (i % 2 == 0 ? 24 : -24), n.length > 1 ? Integer.parseInt(n[1]) : 0, "")); }
                cmd(c.toArray(String[]::new)); double h = r < 2 || r == 7 ? 1.7 : r == 6 ? 1.6 : r == 5 ? 1.2 : 0.7; cam(0, Y + h - 1.0, 5 - near[r], 0, r < 2 || r > 5 ? 0 : 4); pause(30); shot("row" + r + "_near"); if (r < 3) { cam(0, Y + 0.6, -5, 0, 2); pause(6); shot("row" + r + "_10"); cam(0, Y + 0.6, -15, 0, 2); pause(6); shot("row" + r + "_20"); } clear();
            }
        }
        if (want("griff")) {          // the hippogriff of The Four Houses in our body: standing, bowing, rearing, flying
            cmd("summon four_houses:hippogriff 0 %d 5 {NoAI:1b,Rotation:[150f,0f]}".formatted(Y)); cam(0, Y - 0.1, 0.6, 0, 3); pause(40); shot("griff_stand"); cam(-4.5, Y + 0.4, 3, -66, 8); pause(5); shot("griff_side");
            Consumer<java.util.function.Consumer<com.magicwizard.entity.HippogriffEntity>> griff = f -> server(p -> p.level().getAllEntities().forEach(e -> { if (e instanceof com.magicwizard.entity.HippogriffEntity h) f.accept(h); }));
            griff.accept(h -> h.trust(h.level().getServer().getPlayerList().getPlayers().getFirst())); pause(14); shot("griff_bow"); pause(40);
            griff.accept(h -> { h.enrage(h.level().getServer().getPlayerList().getPlayers().getFirst()); h.setTarget(null); }); pause(8); shot("griff_rear"); pause(40);
            griff.accept(h -> { h.setNoGravity(true); h.setPos(0, Y + 3, 6); }); cam(-3.5, Y + 2, 1, -35, -8);
            int[] t = {0}; step("fly", 60, () -> {          // without a rider the server folds its wings again, so it is told to fly on this screen only
                for (var e : mc.level.entitiesForRendering()) if (e instanceof com.magicwizard.entity.HippogriffEntity h) try { var f = com.magicwizard.entity.HippogriffEntity.class.getDeclaredField("FLYING"); f.setAccessible(true); @SuppressWarnings("unchecked") var k = (net.minecraft.network.syncher.EntityDataAccessor<Boolean>) f.get(null); h.getEntityData().set(k, true); } catch (ReflectiveOperationException x) { Saga.LOG.error("griff", x); }
                if (++t[0] == 24 || t[0] == 29 || t[0] == 34) Screenshot.grab(mc.gameDirectory, "griff_fly" + t[0] + ".png", mc.gameRenderer.mainRenderTarget(), 1, c -> {}); return t[0] > 36; });
            once("griff renderer", () -> { for (var e : mc.level.entitiesForRendering()) if (e instanceof com.magicwizard.entity.HippogriffEntity h) check(mc.getEntityRenderDispatcher().getRenderer(h).getClass().getName().startsWith("dev.saga"), "the hippogriff has our body"); }); clear();
        }
        if (want("ghost")) {
            List<String> c = new ArrayList<>(); for (int i = 0; i < 5; i++) c.add(put("ghost", (i - 2) * 1.5, Y, 5, 180 + (i % 2 == 0 ? 30 : -30), i, "")); cmd(c.toArray(String[]::new)); cam(0, Y - 0.3, 1, 0, 2); pause(30); shot("ghost_day"); cam(-3.2, Y - 0.2, 3, 0, 5); pause(5); shot("ghost_close"); cmd("time set 18000"); cam(0, Y - 0.3, 1, 0, 2); pause(20); shot("ghost_night"); cmd("fill -5 %d 7 5 %d 7 torch replace air".formatted(Y, Y)); pause(20); shot("ghost_lamps"); cmd("fill -5 %d 7 5 %d 7 air".formatted(Y, Y), "time set 6000"); clear();
        }
        if (want("glass")) {          // as from a common room under the lake
            cmd("fill -6 %d 0 6 %d 7 water".formatted(Y, Y + 6), "fill -6 %d -1 6 %d -1 green_stained_glass".formatted(Y, Y + 6), put("giant_squid", 0, Y + 2, 5, 150, 0, "")); cam(0, Y + 0.8, -4, 0, -2); pause(40); shot("glass"); clear(); cmd("fill -6 %d -1 6 %d 7 air".formatted(Y, Y + 6));
        }
        if (want("hat")) {
            String[] hats = {"minecraft:iron_helmet", "minecraft:golden_helmet", "minecraft:carved_pumpkin", "minecraft:leather_helmet", "minecraft:turtle_helmet"}; List<String> c = new ArrayList<>();
            for (int i = 0; i < hats.length; i++) { c.add(put("cornish_pixie", (i - 2) * 1.0, Y + 0.3, 5, 180 + (i % 2 == 0 ? 20 : -20), 0, ",\"h" + i + "\"")); c.add("item replace entity @e[tag=h" + i + "] armor.head with " + hats[i]); }
            cmd(c.toArray(String[]::new)); cam(0, Y - 0.8, 2.8, 0, 2); pause(30); shot("hats"); clear();
        }
        if (want("blink")) {
            cmd(put("student", 0, Y, 5, 180, 1, ""), put("owl", 1, Y, 5, 180, 0, ""), put("aragog", 8, Y, 5, 180, 0, "")); cam(0.2, Y - 0.2, 3.6, 0, 0); int[] seen = {0, 0}; Set<Integer> who = new HashSet<>();
            step("blinks", 300, new BooleanSupplier() { int t; boolean shut; public boolean getAsBoolean() { for (var e : mc.level.entitiesForRendering()) if (e instanceof Creature g) { var k = g.getAnimatableInstanceCache().getManagerForId(g.getId()).getAnimationControllers().get("blink"); if (k == null) { if (g instanceof Aragog) seen[1] = 1; continue; } if (k.isPlayingTriggeredAnimation()) { if (who.add(g.getId())) seen[0]++; if (g instanceof Student && !shut) { shut = true; net.minecraft.client.Screenshot.grab(mc.gameDirectory, "blink.png", mc.gameRenderer.mainRenderTarget(), 1, c -> {}); } } } return ++t > 260; } });
            once("blinked", () -> { check(seen[0] == 2, "student and owl blink, " + seen[0]); check(seen[1] == 1, "Aragog has no lids"); }); clear();
        }
        if (want("letter")) {
            cmd("gamemode adventure @s", "summon hogwarts_saga:owl 0 %d 5 {Tags:[\"saga_letter\"],saga_look:0}".formatted(Y + 1)); cam(0, Y, 2, 0, -5); pause(60); int[] n = {0};
            for (int i = 0; i < 3; i++) { pause(22); once("look at the owl", () -> mc.level.entitiesForRendering().forEach(e -> { if (e instanceof Owl) { var d = e.position().subtract(mc.player.getEyePosition()); mc.player.setYRot((float) Math.toDegrees(Math.atan2(-d.x, d.z))); mc.player.setXRot((float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance()))); n[0]++; } })); pause(1); shot("letter" + i); } once("owl", () -> check(n[0] == 3, "the owl with the letter is there")); cmd("gamemode spectator @s"); clear();
        }
        if (want("peeves")) {
            cmd("gamemode adventure @s", "clear @s", "summon hogwarts_saga:peeves 0 %d 2".formatted(Y + 1)); cam(0, Y, -1, 0, 0); Set<String> flown = new HashSet<>(); int[] k = {0}; Set<String> hands = new TreeSet<>();
            step("throws", 620, new BooleanSupplier() { int t, shots; public boolean getAsBoolean() {
                for (var e : mc.level.entitiesForRendering()) { if (e instanceof Peeves q) { var d = q.getEyePosition().subtract(mc.player.getEyePosition()); mc.player.setYRot((float) Math.toDegrees(Math.atan2(-d.x, d.z))); mc.player.setXRot((float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance()))); var a = q.getAnimatableInstanceCache().getManagerForId(q.getId()).getAnimationControllers().get("action"); if (a.isPlayingTriggeredAnimation()) { hands.addAll(q.hidden()); if (shots < 14 && t % 3 == 0) Screenshot.grab(mc.gameDirectory, "throw" + shots++ + ".png", mc.gameRenderer.mainRenderTarget(), 1, c -> {}); } }
                    if (e instanceof Missile m) { flown.add(m.chalk() ? "chalk" : "balloon"); if (k[0] < 8) Screenshot.grab(mc.gameDirectory, "missile" + k[0]++ + ".png", mc.gameRenderer.mainRenderTarget(), 1, c -> {}); } } return ++t > 500 || flown.size() == 2 && t > 330; } });
            once("thrown", () -> { check(flown.size() == 2, "Peeves throws balloon and chalk: " + flown); check(hands.size() == 2, "his hand changes: hidden were " + hands); }); cmd("gamemode spectator @s"); clear();
        }
        if (want("book")) {
            int[] best = {0}; cmd("execute in hogwarts_saga:hogwarts run tp @s 0 200 0"); step("Hogwarts", 600, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS && mc.gui.screen() == null); pause(20);
            cmd("fill -6 198 -6 6 198 6 grass_block", "gamemode creative @s", "tp @s 0 199 0 0 8", "item replace entity @s weapon.mainhand with hogwarts_saga:sketchbook", put("fang", 0, 199, 4, 160, 0, "")); once("hand", () -> mc.gui.hud.toggle()); pause(30); shot("book_closed");
            step("drawing", 260, new BooleanSupplier() { int t, last; public boolean getAsBoolean() { var d = mc.player.getMainHandItem().get(DataComponents.CUSTOM_MODEL_DATA); int n = d == null ? 0 : Math.round(d.getFloat(0)); if (n > best[0]) best[0] = n; if (n != last && n > 0) { last = n; } if (n > 0 && t % 9 == 0) Screenshot.grab(mc.gameDirectory, "book" + n + ".png", mc.gameRenderer.mainRenderTarget(), 1, c -> {}); return ++t > 240 || best[0] == 3 && n == 0; } });
            pause(10); once("closed", () -> { check(best[0] == 3, "the drawing grows to " + best[0]); check(!mc.player.getMainHandItem().has(DataComponents.CUSTOM_MODEL_DATA), "the book is closed again"); });
        }
    }
}
