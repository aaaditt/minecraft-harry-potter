package dev.saga.magic.quidditch;

import com.magicwizard.entity.BroomType;
import com.magicwizard.item.ModItems;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.MagicItems;
import dev.saga.magic.shop.Purse;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

/** The ladder: what a player has won, and what it brings. */
final class Prize {
    private Prize() {}
    static CompoundTag record(ServerPlayer p) { return Mag.sub(Mag.data(p), "quidditch"); }
    static boolean beaten(ServerPlayer p, SagaState.House h) { return record(p).getBooleanOr("beat_" + h.id(), false); }
    static void finish(ServerPlayer p, SagaState.House mine, SagaState.House rival, boolean won, boolean quick, boolean versus, int us, int them) {
        CompoundTag r = record(p); Dialogue.card(java.util.List.of(p), Component.translatable("quidditch.hogwarts_saga.result", us, them), Component.translatable("quidditch.hogwarts_saga." + (won ? "you_won" : us == them ? "you_drew" : "you_lost")));
        if (quick) { if (won) Rewards.give(p, "points*5"); return; }
        r.putInt("played", r.getIntOr("played", 0) + 1); if (r.getIntOr("played", 0) == 1) Rewards.deliver(p, new ItemStack(MagicItems.QUAFFLE)); SagaEvents.happened(p, "quidditch.finish"); Saga.advance(p, "brooms/match"); SagaState st = SagaState.get(p); if (st.player(p).house() != null) st.addPoints(st.player(p).house(), won ? 20 : 5, "points.hogwarts_saga." + (won ? "match_won" : "match")); else Rewards.give(p, "points*" + (won ? 20 : 5));
        if (won) {
            int wins = r.getIntOr("won", 0) + 1; r.putInt("won", wins); SagaEvents.happened(p, "quidditch.win." + rival.id()); Saga.advance(p, "brooms/win"); if (wins <= 3) Purse.give(p, 2 * Purse.GALLEON); else Purse.earn(p, 5 * Purse.SICKLE); if (wins == 1) Rewards.deliver(p, new ItemStack(MagicItems.SNITCH));
            if (!versus) { r.putBoolean("beat_" + rival.id(), true); int n = 0; for (SagaState.House h : SagaState.House.values()) if (h != mine && beaten(p, h)) n++; if (n >= 3 && !r.getBooleanOr("cup", false)) { r.putBoolean("cup", true); Saga.advance(p, "brooms/cup"); Dialogue.card(java.util.List.of(p), Component.translatable("quidditch.hogwarts_saga.cup"), Component.translatable("quidditch.hogwarts_saga.cup_won")); Rewards.deliver(p, new ItemStack(ModItems.BROOMS.get(BroomType.FIREBOLT))); Rewards.give(p, "look:trophy_quidditch"); Rewards.give(p, "look:trim_jersey"); } }
        }
        Mag.dirty(p);
    }
}
