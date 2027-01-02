package dev.saga.creatures;

import dev.saga.core.api.Fx;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;

/** Scenery with a kind heart: whoever is about to drown within 40 blocks is carried up. */
public final class GiantSquid extends Creature {
    private int lift; private ServerPlayer saved;
    public GiantSquid(EntityType<? extends GiantSquid> t, Level l) { super(t, l); pace = 0.12; }
    @Override protected boolean floats() { return true; }
    @Override protected boolean immortal() { return true; }
    @Override public boolean isPushable() { return false; }
    @Override public boolean canBreatheUnderwater() { return true; }
    @Override protected String walk(double v) { return "swim"; }
    @Override protected String[] acts() { return new String[]{"lift"}; }
    @Override protected void think(ServerLevel l) {
        if (Merperson.dry(this)) return;
        if (saved != null) {
            if (saved.isRemoved() || !saved.isAlive() || !saved.isUnderWater() || --lift <= 0) { if (!saved.isRemoved() && !saved.isUnderWater()) { sound(CreatureSounds.SPLASH, 1, 1); Bonds.friend(saved, "giant_squid", this); } saved = null; pace = 0.12; return; }
            pace = 0.4; to = saved.position().add(0, -3, 0);
            if (lift < 90 && lift % 3 == 0) { saved.setDeltaMovement(saved.getDeltaMovement().multiply(0.5, 0, 0.5).add(0, 0.42, 0)); saved.connection.send(new ClientboundSetEntityMotionPacket(saved)); if (lift % 12 == 0) Fx.burst(l, "bubbles", saved.position(), 0xFFBFE8F2, 1); } return;
        }
        if (every(10)) for (ServerPlayer p : l.players()) if (target(p) && p.isUnderWater() && p.getAirSupply() < 40 && !p.hasEffect(MobEffects.WATER_BREATHING) && p.distanceToSqr(this) < 1600) {
            saved = p; lift = 160; act("lift"); p.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 200)); l.playSound(null, p.blockPosition(), CreatureSounds.SQUID, getSoundSource(), 1, 1); Bonds.say(p, "giant_squid", "squid.lift", "warm", 80); return;
        }
        if (to == null && every(40)) { var w = Merperson.wet(this, 16); if (w != null && Merperson.water(l, net.minecraft.core.BlockPos.containing(w).above(2))) to = w; } if (chance(900)) sound(CreatureSounds.SQUID, 0.8f, 0.8f);
    }
}
