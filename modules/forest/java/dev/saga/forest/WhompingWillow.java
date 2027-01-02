package dev.saga.forest;

import com.geckolib.animatable.GeoEntity;
import com.geckolib.animatable.instance.AnimatableInstanceCache;
import com.geckolib.animatable.manager.AnimatableManager;
import com.geckolib.animation.AnimationController;
import com.geckolib.animation.RawAnimation;
import com.geckolib.animation.object.PlayState;
import com.geckolib.util.GeckoLibUtil;
import com.magicwizard.entity.BroomEntity;
import dev.saga.core.api.Fx;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaTick;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/**
 * The tree itself. It strikes at whoever comes within reach, always with a warning, and never harms a block. All blows are counted on the server;
 * the animations only show them. Its foot is made of blocks, so the entity cannot be touched, pushed or hurt.
 */
public final class WhompingWillow extends Entity implements GeoEntity {
    private static final ResourceKey<DamageType> DAMAGE = ResourceKey.create(Registries.DAMAGE_TYPE, Saga.id("willow"));
    private static final EntityDataAccessor<Long> TURNS = SynchedEntityData.defineId(WhompingWillow.class, EntityDataSerializers.LONG);
    private static final EntityDataAccessor<Boolean> FROZEN = SynchedEntityData.defineId(WhompingWillow.class, EntityDataSerializers.BOOLEAN);
    private enum Blow { SLAM, SWEEP, TREMBLE, SWAT }

    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final int[] turns = new int[Reach.BRANCHES], busy = new int[Reach.BRANCHES];     // busy: tick until which a branch is moving
    private Blow blow; private int branch, since, pause = 40, thaw, hits, quiet; private double aim;
    private final List<ServerPlayer> struck = new ArrayList<>();
    /** Client: the shoulders follow the synced turns smoothly. */
    public final float[] shown = new float[Reach.BRANCHES], before = new float[Reach.BRANCHES];

    /** Client: how far the crown has turned to whoever is nearest, in degrees. */
    public float face, faceBefore;
    /** Client: where the leaves of each part of a branch hang, and how fast they swing. The renderer keeps the account. */
    public final float[] hang = new float[Reach.BRANCHES * 5], swing = new float[Reach.BRANCHES * 5]; public long hung;

    public WhompingWillow(EntityType<? extends WhompingWillow> t, Level l) { super(t, l); noPhysics = true; }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { b.define(TURNS, Reach.STILL); b.define(FROZEN, false); }
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override public boolean isPushable() { return false; }
    @Override public boolean shouldRenderAtSqrDistance(double d) { return d < 160 * 160; }
    public boolean frozen() { return entityData.get(FROZEN); }

    // ---- looks
    @Override public void registerControllers(AnimatableManager.ControllerRegistrar c) {
        RawAnimation idle = RawAnimation.begin().thenLoop("idle"), still = RawAnimation.begin().thenLoop("frozen");
        c.add(new AnimationController<WhompingWillow>("body", 12, s -> s.setAndContinue(frozen() ? still : idle)));
        for (int i = 0; i < Reach.BRANCHES; i++) {
            RawAnimation sway = RawAnimation.begin().thenLoop("sway" + i), droop = RawAnimation.begin().thenLoop("droop" + i); var k = new AnimationController<WhompingWillow>("branch" + i, 2, s -> s.setAndContinue(frozen() ? droop : sway));
            for (String n : new String[]{"slam", "sweep", "swat"}) k.triggerableAnim(n, RawAnimation.begin().thenPlay(n + i));
            c.add(k);
        }
        c.add(new AnimationController<WhompingWillow>("whole", 0, s -> PlayState.STOP).additiveAnimations().triggerableAnim("tremble", RawAnimation.begin().thenPlay("tremble")).triggerableAnim("shiver", RawAnimation.begin().thenPlay("shiver")));
    }
    @Override public AnimatableInstanceCache getAnimatableInstanceCache() { return cache; }

