package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Beam lock. Uses magic's struggle when it is there; otherwise tap in time with the pulse. */
final class BeamGame extends Game {
    static final int PULSE = 20; Prop rival; final Map<Pupil, Double> power = new HashMap<>(); final Map<Pupil, Integer> tapped = new HashMap<>(); final Set<Pupil> won = new HashSet<>(); boolean real;
    void begin() {
        rival = prop("actor:" + r.s("rival", "dummy"), at(0, 0, 5), color()); rival.yaw(f.yaw() + 180); rival.state(1);
        for (Pupil p : pupils) { power.put(p, 50.0); warp(p, at(two() ? pupils.indexOf(p) * 3 - 1.5 : 0, 0, -1.5), f.yaw()); }
        if (!two()) { Pupil p = owner(0); real = a.struggle(p, rival, ok -> { if (m.game() != this) return; if (ok) { m.event(p, "beam"); pass(); } else { miss(p.pos().add(0, 1, 0), "beam"); if (m.game() == this) fail("beam"); } }); }
        if (!real) say("beam.pulse");
    }
    void tick() {
        if (real) { if (t > 1200) pass(); return; }
        if (t < 40) return; boolean beat = t % PULSE == 0;
        if (beat) a.sound("mastery.pulse", rival.pos(), 1, 1);
        for (Pupil p : pupils) if (!won.contains(p)) {
            double x = power.merge(p, -r.d("push", 0.22) / ease(), Double::sum); V from = p.eye().add(0, -0.3, 0), to = rival.pos().add(0, 1.4, 0), mid = from.lerp(to, Math.clamp(x / 100, 0.05, 0.95));
            if (t % 4 == 0) { a.beam(from, mid, color(), 5); a.beam(to, mid, 0xFFE0607A, 5); } if (beat) a.burst("pulse", mid, 0xFFFFFFFF, 0.8);
            if (x >= 100) { won.add(p); good(rival.pos().add(0, 1.4, 0), color()); m.event(p, "beam"); if (won.size() >= pupils.size()) { pass(); return; } }
            else if (x <= 0) { power.put(p, 50.0); miss(p.pos().add(0, 1.2, 0), "beam"); if (m.game() == this) fail("beam"); return; }
        }
    }
    boolean input(Pupil p, Input in, boolean sneak) {
        if (real || t < 40 || won.contains(p)) return real; int beat = Math.round(t / (float) PULSE); if (tapped.getOrDefault(p, -1) == beat) return true; tapped.put(p, beat);
        boolean on = Math.abs(t - beat * PULSE) <= 5 * ease(); power.merge(p, on ? 9.0 : -4.0, Double::sum); a.sound(on ? "mastery.note" : "mastery.miss", p.pos(), 0.7, 1); return true;
    }
    double progress() { double b = 0; for (double x : power.values()) b = Math.max(b, x); return b / 100; }
}
