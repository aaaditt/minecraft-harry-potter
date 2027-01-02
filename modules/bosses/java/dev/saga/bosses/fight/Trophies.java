package dev.saga.bosses.fight;

import dev.saga.core.api.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** After the ending: best times, one trophy flag for each modifier, and the two advancements. */
final class Trophies {
    private Trophies() {}
    static final List<String> MODIFIERS = List.of("faster_tells", "no_second_wind", "mixed_moves", "bolt_only");
    static void record(FightBase f, List<ServerPlayer> players, int ticks) {
        if (players.isEmpty()) return; SagaState s = SagaState.get(f.level.getServer()); CompoundTag d = s.data("bosses"), best = d.getCompoundOrEmpty("best"); String id = f.id().id(); int old = best.getIntOr(id, 0); boolean record = old == 0 || ticks < old;
        if (record) { best.putInt(id, ticks); d.put("best", best); }
        List<String> on = new ArrayList<>(); for (String m : MODIFIERS) if (f.modifier(m)) { on.add(m); s.setFlag("trophy." + id + "." + m, true); }
        s.setDirty(); String t = clock(ticks);
        for (ServerPlayer p : players) {
            Dialogue.toast(p, f.title(), Component.translatable(record ? "bosses.hogwarts_saga.best" : "bosses.hogwarts_saga.time", t, clock(record ? ticks : old)), "minecraft:clock"); for (String m : on) if (!p.level().isClientSide()) Dialogue.toast(p, Component.translatable("bosses.hogwarts_saga.trophy"), Component.translatable("bosses.hogwarts_saga.modifier." + m), "minecraft:gold_ingot");
            Saga.advance(p, "bosses/rematch"); Saga.advance(p, "bosses/all", id);
            if (f.id() == BossId.DRAGON) Rewards.give(p, "item:hogwarts_saga:dragon_scale"); if (f.id() == BossId.NAGINI) Rewards.give(p, "item:hogwarts_saga:nagini_scale");
        }
    }
    static String clock(int ticks) { int s = ticks / 20; return String.format(Locale.ROOT, "%d:%02d", s / 60, s % 60); }
}