    // ---- life
    @Override public void tick() {
        super.tick();
        if (level() instanceof ServerLevel l) { long from = System.nanoTime(); live(l); SagaTick.add("forest", "willow", System.nanoTime() - from); return; }
        long v = entityData.get(TURNS);
        for (int i = 0; i < Reach.BRANCHES; i++) { before[i] = shown[i]; shown[i] += (Reach.unpack(v, i) - shown[i]) * 0.3f; }
        faceBefore = face; Player p = frozen() ? null : level().getNearestPlayer(this, 26);
        float want = p == null ? 0 : (float) Math.max(-11, Math.min(11, Reach.wrap(Reach.angle(p.getX() - getX(), p.getZ() - getZ()) - 45) * 0.12)); face += (want - face) * 0.06f;
        var r = level().getRandom();
        if (r.nextInt(frozen() ? 40 : 6) == 0) { double a = r.nextDouble() * Math.TAU, d = 4 + r.nextDouble() * 8; level().addParticle(ParticleTypes.PALE_OAK_LEAVES, getX() + Math.cos(a) * d, getY() + 6 + r.nextDouble() * 4, getZ() + Math.sin(a) * d, 0, 0, 0); }
    }
    private void live(ServerLevel l) {
        boolean turned = false;
        for (int i = 0; i < Reach.BRANCHES; i++) if (busy[i] > 0 && --busy[i] == 0 && turns[i] != 0) { turns[i] = 0; turned = true; }
        if (turned) entityData.set(TURNS, Reach.pack(turns));
        if (thaw > 0) { thaw(l); return; }
        if (blow != null) { strike(l); return; }
        if (pause > 0) { pause--; return; }
        if (tickCount % 4 != 0) return;
        ServerPlayer rider = null, near = null; double best = 999;
        for (ServerPlayer p : l.players()) {
            double dx = p.getX() - getX(), dz = p.getZ() - getZ(), dy = p.getY() - getY(), r = Math.hypot(dx, dz);
            if (r > 15 || dy > 22 || !fair(p)) continue;
            if (p.getVehicle() instanceof BroomEntity) { if (dy > -1) rider = p; }
            else if (r < Reach.LONG - 0.3 && dy < 6 && !Reach.sheltered(dx, dz, dy) && r < best) { best = r; near = p; }
        }
        if (rider != null) begin(l, Blow.SWAT, rider);
        else if (near != null) begin(l, best < 5.5 ? random.nextInt(5) < 2 ? Blow.TREMBLE : Blow.SWEEP : random.nextInt(3) < 2 ? Blow.SLAM : Blow.SWEEP, near);
        else if (++quiet > 90) { quiet = 0; if (hits > 0) hits--; if (random.nextInt(3) == 0) { shiver(l); } }       // shakes off a bird
    }
    private static boolean fair(ServerPlayer p) { return p.isAlive() && !p.isCreative() && !p.isSpectator(); }

    private void begin(ServerLevel l, Blow b, ServerPlayer at) {
        aim = Reach.angle(at.getX() - getX(), at.getZ() - getZ()); since = 0; quiet = 0; struck.clear();
        if (b != Blow.TREMBLE) {
            branch = Reach.nearest(aim, i -> busy[i] == 0);
            if (branch < 0) { pause = 10; return; }
            if (b != Blow.SWEEP && Math.abs(Reach.wrap(aim - Reach.rest(branch))) > 31) b = Blow.SWEEP;     // the right branch is still on the ground
            turns[branch] = Reach.turn(branch, aim); entityData.set(TURNS, Reach.pack(turns)); aim = Reach.rest(branch) + turns[branch];
            busy[branch] = b == Blow.SLAM ? 80 : b == Blow.SWEEP ? 46 : 30;
        }
        blow = b; Vec3 hand = point(8, 8);
        switch (b) {
            case SLAM -> { triggerAnim("branch" + branch, "slam"); ForestSounds.play(l, hand, ForestSounds.CREAK, SoundSource.HOSTILE, 1, 0.95f + random.nextFloat() * 0.1f); Fx.burst(l, "mist_ring", point(9, 0.2), 0xFFE9E2CC, 1.6f); }
            case SWEEP -> { triggerAnim("branch" + branch, "sweep"); ForestSounds.play(l, hand, ForestSounds.CREAK, SoundSource.HOSTILE, 0.8f, 0.72f); }
            case TREMBLE -> { triggerAnim("whole", "tremble"); ForestSounds.play(l, position().add(0, 1, 0), ForestSounds.RUMBLE, SoundSource.HOSTILE, 1, 1); }
            case SWAT -> triggerAnim("branch" + branch, "swat");
        }
    }
    private Vec3 point(double r, double y) { double a = Math.toRadians(aim); return new Vec3(getX() + Math.cos(a) * r, getY() + y, getZ() + Math.sin(a) * r); }

