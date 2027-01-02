package dev.saga.magic.quidditch;

import com.magicwizard.entity.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.broom.Brooms;
import dev.saga.magic.item.MagicEntities;
import dev.saga.magic.quidditch.Game.*;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.*;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** One match on the pitch: feeds the players into the rules, moves bots and balls, talks to crowd, commentator and scoreboard. There is only one at a time. */
public final class Match implements Game.Events {
    private static Match now; private static double cost; private static boolean small;
    private final ServerLevel level; private final SagaState.House[] house; private final Game game; private final boolean versus; private final long begun;
    private final Map<Flyer, ServerPlayer> players = new LinkedHashMap<>(); private final Map<Flyer, MatchBot> bots = new HashMap<>(); private final Map<ServerPlayer, Role> wants = new HashMap<>(); private final Map<ServerPlayer, Integer> walking = new HashMap<>();
    private final MatchBall[] balls = new MatchBall[4]; private int quiet, over = -1; private boolean stopped, shown;

    public record Seat(ServerPlayer player, int team, Role role) {}
    public static boolean running() { return now != null; }
    public static boolean plays(ServerPlayer p) { return now != null && now.players.containsValue(p); }
    static boolean owns(Entity e) { return now != null && (now.bots.containsValue(e) || Arrays.asList(now.balls).contains(e)); }

    /** Places on one side. */
    static int room(boolean quick) { return (small ? 4 : 5) - (quick ? 1 : 0); }
    /** Null, or the lang key of the reason why it cannot start. */
    static String start(ServerLevel l, SagaState.House home, SagaState.House rival, boolean versus, boolean quick, double skill, List<Seat> seats) {
        if (now != null) return "match_running"; BlockPos c = Markers.pos("quidditch.centre", Anchors.QUIDDITCH); List<BlockPos> n = Markers.path("quidditch.hoops_north"), s = Markers.path("quidditch.hoops_south"); if (n.size() < 3 || s.size() < 3) return "match_no_pitch";
        V[][] rings = new V[2][3]; for (int i = 0; i < 3; i++) { rings[0][i] = v(Vec3.atCenterOf(n.get(i))); rings[1][i] = v(Vec3.atCenterOf(s.get(i))); }
        now = new Match(l, new SagaState.House[]{home, rival}, new V(c.getX() + 0.5, 72, c.getZ() + 0.5), rings, versus, quick, skill, seats); return null;
    }
    private Match(ServerLevel l, SagaState.House[] h, V centre, V[][] rings, boolean versus, boolean quick, double skill, List<Seat> seats) {
        level = l; house = h; this.versus = versus; begun = System.nanoTime(); game = new Game(centre, rings, small ? 4 : 5, quick, skill, l.getRandom().nextLong(), this); double max = 0, acc = 0.02;
        for (Seat s : seats) {
            Flyer f = game.find(s.team, s.role); if (f == null || f.human) f = game.flyers.stream().filter(x -> x.team == s.team && !x.human).reduce((a, b) -> b).orElseThrow(); f.human = true; players.put(f, s.player); ServerPlayer p = s.player;
            if (p.isPassenger()) p.stopRiding(); p.teleportTo(l, f.at.x(), f.at.y(), f.at.z(), Set.of(), s.team == 0 ? 0 : 180, 0, true); BroomType t = Brooms.best(p); Brooms.lock(p, true); Brooms.mount(p, t); f.max = t.maxSpeed() * Brooms.handling(p).speed(); f.acc = t.acceleration(); if (f.max > max) { max = f.max; acc = f.acc; } p.closeContainer();
        }
        game.brooms(Math.min(1.0, max), acc); game.pause = 80;
        for (Flyer f : game.flyers) if (!f.human) bot(f); int[] kinds = {MatchBall.QUAFFLE, MatchBall.BLUDGER, MatchBall.BLUDGER, MatchBall.SNITCH}; for (int i = 0; i < 4; i++) if (i < 3 || !quick) { MatchBall b = new MatchBall(MagicEntities.BALL, l); b.kind(kinds[i]); Vec3 at = v(ball(i).at); b.snapTo(at.x, i == 3 ? centre.y() - 7 : at.y, at.z, 0, 0); balls[i] = b; if (i < 3) l.addFreshEntity(b); }
        for (ServerPlayer p : players.values()) hello(p); Fx.sound(l, "magic.whistle", v(centre), 2, 1); say("start", 80, house[0].id(), house[1].id());
    }
    static V v(Vec3 a) { return new V(a.x, a.y, a.z); } static Vec3 v(V a) { return new Vec3(a.x(), a.y(), a.z()); }
    private Game.Ball ball(int i) { return i == 0 ? game.quaffle : i < 3 ? game.bludgers[i - 1] : game.snitch; }
    private void bot(Flyer f) { MatchBot b = new MatchBot(MagicEntities.BOT, level); b.show(house[f.team], f.team * 5 + f.slot); b.snapTo(f.at.x(), f.at.y(), f.at.z(), f.fly.yaw, 0); b.setCustomName(name(f)); bots.put(f, b); level.addFreshEntity(b); }
    private Component name(Flyer f) { ServerPlayer p = f == null ? null : players.get(f); return p != null ? p.getDisplayName() : f == null ? Component.empty() : Component.translatable("quidditch.hogwarts_saga.name." + house[f.team].id() + "." + f.slot); }
    private static Component team(SagaState.House h) { return Component.translatable("quidditch.hogwarts_saga.team." + h.id()); }

