package dev.saga.mastery;

import dev.saga.core.api.*;
import dev.saga.mastery.lesson.V;
import dev.saga.mastery.lesson.Def;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.Entity;

import java.util.*;

/** Who teaches what now, and the short talk that starts lessons. A room whose teacher is gone keeps an enchanted quill that knows the lessons. */
final class Teachers {
    private Teachers() {}
    static String id(ServerPlayer p, Subject s) { return id(SagaState.get(p).stage(), s); }
    static String id(Stage st, Subject s) {
        return switch (s) {
            case CHARMS, DUELLING -> "flitwick"; case DEFENCE -> st.ordinal() < Stage.C3_LAKE.ordinal() ? "crane" : "lupin"; case FLYING -> "hooch"; case POTIONS -> "snape"; case HERBOLOGY -> "sprout"; case CREATURES -> "hagrid"; case ASTRONOMY -> "sinistra"; case TRANSFIGURATION -> "mcgonagall";
        };
    }
    static Component name(ServerPlayer p, Subject s) { return Component.translatable("teacher.hogwarts_saga." + id(p, s)); }

    /** From SagaEvents.NPC_TALK, after the story had its turn. */
    static boolean talk(ServerPlayer p, String npc, Entity e) {
        if (!Saga.inHogwarts(p) || Sessions.of(p) != null) return false; Subject best = null; double near = 40;
        for (Subject s : Subject.values()) if (id(p, s).equals(npc)) { Def d = Lessons.get(s.id() + "_1"); if (d == null) continue; double x = Sessions.room(p, d)[0].dist(Sessions.v(p.position())); if (x < near || best == null && s != Subject.DUELLING) { near = Math.min(near, x); best = s; } }
        if (best == null) return false; open(p, best, e); return true;
    }
    /** What this player can do next here: lesson number, or exam rank + 10, 0 = nothing. */
    static int next(ServerPlayer p, Subject s) {
        var x = Data.of(p).get(s); for (int n = 1; n < 4; n++) if (SkillsImpl.storyLesson(p, s, n)) return n;
        if (x.rank > 0 && x.rank < 4 && SkillsImpl.I.exam(p, s, x.rank + 1) == Xp.Why.OK) return 11 + x.rank;
        for (int n = 1; n < 4; n++) if (!x.passed(n)) return SkillsImpl.I.lesson(p, s, n) == Xp.Why.OK ? n : 0;
        return 0;
    }
    static boolean begin(ServerPlayer p, Subject s, int next) { return next > 10 ? Skills.startExam(p, s, next - 10) : next > 0 && Skills.startLesson(p, s, next); }

