package dev.saga.core;

import com.mojang.serialization.Codec;
import dev.saga.core.api.Company;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The shared part of the save: data/hogwarts_saga/state.dat of the world. Everything is stored by id, never by position in a list.
 * The story in it exists once per company ({@link Tale}); the first one lies at the top of the tag, the others under "tales". Points and the data of all modules but story are common.
 */
public final class StateImpl extends SavedData {
    static final int VERSION = 1;
    private static final Codec<StateImpl> CODEC = CompoundTag.CODEC.xmap(StateImpl::new, StateImpl::write);
    private static final SavedDataType<StateImpl> TYPE = new SavedDataType<>(Saga.id("state"), () -> new StateImpl(new CompoundTag()), CODEC, DataFixTypes.SAVED_DATA_COMMAND_STORAGE);
    private static final String OWN = "story";

    /** flags, counters, goals, points and data are edited in place. */
    private final CompoundTag tag;
    private final Map<Integer, Tale> tales = new LinkedHashMap<>();
    private MinecraftServer server;
    /** The company something is being done for; null outside of one. */
    private static Tale current;

    private StateImpl(CompoundTag saved) {
        tag = saved.copy(); tales.put(0, new Tale(0, tag));
        CompoundTag more = child(tag, "tales"); for (String k : more.keySet()) { int id = Integer.parseInt(k); tales.put(id, new Tale(id, child(more, k))); }
    }
    private CompoundTag write() { tales.values().forEach(Tale::write); CompoundTag t = tag.copy(); t.putInt("v", VERSION); return t; }
    public static StateImpl of(MinecraftServer s) { StateImpl st = s.getDataStorage().computeIfAbsent(TYPE); st.server = s; return st; }

    static CompoundTag child(CompoundTag t, String key) {
        if (t.get(key) instanceof CompoundTag c) return c;
        CompoundTag c = new CompoundTag(); t.put(key, c); return c;
    }

    // ---- companies
    static final SagaState.Provider STATE = new SagaState.Provider() {
        public SagaState get(MinecraftServer s) { StateImpl st = StateImpl.of(s); return current != null && st.tales.get(current.id) == current ? current : st.tales.get(0); }
        public SagaState of(ServerPlayer p) { return tale(p); }
        public SagaState current() { return StateImpl.current; }
        public void with(SagaState s, Runnable r) { Tale was = StateImpl.current; StateImpl.current = (Tale) s; try { r.run(); } finally { StateImpl.current = was; } }
    };
    static Tale tale(ServerPlayer p) { return StateImpl.of(p.level().getServer()).mine(p); }
    Tale first() { return tales.get(0); }
    private Tale mine(ServerPlayer p) { Tale t = tales.get(member(p.getStringUUID()).getIntOr("in", 0)); return t == null ? first() : t; }
    private CompoundTag member(String uuid) { return child(tag, "members").getCompoundOrEmpty(uuid); }
    private List<String> members(int id) { CompoundTag m = child(tag, "members"); return m.keySet().stream().filter(k -> m.getCompoundOrEmpty(k).getIntOr("in", 0) == id).toList(); }
    /** At every login, before anybody reads the state. A first company that everybody has left begins again for whoever comes new. */
    void seen(ServerPlayer p) {
        String id = p.getStringUUID(); CompoundTag m = child(tag, "members"); boolean known = m.contains(id);
        if (!known && members(0).isEmpty() && tales.size() > 1) first().clear();
        put(p, known ? mine(p).id : 0);
    }
    private void put(ServerPlayer p, int id) { CompoundTag t = new CompoundTag(); t.putInt("in", id); t.putString("name", p.getGameProfile().name()); child(tag, "members").put(p.getStringUUID(), t); setDirty(); }

    static List<Company.Info> all(MinecraftServer s) {
        List<Company.Info> l = new ArrayList<>();
        for (Tale t : of(s).tales.values()) {
            List<String> m = of(s).members(t.id); if (m.isEmpty()) continue;
            l.add(new Company.Info(t.id, t.stage, m.stream().map(k -> of(s).member(k).getStringOr("name", "?")).sorted().toList(), s.getPlayerList().getPlayers().stream().filter(p -> tale(p) == t).toList()));
        }
        return l;
    }
    static boolean join(ServerPlayer p, int id) {
        StateImpl st = of(p.level().getServer()); Tale to = st.tales.get(id), from = st.mine(p); if (to == null || to == from) return false;
        st.move(p, from, to); return true;
    }
    static int begin(ServerPlayer p, boolean fromHere) {
        StateImpl st = of(p.level().getServer()); Tale from = st.mine(p); if (st.members(from.id).size() == 1 && fromHere) return from.id;
        int id = 1; while (st.tales.containsKey(id)) id++;
        CompoundTag own = child(child(st.tag, "tales"), Integer.toString(id)); if (fromHere) { from.write(); from.copyTo(own); }
        Tale to = st.new Tale(id, own); st.tales.put(id, to); if (!fromHere && PlayerData.of(p).flag("letter_signed")) to.stage = Stage.C1_WAND;
        st.move(p, from, to); return id;
    }
    private void move(ServerPlayer p, Tale from, Tale to) {
        put(p, to.id); Saga.LOG.info("Story: {} goes from company {} to {}", p.getGameProfile().name(), from.id, to.id);
        SagaEvents.COMPANY_CHANGED.invoker().on(p, from, to);
        if (from.id != 0 && members(from.id).isEmpty()) { tales.remove(from.id); child(tag, "tales").remove(Integer.toString(from.id)); }
        setDirty();
    }

