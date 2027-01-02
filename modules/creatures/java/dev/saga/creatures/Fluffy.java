package dev.saga.creatures;

import dev.saga.core.api.SagaEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.JukeboxBlock;
import net.minecraft.world.phys.Vec3;

/** Three heads on one chain. Any music sends it to sleep for a minute and a half; a playing record for as long as it plays. Its reach is a circle, so the way past is learnable. */
public final class Fluffy extends Creature {
    static final double REACH = 5.5;
    private int asleep, snap, yawn; private BlockPos record; private ServerPlayer bite;
    public Fluffy(EntityType<? extends Fluffy> t, Level l) { super(t, l); }
    @Override protected boolean immortal() { return true; }
    @Override public boolean isPushable() { return false; }
    @Override protected String[] acts() { return new String[]{"yawn", "snap"}; }
    public boolean sleeping() { return asleep > 0; }
    /** Music within 20 blocks. at: a jukebox to listen to, or null. */
    static void lull(ServerPlayer p, BlockPos at) {
        for (Fluffy f : p.level().getEntitiesOfClass(Fluffy.class, p.getBoundingBox().inflate(20), x -> !x.scene())) {
            dev.saga.core.api.SagaEvents.happened(p, "fluffy.lulled");                              // magic: the secret of the corridor
            if (at != null) f.record = at; boolean awake = f.asleep == 0; f.asleep = 1800; if (!awake) continue; f.yawn = 120; f.getNavigation().stop(); f.act("yawn"); f.sound(CreatureSounds.YAWN, 1.4f, 0.8f); Bonds.say(p, "fluffy", "fluffy.sleep", "warm", 100);
        }
    }
    @Override protected void think(ServerLevel l) {
        if (home == null) home = blockPosition();
        if (asleep > 0) {
            if (yawn > 0) { if (--yawn == 0) base("sleep"); return; } asleep--; if (record != null && every(40)) { var s = l.getBlockState(record); if (s.hasProperty(JukeboxBlock.HAS_RECORD) && s.getValue(JukeboxBlock.HAS_RECORD)) asleep = Math.max(asleep, 200); else record = null; }
            if (asleep == 200) base("doze"); if (asleep == 0) { base(""); sound(CreatureSounds.GROWL, 1.2f, 1); } else if (every(90)) { sound(CreatureSounds.SNORE, 1, 1); l.sendParticles(ParticleTypes.CLOUD, getX(), getY() + 1.2, getZ(), 2, 0.8, 0.1, 0.8, 0.01); } return;
        }
        if (snap > 0 && --snap == 0 && bite != null && distanceTo(bite) < REACH && target(bite)) { bite.hurtServer(l, damageSources().mobAttack(this), 8); var d = bite.position().subtract(position()).normalize().scale(0.9); bite.push(d.x, 0.35, d.z); bite.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(bite)); }
        if (!every(10)) return; ServerPlayer p = near(10); if (p == null) { if (!blockPosition().closerThan(home, 1.5)) getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 0.8); return; }
        turn(p.position().subtract(position()), 60); if (Bonds.ready(p, "fluffy.warn", 600)) { sound(CreatureSounds.BARK, 1.6f, 0.8f); Bonds.say(p, "fluffy", "fluffy.warn", "stern", 80); } else if (chance(6)) sound(CreatureSounds.GROWL, 1.2f, 1);
        if (!target(p)) return; if (distanceTo(p) < 4 && snap == 0) { bite = p; snap = 11; act("snap"); sound(CreatureSounds.BARK, 1.4f, 0.9f); getNavigation().stop(); } else if (p.position().distanceTo(Vec3.atCenterOf(home)) < REACH) getNavigation().moveTo(p, 1.1);
    }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { if (asleep > 1 && !scene()) { asleep = 0; yawn = 0; base(""); } sound(CreatureSounds.GROWL, 1.4f, 0.8f); }
}
