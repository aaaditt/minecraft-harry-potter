package dev.saga.creatures;

import dev.saga.core.api.Creative;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.SpawnEggItem;

import java.util.LinkedHashMap;
import java.util.Map;

/** Entity types, their numbers and spawn eggs. Category MISC: vanilla's spawner and mob cap never touch them. */
public final class Kinds {
    private Kinds() {}
    public static final Map<String, EntityType<? extends Creature>> ALL = new LinkedHashMap<>();
    public static final Map<String, Item> EGGS = new LinkedHashMap<>();
    public static final EntityType<Thestral> THESTRAL = type("thestral", EntityType.Builder.of(Thestral::new, MobCategory.MISC).sized(1.4f, 2.3f).eyeHeight(2.2f).passengerAttachments(1.95f), 40, 0.28, 0);
    public static final EntityType<Centaur> CENTAUR = type("centaur", EntityType.Builder.of(Centaur::new, MobCategory.MISC).sized(1.3f, 2.8f).eyeHeight(2.5f), 60, 0.27, 4);
    public static final EntityType<Unicorn> UNICORN = type("unicorn", EntityType.Builder.of(Unicorn::new, MobCategory.MISC).sized(1.2f, 2.1f).eyeHeight(1.9f), 50, 0.32, 0);
    public static final EntityType<Bowtruckle> BOWTRUCKLE = type("bowtruckle", EntityType.Builder.of(Bowtruckle::new, MobCategory.MISC).sized(0.3f, 0.5f), 6, 0.2, 0);
    public static final EntityType<Pixie> CORNISH_PIXIE = type("cornish_pixie", EntityType.Builder.of(Pixie::new, MobCategory.MISC).sized(0.5f, 0.7f), 6, 0.3, 1);
    public static final EntityType<Boggart> BOGGART = type("boggart", EntityType.Builder.of(Boggart::new, MobCategory.MISC).sized(0.9f, 2.2f), 30, 0.2, 3);
    public static final EntityType<Phoenix> PHOENIX = type("phoenix", EntityType.Builder.of(Phoenix::new, MobCategory.MISC).sized(0.7f, 1.1f).fireImmune(), 40, 0.2, 0);
    public static final EntityType<HouseElf> HOUSE_ELF = type("house_elf", EntityType.Builder.of(HouseElf::new, MobCategory.MISC).sized(0.5f, 1f), 20, 0.26, 0);
    public static final EntityType<Ghost> GHOST = type("ghost", EntityType.Builder.of(Ghost::new, MobCategory.MISC).sized(0.6f, 1.9f), 20, 0.2, 0);
    public static final EntityType<Owl> OWL = type("owl", EntityType.Builder.of(Owl::new, MobCategory.MISC).sized(0.4f, 0.65f), 6, 0.2, 0);
    public static final EntityType<Student> STUDENT = type("student", EntityType.Builder.of(Student::new, MobCategory.MISC).sized(0.6f, 1.75f).eyeHeight(1.5f), 20, 0.24, 0);
    public static final EntityType<Merperson> MERPERSON = type("merperson", EntityType.Builder.of(Merperson::new, MobCategory.MISC).sized(0.9f, 2.3f), 30, 0.2, 5);
    public static final EntityType<Grindylow> GRINDYLOW = type("grindylow", EntityType.Builder.of(Grindylow::new, MobCategory.MISC).sized(0.6f, 0.9f), 10, 0.25, 2);
    public static final EntityType<FireCrab> FIRE_CRAB = type("fire_crab", EntityType.Builder.of(FireCrab::new, MobCategory.MISC).sized(1f, 0.85f).fireImmune(), 24, 0.16, 4);
    public static final EntityType<Fluffy> FLUFFY = type("fluffy", EntityType.Builder.of(Fluffy::new, MobCategory.MISC).sized(2.4f, 3.2f).eyeHeight(2.6f), 150, 0.2, 8);
    public static final EntityType<GiantSquid> GIANT_SQUID = type("giant_squid", EntityType.Builder.of(GiantSquid::new, MobCategory.MISC).sized(3f, 2.4f).clientTrackingRange(8), 200, 0.2, 0);
    public static final EntityType<Peeves> PEEVES = type("peeves", EntityType.Builder.of(Peeves::new, MobCategory.MISC).sized(0.6f, 1.4f), 20, 0.3, 0);
    public static final EntityType<Fang> FANG = type("fang", EntityType.Builder.of(Fang::new, MobCategory.MISC).sized(0.9f, 1.2f), 40, 0.3, 0);
    public static final EntityType<Skrewt> BLAST_ENDED_SKREWT = type("blast_ended_skrewt", EntityType.Builder.of(Skrewt::new, MobCategory.MISC).sized(1.3f, 0.95f).fireImmune(), 40, 0.17, 7);
    public static final EntityType<Aragog> ARAGOG = type("aragog", EntityType.Builder.of(Aragog::new, MobCategory.MISC).sized(3.2f, 2.8f).clientTrackingRange(6), 200, 0.2, 0);

    /** Peeves' balloons and chalk. No egg, no numbers, never saved. */
    public static final EntityType<Missile> MISSILE = missile();
    private static EntityType<Missile> missile() { var k = ResourceKey.create(Registries.ENTITY_TYPE, Saga.id("peeves_missile")); return Registry.register(BuiltInRegistries.ENTITY_TYPE, k, EntityType.Builder.<Missile>of(Missile::new, MobCategory.MISC).sized(0.25f, 0.25f).clientTrackingRange(4).updateInterval(5).noLootTable().noSave().noSummon().build(k)); }

    private static <T extends Creature> EntityType<T> type(String id, EntityType.Builder<T> b, double health, double speed, double damage) {
        var k = ResourceKey.create(Registries.ENTITY_TYPE, Saga.id(id)); EntityType<T> t = Registry.register(BuiltInRegistries.ENTITY_TYPE, k, b.noLootTable().build(k)); ALL.put(id, t);
        FabricDefaultAttributeRegistry.register(t, PathfinderMob.createMobAttributes().add(Attributes.MAX_HEALTH, health).add(Attributes.MOVEMENT_SPEED, speed).add(Attributes.ATTACK_DAMAGE, damage).add(Attributes.FOLLOW_RANGE, 24).add(Attributes.STEP_HEIGHT, 1).add(Attributes.KNOCKBACK_RESISTANCE, health >= 40 ? 0.6 : 0));
        var ik = ResourceKey.create(Registries.ITEM, Saga.id(id + "_spawn_egg")); Item egg = Registry.register(BuiltInRegistries.ITEM, ik, new SpawnEggItem(new Item.Properties().setId(ik).spawnEgg(t))); EGGS.put(id, egg); Creative.add(Creative.Section.CREATURES, egg); return t;
    }
    static void init() {}
}
