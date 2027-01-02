package dev.saga.mastery;

import dev.saga.core.api.*;
import dev.saga.mastery.Xp.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Ranks, XP and what they are worth. Everything another module may ask goes through here. */
final class SkillsImpl implements Skills.Provider {
    static final SkillsImpl I = new SkillsImpl();
    static final String[] RANK = {"novice", "student", "adept", "expert", "master"};
    /** Lesson stages of the story and the lesson they stand for (DESIGN.md 7.2). */
    record StoryLesson(Subject s, int n) {}
    static final Map<Stage, List<StoryLesson>> STORY = Map.of(Stage.C1_CHARMS, List.of(new StoryLesson(Subject.CHARMS, 1)), Stage.C2_DEFENCE, List.of(new StoryLesson(Subject.DEFENCE, 1)),
            Stage.C2_REMEDY, List.of(new StoryLesson(Subject.POTIONS, 1), new StoryLesson(Subject.HERBOLOGY, 1)), Stage.C2_FLIGHT, List.of(new StoryLesson(Subject.FLYING, 1)), Stage.C3_PATRONUS, List.of(new StoryLesson(Subject.DEFENCE, 2)),
            Stage.C3_FOREST, List.of(new StoryLesson(Subject.CREATURES, 1)), Stage.C4_FLYING, List.of(new StoryLesson(Subject.FLYING, 2)), Stage.C5_LESSON, List.of(new StoryLesson(Subject.TRANSFIGURATION, 1)), Stage.C5_CLUB, List.of(new StoryLesson(Subject.DUELLING, 1)));

    static boolean storyLesson(ServerPlayer p, Subject s, int n) { return StoryMode.follows(p) && STORY.getOrDefault(SagaState.get(p).stage(), List.of()).contains(new StoryLesson(s, n)); }
    /** Three masteries are the limit until the story is over, or until somebody is an Expert in everything. */
    static boolean free(ServerPlayer p) { return SagaState.get(p).reached(Stage.C8_AFTER) || Arrays.stream(Subject.values()).allMatch(s -> Data.of(p).get(s).rank >= 3); }

    // ---- reading
    public int rank(ServerPlayer p, Subject s) { return Data.of(p).get(s).rank; }
    public int path(ServerPlayer p, Subject s) { return Data.of(p).get(s).path; }
    public int xp(ServerPlayer p, Subject s) { return Data.of(p).get(s).xp; }
    public boolean busy(ServerPlayer p) { return Sessions.of(p) != null; }

    // ---- earning
    public void addXp(ServerPlayer p, Subject s, int amount, String source) {
        if (amount <= 0) return; Data d = Data.of(p); Progress x = d.get(s);
        boolean use = "use".equals(source);
        if (use) { int n = Xp.useXp(x, amount); if (n == 0) return; x.use += n; amount = n; } else if (!x.sources.add(source)) return;
        // A friend who is ahead pulls you along: practice and notes count twice until one rank below.
        if ((use || source.startsWith("note:")) && friendRank(p, s) > x.rank + 1) amount *= 2;
        gain(p, s, amount);
    }
    private void gain(ServerPlayer p, Subject s, int amount) {
        Progress x = Data.of(p).get(s); int need = x.rank < 4 ? Xp.NEED[x.rank + 1] : Integer.MAX_VALUE; boolean before = x.xp >= need; x.xp += amount; Data.save(p); Net.gained(p, s, amount);
        if (!before && x.xp >= need && x.rank > 0 && exam(p, s, x.rank + 1) == Why.OK) ready(p, s);
    }
    private void ready(ServerPlayer p, Subject s) { int r = Data.of(p).get(s).rank + 1; if (Data.of(p).once.add("ready:" + s.id() + r)) { Data.save(p); Dialogue.toast(p, s.title(), Component.translatable("mastery.hogwarts_saga.ready." + (r == 4 ? "trial" : "exam")), icon(s)); } }
    int friendRank(ServerPlayer p, Subject s) { int b = 0; for (ServerPlayer q : p.level().getServer().getPlayerList().getPlayers()) if (q != p) b = Math.max(b, rank(q, s)); return b; }

