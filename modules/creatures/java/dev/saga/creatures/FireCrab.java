package dev.saga.creatures;

import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;

/** A jewelled shell with a temper. Whoever runs at it or hits it sees its back end; kelp or a fish makes friends. */
public final class FireCrab extends Blaster {
    private int hide;
    public FireCrab(EntityType<? extends FireCrab> t, Level l) { super(t, l); }
    @Override protected void registerGoals() { goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.7, 0.001f)); goalSelector.addGoal(7, new RandomLookAroundGoal(this)); }
    @Override protected String[] acts() { return new String[]{"blast"}; }
    @Override protected double range() { return 5; } @Override protected float burn() { return 4; }
    @Override protected void think(ServerLevel l) {
        blastThink(l); if (hide > 0) { getNavigation().stop(); if (--hide == 0) { base(""); if (foe != null) aimAt(foe, 22); } return; } if (aiming()) return;
        if (every(10)) { ServerPlayer p = near(4); if (p != null && target(p) && p.isSprinting() && !Bonds.friends(p, "fire_crab")) aimAt(p, 22); }
        if (home != null && every(40) && !blockPosition().closerThan(home, 7) && getNavigation().isDone()) getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 1);
    }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        ItemStack s = who.getItemInHand(hand); if (!(s.is(Items.KELP) || s.is(Items.SEAGRASS) || s.is(net.minecraft.tags.ItemTags.FISHES))) return InteractionResult.PASS;
        if (who instanceof ServerPlayer p) { s.consume(1, p); heal(6); Bonds.fed(p, "fire_crab"); if (Bonds.friend(p, "fire_crab", this)) Bonds.say(p, "fire_crab", "fire_crab.friend", "warm", 90); } return InteractionResult.SUCCESS;
    }
    @Override public boolean hurtServer(ServerLevel l, DamageSource s, float a) { return super.hurtServer(l, s, hide > 0 ? a * 0.2f : a); }
    @Override protected int nextBlink() { return 100 + random.nextInt(120); }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { if (scene() || hide > 0) return; cancel(); foe = target(p) ? p : null; hide = 40; base("hide"); }
}
