package dev.saga.creatures;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.arrow.AbstractArrow;
import net.minecraft.world.entity.projectile.arrow.Arrow;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Looks up, not at you. Speaks in riddles; the first arrow after an insult is a warning, the next ones are not. */
public final class Centaur extends Creature {
    static final int RIDDLES = 10;
    private int anger, draw, warned; private ServerPlayer foe;
    public Centaur(EntityType<? extends Centaur> t, Level l) { super(t, l); }
    @Override protected void registerGoals() { goalSelector.addGoal(0, new FloatGoal(this)); goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.6, 0.0003f)); }
    @Override protected int looks() { return 3; }
    @Override protected String[] acts() { return new String[]{"shoot", "stamp", "speak"}; }
    @Override protected String walk(double v) { return v > 0.18 ? "run" : "walk"; }
    @Override public String skin() { return look() == 0 ? "centaur" : "centaur_" + (look() + 1); }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p)) return InteractionResult.SUCCESS;
        if (anger > 0) { act("stamp"); Bonds.say(p, "centaur", "centaur.angry", "stern", 60); return InteractionResult.SUCCESS; }
        if (Bonds.ready(p, "centaur", 50)) { face(p.position()); act("speak"); sound(CreatureSounds.CENTAUR, 1, 0.9f + 0.1f * look()); int n = Bonds.of(p).getIntOr("riddle", random.nextInt(RIDDLES)); Bonds.of(p).putInt("riddle", (n + 1) % RIDDLES); Bonds.say(p, "centaur", "centaur.riddle." + (n % RIDDLES + 1), "neutral", 130); }
        return InteractionResult.SUCCESS;
    }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { if (scene() || !target(p)) return; foe = p; if (warned == 0) { warned = 1200; anger = Math.max(anger, 60); act("stamp"); Bonds.say(p, "centaur", "centaur.warning", "stern", 70); shoot(true); } else anger = 400; }
    @Override protected void think(ServerLevel l) {
        if (foe() && foe == null) { foe = near(24); if (foe != null) { warned = 1; anger = 400; } }
        if (warned > 0) warned--; if (anger > 0) anger--;
        if (foe != null && (anger == 0 && !foe() || foe.isRemoved() || !foe.isAlive() || distanceTo(foe) > 40)) { foe = null; draw = 0; }
        if (draw > 0) { if (foe != null) face(foe.position()); if (--draw == 0 && foe != null) loose(l, foe); }
        else if (foe != null && anger > 0 && anger < 380 && every(50) && hasLineOfSight(foe)) shoot(false);
        if (foe == null && chance(900)) sound(CreatureSounds.CENTAUR, 0.5f, 0.85f);
    }
    private boolean warning;
    private void shoot(boolean warn) { warning = warn; draw = 27; getNavigation().stop(); act("shoot"); }       // the animation lets go after 1.35 s
    private void loose(ServerLevel l, ServerPlayer p) {
        ItemStack arrow = new ItemStack(Items.ARROW); Arrow a = new Arrow(l, this, arrow, new ItemStack(Items.BOW)); a.pickup = AbstractArrow.Pickup.DISALLOWED; a.setBaseDamage(1.6); Vec3 from = position().add(0, 2.3, 0).add(getLookAngle().scale(0.9)); a.setPos(from.x, from.y, from.z);
        Vec3 at = warning ? p.position().add(getLookAngle().yRot(1.5f).scale(1.3)) : p.getEyePosition().add(0, -0.4, 0).add(p.getDeltaMovement().multiply(6, 0, 6)); Vec3 d = at.subtract(from); a.shoot(d.x, d.y + d.horizontalDistance() * 0.06, d.z, 2.2f, warning ? 0 : 3); l.addFreshEntity(a); sound(CreatureSounds.BOW, 1, 1);
    }
}
