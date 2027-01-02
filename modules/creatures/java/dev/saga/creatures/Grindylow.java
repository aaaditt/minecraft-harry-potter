package dev.saga.creatures;

import dev.saga.core.api.SagaEvents;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Hides in the weed, takes hold of an ankle and pulls. Relashio or two good hits make it let go; it never holds longer than eight seconds. */
public final class Grindylow extends Creature {
    private int hold, limp, hits;
    public Grindylow(EntityType<? extends Grindylow> t, Level l) { super(t, l); pace = 0.24; }
    @Override protected boolean floats() { return true; }
    @Override public boolean canBreatheUnderwater() { return true; }
    @Override protected String walk(double v) { return "swim"; }
    @Override protected Vec3 seat() { return new Vec3(0.15, -0.65, -0.1); }
    @Override protected void think(ServerLevel l) {
        if (limp > 0) { if (--limp == 0) base(""); return; }
        if (carrier() instanceof ServerPlayer p) {
            if (!target(p) || p.isRemoved() || !p.isInWater() || ++hold > 160) { let(60); return; }
            if (every(4) && !p.onGround()) { p.setDeltaMovement(p.getDeltaMovement().multiply(0.6, 1, 0.6).add(0, -0.11, 0)); p.connection.send(new ClientboundSetEntityMotionPacket(p)); }
            if (hold % 40 == 0) { p.hurtServer(l, damageSources().mobAttack(this), 1); sound(CreatureSounds.GRINDYLOW, 0.8f, 1); } return;
        } else if (carrier() != null || dropped()) { let(20); return; }
        if (Merperson.dry(this)) return;
        if (every(8)) {
            ServerPlayer p = near(foe() ? 24 : 9); boolean go = p != null && target(p) && p.isInWater() && p.isUnderWater() && l.getEntitiesOfClass(Grindylow.class, p.getBoundingBox().inflate(2), g -> g.carrier() == p).isEmpty();
            if (go && distanceTo(p) < 1.6) { carriedBy(p); hold = hits = 0; base("grab"); sound(CreatureSounds.GRINDYLOW, 1, 0.8f); if (Bonds.ready(p, "grindylow", 1200)) Bonds.say(p, "grindylow", "grindylow.grab", "afraid", 70); }
            else if (go) to = p.position().add(0, 0.2, 0); else if (to == null && chance(7)) to = Merperson.wet(this, 7);
        }
    }
    private void let(int ticks) { carriedBy(null); limp = ticks; base("limp"); to = null; }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { if (carrier() != null && ++hits >= 2) let(80); }
    @Override protected boolean spell(ServerPlayer by, String s) { if (s.equals("relashio")) { let(200); return true; } if (carrier() != null) let(80); return super.spell(by, s); }
}
