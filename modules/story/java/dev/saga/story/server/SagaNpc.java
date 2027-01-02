package dev.saga.story.server;

import com.magicwizard.entity.*;
import dev.saga.story.Lines;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** A named person of the story. A body for one entry in {@link People}, which decides where it is; never saved, cannot be hurt or pushed about. */
public class SagaNpc extends WizardEntity {
    private static final EntityDataAccessor<String> WHO = SynchedEntityData.defineId(SagaNpc.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> POSE = SynchedEntityData.defineId(SagaNpc.class, EntityDataSerializers.INT);
    /** 0 silent, else 1 + the mood in the order of {@link #MOODS}: moves mouth, brows and hands. */
    private static final EntityDataAccessor<Integer> TALK = SynchedEntityData.defineId(SagaNpc.class, EntityDataSerializers.INT);
    private static final List<String> MOODS = List.of("afraid", "cold", "neutral", "stern", "warm");
    /** Client: when the pose last changed. */
    public int poseSince; /** Client: the pose before this one. */ public int poseWas; private int poseNow;
    int lookUntil; private int silentAt;
    /** People and things of a story are there for those who play it together; friends in another chapter have their own. */
    int company;
    @Override public boolean broadcastToPlayer(ServerPlayer p) { return dev.saga.core.api.Company.of(p) == company; }

    public SagaNpc(EntityType<? extends WizardEntity> t, Level l) { super(t, l); setSilent(true); getNavigation().setCanOpenDoors(true); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(WHO, "").define(POSE, 0).define(TALK, 0); }
    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> k) { super.onSyncedDataUpdated(k); if (POSE.equals(k)) { poseSince = tickCount; poseWas = poseNow; poseNow = act(); } if (WHO.equals(k)) refreshDimensions(); }
    @Override protected void registerGoals() { goalSelector.addGoal(0, new FloatGoal(this)); }
    public String who() { return entityData.get(WHO); }
    public int act() { return entityData.get(POSE); }
    public int talk() { return entityData.get(TALK); }
    /** Speaks for so many ticks; 0 ends it. */
    void talk(String mood, int ticks) { silentAt = tickCount + ticks; entityData.set(TALK, ticks <= 0 ? 0 : 1 + (MOODS.contains(mood) ? MOODS.indexOf(mood) : 2)); }
    @Override public void tick() { super.tick(); if (!level().isClientSide() && talk() != 0 && tickCount >= silentAt) entityData.set(TALK, 0);
        if (level().isClientSide() && who().equals("doe") && position().distanceToSqr(xo, yo, zo) > .0004) for (int i = 0; i < 2; i++) level().addParticle(net.minecraft.core.particles.ParticleTypes.END_ROD, getRandomX(.5), getY() + .15 + random.nextDouble() * .9, getRandomZ(.5), 0, .006, 0);      // a trail of light
    }
    @Override public EntityDimensions getDefaultDimensions(Pose p) {
        Lines.Person x = Lines.people().get(who()); if (x == null) return super.getDefaultDimensions(p);
        return EntityDimensions.scalable(x.width(), x.height()).withAttachments(EntityAttachments.builder().attach(EntityAttachment.NAME_TAG, 0, x.label(), 0)).withEyeHeight(x.eyes());
    }
    /** Client: the look of somebody, for a thing in a scene that is drawn with a body. */
    public void looksLike(String who) { entityData.set(WHO, who); }
    void act(int pose) { entityData.set(POSE, pose); }
    void become(Lines.Person p) {
        CreatureTraits t = CreatureTraits.DEFAULT;
        applyConfig(new CreatureConfig("", CreatureLook.STEVE, false, 30, false, 1, 0, List.of(), true, 0, "", new CreatureTraits(8, 0, 0, true, true, true, false, t.bossColor(), t.bossStyle(), true, 100, t.lootChances(), true, false, false, List.of(), false, false), new CreatureMovement(0, 0, true, 100, false, false, 0), CreatureRole.DEFAULT));
        entityData.set(WHO, p.id()); setNpcId(p.id()); setCustomName(Lines.name(p.id())); setCustomNameVisible(false);
        var scale = getAttribute(net.minecraft.world.entity.ai.attributes.Attributes.SCALE); if (scale != null) scale.setBaseValue(1); refreshDimensions();
    }
    @Override protected Component getTypeName() { return who().isEmpty() ? super.getTypeName() : Lines.name(who()); }
    @Override public boolean isHostile() { return false; }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override public boolean isPushable() { return false; }
    @Override protected void pushEntities() {}
    @Override public boolean shouldBeSaved() { return false; }
    @Override public boolean canBeLeashed() { return false; }
    @Override public void setTarget(LivingEntity e) { super.setTarget(null); }
    @Override protected InteractionResult mobInteract(Player p, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
        if (p instanceof ServerPlayer sp) Director.talk(sp, who(), this);
        return InteractionResult.SUCCESS;
    }
    /** Turns body and head softly. */
    void face(Vec3 at) {
        Vec3 d = at.subtract(position()); if (d.horizontalDistanceSqr() < .01) return;
        float yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z)); setYRot(net.minecraft.util.Mth.approachDegrees(getYRot(), yaw, 20)); setYBodyRot(getYRot()); setYHeadRot(getYRot());
    }
}
