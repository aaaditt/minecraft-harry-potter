package dev.saga.magic.reward;

import com.magicwizard.item.BroomItem;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.broom.Brooms;
import dev.saga.magic.item.*;
import dev.saga.magic.looks.Looks;
import dev.saga.magic.secret.Cards;
import dev.saga.magic.shop.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.*;

import java.util.*;

/** What the reward names of the story, the lessons and the secrets really give. */
public final class Gifts {
    private Gifts() {}
    private static final Map<String, List<String>> BUNDLES = new LinkedHashMap<>();
    private static void bundle(String id, int galleons, String... rest) { List<String> l = new ArrayList<>(); l.add("knuts*" + galleons * Purse.GALLEON); l.addAll(List.of(rest)); BUNDLES.put(id, List.copyOf(l)); }
    static {
        String S = "item:hogwarts_saga:", F = "item:four_houses:";
        bundle("chapter_1", 3, S + "chocolate_frog*3"); bundle("chapter_2", 5, F + "wiggenweld_potion*2", S + "earmuffs"); bundle("chapter_3", 6, S + "butterbeer*4", "card"); bundle("chapter_4", 8, S + "broom_kit", S + "dragon_scale");
        bundle("chapter_5", 10, F + "wiggenweld_potion*2", "card"); bundle("chapter_6", 12, S + "felix_felicis"); bundle("chapter_7", 25, S + "remembrall"); bundle("relic", 2, "card");
    }
    public static Map<String, List<String>> bundles() { return BUNDLES; }
    private static Item item(String id) { Identifier i = Identifier.tryParse(id); return i == null ? null : BuiltInRegistries.ITEM.getOptional(i).orElse(null); }

    public static void init() {
        Rewards.registerPrefix("item", new Rewards.PrefixGiver() {
            @Override public void give(ServerPlayer p, String id, int n) {
                Item i = item(id); if (i == null) { Saga.LOG.error("Reward item {} does not exist", id); return; }
                if (i instanceof BroomItem b && Shops.refund(p, "broom:" + Brooms.type(b).id())) return;         // bought before: keep that one, and the money back
                if (id.equals("hogwarts_saga:house_cup")) { Rewards.deliver(p, MagicBlocks.cup(HouseCup.leader(p.level().getServer()))); return; }
                int max = new ItemStack(i).getMaxStackSize(); while (n > 0) { int k = Math.min(n, max); Rewards.deliver(p, new ItemStack(i, k)); n -= k; }
            }
            @Override public boolean knows(String id) { return item(id) != null; }
        });
        Rewards.registerPrefix("spell", new Rewards.PrefixGiver() {
            @Override public void give(ServerPlayer p, String id, int n) { if (Mag.spell(id) == null) { Saga.LOG.error("Reward spell {} does not exist", id); return; } if (Mag.knows(p, id)) Shops.refund(p, "spell:" + id); else Mag.teach(p, id); }
            @Override public boolean knows(String id) { return Mag.spell(id) != null; }
        });
        Rewards.registerPrefix("bundle", new Rewards.PrefixGiver() { @Override public void give(ServerPlayer p, String id, int n) { for (int i = 0; i < n; i++) Rewards.giveAll(p, BUNDLES.getOrDefault(id, List.of())); } @Override public boolean knows(String id) { return BUNDLES.containsKey(id); } });
        Rewards.registerPrefix("look", new Rewards.PrefixGiver() { @Override public void give(ServerPlayer p, String id, int n) { Looks.give(p, id); } @Override public boolean knows(String id) { return Looks.exists(id); } });
        Rewards.register("knuts", (p, n) -> Purse.give(p, n));
        if (!Rewards.exists("card")) Rewards.register("card", (p, n) -> { for (int i = 0; i < n; i++) Cards.draw(p); });
        Rewards.register("points", (p, n) -> { SagaState st = SagaState.get(p); var h = st.player(p).house(); if (h != null) st.addPoints(h, n, "points.hogwarts_saga.reward"); else { Mag.data(p).putInt("points_waiting", Mag.data(p).getIntOr("points_waiting", 0) + n); Mag.dirty(p); } });
        SagaEvents.HOUSE_CHOSEN.register(SagaEvents.REWARD, (p, h) -> { int n = Mag.data(p).getIntOr("points_waiting", 0); if (n <= 0) return; Mag.data(p).remove("points_waiting"); Mag.dirty(p); SagaState.get(p).addPoints(h, n, "points.hogwarts_saga.waiting"); });
        HouseCup.init();
    }
}
