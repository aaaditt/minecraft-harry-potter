package dev.saga.creatures;

import dev.saga.core.api.Fx;
import dev.saga.core.api.Rewards;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;

/** Runs from everyone who runs. Who walks up and then stands still is allowed to come close, and becomes a friend. The hair for the wand is the reward of the secret unicorn_glade (magic), so that nobody gets two. */
public final class Unicorn extends Creature {
    private int calm; private ServerPlayer guest;
    public Unicorn(EntityType<? extends Unicorn> t, Level l) { super(t, l); }
    /** Too fast, too loud. */
    static boolean loud(LivingEntity e) { return e instanceof Player p && !p.isSpectator() && (p.isSprinting() || p.isPassenger() || p.isFallFlying()); }
    @Override protected void registerGoals() {
        goalSelector.addGoal(0, new FloatGoal(this)); goalSelector.addGoal(1, new PanicGoal(this, 1.7)); goalSelector.addGoal(2, new AvoidEntityGoal<>(this, Player.class, 14, 1.2, 1.7, Unicorn::loud));
        goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.55, 0.0008f)); goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 12)); goalSelector.addGoal(7, new RandomLookAroundGoal(this));
    }
    @Override protected String[] acts() { return new String[]{"listen", "bow"}; }
    @Override protected String walk(double v) { return v > 0.17 ? "run" : "walk"; }
    @Override protected void think(ServerLevel l) {
        if (every(10)) {
            ServerPlayer p = near(5); boolean still = p != null && !loud(p) && p.getKnownMovement().horizontalDistanceSqr() < 0.002 && getNavigation().isDone();
            if (!still) { calm = 0; guest = null; }
            else if (guest != p) { guest = p; calm = 0; if (Bonds.ready(p, "unicorn.listen", 100)) act("listen"); }
            else if (++calm == 6) meet(l, p);
            // it does not walk away from its glade for good
            if (home != null && !blockPosition().closerThan(home, 26) && getNavigation().isDone()) getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 1);
        }
        if (chance(800)) sound(CreatureSounds.UNICORN, 0.5f, 1);
    }
    private void meet(ServerLevel l, ServerPlayer p) {
        face(p.position()); act("bow"); sound(CreatureSounds.UNICORN, 0.8f, 1.05f); Fx.burst(l, "sparkle", position().add(0, 1.6, 0), 0xFFF4F2EA, 1.2f);
        if (Bonds.friend(p, "unicorn", this)) Bonds.say(p, "unicorn", "unicorn.friend", "neutral", 100);
    }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        ItemStack s = who.getItemInHand(hand); if (!(s.is(Items.APPLE) || s.is(Items.GOLDEN_APPLE) || s.is(Items.CARROT) || s.is(Items.SUGAR))) return InteractionResult.PASS;
        if (who instanceof ServerPlayer p && level() instanceof ServerLevel l) { s.consume(1, p); heal(6); Bonds.fed(p, "unicorn"); l.sendParticles(ParticleTypes.HEART, getX(), getY() + 2, getZ(), 3, 0.4, 0.2, 0.4, 0); meet(l, p); } return InteractionResult.SUCCESS;
    }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { calm = -40; Bonds.say(p, "unicorn", "unicorn.hurt", "cold", 80); }
    /** A faint silver light where it stands. */
    private static final DustParticleOptions SILVER = new DustParticleOptions(0xDCE8FF, 0.55f);
    @Override public void tick() { super.tick(); if (level().isClientSide() && onGround() && random.nextInt(7) == 0) level().addParticle(SILVER, getRandomX(0.8), getY() + 0.06, getRandomZ(0.8), 0, 0.005, 0); }
}