    public void note(ServerPlayer p, Subject s, String id) {
        int bit = Tables.NOTES.get(s).indexOf(id); if (bit < 0) { Saga.LOG.error("Unknown field note {}/{}", s.id(), id); return; }
        Progress x = Data.of(p).get(s); if ((x.notes & 1 << bit) != 0 || !Saga.inHogwarts(p) && !SagaState.get(p).player(p).flag("letter_given")) return;
        x.notes |= 1 << bit; Data.save(p);
        Dialogue.toast(p, Component.translatable("mastery.hogwarts_saga.note"), Component.translatable("note.hogwarts_saga." + s.id() + "." + id), "minecraft:writable_book");
        Saga.advance(p, "classes/" + s.id() + "/notes", id); addXp(p, s, Xp.NOTE, "note:" + id);
    }

    public void setRank(ServerPlayer p, Subject s, int rank) {
        rank = Math.clamp(rank, 0, 4); Progress x = Data.of(p).get(s); int from = x.rank;
        if (rank < from) { x.rank = rank; x.xp = Xp.NEED[rank]; x.use = 0; if (rank < 3) x.path = 0; for (int i = rank + 1; i < 4; i++) x.grade[i] = 0; Data.save(p); return; }
        for (int r = from + 1; r <= rank; r++) { if (r < 4 && x.grade[r] == 0) x.grade[r] = 1; x.xp = Math.max(x.xp, Xp.NEED[r]); up(p, s, r); }
    }
    /** The moment itself: one thing that is new, seen at once. */
    private void up(ServerPlayer p, Subject s, int r) {
        Progress x = Data.of(p).get(s); int from = x.rank; x.rank = r; x.use = 0; x.opened = true; Data.save(p);
        Saga.advance(p, "classes/root"); Saga.advance(p, "classes/" + s.id() + "/open"); Saga.advance(p, "classes/" + s.id() + "/" + RANK[r]);
        Vec3 at = p.position().add(0, 1, 0); Fx.burst(p.level(), "rank_up", at, s.color, 1 + r * 0.3f); Sessions.play(p.level(), "mastery.rank_up", at, 1, 1); Moment.start(p, s, r);
        Dialogue.card(List.of(p), Component.translatable("mastery.hogwarts_saga.rankup", s.title()), Component.translatable("rank.hogwarts_saga." + RANK[r]));
        Dialogue.subtitle(List.of(p), new Dialogue.Line(s.title(), Component.translatable("mastery.hogwarts_saga.new." + s.id() + "." + r), "warm"), 160);
        gifts(p, s, r); SagaEvents.RANK_UP.invoker().on(p, s, from, r); if (r >= 2) SagaEvents.happened(p, "exam." + s.id() + "." + r);
        if (Data.of(p).once.add("tree")) { Data.save(p); Net.open(p, s, 100); }
        if (r == 3) Teachers.askPath(p, s, 80);
    }
    private void gifts(ServerPlayer p, Subject s, int r) {
        if (!Data.of(p).once.add("gift:" + s.id() + r)) return; Data.save(p);
        String g = switch (s.id() + r) { case "astronomy1" -> "item:hogwarts_saga:star_chart"; case "creatures1" -> "item:hogwarts_saga:sketchbook"; case "creatures2" -> "item:hogwarts_saga:creature_whistle"; case "herbology2" -> "item:hogwarts_saga:mandrake*3"; case "herbology4" -> "item:hogwarts_saga:snare_seed*3"; default -> null; };
        if (g != null) Rewards.give(p, g);
    }
    void points(ServerPlayer p, int n, String key) {
        var st = SagaState.get(p); var h = st.player(p).house(); if (h != null) st.addPoints(h, n, "points.hogwarts_saga." + key); else Rewards.give(p, "points*" + n);
    }

    // ---- lessons and exams
    Why lesson(ServerPlayer p, Subject s, int n) {
        return storyLesson(p, s, n) ? Why.OK : Xp.lesson(Data.of(p).get(s), n, Data.of(p).get(s).opened);
    }
    Why exam(ServerPlayer p, Subject s, int r) { return r < 2 || r > 4 ? Why.DONE : Xp.exam(Data.of(p).get(s), r, Data.of(p).masteries(), free(p)); }

