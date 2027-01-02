package dev.saga.magic.reward;

import dev.saga.core.api.*;
import dev.saga.core.api.SagaState.House;
import dev.saga.magic.Mag;
import dev.saga.magic.item.MagicBlocks;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;

/** The other houses live too, so the race is a race. Every 500 points win the cup: at once for those who explore, and for everybody after the feast that ends the story. */
public final class HouseCup {
    private HouseCup() {}
    public static final int AGAIN = 500, SAFE = 250;
    public static House leader(MinecraftServer s) { SagaState st = SagaState.get(s); House best = null; int n = 0; for (House h : House.values()) if (st.points(h) > n) { n = st.points(h); best = h; } return best; }
    private static Set<House> lived(MinecraftServer s) { Set<House> r = EnumSet.noneOf(House.class); CompoundTag d = Mag.sub(Mag.world(s), "houses"); for (House h : House.values()) if (d.contains(h.id())) r.add(h); return r; }
    /** Points a house without players has by the start of a chapter. In chapter 7 they stay below a house of players that has at least 250. */
    static int target(House h, int chapter, int best) { int[] by = {0, 20, 60, 100, 140, 180, 215, 240, 260}; double f = switch (h) { case GRYFFINDOR -> 0.97; case RAVENCLAW -> 1.0; case SLYTHERIN -> 0.94; case HUFFLEPUFF -> 0.86; }; int n = (int) (by[Math.clamp(chapter, 0, 8)] * f); return chapter >= 7 && best >= SAFE ? Math.min(n, best - 10) : n; }
    static void init() {
        SagaTick.every("magic", "houses", 200, HouseCup::day);
        SagaEvents.HOUSE_CHOSEN.register(SagaEvents.STATE, (p, h) -> { Mag.sub(Mag.world(p.level().getServer()), "houses").putBoolean(h.id(), true); SagaState.get(p).setDirty(); });
        SagaEvents.STAGE_CHANGED.register(SagaEvents.REWARD, (s, a, b) -> {
            if (b.ordinal() <= a.ordinal()) return; SagaState st = SagaState.get(s); Set<House> ours = lived(s); int best = ours.stream().mapToInt(st::points).max().orElse(0); if (!ours.isEmpty()) for (House h : House.values()) if (!ours.contains(h)) { int more = target(h, b.chapter, best) - st.points(h); if (more > 0) st.addPoints(h, more, "points.hogwarts_saga.others"); }
            if (b == Stage.values()[Stage.values().length - 1]) { CompoundTag c = Mag.sub(Mag.world(s), "cup"); for (House h : House.values()) c.putInt(h.id(), st.points(h)); st.setDirty(); }
        });
        SagaEvents.POINTS_CHANGED.register(SagaEvents.REWARD, (s, h, before, after, why) -> {
            CompoundTag c = Mag.sub(Mag.world(s), "cup"); int base = c.getIntOr(h.id(), 0); while (after - base >= AGAIN) { base += AGAIN; c.putInt(h.id(), base); SagaState.get(s).setDirty(); for (ServerPlayer p : s.getPlayerList().getPlayers()) if (SagaState.get(s).player(p).house() == h && (SagaState.get(p).reached(Stage.C8_AFTER) || !StoryMode.follows(p))) win(p, h); }
        });
        SagaEvents.STAGE_CHANGED.register(SagaEvents.SHOW, (s, a, b) -> { if (a.ordinal() <= Stage.C7_DAWN.ordinal() && b.ordinal() > Stage.C7_DAWN.ordinal()) for (ServerPlayer p : StoryMode.followers(s)) if (SagaState.get(p).player(p).house() == leader(s)) Saga.advance(p, "houses/cup"); });
    }
    /** A school day of the houses without players, story or not: a few points each, and never more than nine tenths of what the best house of a player has. */
    private static void day(MinecraftServer s) {
        SagaState st = SagaState.get(s); CompoundTag d = Mag.world(s); int day = (int) (s.overworld().getGameTime() / 24000), was = d.getIntOr("houses_day", -1); if (day == was) return; d.putInt("houses_day", day); st.setDirty(); if (was < 0) return;
        Set<House> ours = lived(s); int most = ours.stream().mapToInt(st::points).max().orElse(0) * 9 / 10;
        for (House h : House.values()) if (!ours.contains(h)) { int more = Math.min(most - st.points(h), 5 + s.overworld().getRandom().nextInt(8)); if (more > 0) st.addPoints(h, more, "points.hogwarts_saga.others"); }
    }
    private static void win(ServerPlayer p, House h) { Rewards.deliver(p, MagicBlocks.cup(h)); Saga.advance(p, "houses/cup"); Dialogue.card(List.of(p), Component.translatable("magic.hogwarts_saga.house_cup"), Component.translatable("quidditch.hogwarts_saga.team." + h.id())); Fx.burst(p.level(), "confetti", Mag.mid(p), h.color, 2); }
}
