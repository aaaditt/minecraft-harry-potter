package dev.saga.creatures;

import dev.saga.core.api.Fx;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.level.Level;

import java.util.Set;

/** Armour above, soft below. Spells bounce off until one turns it over. */
public final class Skrewt extends Blaster {
    private static final Set<String> TURN = Set.of("flipendo", "depulso", "wingardium_leviosa", "levicorpus", "alarte_ascendare", "rictusempra", "ascendio");
    private int flipped;
    public Skrewt(EntityType<? extends Skrewt> t, Level l) { super(t, l); }
    @Override protected boolean blinks() { return false; }
    @Override protected void registerGoals() { goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.7, 0.001f)); goalSelector.addGoal(7, new RandomLookAroundGoal(this)); }
    @Override protected String[] acts() { return new String[]{"blast"}; }
    @Override protected double range() { return 6; } @Override protected float burn() { return 6; }
    @Override protected void think(ServerLevel l) {
        if (flipped > 0) { getNavigation().stop(); if (--flipped == 0) base(""); return; } blastThink(l); if (aiming()) return;
        if (every(10)) {
            if (foe == null) { ServerPlayer p = near(foe() ? 24 : 6); if (p != null && target(p) && (foe() || hasLineOfSight(p))) foe = p; }
            if (foe != null) { double d = distanceTo(foe); if (d < 5 && hasLineOfSight(foe)) aimAt(foe, 20); else if (resident && home != null && !blockPosition().closerThan(home, 8)) { foe = null; getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 1); } else getNavigation().moveTo(foe, 1.2); }
        }
        if (chance(240)) sound(CreatureSounds.SKREWT, 0.7f, 1);
    }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { if (flipped == 0 && s.getEntity() != null) { sound(net.minecraft.sounds.SoundEvents.SHIELD_BLOCK.value(), 0.6f, 1.3f); a *= 0.2f; } return super.hurtServer(l, s, a); }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { if (target(p)) foe = p; }
    @Override protected boolean spell(ServerPlayer by, String s) {
        if (scene()) return false; if (TURN.contains(s)) { cancel(); flipped = 110; base("flipped"); sound(CreatureSounds.SKREWT, 1, 1.3f); return true; }
        if (flipped == 0 && !s.equals("impedimenta")) { Fx.burst((ServerLevel) level(), "clang", position().add(0, 0.7, 0), 0xFFB08A5A, 0.8f); if (Bonds.ready(by, "skrewt.hint", 400)) Bonds.say(by, "blast_ended_skrewt", "skrewt.hint", "neutral", 80); return true; } return super.spell(by, s);
    }
}
