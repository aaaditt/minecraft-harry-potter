package dev.sagatest.client;

import dev.saga.core.api.Fx;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SchoolTime;
import dev.saga.core.api.StoryMode;
import dev.saga.core.world.MapPlacer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.Mob;

import java.util.List;
import java.util.Set;
import java.util.function.Consumer;

import static dev.sagatest.client.SagaTestClient.*;

/** --plan views: the same cameras before and after a change of the map, best with --mods all --pack SHADER.zip. With --keep -D sagatest.reuse=true it opens the world of the last run again: the picture of an old world with a new jar.
 *  -D sagatest.views=a,b takes only the cameras whose names begin so; -D sagatest.view=12 sets the render distance. */
final class PolishPlan {
    static void server(String name, Consumer<ServerPlayer> run) { once(name, () -> { var s = mc.getSingleplayerServer(); s.executeBlocking(() -> run.accept(s.getPlayerList().getPlayers().getFirst())); }); }
    static void cmd(String line) { server(line, p -> p.level().getServer().getCommands().performPrefixedCommand(p.level().getServer().createCommandSourceStack(), line)); }
    static void hud(boolean on) { once("hud", () -> { if (mc.gui.hud.isHidden() == on) mc.gui.hud.toggle(); }); }
    static void time(int t) { server("time " + t, p -> { SchoolTime.set(p.level().getServer(), t, 0); SchoolTime.hold(p.level().getServer(), true); }); }
    static void stand(double x, double y, double z, float yaw, float pitch) { server("stand", p -> { p.teleportTo(Saga.hogwarts(p.level().getServer()), x, y, z, Set.of(), yaw, pitch, false); p.getAbilities().flying = true; p.onUpdateAbilities(); }); }
    static void drawn(int least) { int[] n = {0}; step("chunks drawn", 500, () -> { if (mc.gui.screen() != null && n[0] % 8 == 0) mc.gui.setScreen(null); return ++n[0] > least && (mc.levelRenderer.hasRenderedAllSections() || n[0] > 420); }); }
    static void school() {
        pause(100); server("go", p -> { dev.sagatest.Doors.p = p; if (!Saga.inHogwarts(p)) dev.saga.core.api.Travel.force(p, dev.saga.core.api.Anchors.GREAT_HALL); StoryMode.choose(p, false); MapPlacer.start(p.level().getServer()); });
        step("Hogwarts", 3000, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS); step("whole map", 20000, () -> { if (mc.gui.screen() != null) mc.gui.setScreen(null); return MapPlacer.complete(); });
        server("map", p -> { check(MapPlacer.complete(), "the map is complete"); Saga.LOG.info("HAS map {}", MapPlacer.status(p.level().getServer())); }); cmd("gamemode creative @a"); cmd("gamerule spawn_mobs false"); once("view", () -> mc.options.renderDistance().set(Integer.getInteger("sagatest.view", 12)));
    }
    private record View(String name, int time, double x, double y, double z, float yaw, float pitch) {}
    private static final int N = SchoolTime.NOON, D = SchoolTime.DUSK, M = SchoolTime.NIGHT;
    private static final List<View> VIEWS = List.of(
        new View("stairs_a", N, .5, 83, 1, 180, -14), new View("stairs_b", N, .5, 92.2, 0, 180, -22), new View("stairs_c", N, 12, 102, -1, 140, 6), new View("stairs_d", N, -12, 101.5, -12, -50, -30),
        new View("hospital_a", N, 13, 93, 10, 90, 6), new View("hospital_b", N, -13, 93, 10, 270, 6),
        new View("bluedorm_a", N, -70, 122.5, -51, 180, 14), new View("bluedorm_b", N, -60, 122, -60, 90, 14), new View("greenwindow_a", N, -60, 68, 0, 90, 4), new View("greenwindow_b", M, -66, 67.5, 4, 110, 2),
        new View("viaduct_a", N, 46, 84, 150, 140, 8), new View("viaduct_b", D, 84, 66, 150, 120, -6), new View("viaduct_c", N, .5, 84, 124, 180, -10), new View("viaduct_d", N, 30, 70, 196, 150, -4), new View("viaduct_e", N, .5, 84, 146, 180, -4), new View("viaduct_f", D, .5, 66, 222, 180, -10), new View("viaduct_g", N, -26, 66, 140, 250, -14),
        new View("courtyard_a", N, .5, 84, 86, 180, -6), new View("courtyard_b", N, 14, 98, 84, 160, 30), new View("courtyard_c", M, .5, 84, 86, 180, 4),
        new View("street_a", N, 34, 65.5, 300.5, 90, -4), new View("street_b", N, -40, 65.5, 299.5, 270, -2), new View("street_c", N, 17, 65.5, 300, 0, -8), new View("street_d", N, 2, 65.5, 303, 180, -8), new View("street_e", M, 34, 65.5, 300.5, 90, -4), new View("street_f", N, 40, 82, 335, 135, 25), new View("street_g", N, -18, 65.5, 297, 340, -6),
        new View("gates_a", M, .5, 83, 84, 0, 2), new View("gates_b", M, .5, 84, 112, 180, 4),
        new View("seam_a", N, 120, 110, 190, 140, 8), new View("seam_b", N, .5, 88, 215, 180, -2), new View("seam_c", N, -170, 90, 60, 250, -4),
        new View("pines_a", N, 60, 66, 180, 120, -4), new View("pines_b", N, -60, 68, 140, 120, -2),
        new View("entrance", N, .5, 83, 29, 180, 0), new View("hall", D, 40, 83, 6, 180, -10), new View("pitch", N, 230, 76, 30, 180, 0), new View("headland", D, 84, 66, 150, 157, -14),
        new View("user_a", D, -20, 112, 150, 185, 4), new View("user_b", D, 0, 112, 190, 190, 4), new View("user_c", D, -60, 112, 130, 200, 4), new View("user_d", D, -90, 112, 160, 212, 4), new View("user_e", N, -60, 112, 130, 200, 4), new View("user_f", D, -30, 92, 220, 190, -4), new View("user_g", N, 200, 90, 150, 130, -6), new View("user_h", D, -150, 100, 60, 250, -4), new View("user_i", N, 60, 84, 230, 165, -6),
        new View("forest_a", M, -260, 66, 10, 200, -5), new View("forest_b", M, -300, 66, 20, 90, -8), new View("forest_c", M, -232, 67, 14, 90, -4), new View("forest_d", M, -345, 67, 10, 60, -4),
        new View("chamber_a", N, 0, 32, 6, 180, -4), new View("chamber_b", N, 20, 33, -12, 130, -8), new View("chamber_c", N, 35, 32, 8, 180, 0));
    private static Mob foe;
    static void plan(String which) {
        school(); String only = System.getProperty("sagatest.views", ""); hud(false); int[] last = {-1};
        for (View v : VIEWS) { if (!only.isEmpty() && java.util.Arrays.stream(only.split(",")).noneMatch(v.name()::startsWith)) continue; if (v.time() != last[0]) { time(v.time()); last[0] = v.time(); } stand(v.x(), v.y(), v.z(), v.yaw(), v.pitch()); drawn(90); once("fps", () -> Saga.LOG.info("HAS fps {} {}", v.name(), mc.getFps())); shot("v_" + v.name()); }
        if (only.isEmpty() || only.contains("dark")) {
            server("calm", p -> { p.getAbilities().flying = false; p.onUpdateAbilities(); });
            for (int t : new int[]{N, M}) { time(t); for (int far : new int[]{3, 10, 30}) { stand(.5, 81, 46, 0, 0); pause(30); server("voldemort", p -> { if (foe != null) foe.discard(); foe = (Mob) BuiltInRegistries.ENTITY_TYPE.getValue(Saga.id("voldemort")).create(p.level(), EntitySpawnReason.COMMAND); foe.addTag("hogwarts_saga.figure"); foe.setNoAi(true); foe.setPersistenceRequired(); foe.setSilent(true); foe.snapTo(.5, 81, 46 + far, 180, 0); foe.setYHeadRot(180); foe.setYBodyRot(180); p.level().addFreshEntity(foe); Fx.attach(foe, "dread_3", 400); }); pause(85); server("alone", p -> p.level().getEntities(p, p.getBoundingBox().inflate(14), e -> e != foe && e instanceof Mob).forEach(Entity::discard)); pause(3); once("no screen", () -> mc.gui.setScreen(null)); shot("v_dark_" + (t == N ? "noon_" : "night_") + far); } }
            server("gone", p -> foe.discard()); pause(10);
        }
        if (only.isEmpty() || only.contains("griff")) { time(N); stand(.5, 81, 60, 180, 4); pause(40); for (String id : new String[]{"four_houses:hippogriff"}) { server("spawn", p -> { Entity e = BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.parse(id)).create(p.level(), EntitySpawnReason.COMMAND); ((Mob) e).setNoAi(true); e.snapTo(.5, 81, 55, 30, 0); e.setYHeadRot(30); e.addTag("playtest"); p.level().addFreshEntity(e); }); pause(30); once("no screen", () -> mc.gui.setScreen(null)); shot("v_griff"); server("away", p -> p.level().getEntities((Entity) null, p.getBoundingBox().inflate(30), e -> e.entityTags().contains("playtest")).forEach(Entity::discard)); } }
        if (only.isEmpty() || only.contains("door")) openings();
        hud(true);
        if (only.contains("duel")) duel();
    }
    /** The door on the sleepwalker's way, shut and open, and the wall of the Room of Requirement: bare, open, inside. */
    private static void openings() {
        int[] m = {0, 0, 0}, r = {0, 0, 0}; time(N);
        once("marks", () -> { var b = dev.saga.core.api.Markers.pos("door.ravenclaw", dev.saga.core.api.Anchors.COURTYARD); m[0] = b.getX(); m[1] = b.getY(); m[2] = b.getZ(); var c = dev.sagatest.Doors.mid(); r[0] = c.getX(); r[1] = c.getY(); r[2] = c.getZ(); });
        at(m, 18.5, 0, -.5, 90, 0); drawn(90); server("quest", p -> dev.sagatest.Doors.begin(p, "sleepwalker")); pause(160); Entity[] g = {null}; server("gate", p -> g[0] = dev.sagatest.Doors.prop(p, "gate"));
        once("front", () -> check(g[0] != null, "the sleepwalker's door is there")); gate(g, 6, "shut_near"); gate(g, 11, "shut_far"); gate(g, -6, "shut_behind");
        server("use", p -> { p.teleportTo(p.level(), g[0].getX() + 2.5, g[0].getY(), g[0].getZ(), Set.of(), 90, 0, false); p.interactOn(g[0], net.minecraft.world.InteractionHand.MAIN_HAND, g[0].getBoundingBox().getCenter()); }); pause(40); gate(g, 6, "open");
        at(r, .5, 0, 2, 180, 0); drawn(90); shot("v_room_wall"); for (int i = 0; i < 5; i++) { int k = i; server("pass", p -> dev.sagatest.Doors.side(p, k % 2 == 0 ? 1 : -1)); pause(16); }
        at(r, .5, 0, 2, 180, 0); pause(50); shot("v_room_open"); at(r, 3.5, 0, 2, 140, 0); pause(30); shot("v_room_open_side"); at(r, .5, 0, -4, 180, 0); pause(60); shot("v_room_inside"); at(r, .5, 0, -4, 0, 0); pause(40); shot("v_room_out");
    }
    private static void gate(Entity[] g, double far, String name) { server("gate", p -> { p.teleportTo(p.level(), g[0].getX() + far, g[0].getY(), g[0].getZ() + .3, Set.of(), far > 0 ? 90 : 270, 0, false); }); pause(40); shot("v_door_" + name); }
    private static void at(int[] b, double x, double y, double z, float yaw, float pitch) { server("stand", p -> p.teleportTo(Saga.hogwarts(p.level().getServer()), b[0] + x, b[1] + y, b[2] + z, Set.of(), yaw, pitch, false)); pause(30); }
    private static String music() { try { var f = Class.forName("dev.saga.score.client.Orchestra").getDeclaredField("playing"); f.setAccessible(true); return String.valueOf(f.get(null)); } catch (ReflectiveOperationException e) { return e.toString(); } }
    /** The real last duel on the real place: the music of the place gives way to that of the fight and comes back. And the page where explorers choose a fight. */
    private static void duel() {
        cmd("gamemode survival @a"); time(N); stand(.5, 81, 50, 0, 0); pause(200); once("hurry", () -> { try { var f = Class.forName("dev.saga.score.client.Orchestra").getDeclaredField("CONDUCTOR"); f.setAccessible(true); Object c = f.get(null); var g = c.getClass().getDeclaredField("pause"); g.setAccessible(true); g.setInt(c, 1); } catch (ReflectiveOperationException e) { check(false, "hurry: " + e); } }); pause(100); once("before", () -> check(!music().equals("null"), "the place has its music before the fight: " + music()));
        server("fight", p -> check(dev.saga.core.api.Bosses.start(dev.saga.core.api.BossId.VOLDEMORT_FINAL, p.level(), List.of(p)) != null, "the last duel starts"));
        for (int i = 1; i < 7; i++) { pause(100); shot("v_duel_" + i); once("music " + i, () -> { Set<String> on = new java.util.TreeSet<>(); try { var e = mc.getSoundManager().getClass().getDeclaredField("soundEngine"); e.setAccessible(true); var m = e.get(mc.getSoundManager()).getClass().getDeclaredField("instanceToChannel"); m.setAccessible(true); for (Object o : ((java.util.Map<?, ?>) m.get(e.get(mc.getSoundManager()))).keySet()) on.add(((net.minecraft.client.resources.sounds.SoundInstance) o).getIdentifier().getPath()); } catch (ReflectiveOperationException e) { on.add(e.toString()); } Saga.LOG.info("HAS music in the fight {} sounds {}", music(), on); }); }
        once("yields", () -> check(music().equals("null"), "the music of the place is silent in a boss fight: " + music())); server("end", p -> dev.saga.core.api.Bosses.abortAll()); pause(300); once("hurry", () -> { try { var f = Class.forName("dev.saga.score.client.Orchestra").getDeclaredField("CONDUCTOR"); f.setAccessible(true); Object c = f.get(null); var g = c.getClass().getDeclaredField("pause"); g.setAccessible(true); g.setInt(c, 1); } catch (ReflectiveOperationException e) { check(false, "hurry: " + e); } }); pause(100); once("back", () -> check(!music().equals("null"), "the place has its music again after the fight: " + music()));
        once("menu", () -> { try { var c = Class.forName("dev.saga.guide.client.SagaGuideClient"); var m = java.util.Arrays.stream(c.getDeclaredMethods()).filter(x -> x.getName().equals("show")).findFirst().orElseThrow(); m.setAccessible(true); m.invoke(null, Class.forName("dev.saga.guide.client.ui.MenuPage").getConstructor().newInstance()); } catch (ReflectiveOperationException e) { check(false, "menu: " + e); } }); pause(30); shot("v_menu");
        once("fights", () -> { try { var c = Class.forName("dev.saga.guide.client.SagaGuideClient"); var m = java.util.Arrays.stream(c.getDeclaredMethods()).filter(x -> x.getName().equals("show")).findFirst().orElseThrow(); m.setAccessible(true); m.invoke(null, Class.forName("dev.saga.guide.client.ui.AfterPage").getConstructor().newInstance()); } catch (ReflectiveOperationException e) { check(false, "fights: " + e); } }); pause(30); shot("v_fights"); once("close", () -> mc.gui.setScreen(null));
    }
}
