package dev.saga.grounds;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.ValueInput;
import net.minecraft.world.level.storage.ValueOutput;
import net.minecraft.world.phys.Vec3;

/** A coach for four that pulls itself, or so it seems. It waits, leaves three seconds after someone sat down, and drives to the other end. {@link Carriages} places it. */
public final class Carriage extends Entity {
    static final double SPEED = .3; static final int BOARDING = 60;
    /** Blocks from the middle of the coach to the empty harness, along the yaw. */
    public static final double HARNESS = 3.1;
    private Route route; private double dist, speed; private int dir = 1, boarding; private boolean driving;
    /** Client: turn of the wheels in radians per block of radius, and the distance since the last hoof beat. */
    public float roll, rollOld; private float beat; private int hoof;

    public Carriage(EntityType<? extends Carriage> t, Level l) { super(t, l); blocksBuilding = false; }

    void place(Route r, double at, int direction) { route = r; dist = at; dir = direction; double[] p = r.point(at); double y = ground(p); snapTo(p[0], y, p[2], r.yaw(at, direction), 0); }
    boolean waiting() { return !driving; }

    @Override public void tick() {
        super.tick();
        if (level().isClientSide()) { getInterpolation().interpolate(); show(); } else if (route != null) drive(); else discard();
    }
    private void drive() {
        float want = route.yaw(dist, dir), turn = Mth.wrapDegrees(want - getYRot());
        if (!driving) {
            setYRot(getYRot() + Mth.clamp(turn, -4, 4));
            boarding = isVehicle() ? boarding + 1 : 0;
            if (boarding >= BOARDING && Math.abs(turn) < 5) { driving = true; speed = 0; }
            return;
        }
        double left = dir > 0 ? Carriages.last(route) - dist : dist - Carriages.first(route);
        speed = Math.min(Math.min(SPEED, speed + .008), Math.max(.03, left * .05)); dist += Math.min(speed, left) * dir;
        double[] p = route.point(dist); double y = ground(p); setPos(p[0], getY() + Mth.clamp(y - getY(), -.14, .14), p[2]); setYRot(getYRot() + Mth.clamp(turn, -6, 6));
        if (left <= .05) { driving = false; boarding = 0; dir = -dir; ejectPassengers(); }
    }
    /** Top of the road near the height the route gives. The chunk is loaded, since the coach stands in it. */
    private double ground(double[] p) {
        BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos(); int from = Mth.floor(p[1] + 2.5);
        for (int y = from; y > from - 6; y--) { q.set(Mth.floor(p[0]), y, Mth.floor(p[2])); BlockState s = level().getBlockState(q); var shape = s.getCollisionShape(level(), q); if (!shape.isEmpty()) return y + shape.max(net.minecraft.core.Direction.Axis.Y); }
        return p[1];
    }

    // ---- client: only what the unseen animal leaves behind
    private void show() {
        double dx = getX() - xo, dz = getZ() - zo; float go = (float) Math.sqrt(dx * dx + dz * dz); rollOld = roll; if (go < 2) roll += go;
        double yaw = Math.toRadians(getYRot()), fx = -Math.sin(yaw), fz = Math.cos(yaw), hx = getX() + fx * HARNESS, hz = getZ() + fz * HARNESS;
        if (random.nextInt(go > .02f ? 14 : 34) == 0) for (int i = 0; i < 3; i++) level().addParticle(ParticleTypes.POOF, hx + fx * 1.3 + random.nextGaussian() * .08, getY() + 1.75 + random.nextGaussian() * .06, hz + fz * 1.3 + random.nextGaussian() * .08, fx * .04, -.01, fz * .04);
        if (go < .02f || go > 2) return;
        if ((beat += go) < .85f) return;
        beat = 0; hoof++; double side = hoof % 2 == 0 ? .28 : -.28, x = hx - fz * side, z = hz + fx * side; BlockPos under = BlockPos.containing(x, getY() - .3, z); BlockState s = level().getBlockState(under);
        if (!s.isAir()) for (int i = 0; i < 5; i++) level().addParticle(new BlockParticleOption(ParticleTypes.BLOCK, s), x + random.nextGaussian() * .1, getY() + .05, z + random.nextGaussian() * .1, 0, .05, 0);
        level().playLocalSound(x, getY(), z, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.grounds.hoof")), SoundSource.NEUTRAL, .8f, .94f + random.nextFloat() * .12f, false);
        if (hoof % 7 == 0) level().playLocalSound(getX(), getY(), getZ(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.grounds.wheel")), SoundSource.NEUTRAL, .7f, .95f + random.nextFloat() * .1f, false);
    }

    @Override public InteractionResult interact(Player p, InteractionHand hand, Vec3 at) {
        if (hand != InteractionHand.MAIN_HAND || p.isSecondaryUseActive() || p.isPassenger() || !canAddPassenger(p)) return InteractionResult.PASS;
        if (!level().isClientSide() && !p.startRiding(this)) return InteractionResult.PASS;
        return InteractionResult.SUCCESS;
    }
    @Override protected boolean canAddPassenger(Entity e) { return getPassengers().size() < 4; }
    /** Beside the coach, on the road, never on its roof. */
    @Override public Vec3 getDismountLocationForPassenger(LivingEntity e) {
        double yaw = Math.toRadians(getYRot());
        for (int side : new int[]{1, -1}) { double x = getX() + Math.cos(yaw) * 1.7 * side, z = getZ() + Math.sin(yaw) * 1.7 * side; Vec3 v = new Vec3(x, ground(new double[]{x, getY(), z}), z); if (Math.abs(v.y - getY()) < 1.6 && level().noCollision(e, e.getDimensions(Pose.STANDING).makeBoundingBox(v))) return v; }
        return position();
    }
    @Override protected InterpolationHandler createInterpolationHandler() { return LinearInterpolationHandler.create(this, 3); }
    @Override public boolean isPickable() { return !isRemoved(); }
    @Override public boolean isPushable() { return false; }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return false; }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) {}
    @Override protected void readAdditionalSaveData(ValueInput in) {}
    @Override protected void addAdditionalSaveData(ValueOutput out) {}
}
