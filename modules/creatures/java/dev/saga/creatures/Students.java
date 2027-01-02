package dev.saga.creatures;

import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** The timetable: morning, noon and evening have a round each, some always stand in the gallery. Beds at night, nobody in fights, nobody out on the evenings of chapter 5 while that chapter is being played. */
final class Students {
    private Students() {}
    static final int MOST = 14;
    private static final List<Student> ALL = new ArrayList<>(); private static String slot = ""; private static int next;
    static int count() { return ALL.size(); }
    static void clear() { ALL.forEach(net.minecraft.world.entity.Entity::discard); ALL.clear(); slot = ""; }
    static String slot(int t, MinecraftServer s) {
        if (Residents.war(s)) return "";       // classes go on in every other chapter, before the story has begun and whenever it waits
        if (t >= SchoolTime.DAWN || t < 4000) return "morning"; if (t < 11500) return "noon"; if (t < SchoolTime.NIGHT) return StoryMode.playing(s, Stage.C5_DECREE, Stage.C6_BEQUEST) ? "" : "evening"; return "";
    }
    static void keep(MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s); if (l == null) return; ALL.removeIf(e -> e.isRemoved()); String now = slot(SchoolTime.get(s), s); List<ServerPlayer> all = l.players();
        if (!now.equals(slot)) { slot = now; for (int i = 0; i < ALL.size(); i++) give(ALL.get(i), i); }
        for (Student e : List.copyOf(ALL)) if (now.isEmpty() ? !near(all, e.position(), 12) || e.tickCount > 6000 : !Residents.near(all, e.position(), Residents.FAR) || Bosses.near(e.blockPosition(), 64)) { e.discard(); ALL.remove(e); }
        if (now.isEmpty() || ALL.size() >= (StoryMode.playing(s, Stage.C6_BEQUEST, Stage.C7_BELL) ? MOST / 2 : MOST) || Residents.count() >= Residents.MAX) return;
        // one or two a second, never right in front of somebody
        for (int k = 0; k < 2 && ALL.size() < MOST; k++) {
            List<Vec3> r = round(next); if (r.isEmpty()) { next++; return; } int step = l.getRandom().nextInt(r.size()); Vec3 at = r.get(step); BlockPos b = BlockPos.containing(at); next++;
            if (!Residents.near(all, at, Residents.NEAR) || Residents.near(all, at, 14) || Bosses.near(b, 64) || !l.getBlockState(b).getCollisionShape(l, b).isEmpty() || !l.getBlockState(b.above()).getCollisionShape(l, b.above()).isEmpty()) continue;
            int look = free(); Student e = Residents.spawn(l, Kinds.STUDENT, at, look); if (e == null) continue; e.round = r; e.step = step; e.dir = l.getRandom().nextBoolean() ? 1 : -1; l.addFreshEntity(e); ALL.add(e);
        }
    }
    private static boolean near(List<ServerPlayer> all, Vec3 at, double d) { return Residents.near(all, at, d); }
    private static int free() { int[] n = new int[12]; for (Student e : ALL) n[Math.floorMod(e.look(), 12)]++; int best = (next * 5) % 12; for (int i = 0; i < 12; i++) { int k = (next * 5 + i) % 12; if (n[k] < n[best]) best = k; } return best; }
    /** Every fourth one belongs to the gallery. */
    private static List<Vec3> round(int i) { var m = Markers.path("npc.student." + (i % 4 == 3 ? "gallery" : slot)); return m.stream().map(Vec3::atBottomCenterOf).toList(); }
    private static void give(Student e, int i) { e.round = slot.isEmpty() ? List.of() : round(i); e.step = 0; e.dir = 1; }

    /** Those within 12 blocks look at a spell; a bang makes them jump. */
    static void cast(ServerPlayer p, String spell) {
        for (Student e : ALL) if (!e.isRemoved() && e.distanceToSqr(p) < 144 && e.getRandom().nextInt(3) > 0) { e.face(p.position()); switch (spell) { case "bombarda", "bombarda_maxima", "confringo", "reducto", "expulso", "periculum" -> e.show("jump", 24); case "lumos", "lumos_maxima", "expecto_patronum", "orchideous", "avis" -> e.show("look_up", 50); default -> { if (e.getRandom().nextInt(2) == 0) e.show("look_up", 44); } } }
    }
    static void points(SagaState.House h, int gained) { if (gained <= 0) return; boolean heard = false; for (Student e : ALL) if (!e.isRemoved() && e.house() == h) { e.show("cheer", 46); if (!heard) { heard = true; e.sound(CreatureSounds.STUDENT, 0.8f, 1.2f); } } }
}
