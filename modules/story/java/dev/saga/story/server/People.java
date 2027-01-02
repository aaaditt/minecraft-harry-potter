package dev.saga.story.server;

import dev.saga.core.api.*;
import dev.saga.story.Lines;
import dev.saga.story.Things;
import dev.saga.story.script.Beats;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/**
 * Where everybody is. A person exists as a line in this table all the time and has a body only while a player is near, so there is never more than one of each and
 * nothing is saved or loaded for people nobody sees. Scenes move the line; the body follows.
 */
final class People {
    private static final double SEEN = 72, GONE = 96;
    static final class Who { final Lines.Person p; Vec3 at, face, to; double speed; int pose, stuck; boolean scene, hidden; SagaNpc body; Entity figure; Vec3 last; Who(Lines.Person p) { this.p = p; } }
    private final Map<String, Who> all = new LinkedHashMap<>(); private final Stagehand w;
    People(Stagehand w) { this.w = w; for (Lines.Person p : Lines.people().values()) if (p.body()) all.put(p.id(), new Who(p)); }

    /** Everybody who is in no scene goes to the usual place for this stage. */
    void releaseAll() { for (Who x : all.values()) release(x); }
    void release(String who) { Who x = all.get(who); if (x != null) release(x); }
    private void release(Who x) {
        x.scene = x.hidden = false; x.to = null; x.pose = 0; x.face = null; String m = x.p.spot(w.stage()); x.at = m == null ? null : w.at0(m); if (x.at == null) gone(x, false); else if (x.body != null) { if (x.body.position().distanceToSqr(x.at) > 4) gone(x, false); else x.body.act(0); }
    }
    void place(String who, Vec3 at, Vec3 face) {
        Who x = all.get(who); if (x == null) { Saga.LOG.error("Nobody is called {}", who); return; }
        x.scene = true; x.hidden = false; x.to = null; x.at = at; x.face = face; x.pose = 0;
        if (x.body != null && x.body.isAlive()) { x.body.getNavigation().stop(); x.body.act(0); x.body.snapTo(at.x, at.y, at.z, yaw(x, x.body.getYRot()), 0); x.body.setYHeadRot(x.body.getYRot()); x.body.setYBodyRot(x.body.getYRot()); }
    }
    void hide(String who) { Who x = all.get(who); if (x == null) return; x.scene = x.hidden = true; x.to = null; x.at = null; gone(x, true); }
    Vec3 where(String who) { Who x = all.get(who); return x == null || x.hidden || x.at == null ? null : x.body != null && x.body.isAlive() ? x.body.position() : x.at; }
    void walk(String who, Vec3 to, double speed) { Who x = all.get(who); if (x == null || x.at == null) return; if (x.to == null) x.stuck = 0; x.to = to; x.speed = speed; x.face = null; }
    void pose(String who, int pose) { Who x = all.get(who); if (x == null) return; x.pose = pose; if (pose == 1 && sit(w.level(), x) && x.body != null) stand(x.body, x); if (x.body != null) x.body.act(pose); }
    /** Whoever sits where a seat or a step is sits on its front edge with the back to the wall of it, not inside. True: the place has changed. */
    private static boolean sit(ServerLevel l, Who x) {
        if (l == null || x.at == null) return false; BlockPos b = BlockPos.containing(x.at.add(0, .1, 0)); if (!l.isLoaded(b) || x.at.y - b.getY() > .2) return false; var s = l.getBlockState(b); var shape = s.getCollisionShape(l, b); if (shape.isEmpty()) return false;
        if (x.face == null && s.getBlock() instanceof net.minecraft.world.level.block.StairBlock) { var d = s.getValue(net.minecraft.world.level.block.StairBlock.FACING).getOpposite(); x.face = x.at.add(d.getStepX() * 4, 0, d.getStepZ() * 4); }
        Vec3 f = x.face == null ? Vec3.ZERO : x.face.subtract(x.at).multiply(1, 0, 1).normalize().scale(.3); double top = 0, px = .5 + f.x, pz = .5 + f.z; for (var a : shape.toAabbs()) if (px >= a.minX && px <= a.maxX && pz >= a.minZ && pz <= a.maxZ) top = Math.max(top, a.maxY);
        if (top <= 0 || top > .95) return false; x.at = new Vec3(b.getX() + px, b.getY() + top, b.getZ() + pz); return true;
    }
    SagaNpc body(String who) { Who x = all.get(who); return x == null || x.body == null || !x.body.isAlive() ? null : x.body; }

