package dev.saga.magic.item;

import dev.saga.core.api.Saga;
import dev.saga.magic.patronus.SagaPatronus;
import dev.saga.magic.quidditch.*;
import dev.saga.magic.spell.*;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.*;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.*;

public final class MagicEntities {
    private MagicEntities() {}
    public static final EntityType<ConjuredSerpent> SERPENT = add("conjured_serpent", EntityType.Builder.<ConjuredSerpent>of(ConjuredSerpent::new, MobCategory.MISC).sized(0.8f, 0.45f).noSave().clientTrackingRange(8));
    public static final EntityType<KnightStatue> KNIGHT = add("knight_statue", EntityType.Builder.<KnightStatue>of(KnightStatue::new, MobCategory.MISC).sized(0.8f, 2.1f).noSave().fireImmune().clientTrackingRange(8));
    public static final EntityType<SagaPatronus> PATRONUS = add("patronus", EntityType.Builder.<SagaPatronus>of(SagaPatronus::new, MobCategory.MISC).sized(0.9f, 1.1f).noSave().fireImmune().clientTrackingRange(8).updateInterval(1));
    public static final EntityType<ThrownThing> THROWN = add("thrown_joke", EntityType.Builder.<ThrownThing>of(ThrownThing::new, MobCategory.MISC).sized(0.25f, 0.25f).noSave().clientTrackingRange(6).updateInterval(5));
    public static final EntityType<Lively> LIVELY = add("lively", EntityType.Builder.<Lively>of(Lively::new, MobCategory.MISC).sized(0.45f, 0.35f).noSave().noSummon().clientTrackingRange(6).updateInterval(2));
    public static final EntityType<Decoy> DECOY = add("decoy", EntityType.Builder.<Decoy>of(Decoy::new, MobCategory.MISC).sized(0.5f, 0.5f).noSave().clientTrackingRange(8));
    public static final EntityType<MatchBall> BALL = add("match_ball", EntityType.Builder.<MatchBall>of(MatchBall::new, MobCategory.MISC).sized(0.5f, 0.5f).noSave().noSummon().fireImmune().clientTrackingRange(10).updateInterval(1));
    public static final EntityType<MatchBot> BOT = add("match_bot", EntityType.Builder.<MatchBot>of(MatchBot::new, MobCategory.MISC).sized(0.9f, 1.6f).noSave().noSummon().fireImmune().clientTrackingRange(10).updateInterval(1));
    private static <T extends Entity> EntityType<T> add(String id, EntityType.Builder<T> b) { var k = ResourceKey.create(Registries.ENTITY_TYPE, Saga.id(id)); return Registry.register(BuiltInRegistries.ENTITY_TYPE, k, b.build(k)); }
    static void init() {
        FabricDefaultAttributeRegistry.register(SERPENT, ConjuredSerpent.attributes()); FabricDefaultAttributeRegistry.register(KNIGHT, KnightStatue.attributes()); FabricDefaultAttributeRegistry.register(DECOY, Decoy.attributes());
    }
}