    // ---- to the clients
    private void hello(ServerPlayer p) {
        CompoundTag t = new CompoundTag(); t.putInt("home", house[0].ordinal()); t.putInt("rival", house[1].ordinal()); t.putInt("team", flyer(p).team); int[] r = new int[18]; for (int i = 0; i < 6; i++) { V x = game.rings[i / 3][i % 3]; r[i * 3] = (int) Math.floor(x.x()); r[i * 3 + 1] = (int) Math.floor(x.y()); r[i * 3 + 2] = (int) Math.floor(x.z()); } t.putIntArray("rings", r);
        t.putIntArray("stands", Markers.path("quidditch.stands").stream().flatMapToInt(b -> java.util.stream.IntStream.of(b.getX(), b.getY(), b.getZ())).toArray()); t.putIntArray("towers", Markers.path("quidditch.towers").stream().flatMapToInt(b -> java.util.stream.IntStream.of(b.getX(), b.getY(), b.getZ())).toArray()); t.putBoolean("glow", Skills.getPath(p, Subject.FLYING) == Skills.PATH_A); Net.send(p, "match", t); board(p);
    }
    private Flyer flyer(ServerPlayer p) { for (var e : players.entrySet()) if (e.getValue() == p) return e.getKey(); return null; }
    private void board(ServerPlayer p) {
        Flyer f = flyer(p); if (f == null) return; CompoundTag t = new CompoundTag(); t.putInt("a", game.score[0]); t.putInt("b", game.score[1]); t.putInt("left", Math.max(0, (game.extra ? game.length() + Game.EXTRA : game.length()) - game.time)); t.putInt("role", f.role.ordinal()); Role w = wants.get(p); t.putInt("want", w == null ? -1 : w.ordinal());
        t.putBoolean("mine", game.holder == f); t.putInt("holder", game.holder == null ? -1 : game.holder.team); if (game.holder != null) t.putInt("holder_id", id(game.holder)); if (balls[0] != null) t.putInt("quaffle", balls[0].getId()); t.putBoolean("out", game.out); if (balls[3] != null) t.putInt("snitch", balls[3].getId()); t.putFloat("catch", (float) Math.min(1, f.snitch / Game.CATCH_TICKS)); t.putBoolean("extra", game.extra); t.putInt("pause", game.pause);
        Flyer m = game.holder == f ? game.mate(f) : null; if (m != null) t.putInt("mate", id(m)); Net.send(p, "board", t);
    }
    /** The big board at the pitch, for everybody near it: house points always, the score while a match runs. */
    static void tally(net.minecraft.server.MinecraftServer s) {
        ServerLevel l = s.getLevel(Saga.HOGWARTS); if (l == null) return; CompoundTag t = null;
        for (ServerPlayer p : l.players()) {
            if (Math.hypot(p.getX() - Anchors.QUIDDITCH.x, p.getZ() - Anchors.QUIDDITCH.z) > 130) continue;
            if (t == null) { t = new CompoundTag(); for (SagaState.House h : SagaState.House.values()) t.putInt(h.id(), SagaState.get(s).points(h)); Match m = now; if (m != null) { t.putInt("home", m.house[0].ordinal()); t.putInt("rival", m.house[1].ordinal()); t.putInt("a", m.game.score[0]); t.putInt("b", m.game.score[1]); t.putInt("left", Math.max(0, (m.game.extra ? m.game.length() + Game.EXTRA : m.game.length()) - m.game.time)); } }
            Net.send(p, "tally", t);
        }
    }
    private int id(Flyer f) { Entity e = players.containsKey(f) ? players.get(f) : bots.get(f); return e == null ? -1 : e.getId(); }
    private void cheer(int team) { CompoundTag t = new CompoundTag(); t.putInt("team", team); for (ServerPlayer p : players.values()) Net.send(p, "cheer", t); Fx.sound(level, "vfx.mood.crowd", v(game.centre), 1.6f, 1.1f); }
    /** Lee Jordan. Small things wait until he has finished; goals and the like do not. */
    private void say(String event, int ticks, Object... args) {
        if (quiet > 0 && ticks < 60) return; int n = LINES.getOrDefault(event, 1); Object[] a = Arrays.stream(args).map(x -> x instanceof String s && SagaState.House.byId(s) != null ? team(SagaState.House.byId(s)) : x).toArray(); quiet = ticks + 20;
        Dialogue.subtitle(List.copyOf(players.values()), new Dialogue.Line(Component.translatable("quidditch.hogwarts_saga.lee"), Component.translatable("quidditch.hogwarts_saga." + event + "." + level.getRandom().nextInt(n), a), "warm"), ticks);
    }
    /** How many lines there are for each event; the lang generator reads the same table. */
    public static final Map<String, Integer> LINES = Map.ofEntries(Map.entry("start", 4), Map.entry("goal_us", 8), Map.entry("goal_them", 7), Map.entry("own_goal", 2), Map.entry("save", 6), Map.entry("steal", 5), Map.entry("hit", 6), Map.entry("strike", 3), Map.entry("snitch_out", 3), Map.entry("snitch_near", 3), Map.entry("caught_us", 3), Map.entry("caught_them", 3), Map.entry("win", 3), Map.entry("loss", 3), Map.entry("draw", 1), Map.entry("extra", 2), Map.entry("long", 5));

