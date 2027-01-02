package dev.saga.magic.patronus;

import com.magicwizard.entity.*;
import dev.saga.core.api.*;
import dev.saga.magic.Mag;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.*;

import java.util.*;

/** One of sixteen silver animals. It is a Four Houses Patronus, so everything that knows theirs knows ours; course, length and reach are our own. */
public final class SagaPatronus extends PatronusEntity {
    private static final EntityDataAccessor<String> KIND = SynchedEntityData.defineId(SagaPatronus.class, EntityDataSerializers.STRING);
    private ServerPlayer owner; private int life = 100, circle, lived, rank; private double radius = 7; private Runnable arrival; private Entity goal; private final Set<Integer> fled = new HashSet<>();
    public SagaPatronus(EntityType<? extends SagaPatronus> t, Level l) { super(t, l); }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(KIND, "stag"); }
    public String kind() { return entityData.get(KIND); }
    /** Animals that fly or swim through the air keep above the ground. */
    static boolean high(String kind) { return kind.equals("eagle") || kind.equals("phoenix") || kind.equals("dolphin") || kind.equals("swan"); }
    void launch(ServerPlayer p, String kind, int rank) { setup(p, high(kind) ? PatronusAnimal.EAGLE : PatronusAnimal.STAG); entityData.set(KIND, kind); owner = p; this.rank = rank; if (rank >= 2) { life = 120; radius = 8; } if (rank >= 3) circle = 24; if (rank >= 4) radius = 10; }
    /** Cast out of the light of Lumos: twice the reach. */
    void wide() { radius *= 2; }
    /** With nobody to fight it carries a word to a friend and stays beside them for a while. */
    void visit(Entity friend, Runnable word) { goal = friend; arrival = word; life = 200; circle = 0; }
    @Override public void tick() {
        if (level() instanceof ServerLevel l) { lived++; steer(l); if (lived < life - 12) age = Math.min(age, 60); else if (age < 87) age = 87; }
        super.tick(); if (!(level() instanceof ServerLevel l) || isRemoved()) return;
        if (circle > 0 && owner != null && lived <= circle) { double a = Math.toRadians(owner.getYRot()) + lived * 2 * Math.PI / circle; snapTo(owner.getX() - Math.sin(a) * 2, owner.getY() + (high(kind()) ? 1.5 : 0.1), owner.getZ() + Math.cos(a) * 2, (float) Math.toDegrees(a) + 90, 0); }
        else if (goal != null || rank >= 2) { Vec3 d = Vec3.directionFromRotation(0, getYRot()).scale(goal != null ? 0.3 : 0.08); if (l.noCollision(this, getBoundingBox().deflate(0.25).move(d))) setPos(position().add(d)); }
        if (lived % 5 != 0) return;
        for (LivingEntity e : Mag.near(l, position(), radius, x -> x instanceof DementorEntity || x.entityTags().contains("saga_dementor"))) {
            if (e instanceof DementorEntity d) d.startRepel(position()); if (e instanceof Mob m && m.getTarget() != null && m.getTarget() != owner && owner != null) Skills.note(owner, Subject.DEFENCE, "patronus_save"); if (owner != null && fled.add(e.getId())) { SagaEvents.happened(owner, "dementor.fled"); Skills.note(owner, Subject.DEFENCE, "drive_dementor"); }
        }
        if (rank >= 4 && lived % 20 == 0) for (LivingEntity f : Mag.near(l, position(), radius, x -> Mag.friend(x, owner) || x == owner)) if (f.getHealth() < f.getMaxHealth()) { f.heal(1); Fx.burst(l, "heal", Mag.mid(f), 0xFFDDE8F5, 0.5f); }
    }
    private void steer(ServerLevel l) {
        if (goal != null) { if (goal.isRemoved() || goal.level() != l) { goal = null; return; } double d = goal.distanceTo(this); if (d < 3.5) { if (arrival != null) { arrival.run(); arrival = null; life = lived + 60; } setYRot(getYRot() + 6); return; } face(goal.position()); return; }
        if (lived <= circle || lived % 5 != 0) return; LivingEntity t = Mag.nearest(l, position(), 24, x -> x instanceof DementorEntity d && !d.isRepelled() || x.entityTags().contains("saga_dementor")); if (t != null) face(t.position());
    }
    private void face(Vec3 at) { Vec3 d = at.subtract(position()); float yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z)); setYRot(getYRot() + Math.clamp(net.minecraft.util.Mth.wrapDegrees(yaw - getYRot()), -20, 20)); }
}
