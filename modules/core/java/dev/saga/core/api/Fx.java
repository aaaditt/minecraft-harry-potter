package dev.saga.core.api;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Effects started on the server and drawn by clients, one packet each. vfx implements it; without vfx nothing is drawn. */
public final class Fx {
    private Fx() {}
    /** Camera key: position, look angles, ticks to travel from the previous key. */
    public record CamKey(Vec3 pos, float yaw, float pitch, int ticks) {}
    public interface Provider {
        void burst(ServerLevel l, String effect, Vec3 at, int argb, float scale);
        void trail(ServerLevel l, String spellId, Entity projectile, int rank, int argb);
        void beam(ServerLevel l, String effect, Vec3 from, Vec3 to, int argb, int ticks);
        void attach(Entity e, String effect, int ticks);
        void detach(Entity e, String effect);
        void shake(ServerLevel l, Vec3 at, float strength, float radius);
        void screen(ServerPlayer p, String effect, int ticks);
        void sky(ServerLevel l, String mood, int fadeTicks);
        void sky(ServerPlayer p, String mood, int fadeTicks);
        void reflect(ServerLevel l, Entity e, List<net.minecraft.core.BlockPos> pools, int ticks);
        void sound(ServerLevel l, String sound, Vec3 at, float volume, float pitch);
        void cinematic(List<ServerPlayer> to, List<CamKey> path, Runnable done);
        void struggle(ServerPlayer p, Entity rival, float balance, boolean active);
    }
    private static final Provider NONE = new Provider() {
        public void burst(ServerLevel l, String e, Vec3 a, int c, float s) {}
        public void trail(ServerLevel l, String s, Entity p, int r, int c) {}
        public void beam(ServerLevel l, String e, Vec3 a, Vec3 b, int c, int t) {}
        public void attach(Entity e, String x, int t) {}
        public void detach(Entity e, String x) {}
        public void shake(ServerLevel l, Vec3 a, float s, float r) {}
        public void screen(ServerPlayer p, String e, int t) {}
        public void sky(ServerLevel l, String m, int f) {}
        public void sky(ServerPlayer p, String m, int f) {}
        public void reflect(ServerLevel l, Entity e, List<net.minecraft.core.BlockPos> p, int t) {}
        public void sound(ServerLevel l, String s, Vec3 a, float v, float p) {}
        public void cinematic(List<ServerPlayer> to, List<CamKey> path, Runnable done) { done.run(); }
        public void struggle(ServerPlayer p, Entity r, float b, boolean a) {}
    };
    private static Provider impl = NONE;
    public static void provide(Provider p) { impl = p; }

    /** One-shot effect at a place. Names are in DESIGN.md; an unknown name draws a plain sparkle and logs once. */
    public static void burst(ServerLevel l, String effect, Vec3 at, int argb, float scale) { impl.burst(l, effect, at, argb, scale); }
    /** Follows a projectile until it is gone. rank 0 to 4 picks the look. */
    public static void trail(ServerLevel l, String spellId, Entity projectile, int rank, int argb) { impl.trail(l, spellId, projectile, rank, argb); }
    public static void beam(ServerLevel l, String effect, Vec3 from, Vec3 to, int argb, int ticks) { impl.beam(l, effect, from, to, argb, ticks); }
    public static void attach(Entity e, String effect, int ticks) { impl.attach(e, effect, ticks); }
    public static void detach(Entity e, String effect) { impl.detach(e, effect); }
    public static void shake(ServerLevel l, Vec3 at, float strength, float radius) { impl.shake(l, at, strength, radius); }
    /** Full-screen effect for one player; removed by itself, on death, on dimension change and on login. */
    public static void screen(ServerPlayer p, String effect, int ticks) { impl.screen(p, effect, ticks); }
    /** Sky mood for the whole dimension. Names are in design/moods.json; Stage.mood uses the same ones. The time of day belongs to SchoolTime. */
    public static void sky(ServerLevel l, String mood, int fadeTicks) { impl.sky(l, mood, fadeTicks); }
    /** The sky of one player, for scenes and fights: friends elsewhere keep theirs. Null: that of the level again. */
    public static void sky(ServerPlayer p, String mood, int fadeTicks) { impl.sky(p, mood, fadeTicks); }
    /** Shows an entity mirrored in dark pools: water does not reflect entities by itself. pools = centres, each 5 x 5. 0 ticks ends it.
     * Clients that cannot draw it show a sliding glyph with the same position and facing. */
    public static void reflect(ServerLevel l, Entity e, List<net.minecraft.core.BlockPos> pools, int ticks) { impl.reflect(l, e, pools, ticks); }
    /** sound is a path in our namespace. */
    public static void sound(ServerLevel l, String sound, Vec3 at, float volume, float pitch) { impl.sound(l, sound, at, volume, pitch); }
    /** Skippable by each player; players are safe meanwhile. done runs once, when all have finished or left. */
    public static void cinematic(List<ServerPlayer> to, List<CamKey> path, Runnable done) { impl.cinematic(to, path, done); }
    /** Beam struggle picture. balance 0 (losing) to 1 (winning). */
    public static void struggle(ServerPlayer p, Entity rival, float balance, boolean active) { impl.struggle(p, rival, balance, active); }
}
