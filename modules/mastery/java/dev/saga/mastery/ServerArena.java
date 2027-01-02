package dev.saga.mastery;

import com.magicwizard.entity.*;
import dev.saga.core.api.*;
import dev.saga.mastery.lesson.*;
import net.minecraft.core.Direction;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.Attributes;

import java.util.*;
import java.util.function.Consumer;

/** The games' view of Hogwarts. Props that fall out of loaded chunks come back by themselves. */
final class ServerArena implements Arena {
    /** Entities of vanilla or FH that belong to a lesson carry this tag; whatever still has it when a chunk loads is removed. */
    static final String TAG = "saga_lesson"; private static final Set<UUID> LIVE = new HashSet<>();
    static void mark(Entity e) { e.addTag(TAG); LIVE.add(e.getUUID()); }
    static boolean mine(Entity e) { return LIVE.contains(e.getUUID()); }
    static void unmark(Entity e) { LIVE.remove(e.getUUID()); }
    /** A tagged entity nobody knows comes from a crash. */
    static boolean stray(Entity e) { return e.entityTags().contains(TAG) && !LIVE.contains(e.getUUID()); }
    static void forgetAll() { LIVE.clear(); }
    final ServerLevel level; final Subject subject; final V room; final V laneShift; private final Random rng = new Random(); final List<SProp> props = new ArrayList<>();
    ServerArena(ServerLevel l, Subject s, V room, V laneShift) { level = l; subject = s; this.room = room; this.laneShift = laneShift; }

    public Random rng() { return rng; }
    /** Who fights as "teacher": the one who has the post in this player's story. */
    String rival = "crane";
    public Prop spawn(String kind, V at) { if (kind.equals("actor:teacher")) kind = "actor:" + rival; SProp p = new SProp(kind, at); props.add(p); return p; }
    public void burst(String effect, V at, int color, double scale) { Fx.burst(level, effect, Sessions.vec(at), color, (float) scale); Sessions.sparkle(level, at, effect, color); }
    public void beam(V a, V b, int color, int ticks) { Fx.beam(level, "spell", Sessions.vec(a), Sessions.vec(b), color, ticks); Sessions.line(level, a, b, color); }
    public void sound(String id, V at, double v, double p) { Sessions.play(level, id, Sessions.vec(at), (float) v, (float) p); }
    public List<V> path(String m) { List<V> l = place(m, room); return m.equals("lesson.charms.board") && laneShift.len() > 0 ? l.stream().map(v -> v.add(laneShift)).toList() : l; }
    static V floor(BlockPos b) { return new V(b.getX() + 0.5, b.getY(), b.getZ() + 0.5); }

    /** A marker, "anchor:&lt;id&gt;", or a layout made up near the right place. */
    static List<V> place(String m, V room) {
        if (m.equals("south")) return List.of(room.add(0, 0, 5));      // only as a "face"
        if (m.startsWith("anchor:")) { Anchors a = Anchors.byId(m.substring(7)); return List.of(a == null ? room : floor(a.pos())); }
        if (Markers.has(m)) return Markers.path(m).stream().map(ServerArena::floor).toList();
        Anchors a = switch (m) {
            case "path.flying.rings", "quidditch.centre" -> Anchors.QUIDDITCH; case "path.flying.circuit" -> Anchors.COURTYARD; case "exam.late_corridor", "exam.gallery", "lesson.charms.floor", "lesson.charms.board" -> Anchors.CHARMS;
            case "exam.night_patrol" -> Anchors.COURTYARD; case "exam.forest_gathering", "exam.tracks", "exam.circle", "exam.sky_gates", "story.forest_tracks", "story.clearing_landing" -> Anchors.FOREST; case "story.willow_knot" -> Anchors.WILLOW;
            case "lesson.defence.floor" -> Anchors.DADA; case "lesson.transfiguration.floor" -> Anchors.TRANSFIGURATION; case "lesson.herbology.start", "lesson.herbology.pods" -> Anchors.GREENHOUSE; case "lesson.creatures.pen" -> Anchors.HAGRID;
            case "lesson.astronomy.orrery", "story.tower_foot" -> Anchors.ASTRONOMY; case "lesson.duelling.strip" -> Anchors.GREAT_HALL; case "lesson.duelling.strip2" -> Anchors.REQUIREMENT; default -> null; };
        return Layout.points(m, a == null ? room : floor(a.pos()));
    }
    public V ground(V at) {
        BlockPos b = BlockPos.containing(at.x(), at.y() + 0.01, at.z()); if (!level.isLoaded(b)) return at; CollisionContext any = CollisionContext.empty();
        for (int dy : new int[]{0, 1, -1, 2, -2, 3, -3}) {
            BlockPos q = b.above(dy), u = q.below(); var under = level.getBlockState(u).getCollisionShape(level, u, any); var here = level.getBlockState(q).getCollisionShape(level, q, any);
            if (!here.isEmpty() && here.max(Direction.Axis.Y) <= 0.5 && level.getBlockState(q.above()).getCollisionShape(level, q.above(), any).isEmpty()) return new V(at.x(), q.getY() + here.max(Direction.Axis.Y), at.z());
            if (here.isEmpty() && !under.isEmpty()) return new V(at.x(), u.getY() + under.max(Direction.Axis.Y), at.z());
        }
        return at;
    }
    public boolean sees(V a, V b) { return level.clip(new ClipContext(Sessions.vec(a), Sessions.vec(b), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty())).getType() == HitResult.Type.MISS; }
    public boolean struggle(Pupil p, Prop rival, Consumer<Boolean> won) {
        return rival instanceof SProp r && r.entity instanceof LivingEntity e && BeamStruggle.start(((ServerPupil) p).player, e, BeamStruggle.Rules.LESSON, x -> { if (x != BeamStruggle.Result.CANCELLED) won.accept(x != BeamStruggle.Result.LOST); else won.accept(true); });
    }
    java.util.function.Predicate<net.minecraft.server.level.ServerPlayer> audience;
    void tick() { for (int i = 0; i < props.size(); i++) props.get(i).heal(); }
    void close() { for (SProp p : List.copyOf(props)) p.remove(); props.clear(); }

