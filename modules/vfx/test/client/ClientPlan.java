package dev.sagatest.client;

import dev.saga.core.api.Fx;
import dev.saga.core.api.Saga;
import java.util.List;
import java.util.Set;
import java.util.function.Consumer;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;

import static dev.sagatest.client.SagaTestClient.*;

/** Pictures of the effects in the real game. They are for looking at; the checks only say that nothing was thrown and how fast it ran. */
final class ClientPlan {
    private static void server(String name, Consumer<ServerPlayer> run) { once(name, () -> { var s = mc.getSingleplayerServer(); s.executeBlocking(() -> run.accept(s.getPlayerList().getPlayers().getFirst())); }); }
    private static void cmd(String line) { server(line, p -> p.level().getServer().getCommands().performPrefixedCommand(p.level().getServer().createCommandSourceStack(), line)); }
    private static void fps(String name) { once("fps " + name, () -> Saga.LOG.info("HAS fps {} {}", name, mc.getFps())); }
    private static void hud(boolean on) { if (mc.gui.hud.isHidden() == on) mc.gui.hud.toggle(); }
    private static Mob foe; private static double Y;
    private static void stand(String dim, double x, double y, double z, float yaw, float pitch) { server("stand", p -> { ServerLevel l = p.level().getServer().getLevel(net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.DIMENSION, net.minecraft.resources.Identifier.parse(dim))); p.getAbilities().flying = true; p.onUpdateAbilities(); p.teleportTo(l, x, y, z, Set.of(), yaw, pitch, false); }); }
    private static void mob(double z) { server("target", p -> { if (foe != null) foe.discard(); foe = EntityTypes.PILLAGER.create(p.level(), EntitySpawnReason.COMMAND); foe.setNoAi(true); foe.setPersistenceRequired(); foe.setSilent(true); foe.snapTo(.5, Y, z, 180, 0); foe.setYHeadRot(180); p.level().addFreshEntity(foe); }); }
    private static Vec3 chest() { return foe.position().add(0, 1.2, -.3); }
    static void net() {}

    static void plan(String which) {
        pause(100); cmd("gamemode creative @a"); cmd("gamerule advance_time false"); cmd("gamerule advance_weather false"); cmd("gamerule spawn_mobs false"); once("hide", () -> hud(false));
        if (which.equals("boss")) boss(); else if (which.equals("moods")) moods(); else { if (!which.equals("sky")) flat(); if (!which.equals("flat")) sky(); } once("end", () -> check(true, "all steps were shown"));
    }
    private static void flat() {
        server("ground", p -> Y = p.level().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, 0, 0)); server("place", p -> { p.getAbilities().flying = false; p.onUpdateAbilities(); p.teleportTo(p.level(), .5, Y, .5, Set.of(), 0, 4, false); }); mob(7.5); pause(20);
        for (String time : new String[]{"noon", "midnight"}) {
            cmd("time set " + time); pause(30); fps("empty " + time); boolean night = time.equals("midnight");
            for (String s : night ? new String[]{"desmaius", "incendio", "avada_kedavra", "patronus", "expelliarmus"} : new String[]{"desmaius", "incendio", "reducto", "avada_kedavra"}) {
                server("fly " + s, p -> { Fx.burst(p.level(), "cast." + s, p.getEyePosition().add(-.3, -.35, .8), -1, 1); Entity e = EntityTypes.SNOWBALL.create(p.level(), EntitySpawnReason.COMMAND); e.snapTo(.2, Y + 1.3, 1.5, 0, 0); e.setNoGravity(true); e.setDeltaMovement(0, 0, .55); p.level().addFreshEntity(e); Fx.trail(p.level(), s, e, 3, -1); });
                pause(6); shot(time + "_" + s + "_1flight"); server("clear ball", p -> p.level().getEntities((Entity) null, p.getBoundingBox().inflate(30), e -> e.getType() == EntityTypes.SNOWBALL).forEach(Entity::discard));
                server("hit " + s, p -> Fx.burst(p.level(), "hit." + s, chest(), -1, 1)); pause(2); shot(time + "_" + s + "_2hit"); pause(5); shot(time + "_" + s + "_3after"); pause(50);
            }
            server("protego", p -> { Fx.burst(p.level(), "cast.protego", p.getEyePosition().add(-.3, -.35, .8), -1, 1); Fx.attach(foe, "protego", 80); Fx.attach(foe, "burning", 1); }); pause(14); shot(time + "_protego"); pause(70);
            server("struggle", p -> Fx.struggle(p, foe, .5f, true)); pause(20); shot(time + "_struggle_even"); server("struggle2", p -> Fx.struggle(p, foe, .8f, true)); pause(24); shot(time + "_struggle_win"); fps("struggle " + time); server("struggle3", p -> Fx.struggle(p, foe, .9f, false)); pause(3); shot(time + "_struggle_end"); pause(40);
            server("tells", p -> Fx.burst(p.level(), "tell_step", new Vec3(.5, Y + .05, 5), -1, 3)); pause(12); shot(time + "_tell_step"); pause(30);
        }
        for (int far : new int[]{10, 30}) { mob(far + .5); server("dread", p -> Fx.attach(foe, "dread_3", 200)); pause(70); shot("midnight_dread_" + far); server("dread off", p -> Fx.detach(foe, "dread_3")); pause(40); }
        mob(7.5); server("lumos", p -> Fx.attach(p, "lumos", 100)); pause(25); shot("midnight_lumos"); pause(90); cmd("time set noon"); pause(20);
        for (String s : new String[]{"mirror_break", "frost_edge", "memory", "dream", "felix", "hurt_magic"}) { int life = s.equals("mirror_break") ? 60 : s.equals("hurt_magic") ? 30 : 100; once("gui", () -> hud(true)); server("screen " + s, p -> Fx.screen(p, s, life)); pause(s.equals("mirror_break") ? 8 : s.equals("hurt_magic") ? 3 : 45); shot("screen_" + s); if (s.equals("mirror_break")) { pause(14); shot("screen_mirror_break_fall"); } pause(life); } once("gui off", () -> hud(false));
    }
    /** With --only core,vfx,bosses: Voldemort himself at 3, 10 and 30 blocks, the duel with him, a shield seen from inside, and the basilisk in a dark pool. */
    private static void boss() {
        server("ground", p -> Y = p.level().getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, 0, 0)); server("place", p -> { p.getAbilities().flying = false; p.onUpdateAbilities(); p.teleportTo(p.level(), .5, Y, .5, Set.of(), 0, 2, false); });
        for (String time : new String[]{"noon", "midnight"}) { cmd("time set " + time); pause(30); for (int far : new int[]{3, 10, 30}) { figure("voldemort", far + .5, 180); server("dread", p -> Fx.attach(foe, "dread_3", 400)); pause(80); shot("boss_" + time + "_" + far); } }
        figure("voldemort", 10.5, 180); server("dread", p -> Fx.attach(foe, "dread_3", 400)); pause(40); server("struggle", p -> Fx.struggle(p, foe, .5f, true)); pause(20); shot("boss_struggle"); server("struggle end", p -> Fx.struggle(p, foe, .5f, false)); pause(30);
        server("curse", p -> Fx.burst(p.level(), "hit.avada_kedavra", new Vec3(.5, Y + 1.2, 6), -1, 1)); pause(1); shot("boss_green_1"); pause(6); shot("boss_green_2"); pause(14); shot("boss_green_3"); pause(40);
        for (String time : new String[]{"midnight", "noon"}) { cmd("time set " + time); pause(30); for (String s : new String[]{"protego", "shield", "ward"}) { server("own " + s, p -> { if (s.equals("protego")) Fx.burst(p.level(), "cast.protego", p.position().add(0, 1, 0), -1, 1); Fx.attach(p, s.equals("protego") ? "shield" : s, 40); }); pause(12); shot("inside_" + time + "_" + s); pause(50); } }
        cmd("time set midnight"); server("pool", p -> { for (int x = -2; x <= 2; x++) for (int z = 4; z <= 8; z++) { p.level().setBlockAndUpdate(new BlockPos(x, (int) Y - 2, z), net.minecraft.core.registries.BuiltInRegistries.BLOCK.getValue(net.minecraft.resources.Identifier.parse("black_concrete")).defaultBlockState()); p.level().setBlockAndUpdate(new BlockPos(x, (int) Y - 1, z), net.minecraft.world.level.block.Blocks.WATER.defaultBlockState()); } p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.NIGHT_VISION, 2000, 0, false, false)); });
        figure("basilisk", 11, 180); server("reflect", p -> Fx.reflect(p.level(), foe, List.of(new BlockPos(0, (int) Y - 1, 6)), 400)); pause(50); shot("pool_reflection"); server("look down", p -> p.teleportTo(p.level(), .5, Y, 1.5, Set.of(), 0, 28, false)); pause(20); shot("pool_reflection_down");
    }
    private static void figure(String id, double z, float yaw) { server("figure " + id, p -> { if (foe != null) foe.discard(); foe = (Mob) net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getValue(Saga.id(id)).create(p.level(), EntitySpawnReason.COMMAND); foe.addTag("hogwarts_saga.figure"); foe.setNoAi(true); foe.setPersistenceRequired(); foe.setSilent(true); foe.snapTo(.5, Y, z, yaw, 0); foe.setYHeadRot(yaw); foe.setYBodyRot(yaw); p.level().addFreshEntity(foe); }); }
    /** Every mood at its own hour over the castle, and the line where the real castle becomes the far one, at 8 and 12 chunks. */
    private static void moods() {
        String h = "hogwarts_saga:hogwarts"; once("view", () -> mc.options.renderDistance().set(8)); stand(h, 120, 120, 150, 140, 12); step("Hogwarts", 1200, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS && mc.gui.screen() == null); pause(300);
        once("close", () -> { if (mc.gui.screen() != null) mc.gui.screen().onClose(); hud(false); }); cmd("execute in hogwarts_saga:hogwarts run time set 6000"); server("clear", p -> Fx.sky(p, "clear", 0)); pause(40);
        if (!Boolean.getBoolean("x")) for (int view : new int[]{8, 12}) { once("view " + view, () -> mc.options.renderDistance().set(view)); stand(h, 120, 120, 150, 140, 12); pause(200); shot("seam_" + view + "_a"); stand(h, 0, 92, 165, 180, -2); pause(160); shot("seam_" + view + "_b"); stand(h, -150, 100, 40, 255, 2); pause(160); shot("seam_" + view + "_c"); }
        stand(h, 20, 90, 150, 172, -4); pause(140);
        for (String m : new String[]{"clear", "damp", "decree", "cold", "festival", "rust", "dawn", "storm", "clear_night", "lamplight", "grave", "dark_mark", "battle", "truce"}) { int t = switch (m) { case "clear", "damp", "decree", "cold", "festival" -> 6000; case "rust" -> 11000; case "dawn" -> 23600; case "storm" -> 12500; default -> 16000; }; cmd("execute in hogwarts_saga:hogwarts run time set " + t); server("mood " + m, p -> Fx.sky(p, m.startsWith("clear") ? "clear" : m, 0)); pause(150); once("effects", () -> System.out.println("SAGATEST effects " + m + " wanted " + mc.player.getActivePostEffects() + " asked " + mc.gameRenderer.getRequestedPostEffects() + " applied " + mc.gameRenderer.getAppliedPostEffects().size() + " rain " + mc.level.getRainLevel(1))); shot("mood_" + m); }
    }
    private static void sky() {
        String h = "hogwarts_saga:hogwarts"; stand(h, 0, 92, 400, 180, 2); step("Hogwarts", 1200, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS && mc.gui.screen() == null); pause(160);
        cmd("execute in hogwarts_saga:hogwarts run time set 6000"); pause(40); server("clear", p -> Fx.sky(p, "clear", 0)); pause(20); shot("far_noon_south"); fps("far noon"); stand(h, 330, 110, 150, 115, 3); pause(120); shot("far_noon_east");
        cmd("execute in hogwarts_saga:hogwarts run time set 18000"); pause(40); shot("far_night_east"); stand(h, 0, 92, 400, 180, 2); pause(120); shot("far_night_south");
        for (String m : new String[]{"lamplight", "storm", "battle", "cold"}) { cmd("execute in hogwarts_saga:hogwarts run time set " + (m.equals("cold") ? 6000 : m.equals("storm") ? 1000 : 18000)); server("mood " + m, p -> Fx.sky(p, m, 0)); pause(100); shot("mood_" + m); if (m.equals("storm")) { int[] n = {0}; step("lightning", 700, () -> ++n[0] % 2 == 0 && lightning()); shot("mood_storm_bolt"); } fps(m); }
        cmd("execute in hogwarts_saga:hogwarts run time set 23600"); server("dawn", p -> Fx.sky(p, "dawn", 0)); stand(h, -230, 100, 320, -140, -4); pause(140); shot("mood_dawn");
        cmd("execute in hogwarts_saga:hogwarts run time set 18000"); stand(h, 20, 92, 190, 205, -32); server("mark", p -> Fx.sky(p, "dark_mark", 0)); pause(260); shot("mark_south"); fps("mark"); stand(h, 94, 146, 30, 175, -62); pause(100); shot("mark_tower"); stand(h, 0, 80, 330, 195, -16); pause(100); shot("mark_far");
    }
    /** Whether a bolt stands in the sky at this moment: read from the mood by reflection, for the picture only. */
    private static boolean lightning() { try { var f = Class.forName("dev.saga.vfx.client.Mood").getDeclaredField("bolt"); f.setAccessible(true); return f.getInt(null) < 4; } catch (ReflectiveOperationException e) { return true; } }
}
