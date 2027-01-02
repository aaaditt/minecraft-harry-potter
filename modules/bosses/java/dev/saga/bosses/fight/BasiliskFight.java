package dev.saga.bosses.fight;

import dev.saga.bosses.BossSounds;
import dev.saga.bosses.Lent;
import dev.saga.bosses.entity.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Do not look at it; listen. First its eyes are the danger, then it hunts by sound. The one who stands in between receives the Sword. */
public final class BasiliskFight extends FightBase {
    static final int BITE = 18, BITE_END = 46, TAIL = 18, TAIL_END = 40, LUNGE = 26, STARE = 20;
    private enum Mood { BELOW, OUT, DIVE }
    private Snake snake; private Mood mood = Mood.BELOW; private int moodTime, pipe; private final List<Vec3> pipes = new ArrayList<>(); private List<BlockPos> pools = List.of();
    private final Map<UUID, Integer> stare = new HashMap<>(), stone = new HashMap<>(); private Vec3 heard; private int heardAt = -999; private boolean sword; private int swordClock; private double swing; private boolean diary, blinding;

    public BasiliskFight(ServerLevel l, List<ServerPlayer> p) { super(BossId.BASILISK, l, p, 180, BossEvent.BossBarColor.GREEN, BossEvent.BossBarOverlay.NOTCHED_10, BITE); }
    @Override protected Vec3 entrance() { return mid.add(0, 0, 18); }
    @Override protected void prepare() {
        pipes.clear(); for (BlockPos b : Markers.path("boss.basilisk.pipe")) pipes.add(new Vec3(b.getX() + 0.5, b.getY() + 0.9, b.getZ() + 0.5));
        if (pipes.isEmpty()) for (double a : new double[]{-22.5, 22.5, 45, 135, 157.5, 202.5}) pipes.add(mid.add(Math.cos(Math.toRadians(a)) * 26, 1, Math.sin(Math.toRadians(a)) * 26));
        pools = Markers.path("boss.basilisk.pool"); if (pools.isEmpty()) pools = List.of(new BlockPos(12, 29, -32), new BlockPos(-12, 29, -32), new BlockPos(12, 29, -8), new BlockPos(-12, 29, -8));
    }
    @Override protected List<Fx.CamKey> opening() {
        Vec3 statue = center(Markers.pos("boss.basilisk.statue", BossId.BASILISK.anchor)); sound(BossSounds.STONE, statue, 2, 0.5f); say("open", "riddle", "cold");
        return List.of(cam(mid.add(0, 2, 16), statue, 0), cam(mid.add(0, 2, 4), statue, 55), cam(mid.add(-6, 1.4, 2), pipes.get(0), 45));
    }
    @Override protected void begin(int n) {
        blinding = false; if (snake == null || snake.isRemoved()) { snake = snake(BossEntities.BASILISK, behind(0), yawIn(0), mid.y); boss = snake; }
        if (n == 1) { hint("basilisk_eyes"); dive(); } else { snake.flag(Snake.BLIND, true); sword = false; swordClock = 0; if (bird == null || bird.isRemoved()) { bird = prop(BossEntities.PHOENIX, perch(), 180).size(2.1f).loop("sit"); birdAt = time - 400; } if (mood == Mood.BELOW) rise(near()); }
    }
    @Override protected void restorePhase() { hp = max * (phase == 1 ? 1 : 0.6f); snake = null; stare.clear(); stone.clear(); mood = Mood.BELOW; }

