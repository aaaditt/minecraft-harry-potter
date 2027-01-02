package dev.saga.mastery.lesson;

import com.google.gson.*;
import dev.saga.mastery.lesson.Arena.*;
import java.nio.file.*;
import java.util.*;
import java.util.function.Consumer;

/** Bots play every lesson and exam without Minecraft. args: folder of lessons, folder of lang file. Exit code 1 on any problem. */
public final class LessonSim {
    static final String WHY = System.getProperty("why"); static final Map<String, Integer> why = new TreeMap<>(); static int problems; static JsonObject lang; static final Set<String> missing = new TreeSet<>(), kinds = new TreeSet<>(), sounds = new TreeSet<>(), effects = new TreeSet<>();
    static void bad(String s) { problems++; System.out.println("  PROBLEM " + s); }

    static final class FProp implements Prop {
        V at; int state; boolean gone, seen; Pupil only; String kind; FProp(V v) { at = v; }
        public V pos() { return at; } public void pos(V v) { if (Double.isNaN(v.x() + v.y() + v.z())) throw new IllegalStateException("NaN position"); at = v; } public void yaw(double y) {} public void look(String k) { kinds.add(k); } public void color(int c) {}
        public void state(int s) { state = s; } public int state() { return state; } public void scale(double s) {} public void label(String k, Object... a) { text("lesson.hogwarts_saga." + k); } public void only(Pupil p) { only = p; } public void remove() { gone = true; }
    }
    static void text(String k) { if (lang != null && !lang.has(k)) missing.add(k); }
    static class FArena implements Arena {
        final Random rng; final List<FProp> props = new ArrayList<>(); final V base; FArena(long seed, V base) { rng = new Random(seed); this.base = base; }
        public Random rng() { return rng; }
        public Prop spawn(String k, V at) { kinds.add(k); FProp p = new FProp(at); props.add(p); return p; }
        public void burst(String e, V a, int c, double s) { effects.add(e); } public void beam(V a, V b, int c, int t) {} public void sound(String i, V a, double v, double p) { sounds.add(i); }
        public List<V> path(String m) {
            V c = switch (m) { case "anchor:courtyard" -> base.add(0, 0, 90); case "anchor:great_hall" -> base.add(40, 0, 20); case "anchor:transfiguration" -> base.add(55, 0, 50); case "anchor:library" -> base.add(45, 10, 70); case "anchor:owlery" -> base.add(-95, 30, 50); case "anchor:hagrid" -> base.add(-145, -17, 90); default -> base; };
            return Layout.points(m, c);
        }
        public boolean struggle(Pupil p, Prop r, Consumer<Boolean> w) { return false; }
        long live() { return props.stream().filter(p -> !p.gone).count(); }
    }
    static class FPupil implements Pupil {
        final String name; V pos, look = new V(0, 0, -1); boolean sneak, sprint, mounted, landed = true; int brews; final Set<String> learned = new HashSet<>(); String want; int cool; boolean idle; double err; Random rng; Machine m;
        FPupil(String n, V p) { name = n; pos = p; }
        public V pos() { return pos; } public V eye() { return pos.add(0, sneak ? 1.27 : 1.62, 0); } public V look() { return look; } public boolean sneaking() { return sneak; } public boolean sprinting() { return sprint; } public boolean landed() { return landed; } public boolean mounted() { return mounted; }
        public boolean mount(String w, Prop a) { mounted = true; return true; } public void dismount() { mounted = false; } public void warp(V at, double yaw) { pos = at; look = V.ofYaw(yaw); }
        public void say(String k, Object... a) { if (WHY != null && k.startsWith("miss.") && m != null && m.def.id.equals(WHY)) why.merge(k, 1, Integer::sum); text("lesson.hogwarts_saga." + k); if (k.startsWith("cast.")) want = k.substring(5); } public void learn(String s) { learned.add(s); } public void lend(String i) {} public int bowTicks() { return 40; }
        public int brew(String r, V c) { return ++brews > 40 ? 1 : 0; }
        void face(V v) { look = v.sub(eye()).norm(); if (err > 0) look = look.add((rng.nextDouble() - .5) * err, (rng.nextDouble() - .5) * err, (rng.nextDouble() - .5) * err).norm(); }
        void walk(V v, double speed) { pos = pos.towards(v, speed); }
        void ground(V v, double speed) { V n = pos.towards(new V(v.x(), v.y(), v.z()), speed); pos = n; }
        boolean press(Input i, boolean s) { if (cool > 0) return false; cool = 5; m.input(this, i, s); return true; }
        /** attack comes at most every 15 ticks, as in magic's bolt */
        boolean bolt(boolean s) { if (cool > 0) return false; cool = 15; m.input(this, Input.BOLT, s); return true; }
    }

