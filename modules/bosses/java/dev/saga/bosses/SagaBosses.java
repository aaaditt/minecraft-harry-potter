package dev.saga.bosses;

import dev.saga.bosses.entity.BossEntities;
import dev.saga.bosses.fight.*;
import dev.saga.core.api.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Rarity;

import java.util.List;
import java.util.function.BiFunction;

/** The seven boss fights. Others use them through core's Bosses. */
public final class SagaBosses {
    private SagaBosses() {}
    public static Item FANG, NAGINI_SCALE, DRAGON_SCALE;
    private static Item item(String id, Rarity r, int stack) { var k = ResourceKey.create(Registries.ITEM, Saga.id(id)); return Registry.register(BuiltInRegistries.ITEM, k, new Item(new Item.Properties().setId(k).rarity(r).stacksTo(stack))); }
    private static FightBase of(ServerPlayer p) { return Bosses.fightOf(p) instanceof FightBase f ? f : null; }
    private static void fight(BossId id, BiFunction<ServerLevel, List<ServerPlayer>, FightBase> make) {
        Bosses.register(id, (level, players) -> { if (players.isEmpty()) return null; Ledger.restoreIdle(level); FightBase f = make.apply(level, players); SagaState.with(f.tale, f::start); return f.running() ? f : null; });
    }
    public static void init() {
        BossEntities.init(); BossSounds.init(); Music.init(); Note.init(); Omens.init();
        FANG = item("basilisk_fang", Rarity.EPIC, 1); NAGINI_SCALE = item("nagini_scale", Rarity.RARE, 16); DRAGON_SCALE = item("dragon_scale", Rarity.UNCOMMON, 64);
        Creative.add(Creative.Section.RELICS, FANG); Creative.add(Creative.Section.CREATURES, NAGINI_SCALE); Creative.add(Creative.Section.CREATURES, DRAGON_SCALE);
        fight(BossId.TROLL, TrollFight::new); fight(BossId.BASILISK, BasiliskFight::new); fight(BossId.DEMENTORS, DementorFight::new); fight(BossId.DRAGON, DragonFight::new); fight(BossId.VOLDEMORT_RETURN, ReturnFight::new); fight(BossId.NAGINI, NaginiFight::new); fight(BossId.VOLDEMORT_FINAL, FinalFight::new);
        SagaTick.every("bosses", "fight", 1, s -> { for (BossId id : BossId.values()) if (Bosses.running(id) instanceof FightBase f) SagaState.with(f.tale, f::step); });
        Lethal.register(Lethal.Order.BOSS, (p, source) -> { FightBase f = of(p); return f != null && f.lethal(p); });
        SagaEvents.ALLOW_CAST.register((p, input, spell, sneaking) -> { FightBase f = of(p); if (f == null) return SagaEvents.Answer.PASS; if (f.kneels(p)) return SagaEvents.Answer.DENY; if (input == SagaEvents.WandInput.WARD) f.ward(p); return SagaEvents.Answer.PASS; });
        SagaEvents.SPELL_CAST.register((p, spell) -> { FightBase f = of(p); if (f != null) f.spell(p, spell, null, null, false); });
        SagaEvents.SPELL_HIT.register((p, spell, target, block) -> { FightBase f = of(p); if (f != null) f.spell(p, spell, target, block, true); });
        SagaEvents.ALLOW_DRINK.register((p, bottle) -> { FightBase f = of(p); return f == null || f.drink(p, bottle); });
        UseEntityCallback.EVENT.register((p, level, hand, target, hit) -> { if (p instanceof ServerPlayer a && target instanceof ServerPlayer b) { FightBase f = of(a); if (f != null && f.raise(a, b)) return InteractionResult.CONSUME; } return InteractionResult.PASS; });
        SagaEvents.ENTERED.register((p, login) -> { if (of(p) == null) Lent.take(p); });
        // borrowed things cannot be dropped, and outside a fight nobody has any, however he came by them
        net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents.ALLOW_LOAD.register((e, l, reason, disk) -> !(e instanceof net.minecraft.world.entity.item.ItemEntity i && Lent.is(i.getItem())));
        SagaTick.every("bosses", "borrowed", 40, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) if (of(p) == null && Lent.has(p)) Lent.take(p); });
        ServerLifecycleEvents.SERVER_STARTED.register(s -> { ServerLevel l = Saga.hogwarts(s); if (l != null) Ledger.restoreAll(l); });
    }
}
