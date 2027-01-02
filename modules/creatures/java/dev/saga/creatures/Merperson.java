package dev.saga.creatures;

import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Guards the bottom of the lake with a spear. Points the way as long as you keep your wand down. */
public final class Merperson extends Creature {
    private int anger, stab; private ServerPlayer foe;
    public Merperson(EntityType<? extends Merperson> t, Level l) { super(t, l); pace = 0.14; }
    @Override protected boolean floats() { return true; }
    @Override public boolean canBreatheUnderwater() { return true; }
    @Override protected String walk(double v) { return "swim"; }
    @Override protected String[] acts() { return new String[]{"point", "stab"}; }
    static boolean water(Level l, BlockPos p) { return l.getFluidState(p).is(FluidTags.WATER) && l.getFluidState(p.above()).is(FluidTags.WATER); }
    /** A wet place near home, or null. */
    static Vec3 wet(Creature c, int r) { if (c.home == null) c.home = c.blockPosition(); for (int i = 0; i < 6; i++) { BlockPos p = c.home.offset(c.getRandom().nextInt(2 * r + 1) - r, c.getRandom().nextInt(5) - 1, c.getRandom().nextInt(2 * r + 1) - r); if (water(c.level(), p)) return Vec3.atCenterOf(p); } return null; }
    /** Sinks back when it is out of the water. */
    static boolean dry(Creature c) { if (c.level().getFluidState(c.blockPosition()).is(FluidTags.WATER)) return false; c.setDeltaMovement(c.getDeltaMovement().add(0, -0.05, 0)); c.to = null; return true; }
    @Override protected void think(ServerLevel l) {
        if (dry(this)) return; if (anger > 0 && --anger == 0) foe = null; if (foe() && foe == null) { foe = near(20); anger = 200; }
        if (foe != null && (foe.isRemoved() || !target(foe) || distanceTo(foe) > 24)) foe = null;
        if (stab > 0 && --stab == 0 && foe != null && distanceTo(foe) < 3.6) foe.hurtServer(l, damageSources().mobAttack(this), 5);
        if (foe != null) { pace = 0.2; if (every(5) && foe.isInWater()) to = foe.position().add(position().subtract(foe.position()).normalize().scale(1.8)); face(foe.position()); if (stab == 0 && distanceTo(foe) < 3.2 && every(30)) { act("stab"); stab = 10; sound(CreatureSounds.MERPERSON, 1, 0.8f); } return; }
        pace = 0.1; if (to == null && every(60)) to = wet(this, 9); if (chance(500)) sound(CreatureSounds.MERPERSON, 0.6f, 1);
    }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p) || foe != null || !Bonds.ready(p, "merperson", 60)) return InteractionResult.SUCCESS;
        to = null; Vec3 way = Residents.hostages(); face(way.distanceTo(position()) > 6 ? way : p.position()); act("point"); sound(CreatureSounds.MERPERSON, 1, 1); Bonds.say(p, "merperson", SagaState.get(p).stage() == Stage.C4_LAKE ? "merperson.task" : "merperson." + (1 + random.nextInt(4)), "neutral", 100); return InteractionResult.SUCCESS;
    }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { if (scene() || !target(p)) return; for (Merperson m : l.getEntitiesOfClass(Merperson.class, getBoundingBox().inflate(14))) if (!m.scene()) { m.foe = p; m.anger = 400; } Bonds.say(p, "merperson", "merperson.angry", "stern", 60); }
}
