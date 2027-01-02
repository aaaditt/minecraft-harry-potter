package dev.saga.mastery;

import dev.saga.core.api.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.*;

import java.util.*;

/** Your bed in Sprout's greenhouse: one herb in, three out, after the next story stage or ten minutes of play. Mandrakes come from rank 2, snare seeds from rank 4. */
final class Garden {
    private Garden() {}
    private static final Map<String, Item> HERBS = new LinkedHashMap<>(); static { HERBS.put("fern", Items.FERN); HERBS.put("berries", Items.SWEET_BERRIES); HERBS.put("poppy", Items.POPPY); }
    static final int TICKS = 12000;
    private static int age(ServerPlayer p) { return p.getStats().getValue(net.minecraft.stats.Stats.CUSTOM.get(net.minecraft.stats.Stats.PLAY_TIME)); }
    static boolean ripe(ServerPlayer p) { Data d = Data.of(p); return !d.bed.isEmpty() && (SagaState.get(p).stage().ordinal() != d.bedStage || Math.abs(age(p) - d.bedTime) >= TICKS); }

    static void open(ServerPlayer p, Entity sprout) {
        Data d = Data.of(p); String k = "mastery.hogwarts_saga.bed."; List<Component> say = new ArrayList<>(); List<Runnable> run = new ArrayList<>(); String line;
        if (ripe(p)) { line = "ripe"; say.add(Component.translatable(k + "harvest")); run.add(() -> harvest(p)); }
        else if (!d.bed.isEmpty()) line = "growing";
        else {
            line = "empty"; HERBS.forEach((id, item) -> { if (p.getInventory().contains(new ItemStack(item))) { say.add(Component.translatable(k + "plant", new ItemStack(item).getHoverName())); run.add(() -> plant(p, id)); } }); if (say.isEmpty()) line = "nothing";
        }
        say.add(Component.translatable(k + "bye"));
        Dialogue.open(p, sprout, new Dialogue.Script(List.of(new Dialogue.Line(Teachers.name(p, Subject.HERBOLOGY), Component.translatable(k + line), "warm")), say), i -> { if (i >= 0 && i < run.size()) run.get(i).run(); });
    }
    private static void plant(ServerPlayer p, String id) {
        Data d = Data.of(p); if (!d.bed.isEmpty()) return; var inv = p.getInventory(); for (int i = 0; i < inv.getContainerSize(); i++) if (inv.getItem(i).is(HERBS.get(id)) && !ServerPupil.isLent(inv.getItem(i))) { inv.getItem(i).shrink(1); d.bed = id; d.bedStage = SagaState.get(p).stage().ordinal(); d.bedTime = age(p); Data.save(p); Sessions.play(p.level(), "mastery.pick", p.position(), 1, 0.8f); Skills.addXp(p, Subject.HERBOLOGY, Xp.USE, "use"); return; }
    }
    private static void harvest(ServerPlayer p) {
        if (!ripe(p)) return; Data d = Data.of(p); int rank = Skills.getRank(p, Subject.HERBOLOGY); int n = Skills.getPath(p, Subject.HERBOLOGY) == Skills.PATH_A ? 6 : 3; Rewards.deliver(p, new ItemStack(HERBS.getOrDefault(d.bed, Items.FERN), n)); d.herbs.add(d.bed); d.bed = ""; d.freshHerbs = true; Data.save(p);
        if (rank >= 2) { fill(p, Things.MANDRAKE); Rewards.deliver(p, new ItemStack(Things.GILLYWEED)); } if (rank >= 4) fill(p, Things.SNARE_SEED);
        Sessions.play(p.level(), "mastery.good", p.position(), 1, 1); Skills.note(p, Subject.HERBOLOGY, "harvest"); if (d.herbs.size() >= 3) Skills.note(p, Subject.HERBOLOGY, "three_herbs"); Skills.addXp(p, Subject.HERBOLOGY, 3 * Xp.USE, "use");
    }
    private static void fill(ServerPlayer p, Item i) { int have = 0; var inv = p.getInventory(); for (int k = 0; k < inv.getContainerSize(); k++) if (inv.getItem(k).is(i)) have += inv.getItem(k).getCount(); if (have < 3) Rewards.deliver(p, new ItemStack(i, 3 - have)); }
    /** One line when something is ready, once. */
    static void remind(ServerPlayer p) { if (ripe(p) && Data.of(p).once.add("ripe:" + Data.of(p).bedTime)) { Data.save(p); Dialogue.toast(p, Subject.HERBOLOGY.title(), Component.translatable("mastery.hogwarts_saga.bed.ready"), "minecraft:fern"); } }
}
