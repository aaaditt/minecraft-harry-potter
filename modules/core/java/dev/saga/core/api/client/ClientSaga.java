package dev.saga.core.api.client;

import com.magicwizard.client.hud.DuelClient;
import dev.saga.core.api.Anchors;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.Subject;
import net.minecraft.client.Minecraft;

import java.util.Set;

/** What this client knows, kept current by core. Never null; defaults until the first sync. */
public final class ClientSaga {
    private ClientSaga() {}
    /** ranks, xp, paths, notes: index = Subject.ordinal(). friendRanks is null when nobody else is online; goals are "stage/goal"; favourite may be null. */
    public record Snapshot(Stage stage, SagaState.House house, int[] points, Set<Anchors> unlocked, int[] ranks, int[] xp, int[] paths, int[] notes, int[] friendRanks, Set<String> flags, Set<String> goals, Subject favourite) {}
    private static Snapshot now = new Snapshot(Stage.values()[0], null, new int[4], Set.of(), new int[9], new int[9], new int[9], new int[9], null, Set.of(), Set.of(), null);
    private static Runnable listener = () -> {};
    public static Snapshot get() { return now; }
    public static int rank(Subject s) { return now.ranks()[s.ordinal()]; }
    /** Core only. */
    public static void accept(Snapshot s) { now = s; listener.run(); }
    public static void onChange(Runnable r) { Runnable old = listener; listener = () -> { old.run(); r.run(); }; }

    private static int speaker = -1;
    /** guide only: who talks to the player in the conversation that is open now (entity id), -1 for nobody. vfx turns the view to this face. */
    public static void setSpeaker(int entity) { speaker = entity; }
    public static int speaker() { return speaker; }
    private static boolean cinematic;
    /** vfx only: a camera scene is running. */
    public static void setCinematic(boolean on) { cinematic = on; }
    public static boolean inCinematic() { return cinematic; }
    /** Every saga HUD element returns at once when this is true: F1, FH duel, camera scene. */
    public static boolean hudHidden() {
        Minecraft mc = Minecraft.getInstance();
        return mc.player == null || cinematic || mc.gui.hud.isHidden() || DuelClient.isActive();
    }
}
