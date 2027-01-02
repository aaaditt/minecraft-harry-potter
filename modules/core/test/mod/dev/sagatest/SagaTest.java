package dev.sagatest;

import dev.saga.core.api.Saga;
import io.netty.channel.embedded.EmbeddedChannel;
import com.mojang.authlib.GameProfile;
import net.minecraft.core.UUIDUtil;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.CommonListenerCookie;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Deque;
import java.util.function.BooleanSupplier;

/** Runs steps one after the other inside a ticking server. A step returns true when it is finished; it may take many ticks. */
public final class SagaTest {
    private record Step(String name, int limit, BooleanSupplier run) {}
    private static final Deque<Step> STEPS = new ArrayDeque<>();
    private static int waited, passed, failed;
    private static long since;          // the test server ticks as fast as it can, chunks load in real time
    private static boolean planned;
    public static MinecraftServer server;

    public static void init() {}
    public static void step(String name, int limitTicks, BooleanSupplier run) { STEPS.add(new Step(name, limitTicks, run)); }
    public static void once(String name, Runnable run) { step(name, 1, () -> { run.run(); return true; }); }
    public static void pause(int ticks) { int[] n = {0}; step("", ticks + 2, () -> ++n[0] > ticks); }
    public static void check(boolean ok, String what) { if (ok) { passed++; Saga.LOG.info("PASS {}", what); } else { failed++; Saga.LOG.error("FAIL {}", what); } }

    private static final java.util.Set<String> FAKE = new java.util.HashSet<>();
    private static final boolean REAL = Boolean.getBoolean("sagatest.real");
    private static long next, begun;
    static final List<Integer> TICKS = new ArrayList<>();
    /** -Dsagatest.real=true: 20 ticks a second, as on a real server, and the time each tick took. */
    private static void pace() {
        long now = System.nanoTime(); if (next == 0) next = now; else TICKS.add((int) ((now - begun) / 1000));
        next = Math.max(next + 50_000_000L, now);
        server.managedBlock(() -> System.nanoTime() >= next);
        begun = System.nanoTime();
    }
    public static void tick(MinecraftServer s) {
        server = s; if (REAL) pace();
        if (!planned) { planned = true; Plan.plan(System.getProperty("sagatest.plan", "all")); }
        // a real client's connection drives the player's own tick and answers after a change of world
        for (ServerPlayer p : java.util.List.copyOf(s.getPlayerList().getPlayers())) if (FAKE.contains(p.getScoreboardName())) { p.hasChangedDimension(); if (p.isAlive()) p.doTick(); }
        Step st = STEPS.peek();
        if (st == null) { Saga.LOG.info("SAGATEST passed {} failed {}", passed, failed); s.halt(false); return; }
        try {
            if (st.run.getAsBoolean()) { STEPS.poll(); waited = 0; }
            else if (++waited == 1) since = System.nanoTime();
            else if (waited > st.limit && System.nanoTime() - since > st.limit * 20_000_000L) { check(false, st.name + ": not finished after " + st.limit + " ticks"); STEPS.poll(); waited = 0; }
        } catch (Throwable e) { Saga.LOG.error("step {}", st.name, e); check(false, st.name + ": " + e); STEPS.poll(); waited = 0; }
    }

    /** A player whose client answers nothing. */
    public static ServerPlayer join(String name) {
        FAKE.add(name);
        CommonListenerCookie c = CommonListenerCookie.createInitial(new GameProfile(UUIDUtil.createOfflinePlayerUUID(name), name), false);
        ServerPlayer p = new ServerPlayer(server, server.overworld(), c.gameProfile(), c.clientInformation());
        // what the game's PrepareSpawnTask does before a player is placed
        try (var problems = new net.minecraft.util.ProblemReporter.ScopedCollector(Saga.LOG)) {
            var saved = server.getPlayerList().loadPlayerData(p.nameAndId());
            if (saved.isEmpty()) { var at = server.getRespawnData().pos(); server.overworld().getChunkAt(at); at = server.overworld().getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, at); p.snapTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0, 0); }
            saved.ifPresent(t -> {
                p.load(net.minecraft.world.level.storage.TagValueInput.create(problems, server.registryAccess(), t));
                var dim = net.minecraft.resources.Identifier.tryParse(t.getStringOr("Dimension", ""));
                var l = dim == null ? null : server.getLevel(net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.DIMENSION, dim));
                if (l != null) p.setServerLevel(l);
            });
        }
        Connection con = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(con);
        server.getPlayerList().placeNewPlayer(con, p, c);
        p.connection.handleAcceptPlayerLoad(new net.minecraft.network.protocol.game.ServerboundPlayerLoadedPacket());
        return p;
    }
    public static int cmd(String line) { return cmd(server.createCommandSourceStack(), line); }
    public static int cmd(net.minecraft.commands.CommandSourceStack src, String line) {
        int[] r = {Integer.MIN_VALUE};
        server.getCommands().performPrefixedCommand(src.withCallback((ok, v) -> r[0] = ok ? v : -1), line);
        return r[0];
    }
}