    // ---- each tick
    static void tick(net.minecraft.server.MinecraftServer s) { if (now != null) { try { now.step(); } catch (RuntimeException e) { Saga.LOG.error("Quidditch match stopped", e); if (now != null) now.stop(); } } }
    /** Whoever is this far from the middle of the pitch (a journey, a teleport) has left the match; a bot takes the place. */
    private static final double AWAY = 140;
    private void step() {
        if (quiet > 0) quiet--; for (var e : List.copyOf(players.entrySet())) { ServerPlayer p = e.getValue(); if (p.isRemoved() || !p.isAlive() || p.level() != level || p.hasDisconnected()) { leave(e.getKey(), p); continue; } if (Math.hypot(p.getX() - game.centre.x(), p.getZ() - game.centre.z()) > AWAY) { leave(e.getKey(), p); Mag.say(p, "match_left"); continue; } boolean rides = p.getVehicle() instanceof BroomEntity; int w = rides ? 0 : walking.merge(p, 1, Integer::sum); if (rides) walking.remove(p); if (w == 40) Mag.say(p, "match_mount"); if (w > 60 && w % 60 == 0 && p.onGround() || w > 100 && over < 0 && w % 100 == 0) Brooms.mount(p, Brooms.best(p)); if (w > 400) { leave(e.getKey(), p); Mag.say(p, "match_left"); } }
        if (players.isEmpty()) { stop(); return; } if (over >= 0) { if (++over > 60) stop(); return; }
        for (var e : players.entrySet()) { Flyer f = e.getKey(); ServerPlayer p = e.getValue(); f.was = f.at; f.at = v(p.position()); Vec3 k = p.getLookAngle(); f.look = v(k); if (f.at.to(f.was) > 6) f.was = f.at; }
        int before = game.pause; long t0 = System.nanoTime(); game.tick(); cost = cost * 0.995 + (System.nanoTime() - t0) / 1e6 * 0.005; if (before == 1) { Fx.sound(level, "magic.whistle", v(game.centre), 2, 1.2f); }
        for (var e : bots.entrySet()) { Flyer f = e.getKey(); MatchBot b = e.getValue(); b.setPos(f.at.x(), f.at.y(), f.at.z()); b.setYRot(f.fly.yaw); b.setXRot(f.fly.pitch); b.state(f.role, f.daze > 0); }
        for (int i = 0; i < 4; i++) { MatchBall b = balls[i]; if (b == null || i == 3 && !game.out) continue; Vec3 at = v(ball(i).at); if (i == 3 && !shown) { shown = true; b.snapTo(at.x, at.y, at.z, 0, 0); level.addFreshEntity(b); } b.setPos(at.x, at.y, at.z); }
        if (game.time % 4 == 0 || game.pause > 0 && game.pause % 10 == 0) for (ServerPlayer p : players.values()) board(p); if (game.time > 200 && game.time % 500 == 0) say("long", 50, name(game.holder == null ? game.last : game.holder), house[0].id(), house[1].id());
        for (var e : players.entrySet()) if (!game.inside(e.getKey().at, 10) && game.time % 60 == 0) Mag.say(e.getValue(), "match_outside");
    }
    private void leave(Flyer f, ServerPlayer p) { players.remove(f); walking.remove(p); wants.remove(p); f.human = false; f.fly.yaw = p.getYRot(); double max = 0.45, acc = 0.02; for (Flyer o : game.flyers) if (!o.human && o != f) { max = o.max; acc = o.acc; break; } f.max = max; f.acc = acc; free(p); if (!players.isEmpty()) bot(f); }
    private void free(ServerPlayer p) { Brooms.lock(p, false); Net.send(p, "match_end"); }
    private void stop() {
        if (stopped) return; stopped = true; Match m = this; now = null; for (Entity e : bots.values()) e.discard(); for (Entity e : balls) if (e != null) e.discard(); for (ServerPlayer p : List.copyOf(players.values())) free(p); if (cost > 0.6) small = true; Saga.LOG.info("Quidditch match over after {} s, rules took {} ms per tick", (System.nanoTime() - m.begun) / 1_000_000_000L, String.format(Locale.ROOT, "%.3f", cost));
    }
    public static void clear() { if (now != null) now.stop(); now = null; }