    // ------------------------------------------------------------ the bots
    static void play(Machine m, FPupil p, int t) {
        if (p.cool > 0) p.cool--; if (p.idle) return;
        if (m.phase() == Machine.Phase.CAST && t % 25 == 0 && p.want != null) { m.input(p, Input.SPELL, false); m.cast(p, p.want); return; }
        if (m.phase() != Machine.Phase.PLAY || !m.pupils.contains(p)) return;
        Game g = m.game(); p.sneak = false;
        boolean slip = p.err > 0 && p.rng.nextInt(400) == 0; if (slip) { p.bolt(false); return; }
        switch (g) {
            case TraceGame x -> { for (int i = 0; i < x.off.size(); i++) if (x.res[i] == 0) { if (x.owner(i) == p) p.face(x.centre.add(x.off.get(i))); break; } dodgeCushions(x, p, t); }
            case CharmsGames.Sort x -> {
                Integer h = x.held.get(p); if (h == null) { for (int i = 0; i < x.at.size(); i++) if (x.at.get(i) != null && x.fly[i] == 0 && !x.held.containsValue(i)) { if (p.pos.dist(x.at.get(i)) > 8) p.walk(new V(x.at.get(i).x(), p.pos.y(), x.at.get(i).z()), .2); p.face(x.at.get(i)); p.press(Input.SPELL, false); break; } }
                else { p.face(x.baskets.get(x.kind.get(h))); p.bolt(false); }
            }
            case CharmsGames.Route x -> { V s = x.stops.get(x.i); if (p.pos.dist(s) > 6) p.ground(s, .21); p.face(s.add(0, .8, 0)); if (p.pos.dist(s) < 8 && p.cool == 0) { p.cool = 20; m.input(p, Input.SPELL, false); m.cast(p, x.spells.get(x.i)); } }
            case TellGame x -> tell(x, p, t);
            case PotionGames.Rush x -> rush(x, p, t);
            case PotionGames.Real x -> {}
            case PotionGames.Taste x -> {
                Integer c = x.carry.get(p); if (c != null) { V s = x.stands.get(x.what[c]); go(p, s, 3.2); p.face(s); if (p.eye().dist(s) < 4.2) p.press(Input.SPELL, false); }
                else for (int i = 0; i < 5; i++) if (!x.placed.contains(i) && !x.carry.containsValue(i)) { V b = x.bottles.get(i); go(p, b, 3.2); p.face(b); if (p.eye().dist(b) < 4.2) p.press(Input.SPELL, false); break; }
            }
            case PotionGames.Order x -> order(x, p);
            case HerbGames.Creep x -> creep(x, p, t);
            case HerbGames.Gather x -> { V s = x.spots.get(x.kinds.indexOf(x.order.get(x.i))); go(p, s, 1.6); p.face(s.add(0, .5, 0)); if (p.pos.flatDist(s) < 2.5) p.press(Input.SPELL, false); }
            case HerbGames.Willow x -> { go(p, new V(x.knot.x(), p.pos.y(), x.knot.z()), 7); p.face(x.knot); if (p.eye().dist(x.knot) < 9.5) p.bolt(false); }
            case CreatureGames.Bow x -> {
                if (x.stage == 0) { p.face(x.home.add(0, 1.1, 0)); if (!x.raised && p.pos.flatDist(x.home) > 5) p.walk(x.home, .1); }
                else if (x.stage == 1) { p.face(x.home.add(0, 1.1, 0)); p.sneak = true; p.look = x.home.add(0, 1.1, 0).sub(p.eye()).norm(); }
                else if (x.stage == 2) { go(p, x.home, 3); p.face(x.home.add(0, 1.2, 0)); if (x.fright >= 0) p.sneak = true; else if (x.frights == 0) p.press(Input.SPELL, false); }
                else if (x.post < 4) p.walk(x.lap.get(x.post), .15);
            }
            case CreatureGames.Niffler x -> {
                V away = x.at(-5.5, 0, 5.5); p.walk(away, .15); if (x.coins.isEmpty() && x.in.size() < x.beasts.size()) { p.face(x.ring); p.bolt(false); }
            }
            case CreatureGames.Foal x -> {
                if (x.lead != p) return; V fo = x.foal.pos();
                if (x.mood == 0) { V w = x.way.get(Math.min(x.i, x.way.size() - 1)); p.face(w.add(0, 1, 0)); p.walk(w, .12); if (fo.flatDist(p.pos) > 8) p.walk(fo, .3); }
                else if (x.mood == 1) { p.face(fo); p.sneak = true; } else if (x.mood == 2) p.look = p.pos.sub(fo).flat().norm(); else { p.face(fo.add(0, .5, 0)); p.press(Input.SPELL, false); }
            }
            case CreatureGames.Tracks x -> p.ground(x.path.get(x.i), .21);
            case CreatureGames.Lure x -> { int k = x.at.getOrDefault(p, 0); if (k >= x.path.size()) return; V to = x.path.get(k); Prop near = null; for (Prop s : x.spiders) if (s.pos().dist(p.pos) < 12 && (near == null || s.pos().dist(p.pos) < near.pos().dist(p.pos))) near = s;
                if (near != null && near.pos().dist(to) < 7) { V side = to.sub(p.pos).flat().norm().right(); V l = near.pos().add(side.mul(9)); if (l.flatDist(p.pos) > 11.5) l = p.pos.add(l.sub(p.pos).flat().norm().mul(11)); p.look = new V(l.x(), p.pos.y() + .1, l.z()).sub(p.eye()).norm(); if (x.wait == 0) p.bolt(false); if (near.pos().dist(to) < 4.2 || near.pos().dist(p.pos) < 4) return; } p.ground(to, .21); }
            case FlyGames.Course x -> { int i = x.at.getOrDefault(p, 0); if (i >= x.gates.size() && x.friend != null) p.walk(x.friend.pos(), .3); if (i < x.gates.size()) { V to = x.gates.get(i).add(0, -.6, 0); if (x.friend != null && x.owner(0) == p && x.friend.pos().dist(p.pos) > 40) to = x.friend.pos(); p.look = to.sub(p.pos).norm(); boolean chased = false; for (int b = 0; b < x.balls.size(); b++) if (x.calm.get(b) == 0 && x.balls.get(b).pos().dist(p.pos) < 6 && x.owner(b) == p) chased = true; p.walk(to, x.ghost != null || chased ? .62 : .42); p.landed = false; } }
            case FlyGames.Hover x -> { if (!x.hovered.contains(p)) { p.walk(x.cube, .4); p.landed = false; } else { p.walk(x.carpet, .4); p.landed = p.pos.dist(x.carpet) < .5; } }
            case FlyGames.Snitch x -> p.walk(x.ball.pos().add(0, -.8, 0), .45);
            case FlyGames.Post x -> { V to = x.to.get(x.i); p.walk(to, .45); p.landed = p.pos.dist(to) < 1; }
            case SkyGames.Orrery x -> {
                if (x.solvedAt >= 0 || x.two() && x.owner(m.round()) == p || x.wait > 0) return;
                int[] ord = x.n == 3 ? new int[]{0, 1, 2} : new int[]{0, 1, 2, 3, 4}; for (int k : ord) { int d = Math.floorMod(x.goal[k] - x.pos[k], 8); if (d == 0) continue; p.face(x.knobAt.get(k)); if (d <= 4) p.bolt(false); else p.press(Input.SPELL, false); return; }
            }
            case SkyGames.Stars x -> p.look = x.sky.get(x.odd).sub(p.eye()).norm();
            case SkyGames.Walk x -> p.ground(x.way.get(x.i), .21);
            case SkyGames.Dials x -> { V d = x.at.get(x.i); go3(p, d, 3); p.face(d.add(0, 1.4, 0)); if (x.now != x.sign && p.eye().dist(d.add(0, 1.4, 0)) < 6 && x.wait == 0) p.bolt(false); }
            case ShapeGames.Pattern x -> {
                if (x.knock > 0 || t % 2 == 1 || x.t <= x.lookUntil + 12 || x.wait > 0) return;
                for (int i = 0; i < 9; i++) if (x.s.now[i] != x.s.want[i] && (!x.two() || i % 3 == 1 || (i % 3 == 0) == (p == x.owner(0)))) { p.face(x.s.at.get(i)); boolean back = Math.floorMod(x.s.now[i] - x.s.want[i], 4) == 1; p.sneak = back; p.face(x.s.at.get(i)); p.bolt(back); return; }
            }
            case ShapeGames.Gallery x -> { for (int k = 0; k < x.stands.size(); k++) if (!x.done.contains(k)) { var s = x.stands.get(k); go(p, x.at.get(k).add(1.5, 0, 1.5), 1); for (int i = 0; i < 3; i++) if (s.now[i] != s.want[i]) { p.face(s.at.get(i)); if (p.eye().dist(s.at.get(i)) < 6) p.bolt(Math.floorMod(s.now[i] - s.want[i], 4) == 1); return; } return; } }
            case BoardGames.Chess x -> chess(x, p);
            case BoardGames.Turning x -> turning(x, p);
            case BoutGame x -> { for (BoutGame.Side s : x.sides) if (s.p == p) { if (x.versus) { if (x.clock > 5 && s.move < 0) duelPress(p, p.rng.nextInt(3)); return; } p.look = s.at.add(0, 1.2, 0).sub(p.eye()).norm(); if (x.clock > 12 && s.move < 0 && s.plan >= 0) duelPress(p, (s.plan + 1) % 3); } }
            case BeamGame x -> { if (x.t >= 40 && (x.t + (int) (p.err * 60)) % 20 == 0) { p.cool = 0; p.press(Input.BOLT, false); } }
            default -> throw new IllegalStateException("no bot for " + g.getClass());
        }
    }
    static void duelPress(FPupil p, int move) { if (move == 0) p.bolt(false); else p.press(move == 1 ? Input.WARD : Input.SPELL, move == 1); }
    static void go(FPupil p, V to, double stop) { V v = new V(to.x(), p.pos.y(), to.z()); if (p.pos.flatDist(v) > stop) p.walk(v, .21); }
    static void go3(FPupil p, V to, double stop) { if (p.pos.dist(to) > stop) p.walk(to, .21); }
    static void dodgeCushions(TraceGame x, FPupil p, int t) { try { var f = TraceGame.class.getDeclaredField("cushions"); f.setAccessible(true); for (double[] c : (List<double[]>) f.get(x)) { V at = new V(c[0], c[1], c[2]); if (at.dist(p.pos.add(0, 1, 0)) < 4.5) { V d = new V(c[3], 0, c[5]).norm().right(); double side = p.pos.sub(at).dot(d) >= 0 ? 1 : -1; p.pos = p.pos.add(d.mul(.2 * side)); return; } } if (p.pos.flatDist(x.o) > .3) p.walk(new V(x.o.x(), p.pos.y(), x.o.z()), .08); } catch (ReflectiveOperationException e) { throw new RuntimeException(e); } }
    static void tell(TellGame x, FPupil p, int t) {
        if (x.mode.equals("motes") && x.shades.stream().noneMatch(s -> !s.over && !s.lie && s.owner == p && s.kind != 1)) p.look = x.motes.get(x.bright).sub(p.eye()).norm();
        TellGame.Shade mine = null; for (var s : x.shades) if (!s.over && s.owner == p && !s.lie) { mine = s; break; }
        if (mine != null && t % 1 == 0 && x.t - mine.from > 7) { if (mine.kind == 1) p.pos = p.pos.add(mine.line.right().mul(.21 * (p.pos.x() > x.o.x() ? 1 : -1) * Math.signum(mine.line.right().x() + 1e-9))); else { p.look = mine.at.add(0, 1.2, 0).sub(p.eye()).norm(); if (mine.kind == 3) p.bolt(false); else p.press(Input.WARD, true); } return; }
        if (x.mode.equals("patrol") && x.shades.isEmpty() && x.station < x.path.size()) p.ground(x.path.get(x.station), .21);
    }
    static void rush(PotionGames.Rush x, FPupil p, int t) {
        for (int k = 0; k < x.brews.size(); k++) { var b = x.brews.get(k); if (b.fire != null && !b.done && b.heat < .35 && x.carry.get(p) == null && x.stirrer(p)) { go(p, b.pot, 2.5); p.face(b.pot); p.bolt(false); if (p.pos.flatDist(b.pot) < 3) return; } }
        PotionGames.Rush.Brew best = null; for (var b : x.brews) if (!b.done && (b.steps[b.i] < 6 ? x.fetcher(p) : x.stirrer(p)) && (best == null || b.due < best.due)) best = b; if (best == null) return;
        int s = best.steps[best.i]; Integer c = x.carry.get(p);
        if (s < 6) { if (c != null && c != s) { p.face(x.shelves.get(s)); if (p.eye().dist(x.shelves.get(s)) < 5) p.press(Input.SPELL, false); }
            if (c == null) { V h = x.shelves.get(s); go(p, h, 3); p.face(h); if (p.eye().dist(h) < 5) p.press(Input.SPELL, false); } else { go(p, best.pot, 2.4); p.face(best.pot); if (p.eye().dist(best.pot) < 4.5) p.press(Input.SPELL, false); } }
        else { go(p, best.pot, 1.9); if (p.pos.flatDist(best.pot) < 2.6) { double a = x.t * .11 * (s == 10 ? 1 : -1); p.look = best.pot.add(Math.cos(a) * .7, 0, Math.sin(a) * .7).sub(p.eye()).norm(); } }
    }
    static void order(PotionGames.Order x, FPupil p) {
        int k = x.pupils.indexOf(p); Integer c = x.carry.get(p); V pot = x.pots.get(k); int goal = -1, n = 0; for (int i = 0; i < x.beds.size(); i++) if (!x.cured.contains(i) && n++ % x.pupils.size() == k % x.pupils.size()) { goal = i; break; } if (goal < 0) { for (int i = 0; i < x.beds.size(); i++) if (!x.cured.contains(i) && x.pupils.size() == 1) goal = i; if (goal < 0) return; }
        int[] need = x.need.get(goal); List<Integer> mix = x.mix.get(k);
        if (c != null && c >= 100) { int bed = -1; for (int i = 0; i < x.beds.size(); i++) if (!x.cured.contains(i) && x.need.get(i)[0] * 6 + x.need.get(i)[1] == c - 100) bed = i; if (bed < 0) { p.press(Input.WARD, true); return; } V b = x.beds.get(bed); go(p, b, 3); p.face(b); if (p.eye().dist(b) < 4.2) p.press(Input.SPELL, false); }
        else if (c != null) { go(p, pot, 2.4); p.face(pot); if (p.eye().dist(pot) < 4.5) p.press(Input.SPELL, false); }
        else if (mix.size() == 2) { go(p, pot, 2.4); p.face(pot); if (p.eye().dist(pot) < 4.5) p.press(Input.SPELL, false); }
        else { int s = mix.isEmpty() ? need[0] : mix.contains(need[0]) ? need[1] : need[0]; V h = x.shelves.get(s); go(p, h, 3); p.face(h); if (p.eye().dist(h) < 5) p.press(Input.SPELL, false); }
    }
    static void creep(HerbGames.Creep x, FPupil p, int t) {
        boolean still = x.phase == 2 || x.phase == 1 && x.since > 6; V to = null;
        if (x.mandrake) to = x.bearer == p ? x.start : x.bearer == null && x.potted < x.pods.size() && x.owner(x.potted) == p ? x.pods.get(x.potted) : null;
        else if (x.got.size() == x.pods.size()) to = x.start; else for (int i = 0; i < x.pods.size(); i++) if (!x.got.contains(i) && (to == null || p.pos.flatDist(x.pods.get(i)) < p.pos.flatDist(to))) to = x.pods.get(i);
        if (x.mandrake && x.bearer == p && x.wake < 60 && !x.calmed) p.press(Input.SPELL, false);
        if (still && !x.lights.isEmpty() && x.lights.get(x.lights.size() - 1).flatDist(p.pos) < 3) still = false;
        if (still || to == null) return; V n = p.pos.towards(new V(to.x(), p.pos.y(), to.z()), .21); for (Prop v : x.sweep) if (v.pos().flatDist(n) < 1.7 && v.pos().flatDist(n) < v.pos().flatDist(p.pos)) return; p.pos = n;
    }
    static void chess(BoardGames.Chess x, FPupil p) {
        if (x.over.contains(p)) return; int[] c = x.on.get(p); int best = 99; V to = null; for (int u = 0; u < 8; u++) for (int v = 0; v < 8; v++) if (x.legal(c[0], c[1], u, v)) { int d = x.steps(u, v); if (d >= 0 && d < best) { best = d; to = x.square(u, v); } }
        if (to == null) return; int[] u = x.under(p); p.walk(to, .21);
    }
    static void turning(BoardGames.Turning x, FPupil p) {
        if (x.over.contains(p)) return; int[] u = x.under(p); if (u == null) return; int ny = u[1] + 1; V next = x.square(u[0], ny);
        if (x.prop[u[0]][ny] != null && x.row[u[0]][ny] != 2) { p.face(next.add(0, .4, 0)); V here = x.square(u[0], u[1]); p.walk(here, .1); if (p.pos.dist(here) < .3) p.bolt(false); return; }
        if (x.t % 400 > 385 && x.prop[u[0]][ny] != null) return; p.walk(next, .21);
    }

