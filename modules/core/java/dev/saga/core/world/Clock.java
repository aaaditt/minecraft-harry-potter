package dev.saga.core.world;

import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.SchoolTime;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.clock.WorldClock;
import net.minecraft.network.protocol.game.ClientboundSetTimePacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.clock.ClockNetworkState;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

/** The school's own world clock. Time only runs forward, so the moon and the day count stay sensible. */
final class Clock implements SchoolTime.Provider {
    private static final int DAY = 24000;
    private static final ResourceKey<WorldClock> SCHOOL = ResourceKey.create(Registries.WORLD_CLOCK, Saga.id("school"));
    private int left, ticks;                            // a running fade: clock ticks to go, server ticks to go

    static void init() { Clock c = new Clock(); SchoolTime.provide(c); SagaTick.every("core", "school clock", 2, c::tick);
        SagaTick.every("core", "own hours", 20, s -> { for (UUID u : List.copyOf(c.own.keySet())) { ServerPlayer p = s.getPlayerList().getPlayer(u); if (p != null && Saga.inHogwarts(p)) c.show(p); else c.own.remove(u); } });
    }
    private final Map<UUID, Integer> own = new HashMap<>();
    @Override public void own(ServerPlayer p, int time) {
        if (time < 0 ? own.remove(p.getUUID()) == null : Integer.valueOf(time).equals(own.put(p.getUUID(), time))) return;
        if (time >= 0) show(p); else p.connection.send(p.level().getServer().clockManager().createFullSyncPacket());
    }
    /** The server tells everybody the common hour whenever that is changed; so this one is said again after it. */
    private void show(ServerPlayer p) {
        MinecraftServer s = p.level().getServer(); long day = Math.floorDiv(now(s), (long) DAY) * DAY;
        p.connection.send(new ClientboundSetTimePacket(s.overworld().getGameTime(), Map.of(clock(s), new ClockNetworkState(day + own.get(p.getUUID()), 0, 0))));
    }

    private static Holder<WorldClock> clock(MinecraftServer s) { return s.registryAccess().lookupOrThrow(Registries.WORLD_CLOCK).getOrThrow(SCHOOL); }
    private static long now(MinecraftServer s) { return s.clockManager().getInstance(clock(s)).totalTicks(); }

    @Override public int get(ServerPlayer p) { Integer o = own.get(p.getUUID()); return o != null ? o : get(p.level().getServer()); }
    @Override public int get(MinecraftServer s) { return (int) Math.floorMod(now(s), (long) DAY); }
    @Override public void set(MinecraftServer s, int time, int fade) {
        int go = Math.floorMod(time - get(s), DAY);
        if (fade <= 0 || go == 0) { left = 0; if (go != 0) { s.clockManager().addTicks(clock(s), go); again(s); } }
        else { left = go; ticks = fade; }
    }
    @Override public void hold(MinecraftServer s, boolean stopped) {
        if (stopped && left > 0) { s.clockManager().addTicks(clock(s), left); left = 0; }       // a scene begins: be there
        s.clockManager().setPaused(clock(s), stopped); again(s);
    }
    private void tick(MinecraftServer s) {
        if (left <= 0) return;
        int step = ticks <= 2 ? left : Math.min(left, Math.max(1, (int) ((long) left * 2 / ticks)));
        left -= step; ticks -= 2;
        s.clockManager().addTicks(clock(s), step); again(s);
    }
    private void again(MinecraftServer s) { for (UUID u : own.keySet()) { ServerPlayer p = s.getPlayerList().getPlayer(u); if (p != null && Saga.inHogwarts(p)) show(p); } }
}