    // ---------- coming and going
    private float yawIn(int i) { Vec3 d = flat(pipes.get(i), mid); return (float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90; }
    private Vec3 behind(int i) { return pipes.get(i).add(flat(mid, pipes.get(i)).scale(5)); }
    private int near() { ServerPlayer p = anyone(); int b = 0; double d = 1e9; for (int i = 0; i < pipes.size(); i++) { double x = p == null ? i : pipes.get(i).distanceToSqr(p.position()); if (x < d) { d = x; b = i; } } return b; }
    private void dive() { mood = Mood.BELOW; moodTime = 0; snake.flag(Snake.HIDDEN, true); int old = pipe; do pipe = random.nextInt(pipes.size()); while (pipe == old && pipes.size() > 1); snake.place(behind(pipe), yawIn(pipe), 0); if (alone()) Fx.reflect(level, snake, pools, 60); }
    private void rise(int i) { pipe = i; mood = Mood.OUT; moodTime = 0; snake.flag(Snake.HIDDEN, false); snake.place(behind(i).add(0, 0.2, 0), yawIn(i), 0); snake.loop("idle"); sound(BossSounds.SNAKE_ROAR, pipes.get(i), 2, 0.9f); Fx.burst(level, "water", pipes.get(i), 0xFF4FA9D6, 2); debris(pipes.get(i), Blocks.PRISMARINE.defaultBlockState(), 60, 1); Fx.shake(level, pipes.get(i), 0.5f, 24); Fx.reflect(level, snake, pools, 1200); }

    @Override protected void think() {
        if (phase == 1 && mood == Mood.BELOW) {
            Vec3 p = pipes.get(pipe); if (moodTime % 5 == 0) { dots(ParticleTypes.BUBBLE_POP, p, 12, 0.6, 0.05); dots(ParticleTypes.SPLASH, p, 14, 0.7, 0.1); } if (moodTime == 30) { sound(BossSounds.BUBBLES, p, 1.8f, 1); tell(Tell.STEP, p, 40); }
            if (moodTime > 72) rise(pipe); return;
        }
        ServerPlayer p = prey(); Vec3 to = phase == 2 ? heard : p == null ? null : p.position();
        if (mood == Mood.DIVE) { Vec3 q = pipes.get(pipe); snake.aimAt(q, 8); snake.swim(0.6, q.y, 0.2); if (snake.position().distanceTo(q) < 1.6 || moodTime > 160) { dive(); rest(20); } return; }
        if (to == null) { wander(); return; }
        double d = Math.hypot(to.x - snake.getX(), to.z - snake.getZ());
        if (phase == 1 && moodTime > 420) { mood = Mood.DIVE; moodTime = 0; pipe = nearPipe(snake.position()); return; }
        if (phaseTime > 400 && random.nextInt(300) == 0) { hesitate(); return; }
        if (phase == 2 && moodTime % 170 == 40) { spit(to); return; }
        // the tail strikes at whoever stands beside the body
        for (ServerPlayer q : active()) if (d > 6 && snake.near(q.position(), 12) < 2.6 && random.nextInt(20) == 0) { tail(q); return; }
        float left = snake.aimAt(new Vec3(to.x, snake.getY(), to.z), 5.5f); swing += 0.16; snake.aim(snake.yaw() + (float) Math.sin(swing) * 2.2f, 4); snake.swim((d > 12 ? 0.34 : 0.22) * pace, mid.y + 2.1, 0.1);
        if (left < 14 && d < 15 && d > 4 && random.nextInt(phase == 2 ? 14 : 22) == 0) { if (d > 8 || phase == 2) lunge(to); else bite(p); }
        if (time % 50 == 0) sound(BossSounds.HISS, snake.position(), 1.2f, 0.9f + random.nextFloat() * 0.2f);
    }
    private void wander() { swing += 0.12; Vec3 a = mid.add(Math.cos(time * 0.012) * 13, 0, Math.sin(time * 0.012) * 13); snake.aimAt(new Vec3(a.x, snake.getY(), a.z), 4); snake.swim(0.2, mid.y + 2.4 + Math.sin(time * 0.05) * 0.4, 0.08); if (time % 40 == 0) sound(BossSounds.HISS, snake.position(), 1, 1.2f); }
    private ServerPlayer prey() { return nearest(snake.position()); }
    private int nearPipe(Vec3 at) { int b = 0; for (int i = 1; i < pipes.size(); i++) if (pipes.get(i).distanceToSqr(at) < pipes.get(b).distanceToSqr(at)) b = i; return b; }

    // ---------- blows
    private void bite(ServerPlayer p) {
        if (p == null) return; snake.loop("open"); sound(BossSounds.HISS, snake.position(), 1.6f, 0.7f); tell(Tell.STEP, snake.position(), BITE); Vec3[] at = {p.position()}; Mark m = mark(Mark.Shape.CIRCLE, at[0], 1.9, 0, 0, BITE, Tell.STEP.color); boolean[] done = {false};
        act("bite", BITE_END, t -> {
            if (t < 10) { at[0] = new Vec3(p.getX(), mid.y, p.getZ()); m.setPos(at[0].x, at[0].y + 0.06, at[0].z); }
            if (t < BITE) { snake.aimAt(at[0], 9); snake.swim(-0.05, mid.y + 3.2, 0.14); }
            else if (t < BITE + 6) { Vec3 d = at[0].add(0, 0.8, 0).subtract(snake.position()); snake.aimAt(at[0], 40); if (d.length() > 1.4) snake.setPos(snake.position().add(d.scale(1 / Math.max(1., BITE + 6. - t)))); }
            if (t == BITE + 3) { snake.act("bite"); snake.loop("idle"); }
            if (t == BITE + 5 && !done[0]) { done[0] = true; sound(BossSounds.SLAM, at[0], 1.2f, 1.2f); Fx.burst(level, "dust", at[0], 0xFF8A8A7A, 1.6f); for (ServerPlayer q : within(at[0], 1.9, 2)) if (hurt(q, 7, snake.position(), false)) shove(q, snake.look(), 0.8, 0.35); }
            if (t > BITE + 24) snake.swim(-0.06, mid.y + 2.1, 0.12);
        });
    }
    /** Straight ahead until something stops it: lured into the mouth of a pipe or, blind, into the wall. */
    private void lunge(Vec3 to) {
        snake.loop("open"); sound(BossSounds.SNAKE_ROAR, snake.position(), 1.6f, 1.15f); tell(Tell.STEP, snake.position(), LUNGE); Mark m = mark(Mark.Shape.LINE, new Vec3(snake.getX(), mid.y, snake.getZ()), 24, 2.6, snake.yaw(), LUNGE, Tell.STEP.color); Set<UUID> struck = new HashSet<>();
        act("lunge", LUNGE + 40, t -> {
            if (t < LUNGE - 10) { ServerPlayer p = phase == 1 ? prey() : null; snake.aimAt(p != null ? new Vec3(p.getX(), snake.getY(), p.getZ()) : new Vec3(to.x, snake.getY(), to.z), 7); m.yaw(snake.yaw()); }
            if (t < LUNGE) { snake.swim(-0.09, mid.y + 1.6, 0.1); m.setPos(snake.getX(), mid.y + 0.06, snake.getZ()); return; }
            snake.aim(snake.yaw(), 0); snake.swim(1.05 * pace, mid.y + 0.9, 0.3); if (t % 4 == 0) debris(new Vec3(snake.getX(), mid.y + 0.2, snake.getZ()), Blocks.PRISMARINE_BRICKS.defaultBlockState(), 8, 0.8);
            for (ServerPlayer q : active()) if (q.position().distanceTo(snake.position().add(0, -0.8, 0)) < 2.1 && struck.add(q.getUUID()) && hurt(q, 7, snake.position().subtract(snake.look()), false)) shove(q, new Vec3(-snake.look().z, 0, snake.look().x), 0.9, 0.4);
            double r = Math.hypot(snake.getX() - mid.x, snake.getZ() - mid.z); int near = nearPipe(snake.position()); boolean mouth = pipes.get(near).distanceTo(snake.position()) < 3.4;
            if (r < 24.4 && !(mouth && r > 21)) return;
            stop(); sound(BossSounds.CRASH, snake.position(), 2, 0.6f); Fx.shake(level, snake.position(), 1, 30); Fx.burst(level, "rubble", snake.position(), 0xFF5A7A70, 2); debris(snake.position(), Blocks.PRISMARINE_BRICKS.defaultBlockState(), 90, 1.2); snake.act("pain"); snake.loop("stunned");
            if (phase == 1) { if (mouth) { deal(snake, null, Kind.PROP, "pipe", 20); if (state != State.FIGHT || phase != 1) return; open(40); rest(40); } else rest(26); }
            else { open(60); rest(60); if (!sword) hint("sword_soon"); }
            after(phase == 1 ? 40 : 60, () -> snake.loop("idle"));
        });
    }
    private void tail(ServerPlayer p) {
        Vec3 at = new Vec3(p.getX(), mid.y, p.getZ()); tell(Tell.STEP, at, TAIL); mark(Mark.Shape.CIRCLE, at, 2.6, 0, 0, TAIL, Tell.STEP.color);
        act("tail", TAIL_END, t -> { if (t < TAIL) snake.swim(0.1, mid.y + 2.4, 0.1); if (t == TAIL) { sound(BossSounds.WHOOSH, at, 1.3f, 0.7f); sound(BossSounds.SLAM, at, 1, 1.1f); Fx.burst(level, "dust", at, 0xFF7A8A80, 2); for (ServerPlayer q : within(at, 2.6, 1)) if (hurt(q, 5, at, false)) shove(q, flat(at, q.position()), 1.1, 0.4); } });
    }
    private void spit(Vec3 to) {
        snake.loop("open"); sound(BossSounds.HISS, snake.position(), 1.4f, 1.3f); tell(Tell.STEP, to, 20); Vec3 at = new Vec3(to.x, mid.y, to.z); mark(Mark.Shape.CIRCLE, at, 2.3, 0, 0, 20, 0xFF8FD14A);
        act("spit", 34, t -> { snake.aimAt(at, 8); if (t == 16) sound(BossSounds.SPIT, snake.position(), 1.3f, 1); if (t >= 16 && t < 20) { Vec3 a = snake.position().lerp(at, (t - 15) / 5.); dots(new DustParticleOptions(0x8FD14A, 2), a, 10, 0.2, 0); } if (t == 20) { pool(at, 2.3, 200, 2, 0xFF8FD14A); snake.loop("idle"); } });
    }

    // ---------- eyes and ears
    @Override protected void tick() {
        moodTime++; bird(); if (diary) { diary(); return; } if (state != State.FIGHT || snake == null) return;
        if (phase == 1) gaze(); else listen();
        for (Iterator<Map.Entry<UUID, Integer>> i = stone.entrySet().iterator(); i.hasNext(); ) { var e = i.next(); ServerPlayer p = level.getServer().getPlayerList().getPlayer(e.getKey()); if (p == null || time > e.getValue()) { i.remove(); continue; } p.setDeltaMovement(Vec3.ZERO); }
    }
    private void gaze() {
        if (mood != Mood.OUT) return; Vec3 eye = snake.position().add(snake.look().scale(1.2)).add(0, 0.5, 0);
        for (ServerPlayer p : active()) {
            Vec3 d = eye.subtract(p.getEyePosition()); double l = d.length(); boolean seen = l < 30 && !p.hasEffect(MobEffects.BLINDNESS) && p.getViewVector(1).dot(d.scale(1 / l)) > 0.93 && snake.look().dot(d.scale(-1 / l)) > 0.15 && sees(p.getEyePosition(), eye);
            int n = Mth.clamp(stare.getOrDefault(p.getUUID(), 0) + (seen ? 1 : -2), 0, 60); stare.put(p.getUUID(), n);
            if (n == 6) { sound(BossSounds.TELL_WARD, p.position(), 0.9f, 0.6f); hint(p, "look_away"); Fx.screen(p, "vision", 14); }
            if (n >= STARE && time > stone.getOrDefault(p.getUUID(), -999) + 100) {
                stone.put(p.getUUID(), time + 60); stare.put(p.getUUID(), -20); Fx.screen(p, "petrify", 60); p.addEffect(quiet(MobEffects.SLOWNESS, 60, 9)); p.addEffect(quiet(MobEffects.MINING_FATIGUE, 60, 3)); sound(BossSounds.STONE, p.position(), 1.2f, 1.4f); Fx.burst(level, "stone_creep", p.position(), 0xFF9AA0A8, 1);
            }
        }
        // from the dark pools it may be watched: a cold light runs over the basin nearest to it
        if (time % 10 == 0) for (BlockPos b : pools) if (b.closerToCenterThan(snake.position(), 16)) dots(new DustParticleOptions(0xF2D038, 0.8f), center(b).add((snake.getX() - b.getX()) * 0.12, 1.02, (snake.getZ() - b.getZ()) * 0.12), 3, 0.15, 0);
    }
    /** Steps, spells and jumps are heard. Who sneaks is not there. */
    private void listen() {
        for (ServerPlayer p : active()) {
            boolean loud = castAny(p, 4) || !p.isShiftKeyDown() && p.getKnownMovement().horizontalDistanceSqr() > 0.004 || p.isSwinging();
            if (loud && (heard == null || p.distanceTo(snake) < snake.position().distanceTo(heard) + 4 || time - heardAt > 20)) { heard = p.position(); heardAt = time; }
        }
        if (heard != null && time % 12 == 0) dots(ParticleTypes.SCULK_CHARGE_POP, heard.add(0, 0.2, 0), 4, 0.3, 0);
        if (heard != null && time - heardAt > 60) heard = null;
        if (!sword) offerSword();
    }
    private void offerSword() {
        swordClock++; ServerPlayer chosen = null; List<ServerPlayer> l = active(); if (l.isEmpty()) return;
        for (ServerPlayer p : l) for (ServerPlayer o : players()) if (o != p && o.position().distanceTo(p.position()) < 6) { Vec3 a = flat(p.position(), snake.position()), b = flat(p.position(), o.position()); if (a.dot(b) < -0.4 && p.distanceTo(snake) < 10) chosen = p; }
        if (chosen == null && alone() && l.get(0).distanceTo(snake) < 6 && swordClock > 200) chosen = l.get(0);
        if (chosen == null && swordClock > 800) chosen = l.get(random.nextInt(l.size())); if (chosen != null && swordClock > 60) giveSword(chosen);
    }
    @Override protected void raised(ServerPlayer p) { if (phase == 2 && !sword) { ServerPlayer h = nearest(p.position().add(0.01, 0, 0)); for (ServerPlayer o : active()) if (o != p) h = o; if (h != null) giveSword(h); } }
    private void giveSword(ServerPlayer p) {
        sword = true; Vec3 a = p.position().add(0, 6, 0); sound(BossSounds.PHOENIX, a, 1.6f, 1); Fx.burst(level, "sun", a, 0xFFFFB84A, 2); for (int i = 0; i < 12; i++) dots(ParticleTypes.FLAME, a.add(0, -i * 0.45, 0), 5, 0.12, 0.01);
        boolean own = p.getInventory().hasAnyMatching(s -> s.is(SWORD.get())); if (!own) { ItemStack s = new ItemStack(SWORD.get()); if (!Lent.give(p, s)) { ItemStack old = p.getInventory().getItem(8); p.getInventory().setItem(8, Lent.of(new ItemStack(SWORD.get()))); Rewards.deliver(p, old); } }
        Dialogue.toast(p, word("sword_title"), word("sword_text"), "four_houses:godric_gryffindor_sword"); say("sword", "ottilie", "warm"); hint("sword");
    }
    private static net.minecraft.network.chat.Component word(String k) { return net.minecraft.network.chat.Component.translatable("bosses.hogwarts_saga.basilisk." + k); }
    @Override protected boolean sword(BossBody on, ServerPlayer p) {
        if (phase != 2 || !isOpen() || p.getAttackStrengthScale(0.5f) < 0.8f) return false;
        sound(BossSounds.HIT, p.position(), 1.4f, 0.6f); Fx.burst(level, "cut_strokes", on.position().add(0, 0.8, 0), 0xFFF2C14E, 1.4f); snake.act("pain"); deal(snake, p, Kind.PROP, "sword", 20); return true;
    }
    @Override protected float blow(BossBody on, ServerPlayer by, Kind kind, String spell, float amount) {
        if (snake.flag(Snake.HIDDEN)) return 0; if (blinding) { clang(on); return 0; }    // the phoenix comes once, however many blows land meanwhile
        // its hide turns simple bolts while it is unhurt, unless it is stunned
        if (phase == 1 && !isOpen() && (kind == Kind.BOLT || kind == Kind.SPELL && amount <= 2 && !spell.equals("diffindo"))) { clang(on); amount *= 0.35f; }
        if (phase == 1 && hp - amount <= max * 0.6f) { blinding = true; after(1, () -> { if (phase == 1) phoenix(); }); amount = Math.min(amount, Math.max(0.01f, hp - max * 0.6f)); }
        return amount;
    }
    /** Fire comes down out of the dark and takes its eyes. */
    private Prop bird, book; private int birdAt;
    private Vec3 perch() { return mid.add(-5.5, 0, 17); }
    /** The bird after its blow: up round the head of the snake, one wide circle under the roof, then down to the near end, where it sits and sings. */
    private void bird() {
        if (bird == null || bird.isRemoved()) return; int t = time - birdAt; if (t <= 90) return; Vec3 home = perch(); double a = (t - 90) * 0.045 + 1.2, k = Mth.clamp((t - 90) / 40., 0, 1), low = Mth.clamp((t - 210) / 50., 0, 1); low = low * low * (3 - 2 * low);
        if (low >= 1) { if (!bird.loop().equals("sit")) { bird.setPos(home); bird.setYRot(180); bird.needsSync = true; bird.loop("sit"); sound(BossSounds.PHOENIX, home, 1, 1.2f); } return; }
        Vec3 round = mid.add(Math.cos(a) * 11, 8.5 + Math.sin(a * 2), Math.sin(a) * 11), at = bird.position().lerp(round, 0.06 + 0.3 * k).lerp(home, low); bird.fly(at, 14); bird.loop(low > 0.75 ? "strike" : t % 60 < 26 ? "idle" : "glide"); if (t % 2 == 0) dots(ParticleTypes.SMALL_FLAME, at.add(0, 0.5, 0), 1, 0.15, 0.01);
    }
    private void phoenix() {
        hp = max * 0.6f; stop(); hazards.clear(); if (mood == Mood.BELOW) rise(near()); mood = Mood.OUT; snake.loop("idle"); say("phoenix", "ottilie", "warm"); sound(BossSounds.PHOENIX, mid.add(0, 10, 0), 2, 1); rest(110);
        bird = prop(BossEntities.PHOENIX, mid.add(12, 12, 0), 0).size(2.1f); birdAt = time;
        act("phoenix", 90, t -> {
            double k = t / 50.; Vec3 s = snake.position().add(0, 0.8, 0), a = t < 50 ? mid.add(Math.cos(k * 5) * 12 * (1 - k), 12 - 10 * k, Math.sin(k * 5) * 12 * (1 - k)).lerp(s, k * k) : s.add(Math.cos(t * 0.16) * Math.min(4.5, (t - 50) * 0.35), Math.min(6, (t - 50) * 0.22), Math.sin(t * 0.16) * Math.min(4.5, (t - 50) * 0.35));
            bird.fly(t < 50 ? a.add(0, 0.2, 0) : bird.position().lerp(a, 0.4), 30); bird.loop(t > 38 && t < 60 ? "strike" : "idle");
            dots(ParticleTypes.FLAME, bird.position().add(0, 0.5, 0), 3, 0.18, 0.01); dots(new DustParticleOptions(0xFFB84A, 1.4f), bird.position().add(0, 0.5, 0), 2, 0.2, 0); if (t % 6 == 0) dots(ParticleTypes.LAVA, a, 2, 0.2, 0);
            if (t == 50) { snake.act("blind"); snake.flag(Snake.BLIND, true); sound(BossSounds.SNAKE_ROAR, s, 2, 1.3f); Fx.burst(level, "sun", s, 0xFFFFD34D, 2); Fx.shake(level, s, 0.6f, 30); }
            if (t == 90) { hint("basilisk_ears"); after(1, () -> phase(2)); }
        });
    }
    // ---------- the end
    @Override protected void beaten() {
        won(rematch ? 90 : 700); snake.loop("idle"); snake.act("death"); sound(BossSounds.SNAKE_ROAR, snake.position(), 2, 0.7f); Fx.reflect(level, snake, pools, 0); after(36, () -> { sound(BossSounds.SLAM, snake.position(), 2, 0.5f); Fx.shake(level, snake.position(), 1, 40); });
        double y0 = snake.getY(); for (int i = 6; i < 36; i++) { int k = i; after(i, () -> snake.setPos(snake.getX(), Math.max(mid.y + 0.5, y0 - (k - 6) * 0.08), snake.getZ())); }
        if (!rematch) after(80, () -> { diary = true; moodTime = 0; say("fang", "ottilie", "stern"); hint("fang"); for (ServerPlayer p : players()) Dialogue.toast(p, word("fang_title"), word("fang_text"), "hogwarts_saga:basilisk_fang"); });
    }
    /** The fang goes into the diary: walk up to it. */
    private void diary() {
        Vec3 d = center(Markers.has("story.diary") ? Markers.path("story.diary").get(0) : new BlockPos(0, 30, 11)).add(0, 0.6, 0); if (time % 3 == 0) dots(ParticleTypes.SQUID_INK, d, 2, 0.15, 0.02); if (time % 20 == 0) { sound(BossSounds.HEART, d, 1, 1); goal(d.add(0, -0.6, 0), 1.6, 20); } if (book == null) book = prop(BossEntities.DIARY, d.add(0, -0.6, 0), 160);
        ServerPlayer p = nearest(d); if ((p == null || p.position().distanceTo(d) > 2.2) && moodTime < 560) return;
        diary = false; book.loop("awake"); for (int i = 1; i < 7; i++) after(i * 8, () -> { dots(ParticleTypes.SQUID_INK, d, 10, 0.25, 0.08); dots(new DustParticleOptions(0x0A0A12, 2f), d.add(0, 0.2, 0), 8, 0.5, 0); });
        sound(BossSounds.COLD_LAUGH, d, 1.6f, 1.5f); sound(BossSounds.AVADA, d, 1, 0.6f); Fx.burst(level, "relic_scream", d, 0xFF1B1B22, 2); Fx.shake(level, d, 0.8f, 20); dots(ParticleTypes.SQUID_INK, d, 80, 0.4, 0.25); dots(ParticleTypes.END_ROD, d, 40, 0.3, 0.2); say("diary", "riddle", "cold"); after(60, this::finish);
    }
    @Override protected void cleanup() { if (snake != null) Fx.reflect(level, snake, pools, 0); for (ServerPlayer p : players()) { p.removeEffect(MobEffects.MINING_FATIGUE); } }
}