    /** Runs every tick from the first sign to the end of the blow. */
    private void strike(ServerLevel l) {
        since++;
        switch (blow) {
            case SLAM -> {
                if (since < Reach.SLAM && since % 5 == 1) for (double r = 4; r < 13; r += 1.8) { Vec3 q = point(r, 0.25); l.sendParticles(PALE, q.x, q.y, q.z, 2, 0.35, 0.02, 0.35, 0); }      // the pale line: step aside
                if (since < Reach.SLAM) return;
                for (ServerPlayer p : l.players()) if (!safe(p) && Reach.slam(aim, p.getX() - getX(), p.getZ() - getZ(), p.getY() - getY())) {
                    double a = Math.toRadians(aim), side = (p.getZ() - getZ()) * Math.cos(a) - (p.getX() - getX()) * Math.sin(a) >= 0 ? 1 : -1; hit(l, p, new Vec3(-Math.sin(a) * side, 0, Math.cos(a) * side));
                }
                for (double r = 4; r < 13; r += 2) { Vec3 q = point(r, 0.2); l.sendParticles(MUD, q.x, q.y, q.z, 9, 0.5, 0.15, 0.5, 0.12); }
                Vec3 fist = point(12, 0.2); ForestSounds.play(l, fist, ForestSounds.SLAM, SoundSource.HOSTILE, 1, 0.92f + random.nextFloat() * 0.12f); Fx.burst(l, "dust", fist, 0xFF7A6248, 2); Fx.shake(l, fist, 0.6f, 16);
                end(Reach.SLAM_DOWN - 8);                       // the branch lies there: time to run in along it
            }
            case SWEEP -> {
                int t = since - Reach.SWEEP; if (t < 0) return;
                if (t == 0) ForestSounds.play(l, point(9, 1), ForestSounds.WHOOSH, SoundSource.HOSTILE, 1, 0.95f + random.nextFloat() * 0.15f);
                double a = Math.toRadians(aim - 80 + 160. * t / Reach.SWEEP_TIME);
                l.sendParticles(MUD, getX() + Math.cos(a) * 11, getY() + 0.3, getZ() + Math.sin(a) * 11, 4, 0.6, 0.1, 0.6, 0.05);
                for (ServerPlayer p : l.players()) if (!struck.contains(p) && !safe(p) && Reach.sweep(aim, t, p.getX() - getX(), p.getZ() - getZ(), p.getY() - getY(), p.getY() + p.getBbHeight() - getY())) { struck.add(p); hit(l, p, new Vec3(-Math.sin(a) * 0.7 + Math.cos(a), 0, Math.cos(a) * 0.7 + Math.sin(a)).normalize()); }
                if (t >= Reach.SWEEP_TIME - 1) end(24);
            }
            case TREMBLE -> {
                if (since % 4 == 0) for (int i = 0; i < 6; i++) { double a = random.nextDouble() * Math.TAU, r = 3 + random.nextDouble() * 4; l.sendParticles(MUD, getX() + Math.cos(a) * r, getY() + 0.15, getZ() + Math.sin(a) * r, 2, 0.2, 0.05, 0.2, 0.04); }
                if (since < Reach.TREMBLE) return;
                for (ServerPlayer p : l.players()) { double dx = p.getX() - getX(), dz = p.getZ() - getZ(); if (Math.abs(p.getY() - getY()) < 2 && !Reach.sheltered(dx, dz, p.getY() - getY()) && Reach.tremble(dx, dz, p.onGround())) hit(l, p, new Vec3(dx, 0, dz).normalize()); }
                ForestSounds.play(l, position(), ForestSounds.SLAM, SoundSource.HOSTILE, 1, 0.7f); Fx.burst(l, "shockring", position().add(0, 0.2, 0), 0xFF7A6248, 3); Fx.shake(l, position(), 0.5f, 12);
                end(30);
            }
            case SWAT -> {
                if (since < Reach.SWAT) return;
                ForestSounds.play(l, point(10, 8), ForestSounds.WHOOSH, SoundSource.HOSTILE, 1, 1.15f);
                for (ServerPlayer p : l.players()) {
                    if (!(p.getVehicle() instanceof BroomEntity) || !fair(p)) continue;
                    double dx = p.getX() - getX(), dz = p.getZ() - getZ(); if (Math.hypot(dx, dz) > 15.5 || p.getY() - getY() > 22 || Math.abs(Reach.wrap(Reach.angle(dx, dz) - aim)) > 35) continue;
                    p.stopRiding(); p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 100, 0, false, false)); shove(p, new Vec3(dx, 0, dz).normalize(), 1.6, 0.5); Fx.shake(l, p.position(), 0.5f, 4);     // the broom item never left the inventory
                }
                end(24);
            }
        }
    }
    private boolean safe(ServerPlayer p) { return Reach.sheltered(p.getX() - getX(), p.getZ() - getZ(), p.getY() - getY()); }
    /** After several hits it leaves longer gaps, so nobody is stuck here. */
    private void end(int rest) { blow = null; pause = rest + Math.min(hits, 6) * 6; }
    private void hit(ServerLevel l, ServerPlayer p, Vec3 away) {
        if (!fair(p) || p.isPassenger() || !p.hurtServer(l, l.damageSources().source(DAMAGE), 3)) return;       // a ward or a shield stops the push as well
        hits++; shove(p, away, 1.4, 0.45);
    }
    private static void shove(ServerPlayer p, Vec3 way, double h, double up) { p.setDeltaMovement(way.x * h, up, way.z * h); p.connection.send(new ClientboundSetEntityMotionPacket(p)); }
    private void shiver(ServerLevel l) { triggerAnim("whole", "shiver"); ForestSounds.play(l, position().add(0, 8, 0), ForestSounds.GROAN, SoundSource.HOSTILE, 0.8f, 0.9f + random.nextFloat() * 0.2f); }

    // ---- peace
    void freeze(ServerLevel l, int ticks) {
        if (thaw == 0) ForestSounds.play(l, position().add(0, 2, 0), ForestSounds.GROAN, SoundSource.HOSTILE, 1, 0.7f);
        thaw = Math.max(thaw, ticks); blow = null; hits = 0; entityData.set(FROZEN, true);
        for (int i = 0; i < Reach.BRANCHES; i++) { if (busy[i] > 0) stopTriggeredAnim("branch" + i, null); busy[i] = 0; turns[i] = 0; }
        entityData.set(TURNS, Reach.STILL);
    }
    /** Lets go of everything for a moment: Relashio, and a blow that hurts it. */
    void flinch(ServerLevel l) { if (thaw == 0) { blow = null; pause = Math.max(pause, 40); shiver(l); } }
    private void thaw(ServerLevel l) {
        thaw--;
        if (thaw == 80 || thaw == 40) shiver(l);                 // two warnings before it wakes
        if (thaw == 0) { if (Willow.inDoorway(l)) { thaw = 10; return; } entityData.set(FROZEN, false); pause = 30; Willow.close(l); }
    }
    private static final DustParticleOptions PALE = new DustParticleOptions(0xE9E2CC, 1.5f);
    private static final BlockParticleOption MUD = new BlockParticleOption(ParticleTypes.BLOCK, Blocks.PACKED_MUD.defaultBlockState());
}
