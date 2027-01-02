package dev.saga.core;

import dev.saga.core.api.Saga;
import dev.saga.core.api.Stage;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

/** What /saga admin does to the saved state. */
public final class Admin {
    private Admin() {}
    /** payAgain: everything before this stage counts as not received yet. Without it a reward is never paid twice. Only the company of this player; without one the first. */
    public static void setStage(MinecraftServer s, ServerPlayer who, Stage to, boolean payAgain) {
        StateImpl.Tale st = who == null ? StateImpl.of(s).first() : StateImpl.tale(who);
        var party = Saga.party(s).stream().filter(p -> StateImpl.tale(p) == st).toList();
        st.reopenGoals(to);
        if (payAgain) for (ServerPlayer p : party) for (Stage x : Stage.values()) {
            PlayerData d = PlayerData.of(p);
            if (x.ordinal() < to.ordinal()) d.unmarkRewarded(x.id());
            for (String g : StageData.of(x).goals().keySet()) d.unmarkRewarded(x.id() + "/" + g);
        }
        // goals of the stages that are skipped count as done, so that their rewards arrive too
        for (Stage x : Stage.values()) if (x.ordinal() >= st.stage().ordinal() && x.ordinal() < to.ordinal()) for (String g : StageData.of(x).goals().keySet()) st.completeGoal(x, g);
        st.setStage(to);
        if (payAgain) for (ServerPlayer p : party) Catchup.pay(p, to, false);
    }
    /** The story from the beginning, for everybody together (who is offline follows at the next login). Items, the map and the way home stay. */
    public static void reset(MinecraftServer s) {
        StateImpl st = StateImpl.of(s);
        st.clear();
        for (ServerPlayer p : s.getPlayerList().getPlayers()) { PlayerData.of(p).clear(); PlayerData.of(p).follow(st.epoch()); }
        st.first().setStage(Stage.C1_LETTER);
    }
    public static void letter(ServerPlayer p) { dev.saga.core.api.Rewards.deliver(p, new net.minecraft.world.item.ItemStack(CoreItems.LETTER)); PlayerData.of(p).setFlag("letter_given", true); }
}
