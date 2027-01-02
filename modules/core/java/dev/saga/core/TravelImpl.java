package dev.saga.core;

import com.magicwizard.duel.DuelService;
import dev.saga.core.api.Anchors;
import dev.saga.core.api.Bosses;
import dev.saga.core.api.Fx;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Skills;
import dev.saga.core.api.Stage;
import dev.saga.core.api.StoryMode;
import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Travel;
import dev.saga.core.compat.WheelGuard;
import dev.saga.core.world.MapPlacer;
import dev.saga.core.world.Spots;
import net.fabricmc.fabric.api.entity.event.v1.ServerEntityLevelChangeEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.portal.TeleportTransition;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/** Every journey waits until the place is built and its chunks are loaded, then happens in one step. */
public final class TravelImpl implements Travel.Provider {
    /** exact: a saved player position, used as it is. Otherwise the nearest place to stand is taken. */
    private record Trip(ServerLevel level, Vec3 to, float yaw, float pitch, boolean exact, int since, boolean[] told, boolean[] chosen) {}
    private static final Map<UUID, Trip> TRIPS = new HashMap<>();

    static void init() {
        Travel.provide(new TravelImpl());
        SagaTick.every("core", "journeys", 1, TravelImpl::tick);
        ServerPlayerEvents.LEAVE.register(p -> { TRIPS.remove(p.getUUID()); MapPlacer.want(p, null); });
        ServerEntityLevelChangeEvents.AFTER_PLAYER_CHANGE_LEVEL.register((p, from, to) -> { if (to.dimension() == Saga.HOGWARTS) entered(p, false); });
        ServerPlayerEvents.JOIN.register(p -> { if (Saga.inHogwarts(p)) entered(p, true); });
        ServerPlayerEvents.AFTER_RESPAWN.register((old, p, alive) -> { if (Saga.inHogwarts(p) && !Saga.inHogwarts(old)) entered(p, false); });
    }
    static void clear() { TRIPS.clear(); }
    private static void entered(ServerPlayer p, boolean login) {
        MapPlacer.start(p.level().getServer());
        SagaEvents.ENTERED.invoker().on(p, login);
        PlayerData.of(p).setFlag("been_here", true);
    }

    /** To a safe bed that is not built yet. */
    public static void wake(ServerPlayer p, BlockPos bed) { start(p, p.level(), Vec3.atBottomCenterOf(bed), 180, 0, false); }
    static boolean travelling(ServerPlayer p) { return TRIPS.containsKey(p.getUUID()); }
    /** /hogwarts and the portkey: there and back. */
    public static boolean toggle(ServerPlayer p) { return Saga.inHogwarts(p) ? Travel.leave(p) : own(p, enter(p)); }
    /** Followers in chapter 1 to the scene that is open, everybody else to the usual arrival place. */
    static boolean enter(ServerPlayer p) {
        if (Saga.hogwarts(p.level().getServer()) == null) { p.sendSystemMessage(Component.translatable("hogwarts_saga.core.travel.no_world")); return false; }
        Component no = busy(p); if (no != null) { p.sendSystemMessage(no); return false; }
        if (!PlayerData.of(p).flag("letter_signed")) Enrol.sign(p);
        Stage st = SagaState.get(p).stage();
        // the first scene begins in the back yard, in front of the brick wall that has yet to open; the anchor lies behind it
        if (StoryMode.follows(p) && (st == Stage.C1_LETTER || st == Stage.C1_WAND)) return start(p, Saga.hogwarts(p.level().getServer()), Vec3.atBottomCenterOf(Markers.pos("story.brick_wall", Anchors.DIAGON)), Anchors.DIAGON.yaw, 0, false);
        if (st.ordinal() < Stage.C1_SORTING.ordinal() && st.anchor != null && StoryMode.follows(p)) return go(p, st.anchor);
        return start(p, Saga.hogwarts(p.level().getServer()), Vec3.atBottomCenterOf(Markers.pos("story.arrival", Anchors.ARRIVAL)), 180, 0, false);
    }
    /** The player asked for this journey himself. If a fight, a duel or a lesson begins while he waits for it, it is off; where a scene takes him he arrives in any case. */
    private static boolean own(ServerPlayer p, boolean started) { Trip t = TRIPS.get(p.getUUID()); if (started && t != null) t.chosen[0] = true; return started; }
    private static Component busy(ServerPlayer p) {
        if (!p.isAlive()) return Component.empty();
        if (Bosses.fightOf(p) != null || DuelService.isDueling(p)) return Component.translatable("hogwarts_saga.core.travel.fight");
        if (Skills.busy(p)) return Component.translatable("hogwarts_saga.core.travel.lesson");
        return Travel.refusal(p);
    }
    private static boolean go(ServerPlayer p, Anchors a) { return start(p, Saga.hogwarts(p.level().getServer()), a.center(), a.yaw, 0, false); }

