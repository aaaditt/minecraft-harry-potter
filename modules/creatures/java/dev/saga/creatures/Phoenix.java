package dev.saga.creatures;

import dev.saga.core.api.*;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Sits by the headmaster's desk. Once a day its tears heal whoever comes hurt; it gives one feather. In chapter 6 it only sings. */
public final class Phoenix extends Creature {
    static final String FEATHER = "item:hogwarts_saga:wand_core_phoenix_feather";
    private int busy;
    public Phoenix(EntityType<? extends Phoenix> t, Level l) { super(t, l); pace = 0.2; }
    @Override protected boolean floats() { return true; }
    @Override protected boolean immortal() { return true; }
    @Override protected String walk(double v) { return "fly"; }
    @Override protected String[] acts() { return new String[]{"tears", "sing"}; }
    @Override protected void think(ServerLevel l) {
        if (busy > 0) busy--; if (home != null && to == null && position().distanceTo(Vec3.atBottomCenterOf(home)) > 0.6) to = Vec3.atBottomCenterOf(home);
        if (!every(20)) return; ServerPlayer p = near(6); if (p == null) return; if (to == null) turn(p.position().subtract(position()), 40);
        if (busy == 0 && p.getHealth() < p.getMaxHealth() * 0.6f) heal(l, p);
        else if (busy == 0 && SagaState.get(p).chapter() == 6 && chance(8)) { act("sing"); busy = 240; sound(CreatureSounds.PHOENIX_SONG, 1, 1); Bonds.say(p, "phoenix", "phoenix.mourns", "neutral", 100); }
    }
    private void heal(ServerLevel l, ServerPlayer p) {
        if (!Bonds.ready(p, "tears", 24000)) return; busy = 100; act("tears"); p.heal(p.getMaxHealth()); p.removeEffect(net.minecraft.world.effect.MobEffects.POISON); sound(CreatureSounds.PHOENIX_SONG, 0.8f, 1.1f);
        Fx.burst(l, "heal", p.position().add(0, 1, 0), 0xFFF6B24A, 1); Fx.beam(l, "thread", getEyePosition(), p.getEyePosition(), 0xFFF6B24A, 30); Bonds.friend(p, "phoenix", this); gift(p);
    }
    private void gift(ServerPlayer p) { if (Rewards.problems(java.util.List.of(FEATHER)).isEmpty() && Bonds.once(p, "phoenix_feather")) { Rewards.give(p, FEATHER); Bonds.say(p, "phoenix", "phoenix.feather", "warm", 100); } }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p) || !(level() instanceof ServerLevel l) || busy > 0) return InteractionResult.SUCCESS;
        if (p.getHealth() < p.getMaxHealth()) heal(l, p); if (busy == 0) { busy = 160; act("sing"); sound(CreatureSounds.PHOENIX_SONG, 1, 1); l.sendParticles(ParticleTypes.NOTE, getX(), getY() + 1.2, getZ(), 4, 0.4, 0.3, 0.4, 1); if (Bonds.friend(p, "phoenix", this)) Bonds.say(p, "phoenix", "phoenix.friend", "warm", 100); gift(p); }
        return InteractionResult.SUCCESS;
    }
    /** Embers fall from the tail, not out of the air around it. */
    @Override public void tick() { super.tick(); if (level().isClientSide() && random.nextInt(18) == 0) { double a = Math.toRadians(yBodyRot), back = 0.5 + random.nextDouble() * 0.7, side = random.nextGaussian() * 0.1; level().addParticle(ParticleTypes.SMALL_FLAME, getX() + Math.sin(a) * back + Math.cos(a) * side, getY() + 0.25 + random.nextDouble() * 0.15, getZ() - Math.cos(a) * back + Math.sin(a) * side, 0, -0.01, 0); } }
}
