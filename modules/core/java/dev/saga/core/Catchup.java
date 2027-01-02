package dev.saga.core;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Rewards;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.StoryMode;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.List;

/**
 * Pays stage and goal rewards, each once per player, by id. The party gets them at the moment a stage or goal is finished; whoever was away, or explored on his own, gets them on
 * entering Hogwarts or joining the story, with a short page about what happened. Story may pay a stage itself if it marks it as rewarded.
 */
final class Catchup {
    private Catchup() {}
    static void init() {
        SagaEvents.STAGE_CHANGED.register(SagaEvents.REWARD, (server, from, to) -> { if (to.ordinal() > from.ordinal()) for (ServerPlayer p : StoryMode.followers(server)) pay(p, to, false); });
        SagaEvents.GOAL_DONE.register(SagaEvents.REWARD, (server, stage, goal) -> { for (ServerPlayer p : StoryMode.followers(server)) goal(p, stage, goal); });
        SagaEvents.ENTERED.register(SagaEvents.REWARD, (p, login) -> { if (StoryMode.chosen(p) && StoryMode.follows(p)) pay(p, SagaState.get(p).stage(), true); });
        // Somebody who joins the story, early or late, gets what it has given so far; an explorer is left alone.
        SagaEvents.MODE_CHANGED.register(SagaEvents.REWARD, (p, follows, first) -> { if (follows && Saga.inHogwarts(p)) pay(p, SagaState.get(p).stage(), true); });
        SagaEvents.COMPANY_CHANGED.register(SagaEvents.REWARD, (p, from, to) -> { if (StoryMode.chosen(p) && StoryMode.follows(p) && Saga.inHogwarts(p)) pay(p, to.stage(), true); });
    }
    /** Everything before the current stage, and finished goals of the current one. */
    static int pay(ServerPlayer p, Stage now, boolean tell) {
        SagaState st = SagaState.get(p); PlayerData d = PlayerData.of(p);
        List<Stage> missed = new ArrayList<>();
        for (Stage s : Stage.values()) {
            if (s.ordinal() > now.ordinal()) break;
            for (String g : StageData.of(s).goals().keySet()) if (st.goalDone(s, g)) goal(p, s, g);
            if (s == now || d.rewarded(s.id())) continue;
            d.markRewarded(s.id());                                     // first the mark, in the same tick: never twice
            Rewards.giveAll(p, StageData.of(s).rewards());
            advance(p, "story/" + s.id());
            if (s.ordinal() > 0) missed.add(s);                        // everybody signs the letter himself: no news
        }
        if (tell && !missed.isEmpty() && missed.size() < now.ordinal() + 1 && d.flag("been_here")) page(p, missed);
        return missed.size();
    }
    private static void goal(ServerPlayer p, Stage s, String goal) {
        PlayerData d = PlayerData.of(p); String id = s.id() + "/" + goal; var g = StageData.of(s).goals().get(goal);
        if (d.rewarded(id)) return;
        d.markRewarded(id);
        if (g != null) Rewards.giveAll(p, g.rewards());
    }
    private static void advance(ServerPlayer p, String id) { if (p.level().getServer().getAdvancements().get(Saga.id(id)) != null) Saga.advance(p, id); }

    /** At most five lines: a heading, up to three stages, and how many more. */
    private static void page(ServerPlayer p, List<Stage> missed) {
        List<Dialogue.Line> lines = new ArrayList<>(); int from = Math.max(0, missed.size() - 3);
        Component who = Component.translatable("hogwarts_saga.core.away.title");
        lines.add(new Dialogue.Line(who, from > 0 ? Component.translatable("hogwarts_saga.core.away.more", missed.size()) : Component.translatable("hogwarts_saga.core.away.text"), "neutral"));
        for (Stage s : missed.subList(from, missed.size())) lines.add(new Dialogue.Line(who, Component.translatableWithFallback("stage.hogwarts_saga." + s.id(), StageData.of(s).title()), "neutral"));
        MinecraftServer server = p.level().getServer();
        Later.run(server, 60, () -> { if (!p.hasDisconnected()) Dialogue.open(p, null, Dialogue.Script.of(lines), i -> {}); });
    }
}
