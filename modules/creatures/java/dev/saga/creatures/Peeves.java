package dev.saga.creatures;

import dev.saga.core.api.*;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.targeting.TargetingConditions;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** A poltergeist, not a ghost: he throws things and rhymes about your last defeat. He leaves for the Baron, for Riddikulus and for Silencio. In chapter 7 he throws at the others. */
public final class Peeves extends Creature {
    private static final EntityDataAccessor<Boolean> CHALK = SynchedEntityData.defineId(Peeves.class, EntityDataSerializers.BOOLEAN);
    private int life = 900, windup, balloons, flee; private LivingEntity aim;
    public Peeves(EntityType<? extends Peeves> t, Level l) { super(t, l); pace = 0.28; }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(CHALK, false); }
    /** The hand holds what will fly next. */
    @Override public List<String> hidden() { return entityData.get(CHALK) ? BALLOON : STICK; }
    private static final List<String> BALLOON = List.of("balloon"), STICK = List.of("chalk");
    @Override protected boolean floats() { return true; }
    @Override protected boolean immortal() { return true; }
    @Override public boolean isPushable() { return false; }
    @Override protected String[] acts() { return new String[]{"throw", "laugh", "mute"}; }
    @Override protected com.geckolib.animation.RawAnimation once(String n) { return times(n, n.equals("mute") ? 3 : 1); }
    private boolean war(ServerLevel l) { return Residents.war(l.getServer()); }
    @Override protected void think(ServerLevel l) {
        if (flee > 0) { if (--flee == 0) { Fx.burst(l, "smoke_apparate", position().add(0, 0.8, 0), 0xFFE05A3C, 0.8f); discard(); } return; }
        if (resident && --life <= 0) { go(null); return; }
        if (aim != null && (!aim.isAlive() || aim.isRemoved() || aim.distanceToSqr(this) > 484)) aim = null;
        if (every(20)) { aim = war(l) ? l.getNearestEntity(l.getEntitiesOfClass(LivingEntity.class, getBoundingBox().inflate(14), e -> e instanceof Enemy && e.isAlive()), TargetingConditions.forNonCombat().ignoreLineOfSight(), this, getX(), getY(), getZ()) : near(16);
            if (!l.getEntitiesOfClass(Ghost.class, getBoundingBox().inflate(12), g -> g.who().equals("baron")).isEmpty()) { ServerPlayer p = near(16); go(p); return; } ServerPlayer p = near(16); if (p != null && chance(2)) to = p.position().add(random.nextInt(7) - 3, 2.2 + random.nextInt(2) * 0.5, random.nextInt(7) - 3); }
        if (aim != null) turn(aim.position().subtract(position()), 25);
        if (windup > 0) { if (--windup == 0 && aim != null) toss(l, aim); return; }
        if (aim != null && every(70)) { if (war(l) || balloons < 4) { entityData.set(CHALK, balloons % 2 == 1); act("throw"); windup = 11; } if (aim instanceof ServerPlayer p && balloons == 1) rhyme(p); else if (chance(2)) sound(CreatureSounds.PEEVES, 0.9f, 1.1f); }
    }
    private void rhyme(ServerPlayer p) { String f = Bonds.text(p, "fear"); face(p.position()); act("laugh"); Bonds.say(p, "peeves", "peeves." + (KNOWN.contains(f) ? f : "none." + (1 + random.nextInt(4))), "neutral", 140); sound(CreatureSounds.RASPBERRY, 0.9f, 1); }
    /** Bosses with a couplet of their own. */
    static final java.util.Set<String> KNOWN = new java.util.LinkedHashSet<>();
    static { for (BossId b : BossId.values()) KNOWN.add(b.id()); }
    private void toss(ServerLevel l, LivingEntity at) {
        balloons++; Missile s = new Missile(l, this, entityData.get(CHALK), war(l)); double a = Math.toRadians(getYRot()); s.setPos(getX() - Math.cos(a) * 0.3 - Math.sin(a) * 0.35, getEyeY() + 0.1, getZ() - Math.sin(a) * 0.3 + Math.cos(a) * 0.35); Vec3 d = at.getEyePosition().subtract(s.position()); s.shoot(d.x, d.y + d.horizontalDistance() * 0.12, d.z, 1.1f, war(l) ? 2 : 7); l.addFreshEntity(s); sound(CreatureSounds.PEEVES, 0.7f, 1.3f);
    }
    private void go(ServerPlayer p) { if (flee > 0) return; flee = 45; pace = 0.6; to = position().add(random.nextInt(17) - 8, 3, random.nextInt(17) - 8); act("mute"); if (p != null) Bonds.say(p, "peeves", "peeves.baron", "afraid", 80); }
    @Override protected boolean spell(ServerPlayer by, String s) { if (scene()) return false; if (s.equals("riddikulus") || s.equals("silencio") || s.equals("langlock")) { go(null); Bonds.say(by, "peeves", "peeves.silenced", "afraid", 70); return true; } act("laugh"); sound(CreatureSounds.RASPBERRY, 1, 1.1f); return true; }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) { if (hand == InteractionHand.MAIN_HAND && who instanceof ServerPlayer p && !scene() && Bonds.ready(p, "peeves", 60)) rhyme(p); return InteractionResult.SUCCESS; }
}
