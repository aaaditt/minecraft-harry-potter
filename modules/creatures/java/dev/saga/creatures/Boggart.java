package dev.saga.creatures;

import dev.saga.core.api.*;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;

import java.util.Set;

/** Becomes what beat you last. Two people confuse it: it changes for whoever stands nearer. Riddikulus gives it a party hat; three laughs and it bursts. A new shape is a new entity, so the client never mixes two skeletons. */
public final class Boggart extends Creature {
    /** Shapes that are models of this module and therefore walk; the others are bosses, whose animation files may only stand. */
    private static final Set<String> OURS = Set.of("boggart", "aragog", "fluffy", "blast_ended_skrewt", "ghost_baron");
    private static final EntityDataAccessor<String> SHAPE = SynchedEntityData.defineId(Boggart.class, EntityDataSerializers.STRING);
    private int laughs, silly, age; private boolean out;
    public Boggart(EntityType<? extends Boggart> t, Level l) { super(t, l); }
    @Override protected boolean blinks() { return false; }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(SHAPE, "boggart"); }
    public String shape() { return entityData.get(SHAPE); }
    @Override public String model() { return shape(); }
    @Override protected String walk(double v) { return OURS.contains(shape()) ? "walk" : "idle"; }
    static String fear(ServerPlayer p) {
        return switch (Bonds.text(p, "fear")) { case "troll" -> "troll"; case "basilisk" -> "basilisk"; case "dementors" -> "dementor"; case "dragon" -> "dragon"; case "nagini" -> "nagini"; case "voldemort_return", "voldemort_final" -> "voldemort";
            default -> new String[]{"aragog", "fluffy", "blast_ended_skrewt", "ghost_baron"}[Math.floorMod(p.getUUID().hashCode(), 4)]; };
    }
    @Override protected void think(ServerLevel l) {
        ServerPlayer p = near(out ? 14 : foe() ? 14 : 4.5); if (!out) { setInvisible(p == null); if (p == null) return; become(l, fear(p), true); return; }
        if (silly > 0) { if (--silly == 0 && laughs < 3) become(l, p == null ? "boggart" : fear(p), true); return; }
        age++; if (p == null) { if (age > 200 && resident) { l.playSound(null, blockPosition(), CreatureSounds.BOGGART_CHANGE, getSoundSource(), 0.6f, 0.7f); discard(); } return; }
        if (every(30) && age > 40 && !fear(p).equals(shape())) { become(l, fear(p), true); return; }
        face(p.position()); if (every(10) && distanceTo(p) > 2.2 && (home == null || blockPosition().closerThan(home, 9))) getNavigation().moveTo(p, 0.8);
        if (every(30) && distanceTo(p) < 2.8 && target(p)) { p.hurtServer(l, damageSources().mobAttack(this), 3); Fx.screen(p, "cold", 30); sound(CreatureSounds.BOGGART, 1, 0.8f); } else if (chance(160)) sound(CreatureSounds.BOGGART, 0.8f, 0.9f);
    }
    private Boggart become(ServerLevel l, String shape, boolean change) {
        Boggart b = Kinds.BOGGART.create(l, EntitySpawnReason.EVENT); if (b == null) return this;
        b.entityData.set(SHAPE, shape); b.snapTo(getX(), getY(), getZ(), getYRot(), 0); b.setYHeadRot(getYRot()); b.yBodyRot = getYRot(); b.laughs = laughs; b.out = true; b.home = home; b.resident = resident; b.setHealth(getHealth()); entityTags().forEach(b::addTag); if (isPersistenceRequired()) b.setPersistenceRequired();
        Residents.replace(this, b); l.addFreshEntity(b); discard(); Fx.burst(l, "smoke_apparate", position().add(0, 1, 0), 0xFF2B2B33, 1); b.sound(CreatureSounds.BOGGART_CHANGE, 1, 1); return b;
    }
    @Override protected boolean spell(ServerPlayer by, String s) {
        if (!s.equals("riddikulus")) return super.spell(by, s); if (scene() || silly > 0) return true; ServerLevel l = (ServerLevel) level();
        Boggart b = become(l, "boggart", true); b.silly = 70; b.laughs = laughs + 1; b.base("silly"); Fx.burst(l, "confetti", position().add(0, 1.4, 0), 0xFFF2C14E, 1);
        if (b.laughs >= 3) { b.sound(CreatureSounds.BOGGART_POP, 1.2f, 1); Fx.burst(l, "firework", position().add(0, 1.4, 0), 0xFFE86FA0, 1.4f); Bonds.say(by, "boggart", "boggart.beaten", "warm", 80); b.discard(); }
        return true;
    }
    @Override protected boolean immortal() { return true; }        // only laughter works
    @Override protected void struck(ServerLevel l, ServerPlayer p) { if (Bonds.ready(p, "boggart.hint", 200)) Bonds.say(p, "boggart", "boggart.hint", "neutral", 80); }
}