    // ---- common to all
    private int points(SagaState.House h) { return child(tag, "points").getIntOr(h.id(), 0); }

    /** Goes up with every /saga admin reset, so that players who were offline then start again too. */
    int epoch() { return tag.getIntOr("epoch", 0); }
    /** Admin: the world part starts from nothing, with one company of everybody. Module data goes too. */
    void clear() { int next = epoch() + 1; for (String k : Set.copyOf(tag.keySet())) tag.remove(k); tag.putInt("epoch", next); tales.keySet().removeIf(i -> i != 0); for (ServerPlayer p : server.getPlayerList().getPlayers()) put(p, 0); setDirty(); }

    /** The state as one company sees it. */
    final class Tale implements SagaState {
        final int id; private final CompoundTag own; private Stage stage; private boolean firing; private final Deque<Stage> waiting = new ArrayDeque<>();
        Tale(int id, CompoundTag own) {
            this.id = id; this.own = own; stage = Stage.byId(own.getStringOr("stage", Stage.values()[0].id()));
            if (stage == null) {        // a stage that no longer exists: begin its chapter again
                int chapter = Math.clamp(own.getIntOr("chapter", 1), 1, Stage.values()[Stage.values().length - 1].chapter);
                stage = Stage.firstOf(chapter);
                Saga.LOG.warn("Saved stage {} is unknown; the story goes back to {}", own.getStringOr("stage", ""), stage.id());
            }
        }
        void write() { own.putString("stage", stage.id()); own.putInt("chapter", stage.chapter); }
        /** What belongs to the story: to somebody who goes on alone from here. */
        void copyTo(CompoundTag t) { for (String k : List.of("stage", "chapter", "goals", "flags", "counters")) if (own.contains(k)) t.put(k, own.get(k).copy()); child(t, "data").put(OWN, data(OWN).copy()); }
        /** The story of this company from its first scene; what is common stays. */
        void clear() { for (String k : List.of("goals", "flags", "counters")) own.remove(k); child(own, "data").remove(OWN); stage = Stage.values()[0]; setDirty(); }

        @Override public int company() { return id; }
        @Override public Stage stage() { return stage; }
        @Override public void setStage(Stage next) {
            waiting.add(next);
            if (firing) return;
            firing = true;
            try {
                for (Stage s; (s = waiting.poll()) != null; ) {
                    Stage from = stage, to = s;
                    if (from == s) continue;
                    stage = s; setDirty();
                    Saga.LOG.info("Story{}: {} -> {}", id == 0 ? "" : " of company " + id, from.id(), s.id());
                    SagaState.with(this, () -> SagaEvents.STAGE_CHANGED.invoker().on(server, from, to));
                }
            } finally { firing = false; waiting.clear(); }
        }
        @Override public boolean goalDone(Stage s, String goal) { return child(own, "goals").getBooleanOr(s.id() + "/" + goal, false); }
        @Override public void completeGoal(Stage s, String goal) {
            if (goalDone(s, goal)) return;
            child(own, "goals").putBoolean(s.id() + "/" + goal, true); setDirty();
            SagaState.with(this, () -> SagaEvents.GOAL_DONE.invoker().on(server, s, goal));
        }
        /** Admin: goals from this stage on count as open again. */
        void reopenGoals(Stage from) {
            CompoundTag g = child(own, "goals");
            for (String k : Set.copyOf(g.keySet())) { Stage s = Stage.byId(k.substring(0, k.indexOf('/'))); if (s == null || s.ordinal() >= from.ordinal()) g.remove(k); }
            setDirty();
        }
        Set<String> goals() { return Set.copyOf(child(own, "goals").keySet()); }
        Set<String> flags() { return new HashSet<>(child(own, "flags").keySet()); }

        @Override public boolean flag(String name) { return child(own, "flags").getBooleanOr(name, false); }
        @Override public void setFlag(String name, boolean v) { if (v) child(own, "flags").putBoolean(name, true); else child(own, "flags").remove(name); setDirty(); }
        @Override public int counter(String name) { return child(own, "counters").getIntOr(name, 0); }
        @Override public void setCounter(String name, int v) { child(own, "counters").putInt(name, v); setDirty(); }
        @Override public CompoundTag data(String module) { return child(child(module.equals(OWN) ? own : tag, "data"), module); }
        @Override public void setDirty() { StateImpl.this.setDirty(); }

        @Override public int points(House h) { return StateImpl.this.points(h); }
        @Override public void addPoints(House h, int amount, String reasonKey) {
            int before = points(h), after = (int) Math.clamp((long) before + amount, 0, Integer.MAX_VALUE);
            if (before == after) return;
            child(tag, "points").putInt(h.id(), after); setDirty();
            SagaEvents.POINTS_CHANGED.invoker().on(server, h, before, after, reasonKey);
        }
        @Override public Player player(ServerPlayer p) { return new PlayerData(p); }
    }
}