    // ---- what players do
    static void use(ServerPlayer p, float power) {
        if (!plays(p) || now.over >= 0) return; Flyer f = now.flyer(p); V look = v(p.getLookAngle()); if (now.game.shoot(f, look, power)) { Fx.sound(now.level, "mastery.whoosh", p.position(), 1, 1.1f); return; }
        if (f.role == Role.BEATER && now.game.strike(f, look)) return; if (f.seeker() && now.game.snatch(f)) { Fx.burst(now.level, "sparkle", v(now.game.snitch.at), 0xFFFFD24A, 0.6f); return; } if (f.role == Role.BEATER || f.seeker()) p.swing(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, true);
    }
    static void pass(ServerPlayer p) { if (plays(p) && now.game.pass(now.flyer(p))) Fx.sound(now.level, "mastery.whoosh", p.position(), 1, 1.4f); }
    /** Asked for now, done after the next goal. */
    static void want(ServerPlayer p) { if (!plays(p)) return; Role r = now.wants.getOrDefault(p, now.flyer(p).role); Role[] all = Role.values(); do r = all[(r.ordinal() + 1) % all.length]; while (now.game.find(now.flyer(p).team, r) == null); if (r == now.flyer(p).role) now.wants.remove(p); else now.wants.put(p, r); now.board(p); }

