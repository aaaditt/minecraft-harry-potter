package dev.saga.story.server;

import com.magicwizard.entity.*;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.level.Level;

import java.util.List;

/** Death Eaters, silver masks and shades: FH's fighting wizard with our looks and with numbers that suit a scene. Never saved. */
public class StoryFoe extends WizardEntity {
    private static final EntityDataAccessor<String> WHO = SynchedEntityData.defineId(StoryFoe.class, EntityDataSerializers.STRING);
    public StoryFoe(EntityType<? extends WizardEntity> t, Level l) { super(t, l); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(WHO, "eater"); }
    public String who() { return entityData.get(WHO); }
    void become(String kind, double health) {
        entityData.set(WHO, kind); boolean shade = kind.equals("shade");
        CreatureTraits t = CreatureTraits.DEFAULT;
        t = new CreatureTraits(40, 0, 0, shade, true, true, false, t.bossColor(), t.bossStyle(), true, 100, t.lootChances(), false, true, false, List.of(), false, false);
        applyConfig(new CreatureConfig("", CreatureLook.DEATH_EATER_1, true, (int) Math.max(4, health), !shade, 3, kind.equals("duellist") ? 4 : 3, shade ? List.of() : kind.equals("duellist") ? List.of("flipendo", "expelliarmus", "incendio") : List.of("flipendo", "incendio"), true, 0, "", t, CreatureMovement.DEFAULT, CreatureRole.DEFAULT));
        setHealth(getMaxHealth());
    }
    @Override protected Component getTypeName() { return dev.saga.story.Lines.name(who()); }
    @Override public boolean shouldBeSaved() { return false; }
    @Override protected void dropAllDeathLoot(ServerLevel l, DamageSource s) {}
}
