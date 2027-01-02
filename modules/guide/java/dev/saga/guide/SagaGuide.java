package dev.saga.guide;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Objectives;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Stage;
import dev.saga.core.api.StoryMode;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import java.util.List;
import java.util.ArrayList;

/** Tells the player what to do next: objectives, dialogue, cards, menu, journal, pings. */
public final class SagaGuide {
    private SagaGuide() {}
    static final ObjectivesImpl OBJECTIVES = new ObjectivesImpl();
    static final DialogueImpl DIALOGUE = new DialogueImpl();
    /** Cards that nobody asked for by then are shown by the guide itself. */

    public static void init() {
        Net.register();
        Objectives.provide(OBJECTIVES);
        Dialogue.provide(DIALOGUE);

        ServerPlayNetworking.registerGlobalReceiver(Net.Answer.TYPE, (m, c) -> DIALOGUE.answer(c.player(), m.session(), m.choice()));
        ServerPlayNetworking.registerGlobalReceiver(Net.AskAnswer.TYPE, (m, c) -> DIALOGUE.askAnswer(c.player(), m.id(), m.yes()));
        ServerPlayNetworking.registerGlobalReceiver(Net.Action.TYPE, (m, c) -> Actions.run(c.player(), m.action(), m.arg()));

        ServerPlayerEvents.JOIN.register(p -> OBJECTIVES.send(p));
        ServerPlayerEvents.LEAVE.register(p -> { DIALOGUE.left(p); OBJECTIVES.forget(p); Pings.forget(p); Actions.forget(p); });
        ServerLifecycleEvents.SERVER_STOPPED.register(s -> { OBJECTIVES.clear(); DIALOGUE.clear(); Rematch.clear(); CARDS.clear(); });

        SagaEvents.STAGE_CHANGED.register(SagaEvents.STATE, (s, from, to) -> { if (to.ordinal() > from.ordinal()) JournalData.picture(s, from); });
        SagaEvents.STAGE_CHANGED.register(SagaEvents.SHOW, SagaGuide::stageChanged);
        SagaEvents.MODE_CHANGED.register(SagaEvents.SHOW, (p, follows, first) -> { OBJECTIVES.forget(p); OBJECTIVES.check(p.level().getServer()); });
        SagaEvents.GOAL_DONE.register(SagaEvents.SHOW, (s, stage, goal) -> OBJECTIVES.check(s));
        SagaEvents.HAPPENED.register(SagaEvents.STATE, (p, what, n) -> { JournalData.happened(p, what); if (what.startsWith("sidequest.")) OBJECTIVES.questDone(p, what.substring(10)); });

        SagaTick.every("guide", "objectives", 20, s -> { OBJECTIVES.check(s); cards(s); });
        SagaTick.every("guide", "prompts", 5, DIALOGUE::tick);
        SagaTick.every("guide", "rematch", 10, Rematch::tick);
    }

    private static void stageChanged(MinecraftServer s, Stage from, Stage to) {
        OBJECTIVES.check(s);
        if (to.ordinal() <= from.ordinal()) return;
        int now = s.getTickCount();
        // Chapter 1 begins when the letter is signed, not when the world is made.
        SagaState tale = SagaState.current(); if (to.chapter != from.chapter || from == Stage.C1_LETTER) { CARDS.removeIf(c -> c.tale == tale && c.chapter > 0); CARDS.add(new Card(tale, to.chapter, null, now + 200)); }
        if (from.spoiler) CARDS.add(new Card(tale, 0, from, now + 80));
    }
    /** A card on its way to the players of one story: of a chapter, or the true title of a stage. */
    private record Card(SagaState tale, int chapter, Stage reveal, int at) {}
    private static final List<Card> CARDS = new ArrayList<>();
    /** Dialogue ignores a card that was shown within the last 30 s, so story may show both at a better moment and nothing appears twice. */
    private static void cards(MinecraftServer s) {
        int now = s.getTickCount();
        for (Card c : List.copyOf(CARDS)) if (now >= c.at) {
            CARDS.remove(c); if (c.tale == null) continue;
            SagaState.with(c.tale, () -> {
                if (c.reveal != null) Dialogue.card(StoryMode.followers(s), StageInfo.chapter(c.reveal.chapter), StageInfo.title(c.reveal)); else if (c.tale.chapter() == c.chapter) Dialogue.titleCard(StoryMode.followers(s), c.chapter);
            });
        }
    }
    static Component t(String key, Object... args) { return Component.translatable("guide.hogwarts_saga." + key, args); }
}