    public boolean passed(ServerPlayer p, Subject s, int n) { return n > 0 && n < 4 && Data.of(p).get(s).passed(n); }
    public boolean startLesson(ServerPlayer p, Subject s, int n) {
        if (n < 1 || n > 3) return false; if (storyLesson(p, s, n)) meet(p, s); Why w = lesson(p, s, n); if (w != Why.OK) { refuse(p, s, w, n, false); return false; }
        String id = s.id() + "_" + n; boolean passed = Data.of(p).get(s).passed(n);
        if (storyLesson(p, s, n)) { if (passed && Lessons.get(id + "b") != null) id += "b"; else if (s == Subject.TRANSFIGURATION && SagaState.get(p).stage() == Stage.C5_LESSON) id += "k"; }
        return Sessions.start(p, id);
    }
    public boolean startExam(ServerPlayer p, Subject s, int r) { Why w = exam(p, s, r); if (w != Why.OK) { refuse(p, s, w, r, true); return false; } return Sessions.start(p, s.id() + "_exam_" + r); }
    private void refuse(ServerPlayer p, Subject s, Why w, int n, boolean exam) {
        int missing = exam && n < 5 ? Math.max(0, Xp.NEED[n] - xp(p, s)) : 0;
        p.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.no." + w.name().toLowerCase(Locale.ROOT), s.title(), switch (w) { case XP -> missing; case CLOSED -> Teachers.name(p, s); case LESSON_BEFORE -> exam ? n : n - 1; default -> n; }));
    }
    /** Called by the session for everybody who took part. */
    void passed(ServerPlayer p, dev.saga.mastery.lesson.Def def, int grade) {
        Subject s = Subject.byId(def.subject); Data d = Data.of(p); Progress x = d.get(s);
        if (def.versus) return;
        if (def.exam) {
            def.teach.forEach(t -> teach(p, t)); if (s == Subject.TRANSFIGURATION && def.number == 2) note(p, s, "gallery");
            if (exam(p, s, def.number) == Why.OK) { points(p, def.number == 4 ? 40 : 15, "exam"); up(p, s, def.number); if (def.number < 4 && exam(p, s, def.number + 1) == Why.OK) ready(p, s); }
            else { Dialogue.card(List.of(p), s.title(), Component.translatable("mastery.hogwarts_saga.passed")); SagaEvents.happened(p, "exam." + s.id() + "." + def.number); }
            return;
        }
        int n = def.number; Why may = lesson(p, s, n);
        if (may == Why.OK || may == Why.LESSON_BEFORE && storyLesson(p, s, n)) {
            // Somebody who joined late takes the story's lesson first; what came before counts as taken.
            for (int i = 1; i < n; i++) if (!x.passed(i)) { int xp = Xp.lessonXp(x, i, 0); x.grade[i] = 1; x.xp += xp; }
            boolean first = !x.passed(n); int g = def.repeat ? Math.max(0, x.grade[n] - 1) : grade, xp = Xp.lessonXp(x, n, g); boolean top = g == 2 && x.grade[n] < 3; x.grade[n] = Math.max(x.grade[n], g + 1); Data.save(p);
            def.teach.forEach(t -> teach(p, t)); if (grade >= 1) def.teachExceeds.forEach(t -> teach(p, t)); if (grade == 2) def.teachOutstanding.forEach(t -> teach(p, t));
            if (first) points(p, 5, "lesson"); if (top) points(p, 5, "outstanding");
            Dialogue.card(List.of(p), Component.translatable("mastery.hogwarts_saga.lesson", s.title(), n), Component.translatable("grade.hogwarts_saga." + grade));
            if (xp > 0) gain(p, s, xp); if (x.rank == 0) up(p, s, 1);
        } else Dialogue.card(List.of(p), Component.translatable("mastery.hogwarts_saga.lesson", s.title(), n), Component.translatable("mastery.hogwarts_saga.helped"));
        SagaEvents.happened(p, "lesson." + s.id() + "." + n);
    }
    static void teach(ServerPlayer p, String spell) {
        var m = p.getAttached(com.magicwizard.magic.ModAttachments.MAGIC); if (m != null && m.knows(spell)) return; Rewards.give(p, "spell:" + spell);
    }
    boolean choosePath(ServerPlayer p, Subject s, int path) {
        Progress x = Data.of(p).get(s); if (path < 1 || path > 2 || x.rank < 3 || busy(p) || Bosses.fightOf(p) != null || x.path == path) return false;
        x.path = path; Data.save(p); Dialogue.toast(p, s.title(), Component.translatable("path.hogwarts_saga." + s.id() + "." + path), icon(s)); return true;
    }
    static String icon(Subject s) { return switch (s) { case CHARMS -> "minecraft:feather"; case DEFENCE -> "minecraft:shield"; case FLYING -> "four_houses:shooting_star"; case POTIONS -> "four_houses:cauldron"; case HERBOLOGY -> "hogwarts_saga:mandrake"; case CREATURES -> "hogwarts_saga:sketchbook"; case ASTRONOMY -> "hogwarts_saga:star_chart"; case TRANSFIGURATION -> "minecraft:goat_horn"; case DUELLING -> "hogwarts_saga:duelling_medal"; }; }
    /** A subject opens when its teacher is met, in any order and in any chapter. */
    void meet(ServerPlayer p, Subject s) {
        Data d = Data.of(p); if (d.get(s).opened) return; d.get(s).opened = true; Data.save(p); Net.dirty(p);
        Saga.advance(p, "classes/root"); Saga.advance(p, "classes/" + s.id() + "/open"); Dialogue.toast(p, Component.translatable("mastery.hogwarts_saga.opens"), s.title(), icon(s));
    }

