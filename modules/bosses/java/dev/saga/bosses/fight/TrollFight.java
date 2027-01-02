package dev.saga.bosses.fight;

import dev.saga.bosses.BossSounds;
import dev.saga.bosses.entity.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** Read a wind-up, use the room. Its own club, three chandeliers and four pillars do more to it than any wand. */
public final class TrollFight extends FightBase {
    static final int SLAM = 25, SLAM_END = 56, SWEEP = 21, SWEEP_TIME = 6, SWEEP_END = 48, THROW = 22, THROW_END = 40, HOVER = 40;
    private BossMob troll; private Prop club; private int clubAt, shout, thirst; private final List<Vec3> lights = new ArrayList<>(), pillars = new ArrayList<>(); private final List<BossPart> chains = new ArrayList<>(); private final int[] cuts = new int[3];
    private static final float[] PHASES = {1, 0.6f};

    public TrollFight(ServerLevel l, List<ServerPlayer> p) { super(BossId.TROLL, l, p, 120, BossEvent.BossBarColor.GREEN, BossEvent.BossBarOverlay.NOTCHED_10, SWEEP); }
    @Override protected Vec3 entrance() { return mid.add(8, 0, 0); }
    @Override protected boolean inside(Vec3 p, double more) { return Math.abs(p.x - mid.x) < 11.5 + more && Math.abs(p.z - mid.z) < 10.5 + more && Math.abs(p.y - mid.y) < 12; }
    @Override protected void prepare() { troll = mob(BossEntities.TROLL, mid.add(-6, 0, 0), -90); troll.flag(BossMob.ARMED, true); boss = troll; }
    @Override protected List<Fx.CamKey> opening() {
        sound(BossSounds.TROLL_ROAR, troll.position(), 2, 1); troll.act("roar"); say("open", "ottilie", "afraid"); Vec3 face = troll.position().add(0, 3, 0);
        return List.of(cam(mid.add(7, 1.2, 6), face, 0), cam(mid.add(1, 1, 3), face, 45), cam(mid.add(6, 2.2, 0), face, 40));
    }
    @Override protected void begin(int n) {
        if (troll == null || troll.isRemoved()) prepare(); troll.loop("idle"); troll.flag(BossMob.ARMED, true); troll.pace((float) pace); if (club != null && !club.isRemoved()) club.discard(); club = null; for (BossPart c : chains) if (c != null) c.discard(); hp = Math.min(hp, max * PHASES[n - 1]);
        lights.clear(); chains.clear(); pillars.clear(); BlockPos[] fallback = {new BlockPos(-40, 77, -50), new BlockPos(-45, 77, -44), new BlockPos(-35, 77, -44)}; List<BlockPos> found = Markers.path("boss.troll.chandelier");
        for (int i = 0; i < 3; i++) { Vec3 c = center(i < found.size() ? found.get(i) : fallback[i]); lights.add(c); chains.add(level.getBlockState(BlockPos.containing(c.add(0, 1, 0))).isAir() && level.getBlockState(BlockPos.containing(c)).isAir() ? null : part("chandelier", i, c.add(0, -1.2, 0), 2.6f, 3.4f)); cuts[i] = 0; }
        for (int x : new int[]{-6, 6}) for (int z : new int[]{-7, 5}) { Vec3 c = mid.add(x, 0, z); if (!level.getBlockState(BlockPos.containing(c.add(0, 1, 0))).isAir()) pillars.add(c); }
        if (n == 2) { troll.act("roar"); sound(BossSounds.TROLL_ROAR, troll.position(), 2, 0.85f); Fx.shake(level, troll.position(), 0.6f, 20); rest(50); say("angry", "ottilie", "afraid"); }
        hint(n == 1 ? "troll_club" : "troll_pillars");
    }
    @Override protected void restorePhase() { hp = max * PHASES[phase - 1]; troll = null; }

