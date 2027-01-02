package dev.saga.creatures;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/** Huge and a coward. For a piece of meat he comes along for five minutes; when something dangerous is near he stands exactly behind you and looks at it. */
public final class Fang extends Creature {
    private ServerPlayer friend; private int with; private LivingEntity danger;
    public Fang(EntityType<? extends Fang> t, Level l) { super(t, l); }
    @Override protected void registerGoals() { goalSelector.addGoal(0, new FloatGoal(this)); goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.7, 0.001f)); goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 8)); goalSelector.addGoal(7, new RandomLookAroundGoal(this)); }
    @Override protected boolean immortal() { return true; }
    @Override protected String walk(double v) { return v > 0.18 ? "run" : "walk"; }
    @Override protected String[] acts() { return new String[]{"bark", "shake"}; }
    @Override protected void think(ServerLevel l) {
        if (with > 0 && --with == 0 || friend != null && (friend.isRemoved() || !friend.isAlive())) friend = null;
        if (every(20)) { var near = l.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(12, 5, 12), e -> e.isAlive() && (e instanceof Enemy || e instanceof Skrewt || e instanceof Creature c && c.foe())); danger = near.isEmpty() ? null : near.get(0); if (danger != null && chance(4)) sound(CreatureSounds.WHINE, 0.9f, 1); }
        ServerPlayer p = friend != null ? friend : near(12); boolean afraid = danger != null && !danger.isRemoved();
        if (every(8) && p != null && (afraid || friend != null)) {
            Vec3 spot = afraid ? p.position().add(p.position().subtract(danger.position()).multiply(1, 0, 1).normalize().scale(1.7)) : p.position(); double d = position().distanceTo(spot);
            if (d > (afraid ? 1 : 3.5)) { base(""); getNavigation().moveTo(spot.x, spot.y, spot.z, d > 6 || afraid ? 1.6 : 1.1); } else { getNavigation().stop(); if (afraid) { face(danger.position()); base("cower"); } }
            if (friend != null && !afraid && d > 26) { Vec3 b = friend.position(); if (friend.onGround()) snapTo(b.x, b.y, b.z, getYRot(), 0); }
        }
        if (!afraid && base().equals("cower")) base("");
        if (friend == null && home != null && every(60) && !blockPosition().closerThan(home, 12)) getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 1); if (chance(700)) act("shake");
    }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p) || !(level() instanceof ServerLevel l)) return InteractionResult.SUCCESS; ItemStack s = p.getItemInHand(hand);
        if (s.is(ItemTags.MEAT)) { s.consume(1, p); friend = p; with = 6000; act("bark"); sound(CreatureSounds.FANG, 1, 1); l.sendParticles(ParticleTypes.HEART, getX(), getY() + 1.4, getZ(), 4, 0.4, 0.2, 0.4, 0); Bonds.fed(p, "fang"); if (Bonds.friend(p, "fang", this)) Bonds.say(p, "fang", "fang.friend", "warm", 100); }
        else if (friend == p) { friend = null; with = 0; Bonds.say(p, "fang", "fang.stay", "neutral", 60); } else { act("shake"); l.sendParticles(ParticleTypes.FALLING_WATER, getX(), getY() + 1, getZ(), 8, 0.4, 0.2, 0.4, 0); sound(CreatureSounds.FANG, 0.8f, 1.1f); Bonds.say(p, "fang", "fang.drool", "warm", 60); }
        return InteractionResult.SUCCESS;
    }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { sound(CreatureSounds.WHINE, 1, 1); friend = null; }
}