    // ---- what ranks are worth
    public double cooldownFactor(ServerPlayer p, String spell) {
        Subject s = Tables.SPELL.get(spell); if (s == null) return 1; double f = Xp.cooldown(rank(p, s)) * Paths.saddle(p);
        if (Perks.aligned(p)) f *= 0.5; return Math.max(f, 0.45);
    }
    /**
     * Spells: their own stat keys. Besides, for things that are not spells: "broom" speed, turn, boost, refill, crash; "potion" time, heal, drink, bottles, radius;
     * "sidestep" cooldown; "struggle" reserved; "tell" time (bosses: length of tells for this player); "combo" power; "curse" time; "bow" ticks; "mount" speed, health; "vines" time.
     */
    public double statFactor(ServerPlayer p, String id, String stat) {
        int path;
        switch (id) {
            case "broom" -> { path = path(p, Subject.FLYING); return Xp.broom(rank(p, Subject.FLYING), stat) * (path == 1 && stat.equals("turn") ? 1.1 : path == 1 && stat.equals("refill") && rank(p, Subject.FLYING) >= 4 ? 0.7 : 1); }
            case "potion" -> { int r = rank(p, Subject.POTIONS); double f = Xp.potion(r, stat); return r < 2 ? f : stat.equals("time") ? f / Xp.potion(2, stat) : stat.equals("heal") ? f / Xp.potion(2, stat) : f; }     // magic adds the Fine part itself, for a brew without a mistake
            case "sidestep" -> { return Paths.freeStep(p) ? 0.1 : Xp.sidestep(rank(p, Subject.DUELLING)); }
            case "struggle" -> { return 1; }     // magic already counts the rank
            case "tell" -> { path = path(p, Subject.ASTRONOMY); return (Perks.clearSight(p) ? 1.3 : 1) * (path == 2 || seerFriend(p) ? 1.12 : 1); }
            case "combo" -> { return Paths.combo(p); }
            case "curse" -> { return Xp.curse(rank(p, Subject.DEFENCE)); }
            case "bow" -> { return Xp.bow(rank(p, Subject.CREATURES)); }
            case "mount" -> { return rank(p, Subject.CREATURES) >= 3 ? stat.equals("health") ? 1.2 : 1.1 : 1; }
            case "vines" -> { return rank(p, Subject.HERBOLOGY) >= 3 ? 0.5 : 1; }
            default -> {}
        }
        Subject s = Tables.SPELL.get(id); if (s == null) return 1; path = path(p, s); double f = Xp.power(rank(p, s), stat);
        if (id.equals("protego") && path == 1 && stat.equals("radius")) f = rank(p, s) >= 4 ? 5 / 3.0 : 4 / 3.0;
        return f;
    }
    /** A Seer master shares the longer warning with the party. */
    private boolean seerFriend(ServerPlayer p) { for (ServerPlayer f : Saga.party(p.level().getServer())) if (f != p && f.level() == p.level() && path(f, Subject.ASTRONOMY) == 2 && rank(f, Subject.ASTRONOMY) >= 4) return true; return false; }
}
