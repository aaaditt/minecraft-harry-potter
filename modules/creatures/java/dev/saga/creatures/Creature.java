package dev.saga.creatures;

import net.minecraft.world.entity.ai.goal.Goal;
import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.LoopType;
import com.geckolib.animation.object.PlayState;
import com.geckolib.util.GeckoLibUtil;
import dev.saga.core.api.SagaTick;
import net.minecraft.core.BlockPos;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * What all our creatures share: one looping animation, one-shot animations, a skin number, steering for everything that flies or swims, and a home.
 * Tags other modules may put on an entity after spawning it: "saga_scene" = no behaviour of its own, "saga_foe" (or story's "hogwarts_saga.scene_foe") = attacks people at once, "saga_letter" (owl) = brings a letter.
 */
public abstract class Creature extends PathfinderMob implements GeoEntity {
    private static final EntityDataAccessor<String> BASE = SynchedEntityData.defineId(Creature.class, EntityDataSerializers.STRING);
    private static final EntityDataAccessor<Integer> LOOK = SynchedEntityData.defineId(Creature.class, EntityDataSerializers.INT), CARRIER = SynchedEntityData.defineId(Creature.class, EntityDataSerializers.INT);
    private static final Map<String, RawAnimation> LOOPS = new HashMap<>();
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    /** Set by Residents: the entity is never saved, because the server puts it back when somebody comes near. */
    boolean resident; BlockPos home; int frozen;
    /** Where a flyer or swimmer wants to go, and its top speed in blocks per tick. */
    protected Vec3 to; protected double pace = 0.12;
    private double shown; private int blink;

    protected Creature(EntityType<? extends Creature> t, Level l) { super(t, l); xpReward = 0; if (floats()) setNoGravity(true); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(BASE, ""); b.define(LOOK, 0); b.define(CARRIER, 0); }

    // ---- looks
    public final String id() { return EntityType.getKey(getType()).getPath(); }
    /** Name of the model, the animations and, with a suffix, of the texture. */
    public String model() { return id(); }
    public String skin() { return look() == 0 ? model() : model() + "_" + (look() + 1); }
    public int look() { return entityData.get(LOOK); }
    public void look(int v) { entityData.set(LOOK, v); }
    /** How many looks there are to choose from. */
    protected int looks() { return 1; }
    /** From an egg or a command: any of its looks. Residents choose theirs themselves and never come here. */
    @Override public SpawnGroupData finalizeSpawn(ServerLevelAccessor l, DifficultyInstance d, EntitySpawnReason why, SpawnGroupData g) { look(random.nextInt(looks())); return super.finalizeSpawn(l, d, why, g); }
    @Override protected void addAdditionalSaveData(ValueOutput out) { super.addAdditionalSaveData(out); out.putInt("saga_look", look()); }
    @Override protected void readAdditionalSaveData(ValueInput in) { super.readAdditionalSaveData(in); look(in.getIntOr("saga_look", 0)); }
    /** Bones the renderer leaves out. */
    public List<String> hidden() { return List.of(); }
    /** Loops until somebody sets "" again; then the way it moves decides. */
    protected void base(String animation) { if (!entityData.get(BASE).equals(animation)) entityData.set(BASE, animation); }
    protected String base() { return entityData.get(BASE); }
    protected String idle() { return "idle"; }
    protected String walk(double speed) { return "walk"; }
    /** One-shot animations. */
    protected String[] acts() { return new String[0]; }
    public void act(String animation) { triggerAnim("action", animation); }
    /** How a one-shot is played. Always with an end of its own: some files say "loop", and a triggered loop would never stop. */
    protected RawAnimation once(String n) { return times(n, 1); }
    static RawAnimation times(String n, int k) { RawAnimation r = RawAnimation.begin(); for (int i = 0; i < k; i++) r.then(n, LoopType.PLAY_ONCE); return r; }
    static RawAnimation loop(String n) { return LOOPS.computeIfAbsent(n, k -> RawAnimation.begin().thenPlay(k)); }
    @Override public void registerControllers(AnimatableManager.ControllerRegistrar c) {
        c.add(new AnimationController<Creature>("base", 6, s -> s.setAndContinue(loop(!base().isEmpty() ? base() : shown > 0.012 ? walk(shown) : idle()))));
        var a = new AnimationController<Creature>("action", 3, s -> PlayState.STOP); for (String n : acts()) a.triggerableAnim(n, once(n)); c.add(a);
        if (blinks()) c.add(new AnimationController<Creature>("blink", 0, s -> PlayState.STOP).triggerableAnim("blink", times("blink", 1)));
    }
    /** In these the lids belong to the animation: shut, or wide open. */
    private static final Set<String> STARE = Set.of("sleep", "doze", "yawn", "twig", "hide", "frozen", "limp");
    /** Has lids, and an animation "blink" for them. */
    protected boolean blinks() { return true; }
    /** Ticks between two blinks: three to six seconds. */
    protected int nextBlink() { return 60 + random.nextInt(61); }
    /** Only on this player's screen: nobody needs to agree on when somebody blinks. */
    private void blink() { if (blink == 0) blink = 1 + random.nextInt(100); if (--blink > 0) return; blink = nextBlink(); if (isAlive() && !STARE.contains(base())) triggerAnim("blink", "blink"); }
    /** As the client sees it: faster than this, in blocks per tick. */
    protected boolean faster(double v) { return shown > v; }
    @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }

    // ---- life
    protected boolean floats() { return false; }
    protected boolean immortal() { return false; }
    /** Every tick on the server while it is free to act. */
    protected void think(ServerLevel l) {}
    @Override protected final void customServerAiStep(ServerLevel l) { super.customServerAiStep(l); if (!scene()) think(l); }
    protected boolean scene() { return entityTags().contains("saga_scene"); }
    protected boolean foe() { return entityTags().contains("saga_foe") || entityTags().contains("hogwarts_saga.scene_foe"); }
    /** In a scene not even the wandering and looking around of vanilla goes on. */
    @Override protected void updateControlFlags() { super.updateControlFlags(); if (scene()) for (Goal.Flag f : Goal.Flag.values()) goalSelector.setControlFlag(f, false); }
    @Override public void tick() {
        if (level().isClientSide()) { super.tick(); shown = shown * 0.7 + 0.3 * Math.hypot(getX() - xo, Math.hypot(getZ() - zo, floats() ? getY() - yo : 0)); ride(); if (blinks()) blink(); return; }
        long t = System.nanoTime(); if (frozen > 0) frozen--; super.tick(); ride(); SagaTick.add("creatures", "entity ticks", System.nanoTime() - t);
    }
    @Override protected boolean isImmobile() { return super.isImmobile() || frozen > 0; }
    @Override public void travel(Vec3 in) {
        if (!floats()) { super.travel(in); return; }
        if (isImmobile() || carrier() != null) { setDeltaMovement(Vec3.ZERO); return; }
        if (to != null) {
            Vec3 d = to.subtract(position()); double n = d.length();
            if (n < 0.4) to = null;
            else { double push = pace * 0.12 * Math.min(1, n / 2); setDeltaMovement(getDeltaMovement().add(d.scale(push / n))); if (d.horizontalDistanceSqr() > 0.1) turn(d, 12); }
        }
        move(MoverType.SELF, getDeltaMovement()); setDeltaMovement(getDeltaMovement().scale(0.88));
    }
    protected void turn(Vec3 d, float most) { float y = (float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90; setYRot(Mth.approachDegrees(getYRot(), y, most)); yBodyRot = getYRot(); setYHeadRot(getYRot()); }
    protected void face(Vec3 at) { turn(at.subtract(position()), 360); }
    @Override public boolean shouldBeSaved() { return !resident && super.shouldBeSaved(); }
    @Override public boolean removeWhenFarAway(double d) { return false; }
    @Override public boolean causeFallDamage(double d, float m, DamageSource s) { return !floats() && super.causeFallDamage(d, m, s); }
    @Override public boolean canBeLeashed() { return false; }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float amount) {
        if (immortal() && !s.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) { if (s.getEntity() instanceof ServerPlayer p) struck(l, p); return false; }
        boolean hurt = super.hurtServer(l, s, amount); if (hurt && s.getEntity() instanceof ServerPlayer p) struck(l, p); return hurt;
    }
    protected void struck(ServerLevel l, ServerPlayer by) {}
    /** A spell reached it. Return true if it had a special effect here. */
    protected boolean spell(ServerPlayer by, String spell) {
        if (!scene() && !immortal() && (spell.equals("immobulus") || spell.equals("petrificus_totalus") || spell.equals("glacius"))) { freeze(120); return true; }
        return false;
    }
    protected void freeze(int ticks) { frozen = Math.max(frozen, ticks); getNavigation().stop(); }

    // ---- sitting on somebody
    public Entity carrier() { int i = entityData.get(CARRIER); return i == 0 ? null : level().getEntity(i); }
    /** Whoever carried it is gone from this world. */
    protected boolean dropped() { return entityData.get(CARRIER) != 0 && carrier() == null; }
    protected void carriedBy(Entity e) { entityData.set(CARRIER, e == null ? 0 : e.getId()); noPhysics = e != null; setDeltaMovement(Vec3.ZERO); }
    /** Right, up and forward from the feet of whoever carries it. */
    protected Vec3 seat() { return new Vec3(-0.36, 1.42, 0); }
    public Vec3 seatOn(Vec3 feet, float yaw) { Vec3 s = seat(); double a = Math.toRadians(yaw), fx = -Math.sin(a), fz = Math.cos(a); return feet.add(-fz * s.x + fx * s.z, s.y, fx * s.x + fz * s.z); }
    private void ride() { Entity c = carrier(); if (c == null) return; setPos(seatOn(c.position(), c instanceof LivingEntity e ? e.yBodyRot : c.getYRot())); setYRot(c.getYRot()); yBodyRot = getYRot(); setYHeadRot(getYRot()); fallDistance = 0; }

    // ---- help for the others
    protected void sound(SoundEvent s, float volume, float pitch) { level().playSound(null, getX(), getEyeY(), getZ(), s, SoundSource.NEUTRAL, volume, pitch); }
    protected ServerPlayer near(double range) { return level().getNearestPlayer(getX(), getY(), getZ(), range, e -> e instanceof ServerPlayer p && !p.isSpectator() && p.isAlive()) instanceof ServerPlayer p ? p : null; }
    /** Nobody is attacked in the middle of a lesson. */
    protected static boolean target(Player p) { return p.isAlive() && !p.isCreative() && !p.isSpectator() && !(p instanceof ServerPlayer s && dev.saga.core.api.Skills.busy(s)); }
    protected boolean every(int ticks) { return (tickCount + getId()) % ticks == 0; }
    protected boolean chance(int one) { return random.nextInt(one) == 0; }
}