    // ---- what the rules report
    @Override public void goal(Flyer by, int team, boolean own) {
        Vec3 at = v(game.quaffle.at); Fx.burst(level, "confetti", at, house[team].color, 2); cheer(team); if (own) say("own_goal", 60, name(by)); else say(team == 0 ? "goal_us" : "goal_them", 70, name(by), house[team].id(), game.score[0], game.score[1]);
        for (var w : wants.entrySet()) { Flyer f = flyer(w.getKey()); if (f != null && game.swap(f, w.getValue())) Mag.say(w.getKey(), "match_role", Component.translatable("quidditch.hogwarts_saga.role." + w.getValue().name().toLowerCase(Locale.ROOT))); } wants.clear(); for (ServerPlayer p : players.values()) board(p);
    }
    @Override public void save(Flyer k) { Fx.sound(level, "mastery.pick", v(k.at), 1, 0.8f); say("save", 45, name(k), house[k.team].id()); }
    @Override public void take(Flyer f) { Fx.sound(level, "mastery.pick", v(f.at), 0.8f, 1); }
    @Override public void steal(Flyer by, Flyer from) { Fx.sound(level, "mastery.pick", v(by.at), 1, 1.2f); say("steal", 40, name(by), name(from)); }
    @Override public void shot(Flyer by) { if (!by.human) Fx.sound(level, "mastery.whoosh", v(by.at), 0.7f, 1); }
    @Override public void hit(Flyer x, Flyer beater) {
        Fx.sound(level, "mastery.bludger", v(x.at), 1.4f, 0.9f); Fx.burst(level, "clang", v(x.at).add(0, 0.8, 0), 0xFFB8BCC4, 1); ServerPlayer p = players.get(x); if (p != null) { CompoundTag t = new CompoundTag(); t.putInt("ticks", Game.DAZE); Net.send(p, "daze", t); Fx.screen(p, "shock", Game.DAZE); } say("hit", 40, name(x));
    }
    @Override public void strike(Flyer f) { Fx.sound(level, "mastery.bludger", v(f.at), 1.2f, 1.3f); if (level.getRandom().nextInt(3) == 0) say("strike", 40, name(f)); }
    @Override public void snitchOut() { Fx.sound(level, "mastery.wings", v(game.snitch.at), 2, 1.3f); say("snitch_out", 70); }
    @Override public void snitchNear(Flyer f) { say("snitch_near", 60, name(f)); }
    @Override public void extra() { say("extra", 70); Fx.sound(level, "magic.whistle", v(game.centre), 2, 0.9f); }
    @Override public void caught(Flyer f) {
        Fx.burst(level, "confetti", v(f.at), 0xFFFFD24A, 3); cheer(f.team); say(f.team == 0 ? "caught_us" : "caught_them", 80, name(f)); ServerPlayer p = players.get(f); if (p == null) return;
        int s = Math.max(1, (game.time - Game.SNITCH_AT) / 20), best = Mag.data(p).getIntOr("snitch_best", 0); if (best == 0 || s < best) { Mag.data(p).putInt("snitch_best", s); Mag.dirty(p); } SagaEvents.happened(p, "quidditch.snitch"); Saga.advance(p, "brooms/snitch");
        Vec3 a = p.getEyePosition(), side = Mag.flat(p.getLookAngle()); List<Fx.CamKey> k = new ArrayList<>(); for (int i = 0; i < 3; i++) { Vec3 c = a.add(side.yRot(0.5f + i * 0.5f).scale(4)).add(0, 0.8 + i * 0.4, 0), d = a.subtract(c); k.add(new Fx.CamKey(c, (float) Math.toDegrees(Math.atan2(-d.x, d.z)), (float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance())), i == 0 ? 1 : 20)); } Fx.cinematic(List.of(p), k, () -> {});
    }
    @Override public void over(int w) {
        over = 0; Fx.sound(level, "magic.whistle", v(game.centre), 2, 0.8f); if (w < 0) say("draw", 90); else { say(w == 0 ? "win" : "loss", 100, house[w].id(), game.score[0], game.score[1]); cheer(w); }
        for (var e : List.copyOf(players.entrySet())) { board(e.getValue()); int t = e.getKey().team; Prize.finish(e.getValue(), house[t], house[1 - t], w == t, game.quick, versus, game.score[t], game.score[1 - t]); }
    }
}
