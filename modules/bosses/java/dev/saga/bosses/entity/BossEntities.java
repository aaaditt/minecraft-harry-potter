package dev.saga.bosses.entity;

import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;

import java.util.List;

/** None of these is ever saved: a fight that was cut off by a stop leaves nothing behind. */
public final class BossEntities {
    private BossEntities() {}
    public static final EntityType<BossMob> TROLL = mob("troll", 2.2f, 3.5f), DEMENTOR = mob("dementor", 1f, 2.8f), DRAGON = mob("dragon", 3.4f, 3.6f), VOLDEMORT = mob("voldemort", 0.8f, 2.6f),
            DEATH_EATER = mob("death_eater", 0.7f, 1.95f), DEATH_EATER_1 = mob("death_eater_1", 0.7f, 1.95f), DEATH_EATER_2 = mob("death_eater_2", 0.7f, 1.95f), STONE_KNIGHT = mob("stone_knight", 1.1f, 2.8f), SILVER_STAG = mob("silver_stag", 1.4f, 2.4f);
    public static final EntityType<Snake> BASILISK = snake("basilisk", 1.7f, 1.4f), NAGINI = snake("nagini", 0.9f, 0.8f), FIRE_SNAKE = snake("fire_snake", 1.3f, 1.1f);
    public static final EntityType<BossPart> PART = living("boss_part", EntityType.Builder.<BossPart>of(BossPart::new, MobCategory.MISC).sized(1, 1).clientTrackingRange(6).updateInterval(2));
    public static final EntityType<Prop> CLUB = prop("prop_club", 1f, 1f), CHANDELIER = prop("prop_chandelier", 3.6f, 1f), BARREL = prop("prop_barrel", 0.9f, 0.9f), EGG = prop("prop_egg", 0.6f, 0.9f), ROAST = prop("prop_roast", 0.7f, 0.5f), CUP = prop("prop_cup", 0.8f, 0.6f), DIARY = prop("prop_diary", 1f, 0.6f), PHOENIX = prop("prop_phoenix", 1.6f, 1.6f), CHAIN = prop("prop_chain", 0.6f, 1f);
    public static final EntityType<Curse> CURSE = type("curse", EntityType.Builder.<Curse>of(Curse::new, MobCategory.MISC).sized(0.4f, 0.4f).clientTrackingRange(6).updateInterval(1));
    public static final EntityType<Mark> MARK = type("mark", EntityType.Builder.<Mark>of(Mark::new, MobCategory.MISC).sized(0.2f, 0.2f).clientTrackingRange(6).updateInterval(2));
    public static final List<EntityType<BossMob>> MOBS = List.of(TROLL, DEMENTOR, DRAGON, VOLDEMORT, DEATH_EATER, DEATH_EATER_1, DEATH_EATER_2, STONE_KNIGHT, SILVER_STAG);
    public static final List<EntityType<Snake>> SNAKES = List.of(BASILISK, NAGINI, FIRE_SNAKE);
    public static final List<EntityType<Prop>> PROPS = List.of(CLUB, CHANDELIER, BARREL, EGG, ROAST, CUP, DIARY, PHOENIX, CHAIN);

    private static EntityType<BossMob> mob(String id, float w, float h) { return living(id, EntityType.Builder.<BossMob>of(BossMob::new, MobCategory.MISC).sized(w, h).eyeHeight(h * 0.88f).clientTrackingRange(7).updateInterval(2)); }
    private static EntityType<Snake> snake(String id, float w, float h) { return living(id, EntityType.Builder.<Snake>of(Snake::new, MobCategory.MISC).sized(w, h).eyeHeight(h * 0.6f).clientTrackingRange(7).updateInterval(1)); }
    private static EntityType<Prop> prop(String id, float w, float h) { return type(id, EntityType.Builder.<Prop>of(Prop::new, MobCategory.MISC).sized(w, h).clientTrackingRange(6).updateInterval(1)); }
    private static <T extends BossBody> EntityType<T> living(String id, EntityType.Builder<T> b) { EntityType<T> t = type(id, b); FabricDefaultAttributeRegistry.register(t, BossBody.attributes()); return t; }
    private static <T extends Entity> EntityType<T> type(String id, EntityType.Builder<T> b) { var k = ResourceKey.create(Registries.ENTITY_TYPE, Saga.id(id)); return Registry.register(BuiltInRegistries.ENTITY_TYPE, k, b.noSave().noSummon().fireImmune().noLootTable().build(k)); }
    public static void init() {}
}
