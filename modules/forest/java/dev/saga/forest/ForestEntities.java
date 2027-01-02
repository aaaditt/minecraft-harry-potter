package dev.saga.forest;

import dev.saga.core.api.Saga;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;

/** Neither is ever saved: the server puts them back when somebody comes near, so there can never be two. */
public final class ForestEntities {
    private ForestEntities() {}
    public static final EntityType<WhompingWillow> WILLOW = type("whomping_willow", EntityType.Builder.<WhompingWillow>of(WhompingWillow::new, MobCategory.MISC).sized(4, 13).clientTrackingRange(10).updateInterval(20));
    public static final EntityType<WildCar> CAR = type("flying_car", EntityType.Builder.<WildCar>of(WildCar::new, MobCategory.MISC).sized(2.3f, 1.9f).clientTrackingRange(6).updateInterval(2));
    private static <T extends Entity> EntityType<T> type(String id, EntityType.Builder<T> b) { var k = ResourceKey.create(Registries.ENTITY_TYPE, Saga.id(id)); return Registry.register(BuiltInRegistries.ENTITY_TYPE, k, b.noSave().noSummon().fireImmune().noLootTable().build(k)); }
    static void init() {}
}
