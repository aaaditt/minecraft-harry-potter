package dev.saga.vfx;

import dev.saga.core.api.Fx;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.entity.event.v1.ServerEntityLevelChangeEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.EntityTrackingEvents;
import net.fabricmc.fabric.api.networking.v1.PlayerLookup;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.core.BlockPos;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Server half of the Fx API. Keeps only what a player who comes later must still see: moods, long attachments, reflections and running camera scenes. */
final class FxImpl implements Fx.Provider {
    private static final int RANGE = 72;
    private static final class Mood { String id; long since; float pieces = 1; }
    private static final class Scene { Set<UUID> left = new HashSet<>(); long until; Runnable done; }
    private record Kept(Entity e, String effect, long until, List<BlockPos> pools) {}

    private final Map<ResourceKey<Level>, Mood> moods = new HashMap<>();
    private final Map<Integer, Scene> scenes = new HashMap<>();
    private final Map<Integer, Map<String, Kept>> kept = new HashMap<>();
    private int nextScene; private long lastTick = -1; private final Map<String, Vec3> lately = new HashMap<>();

    void listen() {
        ServerLifecycleEvents.SERVER_STOPPED.register(s -> { moods.clear(); own.clear(); scenes.clear(); kept.clear(); });
        ServerPlayConnectionEvents.JOIN.register((h, sender, s) -> sendMood(h.player, 0)); // attachments of a player himself are not in START_TRACKING; travel drops them on his client
        ServerEntityLevelChangeEvents.AFTER_PLAYER_CHANGE_LEVEL.register((p, a, b) -> { sendMood(p, 0); resendOwn(p); leaveScene(p.level().getServer(), p.getUUID()); });
        ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { own.remove(h.player.getUUID()); leaveScene(s, h.player.getUUID()); });
        ServerPlayerEvents.AFTER_RESPAWN.register((old, p, alive) -> { sendMood(p, 0); leaveScene(p.level().getServer(), p.getUUID()); });
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e, source, amount) -> scenes.isEmpty() || !(e instanceof ServerPlayer p) || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY) || !inScene(p.getUUID()));
        EntityTrackingEvents.START_TRACKING.register((e, p) -> { Map<String, Kept> m = kept.get(e.getId()); if (m != null) for (Kept k : m.values()) if (k.e == e) resend(p, k); });
        ServerPlayNetworking.registerGlobalReceiver(Net.SceneOver.TYPE, (m, c) -> { Scene s = scenes.get(m.id()); if (s != null && s.left.remove(c.player().getUUID())) finish(m.id(), s); });
        SagaTick.every("vfx", "scenes", 10, this::check);
    }

    // ---- sending
    private static void send(ServerPlayer p, CustomPacketPayload m) { if (ServerPlayNetworking.canSend(p, m.type())) ServerPlayNetworking.send(p, m); }
    private static void near(ServerLevel l, Vec3 at, double range, CustomPacketPayload m) { double r = range * range; for (ServerPlayer p : l.players()) if (p.distanceToSqr(at) <= r) send(p, m); }
    private static void watching(Entity e, CustomPacketPayload m) { for (ServerPlayer p : PlayerLookup.tracking(e)) send(p, m); if (e instanceof ServerPlayer p) send(p, m); }

    @Override public void burst(ServerLevel l, String effect, Vec3 at, int argb, float scale) {
        if (effect.equals("mark_piece")) { Set<Mood> done = new HashSet<>(); for (ServerPlayer p : l.players()) { Mood m = mood(p); if (done.add(m)) m.pieces = Math.max(0, m.pieces - scale); sendMood(p, 0); } return; }
        if (lastTick != l.getGameTime()) { lastTick = l.getGameTime(); lately.clear(); } lately.put(effect, at); near(l, at, RANGE + 12 * Math.max(0, scale - 1), new Net.Burst(effect, at, argb, Math.clamp(scale, .05f, 12)));
    }
    @Override public void trail(ServerLevel l, String spellId, Entity projectile, int rank, int argb) { near(l, projectile.position(), RANGE + 24, new Net.Trail(spellId, projectile.getId(), Math.clamp(rank, 0, 4), argb)); }
    @Override public void beam(ServerLevel l, String effect, Vec3 from, Vec3 to, int argb, int ticks) { near(l, from.lerp(to, .5), RANGE + from.distanceTo(to) / 2, new Net.Beam(effect, from, to, argb, Math.clamp(ticks, 1, 1200))); }
    @Override public void attach(Entity e, String effect, int ticks) {
        if (ticks <= 0) { detach(e, effect); return; }
        if (!(e.level() instanceof ServerLevel l)) return; keep(l, e, effect, ticks, null); watching(e, new Net.Attach(e.getId(), effect, ticks));
    }
    @Override public void detach(Entity e, String effect) { Map<String, Kept> m = kept.get(e.getId()); if (m != null) m.remove(effect); watching(e, new Net.Attach(e.getId(), effect, 0)); }
    @Override public void shake(ServerLevel l, Vec3 at, float strength, float radius) { near(l, at, Math.max(1, radius), new Net.Shake(at, strength, radius)); }
    @Override public void screen(ServerPlayer p, String effect, int ticks) { send(p, new Net.ScreenFx(effect, Math.max(0, ticks))); }
    @Override public void sound(ServerLevel l, String sound, Vec3 at, float volume, float pitch) {
        if (sound.startsWith("vfx.burst.") && lastTick == l.getGameTime()) { Vec3 b = lately.get(sound.substring(10)); if (b != null && b.distanceToSqr(at) < 64) return; } // the burst brings it
        l.playSound(null, at.x, at.y, at.z, Sounds.event(sound), Sounds.source(sound), volume, pitch); }
    @Override public void struggle(ServerPlayer p, Entity rival, float balance, boolean active) { near(p.level(), p.position(), RANGE, new Net.Struggle(p.getId(), rival == null ? -1 : rival.getId(), balance, active)); }
    @Override public void reflect(ServerLevel l, Entity e, List<BlockPos> pools, int ticks) {
        List<BlockPos> list = List.copyOf(pools.size() > 64 ? pools.subList(0, 64) : pools);
        if (ticks > 0) keep(l, e, "reflect", ticks, list); else { Map<String, Kept> m = kept.get(e.getId()); if (m != null) m.remove("reflect"); }
        for (ServerPlayer p : l.players()) send(p, new Net.Reflect(e.getId(), list, Math.max(0, ticks)));
    }
    private void keep(ServerLevel l, Entity e, String effect, int ticks, List<BlockPos> pools) { kept.computeIfAbsent(e.getId(), i -> new HashMap<>()).put(effect, new Kept(e, effect, l.getGameTime() + ticks, pools)); }
    private void resendOwn(ServerPlayer p) { Map<String, Kept> m = kept.get(p.getId()); if (m != null) for (Kept k : m.values()) if (k.e == p) resend(p, k); }
    private static void resend(ServerPlayer p, Kept k) { int t = (int) (k.until - k.e.level().getGameTime()); if (t > 0) send(p, k.pools == null ? new Net.Attach(k.e.getId(), k.effect, t) : new Net.Reflect(k.e.getId(), k.pools, t)); }

    // ---- moods
    private Mood mood(ServerLevel l) {
        return moods.computeIfAbsent(l.dimension(), k -> { Mood m = new Mood(); m.id = "clear"; m.since = l.getGameTime() - 100000; return m; });
    }
    @Override public void sky(ServerLevel l, String mood, int fade) {
        Mood m = mood(l); if (m.id.equals(mood)) return;
        m.id = mood; m.since = l.getGameTime(); m.pieces = 1; for (ServerPlayer p : l.players()) sendMood(p, Math.max(0, fade));
    }
    /** What one player sees instead of the sky of the level. */
    private final Map<UUID, Mood> own = new HashMap<>();
    private Mood mood(ServerPlayer p) { Mood m = p.level().dimension() == Saga.HOGWARTS ? own.get(p.getUUID()) : null; return m == null ? mood(p.level()) : m; }
    @Override public void sky(ServerPlayer p, String mood, int fade) {
        String was = mood(p).id; if (mood == null) own.remove(p.getUUID());
        else if (!own.containsKey(p.getUUID()) || !own.get(p.getUUID()).id.equals(mood)) { Mood m = new Mood(); m.id = mood; m.since = p.level().getGameTime(); own.put(p.getUUID(), m); }
        if (!was.equals(mood(p).id)) sendMood(p, Math.max(0, fade));
    }
    private void sendMood(ServerPlayer p, int fade) { ServerLevel l = p.level(); Mood m = mood(p); send(p, new Net.Sky(m.id, fade, (int) Math.clamp(l.getGameTime() - m.since, 0, 1_000_000), m.pieces)); }

    // ---- camera scenes
    @Override public void cinematic(List<ServerPlayer> to, List<Fx.CamKey> path, Runnable done) {
        Scene s = new Scene(); int id = ++nextScene, length = 0; for (Fx.CamKey k : path) length += Math.max(0, k.ticks());
        if (!path.isEmpty() && path.size() <= 128) for (ServerPlayer p : to) { leaveScene(p.level().getServer(), p.getUUID()); if (p.isAlive() && !p.hasDisconnected() && ServerPlayNetworking.canSend(p, Net.Scene.TYPE)) { p.stopUsingItem(); s.left.add(p.getUUID()); send(p, new Net.Scene(id, path)); } }
        if (s.left.isEmpty()) { done.run(); return; }
        s.done = done; s.until = to.getFirst().level().getServer().getTickCount() + length + 100L; scenes.put(id, s);
    }
    private boolean inScene(UUID p) { for (Scene s : scenes.values()) if (s.left.contains(p)) return true; return false; }
    private void leaveScene(MinecraftServer server, UUID p) {
        for (int id : Set.copyOf(scenes.keySet())) { Scene s = scenes.get(id); if (s == null || !s.left.remove(p)) continue; ServerPlayer o = server.getPlayerList().getPlayer(p); if (o != null && !o.hasDisconnected()) send(o, new Net.Scene(id, List.of())); finish(id, s); }
    }
    private void finish(int id, Scene s) { if (s.left.isEmpty() && scenes.remove(id) != null) s.done.run(); }
    private void check(MinecraftServer server) {
        for (int id : Set.copyOf(scenes.keySet())) { Scene s = scenes.get(id); if (s == null) continue; s.left.removeIf(u -> { ServerPlayer p = server.getPlayerList().getPlayer(u); return p == null || !p.isAlive(); }); if (server.getTickCount() > s.until) s.left.clear(); finish(id, s); }
        for (Iterator<Map<String, Kept>> i = kept.values().iterator(); i.hasNext(); ) { Map<String, Kept> m = i.next(); m.values().removeIf(k -> k.e.isRemoved() || k.e.level().getGameTime() >= k.until); if (m.isEmpty()) i.remove(); }
    }
}
