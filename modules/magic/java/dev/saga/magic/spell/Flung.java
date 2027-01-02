package dev.saga.magic.spell;

import dev.saga.core.api.*;
import dev.saga.magic.Mag;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Watches bodies after a push: walls, water, ledges and what they are thrown at. */
public final class Flung {
    private Flung() {}
    private static final class Track { Entity e; ServerPlayer by; int until; double top; boolean wet; float wall, hurl; Vec3 last; }
    private static final List<Track> ALL = new ArrayList<>();
    /** wall: damage when it hits a wall; hurl: damage for it and whatever it lands on. */
    static void watch(Entity e, ServerPlayer by, float wall, float hurl) {
        ALL.removeIf(t -> t.e == e); Track t = new Track(); t.e = e; t.by = by; t.until = Mag.now() + 40; t.top = e.getY(); t.wet = e.isInWater(); t.wall = wall; t.hurl = hurl; t.last = e.getDeltaMovement(); ALL.add(t);
    }
    static void tick() {
        for (Track t : List.copyOf(ALL)) {
            Entity e = t.e; if (e.isRemoved() || Mag.now() > t.until || !(e.level() instanceof ServerLevel l)) { ALL.remove(t); continue; }
            t.top = Math.max(t.top, e.getY());
            if (e instanceof LivingEntity b && !Mag.friend(e, t.by)) {
                if (!t.wet && e.isInWater()) { t.wet = true; Skills.note(t.by, Subject.DEFENCE, "into_water"); }
                if (t.top - e.getY() > 3) { Skills.note(t.by, Subject.CHARMS, "push_ledge"); t.top = 1e9; }
                if (t.wall > 0 && e.horizontalCollision && t.last.horizontalDistance() > 0.25) { Mag.hurt(l, b, t.by, t.wall); Fx.burst(l, "dust", Mag.mid(e), 0xFFB0A898, 1); t.wall = 0; }
            }
            if (t.hurl > 0) {
                LivingEntity hit = Mag.nearest(l, Mag.mid(e), 1.6, x -> x != e && x != t.by && !Mag.friend(x, t.by) && !Mag.person(x));
                if (hit != null || (e.horizontalCollision || e.onGround()) && t.until - Mag.now() < 36) {
                    if (hit != null) Mag.hurt(l, hit, t.by, t.hurl); if (e instanceof LivingEntity b && !Mag.friend(e, t.by)) Mag.hurt(l, b, t.by, t.hurl); Fx.burst(l, "impact", Mag.mid(e), 0xFFE8E8E8, 1); t.hurl = 0;
                }
            }
            t.last = e.getDeltaMovement();
        }
    }
    static void clear() { ALL.clear(); }
}
