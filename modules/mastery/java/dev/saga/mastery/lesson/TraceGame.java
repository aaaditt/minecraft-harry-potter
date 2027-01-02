package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Charms: a light runs along points on a beat; follow it with the crosshair. memory hides the points, cushions fly, stations wander round the room. */
final class TraceGame extends Game {
    static final int WAIT = 0, NEXT = 1, HIT = 2, HIDDEN = 3, LOST = 4;
    final List<V> off = new ArrayList<>(); final List<Prop> orbs = new ArrayList<>(); final List<Integer> due = new ArrayList<>(); int[] res;
    int beat, shape, shapes, lost, showFrom, endAt; Prop charm, ribbon; private boolean flying; V centre;
    private final List<double[]> cushions = new ArrayList<>(); private final List<Prop> cushionProps = new ArrayList<>();

    void begin() { beat = r.i("beat", 16); shapes = r.i("shapes", 1); next(); }
    private V board() {
        int n = r.i("stations", 0);
        if (n == 0) return a.path("lesson.charms.board").size() == 1 && r.b("board") ? a.path("lesson.charms.board").get(0).add(0, 0.5, 0) : at(0, 2.6, 6);
        double k = Math.PI * 2 * shape / n; return at(Math.sin(k) * 5.5, 2.4, Math.cos(k) * 5.5);
    }
    private void next() {
        for (Prop p : orbs) drop(p); drop(ribbon); orbs.clear(); off.clear(); due.clear(); lost = 0; centre = board(); endAt = 0;
        int n = r.i("points", 5); V right = centre.sub(o).flat().norm().right(); Set<Integer> used = new HashSet<>(); int gx = rnd(5), gy = rnd(4);
        for (int i = 0; i < n; i++) {
            for (int tries = 0; i > 0 && tries < 60; tries++) { int x = Math.clamp(gx + rnd(5) - 2, 0, 4), y = Math.clamp(gy + rnd(5) - 2, 0, 3); if (!used.contains(x * 4 + y) && (x != gx || y != gy)) { gx = x; gy = y; break; } }
            while (!used.add(gx * 4 + gy)) { gx = rnd(5); gy = rnd(4); }
            off.add(right.mul((gx - 2) * 0.9).add(0, (gy - 1.5) * 0.9, 0));
        }
        showFrom = t + 24; int first = showFrom + (r.b("memory") ? (n + 1) * beat + 16 : beat);
        for (int i = 0; i < n; i++) {
            due.add(first + i * beat);
            Prop p = prop("orb", centre.add(off.get(i)), color()); if (two()) p.only(owner(i)); p.scale(0.35); orbs.add(p);
        }
        res = new int[n]; StringBuilder way = new StringBuilder("ribbon/"); for (V v : off) way.append(way.length() > 7 ? ";" : "").append(String.format(Locale.ROOT, "%.2f,%.2f,%.2f", v.x(), v.y(), v.z())); ribbon = prop(way.toString(), centre, color());
        if (charm == null) { charm = prop("item:feather", at(2.8, 0.92, 5)); charm.scale(1.3); charm.yaw(f.yaw() + 180); if (r.i("stations", 0) == 0) prop("item:desk", at(2.8, 0, 5)).yaw(f.yaw() + 180); } if (r.i("stations", 0) > 0) { charm.look("item:instrument" + shape % 6); charm.scale(1.6); }
    }
    void tick() {
        if (r.i("stations", 0) > 0) { centre = board().add(centre.sub(o).flat().norm().right().mul(Math.sin(t * 0.03) * 1.2)); charm.pos(centre.add(0, -2.0, 0)); }
        for (int i = 0; i < off.size(); i++) orbs.get(i).pos(centre.add(off.get(i))); ribbon.pos(centre);
        cushions();
        if (endAt > 0) { if (t >= endAt) { shape++; if (shape >= shapes) pass(); else next(); } return; }
        boolean memory = r.b("memory"); int w = (int) Math.round(Math.min(6 * ease(), beat / 2.0));
        if (memory && t < due.get(0) - beat) {
            for (int i = 0; i < off.size(); i++) { int s = showFrom + i * beat; orbs.get(i).state(t < s ? WAIT : t < s + beat ? NEXT : HIDDEN); if (t == s) note(i); }
            if (t == due.get(0) - beat - 1) say("trace.yours");
            return;
        }
        boolean open = false;
        for (int i = 0; i < off.size(); i++) {
            if (res[i] != 0) continue;
            open = true; int d = due.get(i); Prop orb = orbs.get(i);
            if (t == d - w - 2 && !memory) orb.state(NEXT);
            if (Math.abs(t - d) <= w && aim(owner(i), centre.add(off.get(i)), 6 * ease())) { res[i] = 1; orb.state(HIT); ribbon.state(i + 1); a.burst("sparkle", centre.add(off.get(i)), color(), 0.5); note(i); lift(); }
            else if (t > d + w) {
                res[i] = 2; orb.state(LOST); lost++; miss(centre.add(off.get(i)), "trace"); if (m.game() != this) return;
                if (lost >= 3) { say("trace.again"); next(); return; }
            }
            break;
        }
        if (!open) {
            a.burst("shockring", charm.pos(), color(), 1); a.sound("mastery.good", charm.pos(), 1, 1.3); endAt = t + 24; ribbon.state(50);
            if (r.i("stations", 0) > 0) say("trace.quiet");
        }
    }
    private void note(int i) { a.sound("mastery.note", centre.add(off.get(i)), 0.8, 0.8 + off.get(i).y() * 0.15 + i * 0.05); }
    private void lift() { if (r.i("stations", 0) == 0) { charm.state(1); charm.pos(charm.pos().add(0, 2.6 / (off.size() * shapes), 0)); } }

    private void cushions() {
        int every = r.i("cushions", 0); if (every == 0) return;
        if (t > 40 && t % every == 0 && endAt == 0) {
            Pupil p = owner(t / every); V from = centre.add(side.mul(rnd(2) == 0 ? 3.4 : -3.4)).add(0, -0.6, 0), d = p.pos().add(0, 1, 0).sub(from).norm().mul(0.42);
            cushions.add(new double[]{from.x(), from.y(), from.z(), d.x(), d.y(), d.z(), 0}); Prop c = prop("item:cushion", from); cushionProps.add(c); a.sound("mastery.whoosh", from, 0.6, 1);
        }
        for (int i = cushions.size() - 1; i >= 0; i--) {
            double[] c = cushions.get(i); for (int k = 0; k < 3; k++) c[k] += c[k + 3]; V at = new V(c[0], c[1], c[2]); cushionProps.get(i).pos(at); boolean gone = ++c[6] > 45;
            for (Pupil p : pupils) if (p.pos().add(0, 1, 0).dist(at) < 0.75) { gone = true; miss(at, "cushion"); if (m.game() != this) return; }
            if (gone) { drop(cushionProps.remove(i)); cushions.remove(i); }
        }
    }
}
