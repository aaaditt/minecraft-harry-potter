package dev.saga.bosses.fight;

import com.magicwizard.entity.BroomEntity;
import dev.saga.bosses.BossSounds;
import dev.saga.bosses.Lent;
import dev.saga.bosses.entity.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Nobody has to die here, least of all a mother. Cover, a joint of beef and, in the end, a broom. Three attempts at the egg. */
public final class DragonFight extends FightBase {
    static final int FIRE = 26, FIRE_STOP = 62, FIRE_END = 80, TAIL = 16, TAIL_END = 44, GUST = 21, GUST_END = 64, STAMP = 18, STAMP_END = 36; static final double REACH = 17, HALF = 22;
    private BossMob dragon; private Prop egg; private Vec3 stake = Vec3.ZERO, nest = Vec3.ZERO; private final List<BlockPos> rocks = new ArrayList<>(); private final int[] burnt = new int[8]; private final List<Prop> roasts = new ArrayList<>();
    private final Map<UUID, Integer> carries = new HashMap<>(); private Prop bait, chain; private int baitLeft, sulk, cooled; private float annoyed; private boolean brooms;

    public DragonFight(ServerLevel l, List<ServerPlayer> p) { super(BossId.DRAGON, l, p, 100, BossEvent.BossBarColor.RED, BossEvent.BossBarOverlay.PROGRESS, 24); }
    @Override protected Vec3 entrance() { return mid.add(-20, 0, 12); }
    @Override protected boolean inside(Vec3 p, double more) { double r = id.radius + 4 + more; return p.y < mid.y + 40 && (p.x - mid.x) * (p.x - mid.x) + (p.z - mid.z) * (p.z - mid.z) < r * r; }
    @Override protected void prepare() {
        BlockPos n = Markers.has("boss.dragon.nest") ? Markers.path("boss.dragon.nest").get(0) : new BlockPos(330, 64, 178), c = Markers.has("boss.dragon.chain") ? Markers.path("boss.dragon.chain").get(0) : new BlockPos(338, 64, 206); nest = center(n); stake = center(c);
        rocks.clear(); List<BlockPos> m = Markers.path("boss.dragon.rocks"); if (m.isEmpty()) m = List.of(new BlockPos(348, 64, 210), new BlockPos(336, 64, 216), new BlockPos(322, 64, 220), new BlockPos(316, 64, 208), new BlockPos(312, 64, 194), new BlockPos(324, 64, 188), new BlockPos(338, 64, 184), new BlockPos(344, 64, 196)); for (BlockPos b : m) if (rocks.size() < 8) rocks.add(b);
        dragon = mob(BossEntities.DRAGON, nest.add(5, 0, 10), 90); boss = dragon; dragon.pace((float) pace); neck();
    }
    private void neck() { BossPart h = part("head", 0, dragon.position(), 1.8f, 1.8f); h.owner = dragon; BossPart t = part("tail", 1, dragon.position(), 2, 1.6f); t.owner = dragon; heads = new BossPart[]{h, t}; }
    private BossPart[] heads = {};
    @Override protected List<Fx.CamKey> opening() { dragon.act("roar"); sound(BossSounds.DRAGON_ROAR, dragon.position(), 3, 1); say("open", "hooch", "stern"); Vec3 h = dragon.position().add(0, 4, 0); return List.of(cam(mid.add(-14, 3, 14), h, 0), cam(dragon.position().add(-9, 2, 9), h, 60), cam(nest.add(-3, 2, 6), nest.add(0, 0.5, 0), 45)); }
    @Override protected void begin(int n) {
        if (dragon == null || dragon.isRemoved()) prepare(); carries.clear(); bait = null; baitLeft = 0; sulk = 0; annoyed = 0; if (egg == null || egg.isRemoved()) egg = prop(BossEntities.EGG, nest.add(0, 0.1, 0), 0);
        for (Prop r : roasts) r.discard(); roasts.clear(); for (int i = n; i < rocks.size(); i += 3) { Vec3 a = center(rocks.get(i)).add(-0.5, 0, -2), out = flat(mid, a); roasts.add(prop(BossEntities.ROAST, new Vec3(a.x + out.x * 3.4, mid.y, a.z + out.z * 3.4), i * 60)); }
        if (n == 1) { say("first", "hooch", "stern"); hint("dragon_cover"); } if (n == 2) { say("second", "hooch", "stern"); hint("dragon_roast"); }
        if (n == 3) { say("third", "hooch", "warm"); hint("dragon_broom"); brooms = true; for (ServerPlayer p : players()) if (!hasBroom(p)) Lent.give(p, new ItemStack(BuiltInRegistries.ITEM.getValue(Identifier.parse("four_houses:nimbus_2000")))); }
    }
    private static boolean hasBroom(ServerPlayer p) { return p.getVehicle() instanceof BroomEntity || p.getInventory().hasAnyMatching(s -> s.getItem() instanceof com.magicwizard.item.BroomItem); }
    @Override protected void restorePhase() { dragon = null; egg = null; Arrays.fill(burnt, 0); roasts.clear(); }
    @Override protected float progress() { return 1 - (phase - 1) / 3f; }
    /** How far the chain lets it go: it slips a little with every attempt. */
    private double leash() { return phase == 1 ? 15 : phase == 2 ? 19 : 23; }

