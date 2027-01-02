package dev.saga.guide;

import dev.saga.core.api.BossId;
import dev.saga.core.api.Bosses;
import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Skills;
import dev.saga.core.api.Stage;
import dev.saga.core.api.StoryMode;
import dev.saga.core.api.Travel;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

/** Boss rematches from the menu, after the ending. Modifiers are shared world flags "rematch.&lt;name&gt;" that the fights read. */
final class Rematch {
    private Rematch() {}
    static final String FLAG = "rematch.";
    static final List<String> MODIFIERS = List.of("faster_tells", "no_second_wind", "mixed_moves", "bolt_only");
    private static BossId waiting; private static List<UUID> who = List.of(); private static int until;

    static Component name(BossId b) { return Component.translatable("guide.hogwarts_saga.boss." + b.id()); }
    private static Component t(String k, Object... a) { return Component.translatable("guide.hogwarts_saga." + k, a); }

    static void toggle(ServerPlayer p, String mod) {
        SagaState st = SagaState.get(p); if (st.stage() == Stage.C8_AFTER && MODIFIERS.contains(mod)) st.setFlag(FLAG + mod, !st.flag(FLAG + mod));
    }
    /** Returns why it cannot start, or null. */
    static Component start(ServerPlayer p, String id) {
        BossId boss = null; for (BossId b : BossId.values()) if (b.id().equals(id)) boss = b;
        MinecraftServer server = p.level().getServer();
        if (boss == null || SagaState.get(p).stage() != Stage.C8_AFTER && StoryMode.follows(p)) return t("rematch.later");
        if (!Bosses.registered(boss) || Saga.hogwarts(server) == null) return t("rematch.missing");
        for (BossId b : BossId.values()) if (Bosses.running(b) != null) return t("rematch.running");
        if (waiting != null) return t("rematch.running");
        if (StoryMode.sceneAt(server, Markers.pos(boss.marker, boss.anchor), boss.radius + 30)) return t("rematch.scene");      // others are playing their story there
        if (Skills.busy(p)) return t("rematch.lesson");
        waiting = boss; until = server.getTickCount() + 400; who = new ArrayList<>(List.of(p.getUUID()));
        Travel.force(p, boss.anchor);
        for (ServerPlayer o : Saga.party(server)) if (o != p && !Skills.busy(o)) {
            BossId b = boss; UUID guest = o.getUUID();
            Dialogue.ask(o, t("rematch.join", p.getDisplayName(), name(boss)), 12, a -> {
                ServerPlayer friend = server.getPlayerList().getPlayer(guest); if (a != 1 || friend == null) return;
                Bosses.Fight f = Bosses.running(b);
                if (waiting == b) { who.add(guest); Travel.force(friend, b.anchor); } else if (f != null) { Travel.force(friend, b.anchor); f.join(friend); }
            });
        }
        return null;
    }
    /** Every 10 ticks while somebody travels: starts when the challenger has arrived and had 3 seconds to look around. */
    static void tick(MinecraftServer server) {
        if (waiting == null) return;
        List<ServerPlayer> here = who.stream().map(u -> server.getPlayerList().getPlayer(u)).filter(p -> p != null && Saga.inHogwarts(p)
                && p.blockPosition().closerThan(Markers.pos(waiting.marker, waiting.anchor), waiting.radius + 40)).toList();
        boolean first = !here.isEmpty() && here.get(0).getUUID().equals(who.get(0));
        int left = until - server.getTickCount();
        if (left <= 0 || (first && left < 340 && here.size() == who.size())) {
            BossId b = waiting; waiting = null;
            if (!first || Bosses.start(b, Saga.hogwarts(server), here) == null) for (ServerPlayer p : here) Dialogue.toast(p, name(b), t("rematch.missing"), "");
        }
    }
    static void clear() { waiting = null; who = List.of(); }
}