    final class SProp implements Prop {
        private String kind; private V at; private double yaw, size = 1; private int color = -1, state; private Component label; private UUID viewer; private boolean gone; Entity entity;
        SProp(String kind, V at) { this.kind = kind; this.at = at; }        // the entity comes with the next heal(), after only() and colours are set
        void heal() {
            if (gone || entity != null && !entity.isRemoved()) return;
            BlockPos b = BlockPos.containing(at.x(), at.y(), at.z()); if (!level.isLoaded(b) || !level.isPositionEntityTicking(b)) return;
            if (entity != null) LIVE.remove(entity.getUUID());      // the saved copy of an animal whose chunk went away must not come back beside the new one
            Entity e;
            if (kind.startsWith("mob:")) {
                var type = switch (kind.substring(4)) { case "niffler" -> ModEntities.NIFFLER; case "acromantula" -> ModEntities.ACROMANTULA; default -> ModEntities.HIPPOGRIFF; };
                e = type.create(level, EntitySpawnReason.EVENT); if (e == null) return;
                if (e instanceof Mob m) { m.setNoAi(true); m.setSilent(true); m.setPermanentlyInvulnerable(true); m.setPersistenceRequired(); if (kind.equals("mob:foal")) { var s = m.getAttribute(Attributes.SCALE); if (s != null) s.setBaseValue(0.55); } }
            } else e = kind.startsWith("item:") || !kind.contains(":") ? new LessonProp(Things.PROP, level) : new LessonActor(Things.ACTOR, level);
            mark(e); entity = e; push(); e.snapTo(at.x(), at.y(), at.z(), (float) yaw, 0); e.setYHeadRot((float) yaw); level.addFreshEntity(e);
        }
        private void push() { if (entity instanceof Shown s) { s.kind(kind); s.color(color); s.state(state); s.size((float) size); s.viewer(viewer); s.audience(audience); } if (label != null && entity != null) { entity.setCustomName(label); entity.setCustomNameVisible(true); } }
        public V pos() { return entity != null && entity.isVehicle() ? Sessions.v(entity.position()) : at; }
        public void pos(V v) { at = v; if (entity != null && !entity.isVehicle()) entity.setPos(v.x(), v.y(), v.z()); }
        public void yaw(double y) { yaw = y; if (entity != null && !entity.isVehicle()) { entity.setYRot((float) y); entity.setYHeadRot((float) y); entity.setYBodyRot((float) y); } }
        public void look(String k) { kind = k; if (entity instanceof Shown s) s.kind(k); }
        public void color(int c) { color = c; if (entity instanceof Shown s) s.color(c); }
        public void state(int s) {
            if (state == s) return; state = s; if (entity instanceof Shown x) x.state(s);
            if (entity instanceof HippogriffEntity h) { if (s == 1) Fx.burst(level, "dust", h.position(), 0xFFB0A080, 0.7f); h.setXRot(s == 1 ? -30 : s == 2 ? 40 : 0); }
        }
        public int state() { return state; }
        public void scale(double s) { size = s; if (entity instanceof Shown x) x.size((float) s); }
        public void label(String key, Object... args) { label = Component.translatable("lesson.hogwarts_saga." + key, args); push(); }
        public void only(Pupil p) { viewer = p == null ? null : ((ServerPupil) p).player.getUUID(); if (entity instanceof Shown s) s.viewer(viewer); }
        public void remove() {
            gone = true; props.remove(this); Entity e = entity; entity = null; if (e == null) return; e.ejectPassengers();
            if (e instanceof LessonProp q && kind.startsWith("item:") && !e.isRemoved()) { q.state(LessonProp.LEAVING); Sessions.expire(e, LessonProp.LEAVE_TICKS); } else { e.discard(); LIVE.remove(e.getUUID()); }
        }
    }
}