    private static float yaw(Who x, float now) { if (x.face == null) return now; Vec3 d = x.face.subtract(x.at); return d.horizontalDistanceSqr() < .01 ? now : (float) Math.toDegrees(Math.atan2(-d.x, d.z)); }
    /** Voldemort has the body of the bosses module, with his own aura. The tag keeps it alive without a fight. False: that module is not there, and he gets a plain figure. */
    private boolean figure(ServerLevel l, Who x) {
        EntityType<?> t = net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getOptional(Saga.id("voldemort")).orElse(null); Entity e = t == null ? null : t.create(l, EntitySpawnReason.EVENT); if (e == null) return false;
        e.addTag("hogwarts_saga.figure"); stand(e, x); if (!l.addFreshEntity(e)) return false; x.figure = e; Fx.attach(e, "dread_1", 72000); return true;
    }
    private static void stand(Entity e, Who x) { float y = yaw(x, e.getYRot()); e.snapTo(x.at.x, x.at.y, x.at.z, y, 0); e.setYHeadRot(y); e.setYBodyRot(y); }
    private void gone(Who x, boolean smoke) {
        if (x.figure != null) { Entity e = x.figure; x.figure = null; if (!e.isRemoved()) { if (smoke && e.level() instanceof ServerLevel l) Fx.burst(l, "dark_step", e.position().add(0, 1.2, 0), 0xFF040406, 1); e.discard(); } }
        SagaNpc b = x.body; x.body = null; if (b == null || b.isRemoved()) return; if (smoke && b.level() instanceof ServerLevel l) Fx.burst(l, "dust", b.position().add(0, 1, 0), 0xFFB8B0C8, .8f); b.discard();
    }

