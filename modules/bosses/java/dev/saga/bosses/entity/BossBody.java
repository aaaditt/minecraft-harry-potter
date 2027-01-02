package dev.saga.bosses.entity;

import dev.saga.bosses.fight.FightBase;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Anything of a fight that can be struck. It has no mind of its own: the fight moves it, and the fight decides what a blow does.
 * It is a Mob because spells only look for living things. Nothing from outside can freeze, push, name, leash or kill it.
 */
public abstract class BossBody extends Mob {
    protected FightBase fight;
    /** A body with this entity tag stands in a scene of the story and belongs to no fight: it stays, nothing hurts it, and whoever placed it takes it away. */
    public static final String FIGURE = "hogwarts_saga.figure";
    private boolean figure() { return fight == null && entityTags().contains(FIGURE); }
    protected BossBody(EntityType<? extends BossBody> t, Level l) { super(t, l); setNoGravity(true); setPersistenceRequired(); }
    public static AttributeSupplier.Builder attributes() { return createMobAttributes().add(Attributes.MAX_HEALTH, 1000).add(Attributes.KNOCKBACK_RESISTANCE, 1).add(Attributes.FOLLOW_RANGE, 8); }
    public void bind(FightBase f) { fight = f; }
    public FightBase fight() { return fight; }

    @Override public void tick() {
        if (level() instanceof ServerLevel && (fight == null || !fight.running()) && !figure()) { discard(); return; }        // nobody steers it any more
        super.tick();
    }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float amount) {
        if (fight == null || isRemoved()) return false;
        if (s.is(DamageTypes.FELL_OUT_OF_WORLD)) { discard(); return true; }
        setInvulnerableTime(0);
        return fight.struck(this, s, amount);
    }
    @Override public void kill(ServerLevel l) { if (fight != null) fight.abort(); discard(); }
    @Override public void die(DamageSource s) {}
    @Override protected void tickDeath() {}
    @Override public void travel(Vec3 v) {}
    @Override public void knockback(double a, double b, double c, DamageSource s, float d) {}
    @Override public void knockback(double a, double b, double c, DamageSource s, float d, boolean e) {}
    @Override public void push(double x, double y, double z) {}
    @Override public void push(Entity e) {}
    @Override protected void pushEntities() {}
    @Override public boolean isPushable() { return false; }
    /** Freezing spells switch minds off; there is none here. Control spells are answered by the fight. */
    @Override public void setNoAi(boolean b) {}
    /** The body looks where the fight turns it, on both sides; the game would let it lag behind. */
    @Override protected void tickHeadTurn(float f) { yBodyRot = getYRot(); yHeadRot = getYRot(); }
    @Override public boolean removeWhenFarAway(double d) { return false; }
    @Override public boolean canBeLeashed() { return false; }
    @Override public boolean isAffectedByPotions() { return false; }
    @Override public boolean causeFallDamage(double d, float f, DamageSource s) { return false; }
    @Override protected void playStepSound(BlockPos p, net.minecraft.world.level.block.state.BlockState b) {}
    @Override public boolean isInWall() { return false; }
    @Override public boolean canBeAffected(net.minecraft.world.effect.MobEffectInstance e) { return false; }
}
