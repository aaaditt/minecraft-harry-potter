package dev.saga.creatures;

import dev.saga.core.api.SagaEvents;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Dozes in the owlery, sits on your arm when asked with an empty hand. With the tag "saga_letter" it carries a letter and circles the nearest player until it is taken. */
public final class Owl extends Creature {
    private static final EntityDataAccessor<Boolean> LETTER = SynchedEntityData.defineId(Owl.class, EntityDataSerializers.BOOLEAN);
    private int away, rest;
    public Owl(EntityType<? extends Owl> t, Level l) { super(t, l); pace = 0.3; }
    @Override protected void defineSynchedData(SynchedEntityData.Builder b) { super.defineSynchedData(b); b.define(LETTER, false); }
    @Override protected int looks() { return 3; }
    @Override protected boolean floats() { return true; }
    @Override protected boolean immortal() { return entityData.get(LETTER) || carrier() != null; }
    @Override protected String walk(double v) { return v > 0.05 ? "fly" : "idle"; }
    @Override protected String[] acts() { return new String[]{"ruffle"}; }
    /** What only the other two have; then one of the letters: at the foot in flight, in the beak on a perch. */
    private static final List<List<String>> NOT = List.of(List.of("heart"), List.of("heart", "tufts"), List.of("disc", "tufts"));
    @Override public List<String> hidden() { var l = new java.util.ArrayList<>(NOT.get(Math.floorMod(look(), 3))); boolean has = entityData.get(LETTER), air = base().isEmpty() && faster(0.05); if (!has || !air) l.add("letter_foot"); if (!has || air) l.add("letter_beak"); return l; }
    @Override protected int nextBlink() { return 100 + random.nextInt(120); }
    @Override protected Vec3 seat() { return new Vec3(0.42, 0.98, 0.36); }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p)) return InteractionResult.SUCCESS;
        if (entityData.get(LETTER)) { removeTag("saga_letter"); entityData.set(LETTER, false); sound(CreatureSounds.OWL, 1, 1.1f); away = 200; to = position().add(p.getLookAngle().scale(30)).add(0, 25, 0); return InteractionResult.SUCCESS; }
        if (carrier() == p) leave(); else if (carrier() == null && p.getItemInHand(hand).isEmpty() && Residents.pet(p) == null) { carriedBy(p); base("idle"); sound(CreatureSounds.OWL, 0.8f, 1); Bonds.friend(p, "owl", this); }
        return InteractionResult.SUCCESS;
    }
    private void leave() { carriedBy(null); base(""); to = home == null ? position().add(0, 6, 0) : Vec3.atBottomCenterOf(home); sound(CreatureSounds.SCREECH, 0.5f, 1.2f); }
    @Override protected void think(ServerLevel l) {
        boolean letter = entityTags().contains("saga_letter"); if (entityData.get(LETTER) != letter) entityData.set(LETTER, letter);
        if (away > 0 && --away == 0) { discard(); return; }
        if (carrier() instanceof ServerPlayer p) { if (!p.isAlive() || p.isRemoved() || p.isShiftKeyDown() && p.isSprinting() || p.isUnderWater() || p.isPassenger()) leave(); else if (chance(400)) { act("ruffle"); sound(CreatureSounds.OWL, 0.4f, 1); } return; } else if (carrier() != null || dropped()) leave();
        if (letter) { ServerPlayer p = near(80); if (p != null) { double a = l.getGameTime() * 0.05, r = p.distanceTo(this) > 12 ? 1 : 2.4; to = p.getEyePosition().add(Math.cos(a) * r, 0.7 + Math.sin(a * 2) * 0.2, Math.sin(a) * r); } if (every(100)) sound(CreatureSounds.OWL, 0.9f, 1.1f); return; }
        if (away > 0) return; if (rest > 0) rest--; if (to == null && home != null && rest == 0) { rest = 500 + random.nextInt(900); to = chance(2) ? Vec3.atBottomCenterOf(home) : Vec3.atBottomCenterOf(home).add(random.nextInt(7) - 3, 1.5 + random.nextInt(3), random.nextInt(7) - 3); }
        if (to == null && !onGround() && home != null && position().distanceTo(Vec3.atBottomCenterOf(home)) > 0.5 && rest < 420) to = Vec3.atBottomCenterOf(home);       // back to the perch
        if (chance(900)) { act("ruffle"); sound(CreatureSounds.OWL, 0.6f, 0.9f + random.nextFloat() * 0.2f); }
    }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { sound(CreatureSounds.SCREECH, 1, 1); if (carrier() != null) leave(); else to = position().add(0, 5, 0); }
}