    /** Every two ticks. */
    void tick(ServerLevel l, List<ServerPlayer> players, int now) {
        int i = 0;
        for (Who x : all.values()) {
            i++; if (x.at == null || x.hidden) { if (x.body != null || x.figure != null) gone(x, false); continue; }
            if (x.figure != null) { if (x.figure.isRemoved() || x.figure.level() != l || nearest(players, x.at) > GONE) gone(x, false); else if (x.figure.position().distanceToSqr(x.at) > .25) stand(x.figure, x); continue; }
            if (x.body != null && (!x.body.isAlive() || x.body.level() != l)) { x.at = x.body.level() == l ? x.body.position() : x.at; x.body = null; }
            if ((now / 2 + i) % 5 == 0) { double d = nearest(players, x.body != null ? x.body.position() : x.at); if (x.body == null && d < SEEN) spawn(l, x); else if (x.body != null && d > GONE) { x.at = x.body.position(); gone(x, false); } }
            if (x.body == null) { if (x.to != null) { x.at = Beats.toward(x.at, x.to, .28 * x.speed); if (x.at.equals(x.to)) { x.at = w.ground(x.to); x.to = null; } } continue; }
            step(l, x, players, now);
        }
    }
    private static double nearest(List<ServerPlayer> l, Vec3 at) { double d = 1e9; for (ServerPlayer p : l) d = Math.min(d, p.position().distanceTo(at)); return d; }
    private void spawn(ServerLevel l, Who x) {
        BlockPos b = BlockPos.containing(x.at); if (!l.isLoaded(b)) return; if (x.p.id().equals("voldemort") && figure(l, x)) return;
        SagaNpc n = Things.PERSON.create(l, EntitySpawnReason.EVENT); if (n == null) return;
        if (x.pose == 1) sit(l, x); n.company = w.tale.company(); n.become(x.p); n.act(x.pose); float yaw = x.face != null ? yaw(x, 0) : room(l, b); n.snapTo(x.at.x, x.at.y, x.at.z, yaw, 0); n.setYHeadRot(yaw); n.setYBodyRot(yaw); if (floats(x)) n.setNoGravity(true);
        x.body = n; if (!l.addFreshEntity(n)) x.body = null;
    }
    private static final Set<String> FLOATS = Set.of("myrtle", "grey_lady", "cadmus", "ghost_dumbledore", "ghost_snape", "ghost_imogen", "voldemort", "reflection", "doe", "hat", "shade");
    private static boolean floats(Who x) { return FLOATS.contains(x.p.id()); }
    /** Without a direction people look into the room: to where the view is longest. */
    private static float room(ServerLevel l, BlockPos at) {
        int best = -1; float yaw = 0; int[][] d = {{0, 1, 0}, {-1, 0, 90}, {0, -1, 180}, {1, 0, 270}};
        for (int[] v : d) { int n = 0; while (n < 12) { BlockPos q = at.offset(v[0] * (n + 1), 1, v[1] * (n + 1)); if (!l.isLoaded(q) || !l.getBlockState(q).getCollisionShape(l, q).isEmpty()) break; n++; } if (n > best) { best = n; yaw = v[2]; } }
        return yaw;
    }
    private void step(ServerLevel l, Who x, List<ServerPlayer> players, int now) {
        SagaNpc b = x.body; Vec3 at = b.position();
        if (x.to != null) {
            double left = at.distanceTo(x.to); if (left < 1.3) { b.getNavigation().stop(); x.at = at; x.to = null; x.stuck = 0; return; }
            if (floats(x)) { Vec3 n = Beats.toward(at, x.to, .28 * x.speed); b.setPos(n); b.face(x.to); return; }
            if ((now / 2) % 8 == 0 || b.getNavigation().isDone()) { b.getNavigation().moveTo(x.to.x, x.to.y, x.to.z, Math.max(.5, x.speed)); if (x.last != null && x.last.distanceTo(at) < .4) x.stuck++; else x.stuck = 0; x.last = at; }
            if (x.stuck > 8) {                                     // no way there on foot: a few blocks along the straight line, or the end of it
                x.stuck = 0; Vec3 n = w.ground(Beats.toward(at, x.to, 5)); if (n.distanceTo(x.to) >= left - .5) n = w.ground(x.to);
                Fx.burst(l, "dust", at.add(0, 1, 0), 0xFFB8B0C8, .6f); b.snapTo(n.x, n.y, n.z, b.getYRot(), 0);
            }
            return;
        }
        // back to the place, if something moved the body
        if (at.distanceToSqr(x.at) > 2.5 * 2.5) b.snapTo(x.at.x, x.at.y, x.at.z, b.getYRot(), 0);
        if (x.pose == 3 || x.pose == 6) return;
        if (x.face != null && b.lookUntil < now) { b.face(x.face); return; }
        ServerPlayer near = null; double d = 36; for (ServerPlayer p : players) { double k = p.distanceToSqr(b); if (k < d) { d = k; near = p; } }
        if (near != null) { b.getLookControl().setLookAt(near, 30, 30); if (b.lookUntil >= now) b.face(near.position()); }
    }
    void clear() { for (Who x : all.values()) gone(x, false); }

    /** For the other modules. */
    void place(String id, BlockPos pos, float yaw) { Vec3 v = Vec3.atBottomCenterOf(pos); place(id, v, v.add(-Math.sin(Math.toRadians(yaw)) * 4, 0, Math.cos(Math.toRadians(yaw)) * 4)); }
}
