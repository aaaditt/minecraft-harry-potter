package dev.saga.guide;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.StoryMode;
import dev.saga.core.api.Travel;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Buttons of the menu, checked on the server. */
final class Actions {
    private Actions() {}
    /** At most this many per second and player; a button cannot be used to flood the server. */
    private static final int RATE = 8;
    private static final Map<UUID, int[]> SEEN = new HashMap<>();

    static void run(ServerPlayer p, String action, String arg) {
        int second = p.level().getServer().getTickCount() / 20; int[] r = SEEN.computeIfAbsent(p.getUUID(), k -> new int[2]);
        if (r[0] != second) { r[0] = second; r[1] = 0; }
        if (++r[1] > RATE) return;
        switch (action) {
            case "ping" -> Pings.ping(p);
            case "journal" -> Net.send(p, new Net.Journal(JournalData.build(p, number(arg, 0), SagaGuide.OBJECTIVES.quest(p))));
            case "pick" -> SagaGuide.OBJECTIVES.pick(p, number(arg, -1));
            case "untrack" -> SagaGuide.OBJECTIVES.track(p, null);
            case "quest" -> {
                var q = StageInfo.quests().get(arg);
                if (q != null && q.open(SagaState.get(p).stage())) { SagaGuide.OBJECTIVES.trackQuest(p, q); Net.send(p, new Net.Journal(JournalData.build(p, 0, SagaGuide.OBJECTIVES.quest(p)))); }
            }
            case "travel" -> {
                Anchors a = Anchors.byId(arg);
                if (a != null && a.travel && Saga.inHogwarts(p) && SagaState.get(p).player(p).unlocked().contains(a)) Travel.to(p, a);      // core says why when it refuses
            }
            // The same command everybody can type; core decides whether it leads there or back.
            case "hogwarts" -> p.level().getServer().getCommands().performPrefixedCommand(p.createCommandSourceStack(), "hogwarts");
            case "rematch" -> { Component no = Rematch.start(p, arg); if (no != null) Dialogue.toast(p, Component.translatable("guide.hogwarts_saga.after.rematches"), no, ""); }
            case "modifier" -> { Rematch.toggle(p, arg); Net.send(p, new Net.Journal(JournalData.build(p, 0, SagaGuide.OBJECTIVES.quest(p)))); }
            case "mode" -> StoryMode.choose(p, !StoryMode.follows(p));
            case "company" -> { if (Saga.inHogwarts(p)) StoryMode.ask(p); else Dialogue.toast(p, Component.translatable("guide.hogwarts_saga.menu.company"), Component.translatable("guide.hogwarts_saga.menu.company.there"), ""); }
            case "last_scene" -> { if (SagaState.get(p).stage() == Stage.C8_AFTER && Saga.inHogwarts(p)) SagaEvents.happened(p, "menu.last_scene"); }
            default -> { }
        }
    }
    static void forget(ServerPlayer p) { SEEN.remove(p.getUUID()); }
    private static int number(String s, int or) { try { return Integer.parseInt(s); } catch (NumberFormatException e) { return or; } }
}
