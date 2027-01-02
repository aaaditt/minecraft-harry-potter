package dev.saga.guide.client;

import dev.saga.core.api.Objectives.Objective;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.guide.Net;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** What the server told this client. Times are milliseconds and stand still while the HUD is hidden, so no card or line is lost behind a scene. */
public final class State {
    private State() {}
    public static List<Objective> goals = List.of();
    public static int pick = -1;
    public static Objective side;
    public static long goalsChanged = -100000;
    public static Net.Talk talk;
    public static CompoundTag journal = new CompoundTag();

    /** An item that is on screen since "from". */
    public static final class Shown<T> { public final T what; public final int millis; public long from = -1; public Shown(T w, int ms) { what = w; millis = ms; } }
    public static final ArrayDeque<Shown<Net.Subtitle>> subtitles = new ArrayDeque<>();
    public static final ArrayDeque<Shown<Net.Card>> cards = new ArrayDeque<>();
    public static final ArrayDeque<Shown<Net.Toast>> toasts = new ArrayDeque<>();
    public static Shown<Net.Ask> ask;
    public static long remembered = -100000;
    public record Mark(Net.Ping ping, long from) {}
    public static final List<Mark> pings = new ArrayList<>();
    public static final int PING_MS = 8000;

    public static void clear() {
        goals = List.of(); pick = -1; side = null; talk = null; journal = new CompoundTag(); subtitles.clear(); cards.clear(); toasts.clear(); ask = null; pings.clear(); known = null; remembered = goalsChanged = -100000;
    }
    public static void goals(Net.Goals g, long now) {
        if (!g.list().equals(goals)) goalsChanged = now;
        goals = g.list(); pick = g.pick(); side = g.side();
    }
    /** The front of a queue, started and dropped by time. */
    public static <T> Shown<T> front(ArrayDeque<Shown<T>> q, long now) {
        Shown<T> s = q.peek(); if (s == null) return null;
        if (s.from < 0) s.from = now;
        if (now - s.from > s.millis) { q.poll(); return front(q, now); }
        return s;
    }

    public static boolean finished(Objective o) { return o.goal() > 0 && o.done() >= o.goal(); }
    /** The task the needle follows: the player's choice, else the nearest open one with a place, else the first open one. -1 if none. */
    public static int active(double x, double z) {
        if (pick >= 0 && pick < goals.size() && !finished(goals.get(pick))) return pick;
        int best = -1; double d = Double.MAX_VALUE;
        for (int i = 0; i < goals.size(); i++) {
            Objective o = goals.get(i); if (finished(o)) continue;
            double q = o.target() == null ? 1e18 : (o.target().getX() + .5 - x) * (o.target().getX() + .5 - x) + (o.target().getZ() + .5 - z) * (o.target().getZ() + .5 - z);
            if (q < d) { d = q; best = i; }
        }
        return best;
    }

    /** Goals with the same words are one line with a count, however many the story sends. index: the goal to follow, the nearest open one. */
    public record Task(Objective shown, int index, boolean followed) {}
    public static List<Task> tasks(double x, double z) {
        int active = active(x, z); java.util.Map<String, List<Integer>> same = new java.util.LinkedHashMap<>();
        for (int i = 0; i < goals.size(); i++) same.computeIfAbsent(goals.get(i).text().getString(), k -> new ArrayList<>()).add(i);
        List<Task> out = new ArrayList<>();
        for (List<Integer> l : same.values()) {
            int index = l.get(0), done = 0, all = 0; double d = Double.MAX_VALUE;
            for (int i : l) {
                Objective o = goals.get(i); all += Math.max(1, o.goal()); done += Math.min(o.done(), Math.max(1, o.goal())); if (finished(o)) continue;
                double q = o.target() == null ? 1e18 : Math.hypot(o.target().getX() + .5 - x, o.target().getZ() + .5 - z); if (q < d) { d = q; index = i; }
            }
            if (l.contains(active)) index = active;
            Objective o = goals.get(index); out.add(new Task(l.size() == 1 ? o : new Objective(o.text(), o.where(), o.target(), done, all), index, index == active));
        }
        return out;
    }

    /** This player explores freely: no story task is shown (StoryMode). */
    public static boolean exploring() { return ClientSaga.get().flags().contains("me/" + dev.saga.core.api.StoryMode.EXPLORE); }
    /** What the menu and the journal say when there is no task: the stage's own line, or that the story waits. */
    public static Component next() { return exploring() ? Component.translatable("guide.hogwarts_saga.menu.exploring") : dev.saga.guide.StageInfo.objective(ClientSaga.get().stage()); }

    /** Choices with an echo later (DESIGN.md 6.5). A new one shows the small quill, not what it does. */
    private static final Set<String> CHOICES = Set.of("toad_found", "trusted_lupin", "helped_bram", "warned_flitwick", "warned_hagrid", "caspian_trusted", "relic_kept_quiet", "frame_given", "crane_named");
    private static Set<String> known;
    public static void flags(long now) {
        Set<String> f = new HashSet<>(); for (String s : ClientSaga.get().flags()) { String n = s.startsWith("me/") ? s.substring(3) : s; if (CHOICES.contains(n)) f.add(n); }      // core marks personal flags with me/
        if (known != null && !known.containsAll(f)) remembered = now;
        known = f;
    }

    /** Cracks in the mirror, 0 to 6; 7 once it is broken (DESIGN.md 6.1). */
    public static int cracks() {
        ClientSaga.Snapshot s = ClientSaga.get(); int at = s.stage().ordinal();
        if (at > Stage.C7_FOREST.ordinal()) return 7;
        if (at > Stage.C6_NAGINI.ordinal()) return 6;
        int n = at > Stage.C2_BASILISK.ordinal() ? 1 : 0; if (at > Stage.C5_DECREE.ordinal()) n++;
        if (at > Stage.C6_RELICS.ordinal()) return n + 3;
        for (String r : new String[]{"locket", "cup", "diadem"}) if (s.goals().contains("c6_relics/" + r)) n++;
        return n;
    }
    public static Component house(SagaState.House h) { return Component.translatable("house.four_houses." + h.id()); }
}
