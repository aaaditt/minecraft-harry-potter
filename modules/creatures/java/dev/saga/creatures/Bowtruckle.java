package dev.saga.creatures;

import dev.saga.core.api.SagaEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;

/** Pretends to be a twig, badly. Given a stick it moves in on your shoulder and opens one lock every ten minutes. */
public final class Bowtruckle extends Creature {
    static final int LOCK = 12000;
    ServerPlayer owner;
    public Bowtruckle(EntityType<? extends Bowtruckle> t, Level l) { super(t, l); }
    @Override protected void registerGoals() { goalSelector.addGoal(0, new FloatGoal(this)); goalSelector.addGoal(1, new PanicGoal(this, 1.6)); }
    @Override protected String[] acts() { return new String[]{"wave"}; }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; ItemStack s = who.getItemInHand(hand);
        if (!(who instanceof ServerPlayer p)) return InteractionResult.SUCCESS; if (owner != null) return InteractionResult.PASS;
        if (s.is(Items.STICK) || s.is(ItemTags.SAPLINGS)) { s.consume(1, p); Bonds.fed(p, "bowtruckle"); act("wave"); sound(CreatureSounds.BOWTRUCKLE, 1, 1.1f); if (Bonds.friend(p, "bowtruckle", this)) Bonds.say(p, "bowtruckle", "bowtruckle.friend", "warm", 120); Bonds.once(p, "bowtruckle_on"); }
        else { sound(CreatureSounds.BOWTRUCKLE, 1, 0.9f); Bonds.say(p, "bowtruckle", "bowtruckle.twig", "neutral", 70); }
        return InteractionResult.SUCCESS;
    }
    void sit(ServerPlayer p) { owner = p; carriedBy(p); base("sit"); }
    @Override protected boolean immortal() { return owner != null; }
    @Override protected void think(ServerLevel l) {
        if (owner != null) { if (owner.isRemoved() || !owner.isAlive() || owner.isSpectator() || owner.level() != l || !Bonds.has(owner, "bowtruckle_on")) discard(); else if (chance(1200)) { sound(CreatureSounds.BOWTRUCKLE, 0.4f, 1); act("wave"); } return; }
        if (!every(10)) return; ServerPlayer p = near(5); boolean stick = p != null && (p.getMainHandItem().is(Items.STICK) || p.getMainHandItem().is(ItemTags.SAPLINGS)); base(p == null || stick ? "" : "twig"); if (stick) face(p.position());
        if (p == null && chance(12) && home != null) getNavigation().moveTo(home.getX() + random.nextInt(5) - 2, home.getY(), home.getZ() + random.nextInt(5) - 2, 1);
    }
    /** Sneak and use an empty hand on something locked: it works like the opening charm. magic decides what the block does. */
    static boolean pick(ServerPlayer p, BlockPos at) {
        if (!(Residents.pet(p) instanceof Bowtruckle b)) return false;
        if (!Bonds.ready(p, "lock", LOCK)) { Bonds.say(p, "bowtruckle", "bowtruckle.tired", "neutral", 60); return true; }
        b.act("wave"); b.sound(CreatureSounds.BOWTRUCKLE, 1, 1.3f); SagaEvents.SPELL_HIT.invoker().on(p, "alohomora", null, at); return true;
    }
}