    @Override protected void think() {
        ServerPlayer p = nearest(troll.position()); if (p == null) return; double d = Math.hypot(p.getX() - troll.getX(), p.getZ() - troll.getZ());
        if (!troll.flag(BossMob.ARMED)) return;
        if (phase == 2 && d > 4.5 && random.nextInt(3) > 0 && sees(troll.getEyePosition(), p.getEyePosition())) { charge(p); return; }
        if (phaseTime > 300 && random.nextInt(4) == 0) hesitate(); if (d < 4.4) { if (random.nextInt(3) > 0) slam(p); else sweep(); return; }
        if (d > 6 && --thirst < 0 && random.nextInt(40) == 0) { thirst = 100; barrel(p); return; }
        troll.loop("walk"); troll.walk(p.position(), 0.17 * pace, 7); if (time % 14 == 0) { sound(BossSounds.STONE, troll.position(), 0.5f, 0.6f); Fx.shake(level, troll.position(), 0.12f, 9); }
    }
    @Override protected void tick() {
        // Ottilie sees when it stands right
        if (shout > 0) shout--;
        for (int i = 0; i < lights.size(); i++) if (chains.get(i) != null && !chains.get(i).isRemoved() && troll.position().distanceTo(new Vec3(lights.get(i).x, troll.getY(), lights.get(i).z)) < 2.4) {
            if (time % 6 == 0) dots(ParticleTypes.WAX_ON, lights.get(i).add(0, 1.6, 0), 4, 0.3, 0.1);
            if (shout == 0) { shout = 120; Dialogue.subtitle(players(), new Dialogue.Line(net.minecraft.network.chat.Component.translatable("bosses.hogwarts_saga.who.ottilie"), net.minecraft.network.chat.Component.translatable("bosses.hogwarts_saga.troll.now" + random.nextInt(3)), "afraid"), 40); tell(Tell.OPEN, lights.get(i), 40); }
        }
        if (club != null && !club.isRemoved()) { clubAt++; if (clubAt <= HOVER) { club.setPos(troll.getX(), troll.getY() + 5.2 + Math.sin(clubAt * 0.3) * 0.12, troll.getZ()); club.setYRot(clubAt * 3); club.needsSync = true; if (clubAt % 3 == 0) dots(ParticleTypes.END_ROD, club.position(), 2, 0.5, 0.01); if (clubAt == HOVER) drop(); } }
    }
    private void slam(ServerPlayer p) {
        troll.loop("idle"); troll.act("slam"); sound(BossSounds.TROLL_GRUNT, troll.position(), 1.3f, 0.9f); Vec3[] at = {null}; Mark[] m = {null}; boolean[] hit = {false}; List<ServerPlayer> stood = new ArrayList<>();
        act("slam", SLAM_END, t -> {
            if (t < 12) troll.face(p.position(), 9);
            if (t == 6) tell(Tell.STEP, troll.position(), SLAM - 6);
            if (t >= 10 && t < SLAM && t % 2 == 0) level.sendParticles(new net.minecraft.core.particles.BlockParticleOption(ParticleTypes.FALLING_DUST, Blocks.COARSE_DIRT.defaultBlockState()), troll.at(1, 2.2, 0).x, troll.getY() + 4.8, troll.at(1, 2.2, 0).z, 3, 0.4, 0.3, 0.4, 0);
            if (t < 12) { at[0] = troll.at(3.6, 0.8, 0); if (m[0] == null) m[0] = mark(Mark.Shape.CIRCLE, at[0], 2.3, 0, 0, SLAM, Tell.STEP.color); else m[0].setPos(at[0].x, at[0].y + 0.06, at[0].z); }
            if (t == 12) stood.addAll(within(at[0], 2.3, 1.6));
            if (t == SLAM) { for (ServerPlayer q : stood) if (active().contains(q) && !within(at[0], 2.3, 1.6).contains(q)) Skills.note(q, Subject.DEFENCE, "sidestep_slam"); sound(BossSounds.SLAM, at[0], 1.6f, 0.9f); Fx.burst(level, "shockring", at[0], 0xFF8A7A62, 2); Fx.shake(level, at[0], 0.7f, 18); debris(at[0].add(0, 0.2, 0), Blocks.TUFF_BRICKS.defaultBlockState(), 40, 1.2); for (ServerPlayer q : within(at[0], 2.3, 1.6)) if (hurt(q, 6, at[0], false)) { hit[0] = true; shove(q, flat(at[0], q.position()), 0.7, 0.35); } }
            if (t == SLAM_END) missed(hit[0]);
        });
    }
    private void sweep() {
        troll.loop("idle"); troll.act("sweep"); sound(BossSounds.TROLL_GRUNT, troll.position(), 1.2f, 1.1f); tell(Tell.STEP, troll.position(), SWEEP); mark(Mark.Shape.CONE, troll.position(), 4.8, 80, troll.getYRot(), SWEEP, Tell.STEP.color); List<ServerPlayer> struck = new ArrayList<>();
        act("sweep", SWEEP_END, t -> {
            if (t == SWEEP) sound(BossSounds.WHOOSH, troll.position().add(0, 1, 0), 1.4f, 0.8f);
            if (t >= SWEEP && t < SWEEP + SWEEP_TIME) for (ServerPlayer q : active()) if (!struck.contains(q) && Rules.inCone(q.getX() - troll.getX(), q.getZ() - troll.getZ(), troll.getYRot(), 4.8, 80) && q.getY() < troll.getY() + 1.1) { struck.add(q); if (hurt(q, 5, troll.position(), false)) shove(q, flat(troll.position(), q.position()), 1, 0.4); }
            if (t == SWEEP_END) missed(!struck.isEmpty());
        });
    }
    /** A single player gets a moment after every miss. */
    private void missed(boolean hit) { if (!hit && alone()) { troll.loop("stuck"); tell(Tell.OPEN, troll.position(), 30); rest(30); after(30, () -> { if (troll.flag(BossMob.ARMED)) troll.loop("idle"); }); } else rest(12); }
    private void barrel(ServerPlayer p) {
        troll.loop("idle"); troll.act("throw"); Prop[] b = {null};
        act("throw", THROW_END, t -> {
            troll.face(p.position(), t < THROW ? 8 : 0); if (t == 7) b[0] = prop(BossEntities.BARREL, troll.at(1, -1.4, 1), 0);
            if (b[0] != null && t > 7 && t < THROW) { Vec3 h = troll.at(0.2, -1.5, 1 + Math.min(1, (t - 7) / 9.) * 3.4); b[0].setPos(h.x, h.y, h.z); b[0].needsSync = true; }
            if (t == THROW && b[0] != null) { Vec3 to = new Vec3(p.getX(), mid.y, p.getZ()); int fly = Math.max(16, (int) (16 / pace)); mark(Mark.Shape.CIRCLE, to, 1.9, 0, 0, (int) (fly * pace), Tell.STEP.color); sound(BossSounds.TELL_STEP, to, 1.2f, 1.1f); b[0].spin = 23; sound(BossSounds.WHOOSH, troll.position(), 1, 1.1f);
                b[0].toss(to, fly, 0.05, x -> { sound(BossSounds.CRASH, to, 1.2f, 1); debris(to.add(0, 0.4, 0), Blocks.BARREL.defaultBlockState(), 50, 0.6); for (ServerPlayer q : within(to, 1.9, 1.6)) hurt(q, 4, to, false); x.discard(); }); }
        });
    }
    private void charge(ServerPlayer p) {
        troll.loop("idle"); troll.act("roar"); sound(BossSounds.TROLL_ROAR, troll.position(), 1.4f, 1.1f); tell(Tell.STEP, troll.position(), 24); Mark m = mark(Mark.Shape.LINE, troll.position(), 15, 2.4, troll.getYRot(), 24, Tell.STEP.color); List<ServerPlayer> struck = new ArrayList<>(); 
        act("charge", 64, t -> {
            if (t < 18) { troll.face(p.position(), 12); m.yaw(troll.getYRot()); } if (t == 23) { troll.stopAct(); troll.loop("charge"); } if (t < 24) return;
            Vec3 before = troll.position(), to = before.add(troll.forward().scale(3)); troll.walk(to, 0.52 * pace, 0); if (time % 5 == 0) { sound(BossSounds.STONE, before, 0.9f, 0.7f); Fx.shake(level, before, 0.25f, 12); }
            for (ServerPlayer q : active()) if (!struck.contains(q) && q.distanceTo(troll) < 2.4) { struck.add(q); if (hurt(q, 7, before, false)) shove(q, new Vec3(troll.forward().z, 0, -troll.forward().x), 0.9, 0.45); }
            boolean wall = t > 26 && troll.position().distanceTo(before) < 0.12 * pace; if (!wall && t < 64) return;
            Vec3 pillar = null; for (Vec3 c : pillars) if (Math.hypot(c.x - troll.getX(), c.z - troll.getZ()) < 4) pillar = c;
            sound(BossSounds.CRASH, troll.position(), 1.8f, 0.7f); Fx.shake(level, troll.position(), 0.9f, 24);
            if (wall && pillar != null) { fell(pillar); deal(troll, null, Kind.PROP, "pillar", 25); if (state != State.FIGHT) return; stuck(50); } else if (wall) stuck(24); else { troll.loop("idle"); rest(16); }
            stop();
        });
    }
    private void stuck(int ticks) { troll.loop("stuck"); open(ticks); rest(ticks); after(ticks, () -> { if (troll.flag(BossMob.ARMED)) troll.loop("idle"); }); }
    private void fell(Vec3 c) {
        pillars.remove(c); BlockPos b = BlockPos.containing(c); for (int y = 0; y < 7; y++) for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) { BlockPos q = b.offset(x, y, z); if (!level.getBlockState(q).isAir() && (y > 0 || random.nextInt(3) > 0)) change(q, Blocks.AIR.defaultBlockState()); }
        debris(c.add(0, 1.5, 0), Blocks.TUFF_BRICKS.defaultBlockState(), 160, 1.4); Fx.burst(level, "rubble", c.add(0, 1.5, 0), 0xFF6A6A62, 3); dots(ParticleTypes.CAMPFIRE_COSY_SMOKE, c.add(0, 1, 0), 14, 1.2, 0.02);
    }

    // ---------- club and chandeliers
    @Override protected void magic(ServerPlayer p, String spell, LivingEntity target, BlockPos block, boolean landed) {
        boolean lift = spell.equals("wingardium_leviosa"), cut = lift || spell.equals("diffindo") || spell.equals("reducto") || spell.equals("confringo") || spell.equals("depulso") || spell.equals("incendio");
        if (lift && troll.flag(BossMob.ARMED) && (doing().equals("slam") && doingTick() < SLAM || doing().equals("sweep") && doingTick() < SWEEP) && (target == troll || looksAt(p, troll.position().add(0, 3, 0), 22))) { lift(p); return; }
        if (cut) for (int i = 0; i < lights.size(); i++) { Vec3 c = lights.get(i); if (landed && block != null && center(block).distanceTo(c) < 4 || looksAt(p, c.add(0, 1.4, 0), 9) && sees(p.getEyePosition(), c.add(0, -0.6, 0))) { fall(i); return; } }
    }
    @Override protected void touched(BossPart part, ServerPlayer by, Kind kind, String spell) { if (part.what.equals("chandelier") && kind != Kind.MELEE && (cuts[part.index] += kind == Kind.SPELL ? 2 : 1) >= 2) fall(part.index); }
    private void lift(ServerPlayer p) {
        stop(); troll.stopAct(); troll.flag(BossMob.ARMED, false); troll.loop("reach"); club = prop(BossEntities.CLUB, troll.at(0, 0, 5), 0); clubAt = 0; sound(BossSounds.SILVER, club.position(), 0.8f, 1.4f); SagaEvents.happened(p, "troll.club_lifted"); say("club", "ottilie", "warm"); tell(Tell.OPEN, troll.position(), HOVER); rest(HOVER + 40);
    }
    private void drop() {
        club.drop(troll.getY() + 3.4, 0.09, c -> {
            sound(BossSounds.SLAM, troll.position(), 1.6f, 1.25f); Fx.burst(level, "shockring", c.position(), 0xFFF2C14E, 1.5f); troll.act("pain"); troll.loop("stuck"); deal(troll, null, Kind.PROP, "club", 30); if (state != State.FIGHT) return;
            c.toss(troll.at(1.8, 1.4, 0), 12, 0.06, x -> sound(BossSounds.CRASH, x.position(), 0.7f, 1.2f)); after(44, () -> { c.discard(); club = null; troll.flag(BossMob.ARMED, true); troll.loop("idle"); });
        });
    }
    private void fall(int i) {
        BossPart chain = chains.get(i); if (chain == null || chain.isRemoved()) return; chain.discard(); chains.set(i, null); Vec3 c = lights.get(i); BlockPos b = BlockPos.containing(c); sound(BossSounds.CHAIN, c, 1.6f, 1); Fx.burst(level, "cut_strokes", c.add(0, 2, 0), 0xFFF4F6FF, 1);
        for (int x = -3; x <= 3; x++) for (int z = -3; z <= 3; z++) for (int y = -2; y <= 4; y++) { BlockPos q = b.offset(x, y, z); var s = level.getBlockState(q); if (!s.isAir() && q.getY() < (int) mid.y + 9 && !(Math.abs(x) + Math.abs(z) > 1 && y > 2) && !s.isCollisionShapeFullBlock(level, q)) change(q, Blocks.AIR.defaultBlockState()); }
        Vec3 floor = new Vec3(c.x, mid.y, c.z); mark(Mark.Shape.CIRCLE, floor, 2.4, 0, 0, 12, Tell.STEP.color); Prop w = prop(BossEntities.CHANDELIER, c.add(0, -0.6, 0), 0);
        w.drop(mid.y, 0.075, x -> {
            sound(BossSounds.CRASH, floor, 2, 0.8f); Fx.shake(level, floor, 0.8f, 20); dots(ParticleTypes.FLAME, floor.add(0, 0.6, 0), 40, 1.2, 0.05); debris(floor.add(0, 0.5, 0), Blocks.IRON_BLOCK.defaultBlockState(), 60, 1.4);
            for (ServerPlayer q : within(floor, 2.4, 1.6)) hurt(q, 4, floor, false);
            if (Math.hypot(troll.getX() - floor.x, troll.getZ() - floor.z) < 3) { stop(); troll.act("pain"); deal(troll, null, Kind.PROP, "chandelier", 40); if (state == State.FIGHT && troll.flag(BossMob.ARMED)) stuck(50); }
            fade(x, 100);
        });
    }
    @Override protected void stagger() { troll.act("pain"); }
    @Override protected float blow(BossBody on, ServerPlayer by, Kind kind, String spell, float amount) {
        if (phase == 1 && hp - amount <= max * PHASES[1]) after(1, () -> { if (phase == 1) { hp = Math.min(hp, max * PHASES[1]); phase(2); } }); return amount;
    }
    @Override protected void beaten() {
        won(100); if (club != null && !club.isRemoved()) club.discard(); troll.flag(BossMob.ARMED, false); Prop c = prop(BossEntities.CLUB, troll.at(1.6, 1.2, 0), troll.getYRot()); c.tumble(mid.y - 0.1, 0.06, troll.at(0, 0.34, 0).subtract(troll.position())); after(9, () -> sound(BossSounds.SLAM, c.position(), 0.8f, 1.5f)); troll.loop("idle"); troll.act("death"); sound(BossSounds.TROLL_ROAR, troll.position(), 1.6f, 0.6f);
        after(50, () -> { sound(BossSounds.SLAM, troll.position(), 2, 0.6f); Fx.shake(level, troll.position(), 1, 26); dots(ParticleTypes.CAMPFIRE_COSY_SMOKE, troll.at(2, 0, 0.3), 30, 1.6, 0.03); }); after(70, () -> say("won", "ottilie", "warm"));
        Vec3 look = troll.at(1.5, 0, 1); if (!rematch) Fx.cinematic(players(), List.of(cam(troll.at(6, 4, 1.4), look.add(0, 1.4, 0), 0), cam(troll.at(7, 3, 2.4), look, 90)), () -> {});
    }
}