    static void open(ServerPlayer p, Subject s, Entity e) {
        SkillsImpl.I.meet(p, s);
        List<Component> say = new ArrayList<>(); List<Runnable> run = new ArrayList<>(); var x = Data.of(p).get(s); int next = next(p, s); String k = "mastery.hogwarts_saga.talk.";
        if (next > 0) { say.add(Component.translatable(k + (next == 14 ? "trial" : next > 10 ? "exam" : "lesson"), next > 10 ? Component.translatable("rank.hogwarts_saga." + SkillsImpl.RANK[next - 10]) : next)); run.add(() -> begin(p, s, next)); }
        if (s == Subject.HERBOLOGY && x.rank > 0) { say.add(Component.translatable(k + "bed")); run.add(() -> Garden.open(p, e)); }
        else if (s == Subject.DUELLING && x.passed(1) && friend(p) != null) { say.add(Component.translatable(k + "bout")); run.add(() -> bout(p)); }
        else if (x.rank >= 3) { say.add(Component.translatable(k + "path")); run.add(() -> askPath(p, s, 0)); }
        int again = 0; for (int n = 1; n < 4; n++) if (x.passed(n) && n != next) again = n; int practise = again;
        if (again > 0 && say.size() < 3) { say.add(Component.translatable(k + "again")); run.add(() -> practise(p, s, e)); }
        say.add(Component.translatable(k + "tree")); run.add(() -> Net.open(p, s, 0));
        Component line = Component.translatable(k + (next > 10 ? "ready" : next > 0 ? "welcome" : "later") + "." + s.id(), p.getDisplayName());
        Dialogue.open(p, e, new Dialogue.Script(List.of(new Dialogue.Line(name(p, s), line, "neutral")), say), i -> { if (i >= 0 && i < run.size() && !p.hasDisconnected()) run.get(i).run(); });
    }
    private static void practise(ServerPlayer p, Subject s, Entity e) {
        List<Component> say = new ArrayList<>(); List<Integer> n = new ArrayList<>(); var x = Data.of(p).get(s);
        for (int i = 1; i < 4; i++) if (x.passed(i)) { n.add(i); say.add(Component.translatable("mastery.hogwarts_saga.talk.repeat", i, Component.translatable("grade.hogwarts_saga." + (x.grade[i] - 1)))); }
        Dialogue.open(p, e, new Dialogue.Script(List.of(new Dialogue.Line(name(p, s), Component.translatable("mastery.hogwarts_saga.talk.which"), "neutral")), say), i -> { if (i >= 0 && i < n.size()) Skills.startLesson(p, s, n.get(i)); });
    }
    static void askPath(ServerPlayer p, Subject s, int delay) {
        later(p, delay, () -> { if (Sessions.of(p) != null || Data.of(p).get(s).rank < 3) return;
            Dialogue.open(p, Npcs.get(p, id(p, s)), new Dialogue.Script(List.of(new Dialogue.Line(name(p, s), Component.translatable("mastery.hogwarts_saga.talk.fork"), "warm")),
                    List.of(Component.translatable("mastery.hogwarts_saga.talk.choose", Component.translatable("path.hogwarts_saga." + s.id() + ".1"), Component.translatable("path.hogwarts_saga." + s.id() + ".1.a")), Component.translatable("mastery.hogwarts_saga.talk.choose", Component.translatable("path.hogwarts_saga." + s.id() + ".2"), Component.translatable("path.hogwarts_saga." + s.id() + ".2.a")), Component.translatable("mastery.hogwarts_saga.talk.think"))),
                i -> { if (i == 0 || i == 1) SkillsImpl.I.choosePath(p, s, i + 1); }); });
    }
    /** The one question of Defence 2. magic picks the animal from the player stat "patronus_memory" (1 to 4). */
    static void askMemory(ServerPlayer p) {
        if (SagaState.get(p).player(p).stat("patronus_memory") > 0) return;
        List<Component> c = new ArrayList<>(); for (int i = 1; i < 5; i++) c.add(Component.translatable("mastery.hogwarts_saga.memory." + i));
        later(p, 40, () -> Dialogue.open(p, Npcs.get(p, id(p, Subject.DEFENCE)), new Dialogue.Script(List.of(new Dialogue.Line(name(p, Subject.DEFENCE), Component.translatable("mastery.hogwarts_saga.memory"), "warm")), c), i -> { var st = SagaState.get(p).player(p); if (i >= 0 && i < 4 && st.stat("patronus_memory") == 0) { st.addStat("patronus_memory", i + 1); st.setDirty(); } }));
    }
    private static ServerPlayer friend(ServerPlayer p) { for (ServerPlayer q : p.level().players()) if (q != p && !q.isSpectator() && q.distanceTo(p) < 24 && Sessions.of(q) == null) return q; return null; }
    static void bout(ServerPlayer p) {
        ServerPlayer q = friend(p); if (q == null) { p.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.no.friend")); return; }
        Dialogue.ask(q, Component.translatable("mastery.hogwarts_saga.bout", p.getDisplayName()), 15, a -> { if (a != 1 || Sessions.of(q) != null || Sessions.of(p) != null) { p.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.no.refused")); return; } if (Sessions.start(p, "duelling_friend")) { Session s = Sessions.of(p); if (s != null) s.join(q, Sessions.room(p, s.def)[1]); } });
    }

    // ---- delayed work
    private record Job(int at, ServerPlayer p, Runnable r) {}
    private static final List<Job> JOBS = new ArrayList<>();
    static void later(ServerPlayer p, int ticks, Runnable r) { if (ticks <= 0) r.run(); else JOBS.add(new Job(p.level().getServer().getTickCount() + ticks, p, r)); }
    static void jobs(MinecraftServer s) { if (JOBS.isEmpty()) return; for (Job j : List.copyOf(JOBS)) if (s.getTickCount() >= j.at) { JOBS.remove(j); if (!j.p.hasDisconnected() && !j.p.isRemoved()) j.r.run(); } }

    // ---- the quill
    private static final Map<Subject, LessonProp> QUILL = new EnumMap<>(Subject.class);
    static void quills(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); if (l == null) return;
        for (Subject s : Subject.values()) {
            LessonProp q = QUILL.get(s); if (q != null && q.isRemoved()) { QUILL.remove(s); q = null; } boolean want = false; V at = null; Def d = Lessons.get(s.id() + "_1");
            if (d != null) for (ServerPlayer p : l.players()) { V[] r = Sessions.room(p, d); if (r[0].dist(Sessions.v(p.position())) > 28) continue; at = r[0].sub(r[1].mul(3)).add(r[1].right().mul(-3)); Entity t = Npcs.get(p, id(p, s)); want = !Sessions.in(s) && (t == null || t.level() != l || Sessions.v(t.position()).dist(r[0]) > 28); break; }
            if (!want && q != null) { q.discard(); QUILL.remove(s); }
            if (want && q == null && l.isLoaded(net.minecraft.core.BlockPos.containing(Sessions.vec(at)))) {
                q = new LessonProp(Things.PROP, l); q.kind("item:quill"); q.color(s.color); q.size(1.2f); q.setPos(at.x(), at.y() + 1.1, at.z()); q.setCustomName(Component.translatable("mastery.hogwarts_saga.quill", s.title())); q.nameWithin(7); LessonProp me = q; q.onUse(p -> open(p, s, me)); l.addFreshEntity(q); QUILL.put(s, q);
            }
        }
    }
    static void clear() { QUILL.values().forEach(Entity::discard); QUILL.clear(); JOBS.clear(); }
}