    // ------------------------------------------------------------ runs
    record Out(Machine m, int ticks, FArena a, String note) {}
    static Out run(Def d, long seed, int players, double err, boolean idle, int leaveAt, int joinAt, int max, int tries) {
        V floor = new V(0, 81, 0); FArena a = new FArena(seed, floor); Random rng = new Random(seed * 31 + 7); List<FPupil> ps = new ArrayList<>(); for (int i = 0; i < 2; i++) { FPupil p = new FPupil("p" + i, floor.add(i * 1.5, 0, 0)); p.err = err; p.idle = idle; p.rng = rng; ps.add(p); }
        Machine m = new Machine(d, a, new ArrayList<Pupil>(ps.subList(0, players)), floor, new V(0, 0, -1), -1, tries); for (FPupil p : ps) p.m = m; List<FPupil> in = new ArrayList<>(ps.subList(0, players));
        int t = 0; for (; t < max && !m.over(); t++) {
            m.tick(); for (FPupil p : List.copyOf(in)) play(m, p, t);
            if (t == leaveAt) { m.leave(in.remove(1)); } if (t == joinAt && in.size() == 1) { in.add(ps.get(1)); m.join(ps.get(1)); }
        }
        m.stop(); if (a.live() != 0) bad(d.id + ": " + a.live() + " props left behind"); return new Out(m, t, a, "");
    }
    public static void main(String[] args) throws Exception {
        if (args.length > 1) lang = JsonParser.parseString(Files.readString(Path.of(args[1]))).getAsJsonObject();
        List<Def> defs = new ArrayList<>(); try (var s = Files.list(Path.of(args[0]))) { for (Path p : s.sorted().toList()) defs.add(new Def(p.getFileName().toString().replace(".json", ""), JsonParser.parseString(Files.readString(p)).getAsJsonObject())); }
        System.out.printf("%-24s %7s %7s | %7s %7s | %8s | %s%n", "lesson", "good s", "miss", "two s", "miss", "clumsy", "passes clumsy bot");
        for (Def d : defs) { if (WHY != null && !WHY.equals(d.id)) continue;
            int N = 12, lim = 20 * 60 * 9; double[] s1 = new double[4]; int[] pass = new int[3], miss = new int[3]; double[] secs = new double[3];
            for (int i = 0; i < N; i++) {
                Out o = run(d, i + 1, 1, 0, false, -1, -1, lim, 0); if (o.m.phase() == Machine.Phase.PASSED) pass[0]++; miss[0] += o.m.mistakes(); secs[0] += o.ticks / 20.0;
                o = run(d, i + 101, 2, 0, false, -1, -1, lim, 0); if (o.m.phase() == Machine.Phase.PASSED) pass[1]++; miss[1] += o.m.mistakes(); secs[1] += o.ticks / 20.0;
                int tries = 0; do o = run(d, i + 201 + tries * 50, 1, .06, false, -1, -1, lim, tries++); while (d.exam && o.m.phase() == Machine.Phase.FAILED && tries < 8); if (o.m.phase() == Machine.Phase.PASSED) pass[2]++; miss[2] += o.m.mistakes(); secs[2] += tries;
                run(d, i, 1, 0, true, -1, -1, 3000, 0); run(d, i, 2, 0, false, 300 + i * 37, -1, lim, 0); run(d, i, 1, 0, false, -1, 160 + i * 53, lim, 0); run(d, i, 2, 0, false, 200 + i * 20, 500 + i * 40, lim, 0);
            }
            System.out.printf("%-24s %7.0f %7.1f | %7.0f %7.1f | %8.1f | %d/%d, tries %.1f%n", d.id, secs[0] / N, miss[0] / (double) N, secs[1] / N, miss[1] / (double) N, miss[2] / (double) N, pass[2], N, secs[2] / N);
            if (pass[0] < N) bad(d.id + ": a good player alone passes only " + pass[0] + "/" + N); if (pass[1] < N) bad(d.id + ": two good players pass only " + pass[1] + "/" + N); if (pass[2] < N) bad(d.id + ": a clumsy player passes only " + pass[2] + "/" + N);
        }
        if (lang != null) for (String k : missing) bad("no text " + k);
        Files.write(Path.of(args.length > 2 ? args[2] : "sim-uses.txt"), List.of("kinds " + kinds, "sounds " + sounds, "effects " + effects)); if (WHY != null) System.out.println(why); System.out.println(problems == 0 ? "ALL GOOD" : problems + " problems"); System.exit(problems == 0 ? 0 : 1);
    }
}
