package dev.saga.core.api;

import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.List;

/**
 * Following the story or exploring freely. Each player chooses for himself, on arrival, and can change it in the menu at any time.
 * The story (objectives, title cards, scenes, stage rewards) belongs to the followers only and waits while there are none; everything else in the world belongs to everybody.
 * Clients read the choice as the flags "me/{@link #EXPLORE}" and "me/{@link #CHOSEN}" of ClientSaga.
 */
public final class StoryMode {
    private StoryMode() {}
    /** Personal flags. Somebody who has not chosen yet counts as a follower. */
    public static final String EXPLORE = "explore", CHOSEN = "mode_chosen";

    public static boolean follows(ServerPlayer p) { return !SagaState.get(p).player(p).flag(EXPLORE); }
    public static boolean chosen(ServerPlayer p) { return SagaState.get(p).player(p).flag(CHOSEN); }
    /** Fires MODE_CHANGED if this call changed something, also for the first choice. */
    public static void choose(ServerPlayer p, boolean follow) {
        SagaState.Player s = SagaState.get(p).player(p); boolean first = !s.flag(CHOSEN), changed = s.flag(EXPLORE) == follow;
        if (!first && !changed) return;
        s.setFlag(CHOSEN, true); s.setFlag(EXPLORE, !follow); s.setDirty();
        SagaEvents.MODE_CHANGED.invoker().on(p, follow, first);
    }
    /** Everybody in Hogwarts who follows the story: the party of its scenes. Inside {@link SagaState#with} only those of that company. Saga.party is everybody. */
    public static List<ServerPlayer> followers(MinecraftServer server) { SagaState c = SagaState.current(); return Saga.party(server).stream().filter(p -> follows(p) && (c == null || SagaState.get(p) == c)).toList(); }

    /** Every answer is about all companies. */
    public interface Provider {
        boolean sceneAt(MinecraftServer server, BlockPos at, double radius);
        boolean playing(MinecraftServer server, Stage from, Stage before);
        /** Asks the player whether, and with whom, he wants to follow the story. */
        void ask(ServerPlayer p);
    }
    private static Provider impl = new Provider() {
        public boolean sceneAt(MinecraftServer s, BlockPos at, double r) { return false; }
        public boolean playing(MinecraftServer s, Stage from, Stage before) { return false; }
        public void ask(ServerPlayer p) {}
    };
    /** Story tells where its scenes are. */
    public static void provide(Provider p) { impl = p; }
    /** True while followers are playing a scene within this distance. A scene that waits for its players blocks nothing. */
    public static boolean sceneAt(MinecraftServer server, BlockPos at, double radius) { return impl.sceneAt(server, at, radius); }
    /**
     * Followers somewhere play a stage of this range, and for two minutes after, so that the way from one scene to the next counts too.
     * Whatever a stage takes from the whole school (students, carriages, evenings) must ask this and not only the stage: a story that waits takes nothing from anybody.
     */
    public static boolean playing(MinecraftServer server, Stage from, Stage before) { return impl.playing(server, from, before); }
    /** The question of the arrival again, from the menu. */
    public static void ask(ServerPlayer p) { impl.ask(p); }
}