    @Override protected void think() {
        if (baitLeft > 0) return; ServerPlayer p = prey(); if (p == null) return; Vec3 d = p.position().subtract(dragon.position()); double l = Math.hypot(d.x, d.z), side = Math.abs(Mth.degreesDifference(dragon.getYRot(), (float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90));
        if (sulk > 0) sulk--; if (cooled > 0) cooled--;
        if (l < 11 && side > 110) { tail(); return; } if (l < 6.5 && side < 70 && p.getY() < dragon.getY() + 3) { if (random.nextInt(3) == 0) gust(); else stamp(); return; }
        if (side < 34 && l < REACH + 4 && cooled == 0) { cooled = 45; if (p.isPassenger() && random.nextInt(3) == 0) gust(); else fire(p); return; }
        if (phaseTime > 260 && random.nextInt(260) == 0) { hesitate(); return; }
        go(phase == 3 && l > 16 ? nest.add(3, 0, 7) : p.position(), 0.13, 3.4f);
    }
    /** The one who is nearest to the egg annoys it most. */
    private ServerPlayer prey() { ServerPlayer a = null; double b = 1e9; for (ServerPlayer p : active()) { double s = p.position().distanceTo(nest) + p.distanceTo(dragon) * 0.5 - (p.isPassenger() ? 6 : 0); if (s < b) { b = s; a = p; } } return a; }
    private void go(Vec3 to, double speed, float turn) {
        dragon.loop("walk"); Vec3 o = to.subtract(stake), t = Math.hypot(o.x, o.z) > leash() ? stake.add(new Vec3(o.x, 0, o.z).normalize().scale(leash())) : to; double left = dragon.walk(new Vec3(t.x, dragon.getY(), t.z), speed * pace, turn);
        if (left < 0.6) { dragon.loop("idle"); dragon.face(to, turn); } if (time % 18 == 0 && left > 0.6) { sound(BossSounds.STONE, dragon.position(), 0.8f, 0.5f); Fx.shake(level, dragon.position(), 0.2f, 14); }
    }
    @Override protected void tick() {
        if (dragon == null) return; if (heads.length > 0) { Vec3 h = dragon.at(5, 0, 2.6), t = dragon.at(-5.4, 0, 0.4); heads[0].setPos(h); heads[1].setPos(t); }
        if (chain == null || chain.isRemoved()) chain = prop(BossEntities.CHAIN, stake, 0).target(dragon); chain.size((float) (Math.max(leash(), Math.hypot(dragon.getX() - stake.x, dragon.getZ() - stake.z)) + 1.2));
        double pull = Math.hypot(dragon.getX() - stake.x, dragon.getZ() - stake.z) / leash(); if (pull > 0.96 && time % 34 == 0 && dragon.loop().equals("walk")) { sound(BossSounds.CHAIN, dragon.position().lerp(stake, 0.5), 0.9f, 1.1f); dots(ParticleTypes.CRIT, stake.add(0, 0.6, 0), 6, 0.2, 0.2); }
        if (state != State.FIGHT) return; roasts();
        if (time % 10 == 0) dots(ParticleTypes.WAX_ON, nest.add(0, 0.8, 0), 3, 0.3, 0);
        for (ServerPlayer p : active()) {
            double d = p.position().distanceTo(nest); boolean rides = p.isPassenger();
            if (phase == 3 && (rides && d < 4.2 || !rides && d < 1.8 && phaseTime > 1200)) { taken(p); return; }
            if (phase == 3 && !rides && d < 4 && time % 20 == 0) { drain(p, 3); hint(p, "dragon_broom"); dots(ParticleTypes.FLAME, p.position(), 20, 0.6, 0.03); }
            if (phase < 3 && d < 2.4 && !doing().equals("snatched")) { stop(); snatched(p); return; }
        }
        if (phase == 3 && time % 8 == 0) for (int i = 0; i < 8; i++) { double a = Math.TAU * i / 8 + time * 0.01; dots(ParticleTypes.FLAME, nest.add(Math.cos(a) * 3, 0.2, Math.sin(a) * 3), 3, 0.25, 0.01); }
    }
    /** The hand was on it. The first time the chain gives, the second time it takes the egg back. */
    private void snatched(ServerPlayer p) {
        baitLeft = 0; if (bait != null) { bait.discard(); bait = null; } hazards.clear(); int n = phase; say(n == 1 ? "chain" : "close", "hooch", "afraid"); sound(BossSounds.CHAIN, stake, 2, 0.7f); rest(90); dragon.loop("idle"); tell(Tell.STEP, nest, GUST); Vec3 from = dragon.position(), to = new Vec3(nest.x + 3, mid.y, nest.z + 8); dragon.act("gust"); Fx.shake(level, nest, 0.8f, 40);
        act("snatched", 60, t -> { dragon.face(p.position(), 12); if (t <= GUST) { double k = t / (double) GUST; Vec3 v = from.lerp(to, k * k * (3 - 2 * k)); dragon.setPos(v.x, mid.y + Math.sin(k * Math.PI) * Math.min(4, from.distanceTo(to) * 0.3), v.z); } if (t == GUST || t == GUST + 10 || t == GUST + 20) { blowAway(1.5, 24); if (t == GUST) for (ServerPlayer q : within(nest, 9, 6)) hurt(q, 4, dragon.position()); } if (t == 60) after(1, () -> phase(n + 1)); });
    }
    private void taken(ServerPlayer p) {
        egg.discard(); SagaEvents.happened(p, "dragon.egg_taken"); dots(ParticleTypes.WAX_ON, nest.add(0, 1, 0), 50, 0.6, 0.4); sound(BossSounds.SILVER, nest, 2, 1.3f); hp = 0; won(120); dragon.loop("idle"); dragon.act("roar"); sound(BossSounds.DRAGON_ROAR, dragon.position(), 3, 0.8f); after(40, () -> say("won", "hooch", "warm")); after(70, () -> { dragon.loop("eat"); });
    }
    // ---------- roasts
    private void roasts() {
        for (ServerPlayer p : active()) {
            Integer since = carries.get(p.getUUID());
            if (since == null) { for (Prop r : roasts) if (!r.isRemoved() && r != bait && r.distanceTo(p) < 1.7) { r.discard(); carries.put(p.getUUID(), time); hint(p, "dragon_throw"); sound(BossSounds.SPIT, p.position(), 0.5f, 1.4f); break; } }
            else if (p.isSwinging() && time - since > 8 || cast(p, 1, "depulso", "flipendo")) {
                carries.remove(p.getUUID()); Vec3 v = p.getLookAngle(), to = p.position().add(v.x * 13, 0, v.z * 13); to = new Vec3(to.x, mid.y, to.z); Prop r = prop(BossEntities.ROAST, p.getEyePosition(), p.getYRot()); r.spin = 14; Vec3 at = to; sound(BossSounds.WHOOSH, p.position(), 0.8f, 1.3f);
                r.toss(to, 18, 0.05, x -> { if (bait != null) bait.discard(); bait = x; baitLeft = alone() ? 240 : 160; if (!doing().equals("snatched")) { stop(); dragon.stopAct(); } sound(BossSounds.DRAGON_ROAR, dragon.position(), 1.2f, 1.4f); goal(at, 1.4, 30); });
            } else if (time % 40 == 0) hint(p, "dragon_throw");
        }
        if (baitLeft <= 0 || bait == null || !doing().isEmpty()) return; double d = Math.hypot(bait.getX() - dragon.getX(), bait.getZ() - dragon.getZ());
        Vec3 o = bait.position().subtract(stake); if (Math.hypot(o.x, o.z) > leash() + 6) { baitLeft = 0; hint("dragon_far"); return; }
        if (d > 6.2) go(bait.position(), 0.24, 6); else { dragon.loop("eat"); dragon.face(bait.position(), 6); if (time % 16 == 0) { sound(BossSounds.SPIT, bait.position(), 0.9f, 0.6f); dots(new DustParticleOptions(0x8A4A2A, 1.4f), bait.position().add(0, 0.3, 0), 6, 0.3, 0); } } if (--baitLeft <= 0) { bait.discard(); bait = null; dragon.loop("idle"); rest(20); }
    }

    // ---------- blows
    private void fire(ServerPlayer p) {
        dragon.loop("idle"); dragon.act("fire"); sound(BossSounds.INHALE, dragon.position(), 2, 1); tell(Tell.STEP, dragon.position(), FIRE); Mark m = mark(Mark.Shape.CONE, dragon.at(3, 0, 0), REACH, HALF, dragon.getYRot(), FIRE, 0xFFF07A1E); Set<UUID> hit = new HashSet<>(); Set<Integer> charred = new HashSet<>();
        act("fire", FIRE_END, t -> {
            dragon.face(p.position(), t < FIRE - 6 ? 4 : t < FIRE_STOP ? 0.9f : 0); Vec3 mouth = dragon.at(7.5, 0, 2.8); if (t < FIRE) { m.yaw(dragon.getYRot()); if (t % 3 == 0) dots(ParticleTypes.SMALL_FLAME, mouth, (t / 5) + 1, 0.2, 0.02); return; }
            if (t >= FIRE_STOP) return; if (t == FIRE || t == FIRE + 18) sound(BossSounds.FIRE, mouth, 2.4f, 1); Vec3 f = dragon.forward();
            // the jet itself belongs to the model (28 lumps of fire, whatever the number of players); here only sparks in it, and fire that runs along the ground
            for (int i = 0; i < 3; i++) { double a = Math.toRadians((random.nextDouble() - 0.5) * 2 * HALF * 0.8); Vec3 v = f.yRot((float) a).add(0, -0.08 + random.nextDouble() * 0.1, 0); level.sendParticles(ParticleTypes.FLAME, mouth.x, mouth.y, mouth.z, 0, v.x, v.y, v.z, 0.9 + random.nextDouble() * 0.5); }
            if (t > FIRE + 6) for (int i = 0; i < 4; i++) { double a = Math.toRadians((random.nextDouble() - 0.5) * 2 * HALF), r = 5 + random.nextDouble() * (REACH - 3); Vec3 v = dragon.at(3, 0, 0).add(f.yRot((float) a).scale(r)); level.sendParticles(i == 0 ? ParticleTypes.LAVA : ParticleTypes.FLAME, v.x, mid.y + 0.1, v.z, i == 0 ? 1 : 3, 0.4, 0.05, 0.4, 0.02); }
            if (t % 3 != 0) return; Vec3 b = dragon.at(3, 0, 0);
            for (ServerPlayer q : active()) if (!hit.contains(q.getUUID()) && Rules.inCone(q.getX() - b.x, q.getZ() - b.z, dragon.getYRot(), REACH, HALF) && q.getY() < mid.y + 7 && sees(mouth, q.position().add(0, 0.9, 0))) { hit.add(q.getUUID()); if (shielded(q, mouth)) sound(BossSounds.RETURN, q.position(), 1, 0.7f); else { hurt(q, 7, mouth); q.igniteForSeconds(2); } }
            for (int i = 0; i < rocks.size(); i++) { Vec3 r = center(rocks.get(i)).add(-0.5, 1.5, -2); if (Rules.inCone(r.x - b.x, r.z - b.z, dragon.getYRot(), REACH, HALF - 4) && charred.add(i)) burn(i); }
        });
    }
    private void burn(int i) {
        BlockPos b = rocks.get(i); int n = ++burnt[i]; Vec3 c = center(b).add(-0.5, 1.5, -2); if (n > 2) return; if (n == 2) { sound(BossSounds.CRASH, c, 1.8f, 0.7f); Fx.burst(level, "rubble", c, 0xFF4A4038, 3); debris(c, Blocks.COBBLED_DEEPSLATE.defaultBlockState(), 120, 1.4); }
        for (int x = -3; x <= 2; x++) for (int z = -5; z <= 0; z++) for (int y = 0; y <= 6; y++) { BlockPos q = b.offset(x, y, z); var s = level.getBlockState(q); if (s.isAir()) continue; if (n == 2) change(q, Blocks.AIR.defaultBlockState()); else if (s.isCollisionShapeFullBlock(level, q)) change(q, (random.nextInt(4) == 0 ? Blocks.MAGMA_BLOCK : Blocks.BLACKSTONE).defaultBlockState()); }
    }
    private void tail() {
        dragon.loop("idle"); dragon.act("tail"); tell(Tell.STEP, dragon.position(), TAIL); mark(Mark.Shape.CONE, dragon.position(), 10.5, 75, dragon.getYRot() + 180, TAIL, Tell.STEP.color); Set<UUID> hit = new HashSet<>();
        act("tail", TAIL_END, t -> { if (t == TAIL) sound(BossSounds.WHOOSH, dragon.at(-5, 0, 1), 2, 0.6f); if (t >= TAIL && t < TAIL + 5) for (ServerPlayer q : active()) if (Rules.inCone(q.getX() - dragon.getX(), q.getZ() - dragon.getZ(), dragon.getYRot() + 180, 10.5, 75) && q.getY() < mid.y + 1.4 && hit.add(q.getUUID()) && hurt(q, 6, dragon.position(), false)) shove(q, flat(dragon.position(), q.position()), 1.4, 0.5); });
    }
    private void blowAway(double force, double reach) { Vec3 c = dragon.position(); sound(BossSounds.WING, c, 2.4f, 0.8f); Fx.burst(level, "dust", c, 0xFFB9A67A, 5); dots(ParticleTypes.CLOUD, dragon.at(4, 0, 1), 40, 3, 0.25); for (ServerPlayer q : active()) if (q.distanceTo(dragon) < reach) { Vec3 w = flat(c, q.position()); if (q.getVehicle() != null) { q.getVehicle().setDeltaMovement(w.scale(force * 0.7)); q.getVehicle().needsSync = true; } else shove(q, w, force, 0.4); } }
    private void gust() { dragon.loop("idle"); dragon.act("gust"); tell(Tell.STEP, dragon.position(), GUST); mark(Mark.Shape.CONE, dragon.position(), 14, 70, dragon.getYRot(), GUST, 0xFFB9C6D6); act("gust", GUST_END, t -> { if (t == GUST || t == GUST + 10 || t == GUST + 20) { blowAway(0.9, 14); if (t == GUST) for (ServerPlayer q : active()) if (q.distanceTo(dragon) < 7) hurt(q, 3, dragon.position(), false); } }); }
    private void stamp() { dragon.loop("idle"); dragon.act("stamp"); Vec3 at = dragon.at(3.2, 0, 0); tell(Tell.STEP, at, STAMP); mark(Mark.Shape.CIRCLE, at, 4.2, 0, 0, STAMP, Tell.STEP.color); act("stamp", STAMP_END, t -> { if (t == STAMP) { sound(BossSounds.SLAM, at, 2, 0.7f); Fx.burst(level, "shockring", at, 0xFF8A7A62, 4); Fx.shake(level, at, 0.8f, 26); debris(at.add(0, 0.2, 0), Blocks.COARSE_DIRT.defaultBlockState(), 80, 2.2); for (ServerPlayer q : within(at, 4.2, 0.8)) if (hurt(q, 5, at, false)) shove(q, flat(at, q.position()), 0.8, 0.5); } }); }

    /** Spells do not hurt it; they annoy it. Enough of them and it looks away for a moment. */
    @Override protected float blow(BossBody on, ServerPlayer by, Kind kind, String spell, float amount) {
        if (sulk > 0) return 0; annoyed += Math.min(8, amount); if (annoyed < 20 || !doing().isEmpty() || baitLeft > 0) return 0; annoyed = 0; sulk = 200; dragon.act("pain"); sound(BossSounds.DRAGON_ROAR, dragon.position(), 1.6f, 1.3f); rest(30); tell(Tell.OPEN, dragon.position(), 30); return 0;
    }
    @Override protected void stagger() { dragon.act("pain"); }
    @Override protected void beaten() {}
    /** Landed riders lose nothing: a broom that was only lent is taken from under them gently. */
    @Override protected void cleanup() { if (brooms) for (ServerPlayer p : players()) if (Lent.has(p) && p.getVehicle() instanceof BroomEntity) { p.stopRiding(); p.addEffect(quiet(net.minecraft.world.effect.MobEffects.SLOW_FALLING, 200, 0)); } }
}