    @Override public boolean to(ServerPlayer p, Anchors a, boolean force) {
        if (Saga.hogwarts(p.level().getServer()) == null) return false;
        if (!force) {
            Component no = busy(p);
            if (no == null && !a.travel) no = Component.translatable("hogwarts_saga.core.travel.not_there");
            if (no == null && !PlayerData.of(p).unlocked().contains(a)) no = Component.translatable("hogwarts_saga.core.travel.unknown", a.title());
            if (no != null) { p.sendSystemMessage(no); return false; }
        }
        return force ? go(p, a) : own(p, go(p, a));
    }
    @Override public boolean leave(ServerPlayer p) {
        if (!Saga.inHogwarts(p)) return false;
        Component no = busy(p); if (no != null) { p.sendSystemMessage(no); return false; }
        PlayerData.Back b = PlayerData.of(p).back(); ServerLevel l = b == null ? null : p.level().getServer().getLevel(b.dim());
        if (l != null) return own(p, start(p, l, b.pos(), b.yaw(), b.pitch(), true));
        TeleportTransition home = p.findRespawnPositionAndUseSpawnBlock(false, TeleportTransition.DO_NOTHING);      // came here by a command: bed or world spawn
        if (home.newLevel().dimension() == Saga.HOGWARTS) { ServerLevel o = p.level().getServer().overworld(); return start(p, o, Vec3.atBottomCenterOf(o.getHeightmapPos(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING, p.level().getServer().getRespawnData().pos())), 0, 0, false); }
        return start(p, home.newLevel(), home.position(), home.yRot(), home.xRot(), true);
    }
    @Override public void visit(ServerPlayer p, ServerPlayer friend) {
        if (p == friend || !visitable(p, friend)) return; p.sendSystemMessage(Component.translatable("hogwarts_saga.core.travel.friend_asked", friend.getDisplayName()));
        Dialogue.ask(friend, Component.translatable("hogwarts_saga.core.travel.friend_ask", p.getDisplayName()), 20, a -> {
            if (p.hasDisconnected()) return; if (a != 1) { p.sendSystemMessage(Component.translatable("hogwarts_saga.core.travel.friend_no", friend.getDisplayName())); return; }
            if (visitable(p, friend)) own(p, start(p, friend.level(), friend.position(), friend.getYRot(), 0, false));
        });
    }
    private static boolean visitable(ServerPlayer p, ServerPlayer friend) {
        Component no = busy(p); if (no == null && (friend.hasDisconnected() || !Saga.inHogwarts(friend) || busy(friend) != null)) no = Component.translatable("hogwarts_saga.core.travel.friend_busy", friend.getDisplayName());
        if (no != null) p.sendSystemMessage(no); return no == null;
    }
    @Override public void hop(ServerPlayer p, String marker) {
        if (!Saga.inHogwarts(p)) return;
        if (!Markers.has(marker)) { Saga.LOG.error("No marker {} to hop to", marker); return; }
        Fx.screen(p, "fade", 30);
        start(p, p.level(), Vec3.atBottomCenterOf(Markers.path(marker).getFirst()), p.getYRot(), 0, false);
    }

    private static boolean start(ServerPlayer p, ServerLevel l, Vec3 to, float yaw, float pitch, boolean exact) {
        MinecraftServer s = p.level().getServer();
        if (l.dimension() == Saga.HOGWARTS) { MapPlacer.start(s); MapPlacer.want(p, BlockPos.containing(to)); }
        TRIPS.put(p.getUUID(), new Trip(l, to, yaw, pitch, exact, s.getTickCount(), new boolean[1], new boolean[1]));
        return true;
    }
    private static void tick(MinecraftServer s) {
        if (TRIPS.isEmpty()) return;
        for (UUID id : List.copyOf(TRIPS.keySet())) {
            Trip t = TRIPS.get(id); ServerPlayer p = s.getPlayerList().getPlayer(id);
            if (p == null || !p.isAlive()) { TRIPS.remove(id); continue; }
            BlockPos at = BlockPos.containing(t.to); int waited = s.getTickCount() - t.since;
            if (t.level.dimension() == Saga.HOGWARTS && !MapPlacer.built(at)) {
                if (waited == 100 && !t.told[0]) { t.told[0] = true; p.sendSystemMessage(Component.translatable("hogwarts_saga.core.travel.building")); }
                continue;
            }
            ChunkPos c = ChunkPos.containing(at); var chunks = t.level.getChunkSource();
            if (waited % 10 == 0 || !t.told[0]) { chunks.addTicketWithRadius(TicketType.PLAYER_SPAWN, c, 2); }
            boolean ready = true;
            for (int x = -1; x <= 1 && ready; x++) for (int z = -1; z <= 1; z++) if (chunks.getChunkNow(c.x() + x, c.z() + z) == null) { ready = false; break; }
            if (!ready && waited < 1200) continue;                  // after a minute they are loaded on the spot, by Spots or the teleport itself
            TRIPS.remove(id); MapPlacer.want(p, null);
            if (t.chosen[0] && (Skills.busy(p) || Bosses.fightOf(p) != null || DuelService.isDueling(p))) continue;              // something has begun while the place was being built
            Vec3 to = t.exact ? t.to : Spots.near(t.level, at);
            if (t.level.dimension() == Saga.HOGWARTS && !Saga.inHogwarts(p)) PlayerData.of(p).rememberHere();
            move(p, t.level, to, t.yaw, t.pitch);
        }
    }
    /** The move itself, with everything that must be put in order before it. */
    public static void move(ServerPlayer p, ServerLevel l, Vec3 to, float yaw, float pitch) {
        WheelGuard.close(p);
        if (p.isSleeping()) p.stopSleepInBed(true, true);
        p.closeContainer();
        p.stopRiding();
        boolean far = p.level() != l;
        p.teleportTo(l, to.x, to.y, to.z, Set.of(), yaw, pitch, true);
        p.resetFallDistance(); p.setPortalCooldown();
        Fx.burst(l, "smoke_apparate", to.add(0, 1, 0), 0xFF5B3A8C, 1);
        if (far) l.playSound(null, BlockPos.containing(to), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.arrive")), net.minecraft.sounds.SoundSource.PLAYERS, 0.8f, 1);
    }
}
