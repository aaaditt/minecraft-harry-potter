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
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Be hunted, for once. First somebody who is not Ottilie, then something in the walls, then a coil. */
public final class NaginiFight extends FightBase {
    static final int STRIKE = 22, BITE = 18; static final float[] PHASES = {1, 1, 0.45f};
    private Snake snake; private final List<Vec3> holes = new ArrayList<>(); private Entity girl; private boolean known; private int hole, shout, lumos = -999, poisonUntil; private UUID poisoned; private ServerPlayer coiled; private int taps, coilAt; private boolean swung, dying, arrived; private int dyingAt;

    public NaginiFight(ServerLevel l, List<ServerPlayer> p) { super(BossId.NAGINI, l, p, 240, BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_10, BITE); }
    @Override protected Vec3 entrance() { return mid.add(0, 0, -5); }
    @Override protected boolean inside(Vec3 p, double more) { return Math.abs(p.x - mid.x) < 9.5 + more && Math.abs(p.z - mid.z) < 9.5 + more && p.y > mid.y - 4 && p.y < mid.y + 9 + more; }
    @Override protected void prepare() {
        holes.clear(); for (BlockPos b : Markers.path("boss.nagini.hole")) holes.add(center(b).add(0, 0.6, 0)); if (holes.isEmpty()) for (int[] h : new int[][]{{145, 263}, {153, 263}, {143, 275}, {157, 266}, {157, 273}, {148, 277}}) holes.add(new Vec3(h[0] + 0.5, 64.6, h[1] + 0.5));
        snake = snake(BossEntities.NAGINI, holes.get(0).add(0, -6, 0), 0, mid.y); snake.flag(Snake.HIDDEN, true); boss = snake;
        if (!rematch && phase == 1) { Npcs.place(level.getServer(), "ottilie", BlockPos.containing(mid.add(0, 0.1, 4)), 180); girl = Npcs.get(level.getServer(), "ottilie"); }
    }
    @Override protected List<Fx.CamKey> opening() { say("open", "ottilie", "warm"); return rematch ? List.of() : List.of(cam(mid.add(-5, 2.4, -5), mid.add(0, 1.2, 4), 0), cam(mid.add(-1, 1.6, 0), mid.add(0, 1.3, 4), 70)); }
    @Override protected void begin(int n) {
        coiled = null; dying = false; if (snake == null || snake.isRemoved()) prepare(); hp = Math.min(hp, max * PHASES[n - 1]);
        if (n == 1) { known = false; if (girl == null) after(1, () -> phase(2)); else hint("listen"); return; }
        if (n == 2) { known = true; if (arrived) { arrived = false; Npcs.hide(level.getServer(), "ottilie"); } vanish(); shout = alone() ? 700 : 900; hint("walls"); } else { say("coil", "voice", "cold"); hint("coil"); snake.flag(Snake.HIDDEN, false); snake.loop("idle"); int i = nearHole(anyone()); snake.place(holes.get(i), yaw(i), 0); }
    }
    @Override protected void restorePhase() { snake = null; hp = max * PHASES[phase - 1]; }
    private float yaw(int i) { Vec3 d = flat(holes.get(i), mid); return (float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90; }
    private int nearHole(ServerPlayer p) { int b = 0; double d = 1e9; for (int i = 0; i < holes.size(); i++) { double x = p == null ? i : holes.get(i).distanceToSqr(p.position()); if (x < d) { d = x; b = i; } } return b; }
    private void vanish() { snake.flag(Snake.HIDDEN, true); snake.setPos(holes.get(hole).add(0, -7, 0)); snake.loop("idle"); }

    // ---------- somebody who is not Ottilie
    @Override protected void tick() {
        if (state != State.FIGHT) return;
        if (phase == 1 && !known && girl != null) {
            Vec3 g = girl.position(); double sway = Math.sin(phaseTime * 0.12);
            // what is wrong: a winding track in the dust behind her, dust that no breath moves, and words that come before her mouth
            if (phaseTime % 5 == 0) dots(new DustParticleOptions(0x8A7A48, 1.2f), g.add(sway * 0.9, 0.08, 1.2 + phaseTime % 60 / 20.), 3, 0.08, 0); if (phaseTime % 70 == 30) sound(BossSounds.HISS, g, 0.5f, 1.6f);
            if (phaseTime == 60) say("closer1", "ottilie", "warm"); if (phaseTime == 180) say("closer2", "ottilie", "warm"); if (phaseTime == 300) say("closer3", "ottilie", "cold"); if (phaseTime == 240) hint("listen");
            ServerPlayer near = nearest(g); if (near != null && phaseTime > 30 && near.position().distanceTo(g) < 2.8) { reveal(near, false); return; } if (phaseTime > 520) reveal(null, false);
        }
        if (poisoned != null && time % 20 == 0) { ServerPlayer p = level.getServer().getPlayerList().getPlayer(poisoned); if (p == null || time > poisonUntil) poisoned = null; else { drain(p, 1); dots(new DustParticleOptions(0x8FD14A, 1.2f), p.position().add(0, 1, 0), 8, 0.3, 0); } }
        if (dying) { end(); return; } if (phase < 2) return;
        if (--shout == 0) { arrive(); shout = alone() ? 400 : 440; say("shout" + random.nextInt(3), "ottilie", "stern"); sound(BossSounds.WALL, mid.add(0, 4, 8), 1, 1.6f); flinch(40); }
        coil();
    }
    private void reveal(ServerPlayer bitten, boolean seen) {
        if (known) return; known = true; Vec3 g = girl == null ? mid : girl.position(); Npcs.hide(level.getServer(), "ottilie"); girl = null; Fx.burst(level, "smoke_apparate", g.add(0, 0.8, 0), 0xFF5A3A5C, 1.4f); sound(BossSounds.SNAKE_ROAR, g, 1.4f, 1.3f); snake.flag(Snake.HIDDEN, false); snake.place(g.add(0, 1.2, 0), 180, 0); snake.loop("open");
        if (seen) { say("seen", "voice", "cold"); snake.act("pain"); open(80); rest(80); } else { rest(40); if (bitten != null) { snake.act("bite"); snake.aimAt(bitten.position(), 360); if (hurt(bitten, 6, g, false)) poison(bitten); } }
        after(seen ? 80 : 40, () -> after(1, () -> phase(2)));
    }
    private void poison(ServerPlayer p) { poisoned = p.getUUID(); poisonUntil = time + 62; }
    @Override protected void magic(ServerPlayer p, String spell, LivingEntity target, BlockPos block, boolean landed) {
        if (phase == 1 && !known && girl != null) { if (target == girl || spell.equals("revelio") || !landed && looksAt(p, girl.position().add(0, 1, 0), 9)) reveal(null, true); return; }
        if (coiled == p && spell.equals("relashio")) { release(true); return; }
        if (spell.startsWith("lumos") && phase > 1 && time - lumos > 400 && p.distanceTo(snake) < 9 && !snake.flag(Snake.HIDDEN)) { lumos = time; Fx.burst(level, "sun", p.getEyePosition().add(p.getLookAngle()), 0xFFFFF2C8, 1); flinch(36); }
    }
    private void flinch(int ticks) { if (dying || phase < 2) return; if (coiled != null) release(false); stop(); if (snake.flag(Snake.HIDDEN)) { Vec3 h = holes.get(hole); snake.flag(Snake.HIDDEN, false); snake.place(h, yaw(hole), 0); snake.setPos(h.add(flat(h, mid).scale(2.4))); } snake.act("pain"); snake.loop("stunned"); open(ticks); rest(ticks); after(ticks, () -> { if (!dying) snake.loop("idle"); }); }

    // ---------- in the walls
    @Override protected void think() {
        if (phase == 1) return; ServerPlayer p = anyone(); if (p == null) return; if (phase == 2) { if (snake.flag(Snake.HIDDEN)) strike(p); else back(); return; }
        ServerPlayer q = nearest(snake.position()); if (q == null) return; double d = Math.hypot(q.getX() - snake.getX(), q.getZ() - snake.getZ()); if (phaseTime > 200 && random.nextInt(260) == 0) { hesitate(); return; }
        float left = snake.aimAt(new Vec3(q.getX(), snake.getY(), q.getZ()), 7); snake.aim(snake.yaw() + (float) Math.sin(time * 0.2) * 3, 0); keepInside(0.2 * pace, mid.y + 0.9);
        if (d < 5 && left < 20 && random.nextInt(16) == 0) { if (random.nextInt(5) < 3) bite(q); else wrap(q); } if (time % 40 == 0) sound(BossSounds.HISS, snake.position(), 0.9f, 1.3f);
    }
    private void keepInside(double speed, double h) { snake.swim(speed, h, 0.12); double x = Mth.clamp(snake.getX(), mid.x - 7.6, mid.x + 7.6), z = Mth.clamp(snake.getZ(), mid.z - 7.6, mid.z + 7.6); if (x != snake.getX() || z != snake.getZ()) snake.setPos(x, snake.getY(), z); }
    /** Light and dust fall out of one hole; then she comes out of it. */
    private void strike(ServerPlayer p) {
        int old = hole; for (int i = 0; i < 6 && (hole == old || holes.get(hole).distanceTo(p.position()) < 2.5); i++) hole = random.nextInt(holes.size()); Vec3 h = holes.get(hole); Vec3[] way = {flat(h, p.position())}; Mark m = mark(Mark.Shape.LINE, new Vec3(h.x, mid.y, h.z), 9, 1.7, 0, STRIKE, Tell.STEP.color); boolean[] hit = {false}; tell(Tell.STEP, h, STRIKE); sound(BossSounds.WALL, h, 1.4f, 1);
        act("strike", STRIKE + 58, t -> {
            if (t < STRIKE - 8) way[0] = flat(h, p.position()); float a = (float) Math.toDegrees(Math.atan2(way[0].z, way[0].x)) - 90;
            if (t < STRIKE) { m.yaw(a); if (t % 2 == 0) { debris(h, Blocks.SPRUCE_PLANKS.defaultBlockState(), 5, 0.3); dots(ParticleTypes.WAX_OFF, h, 2, 0.25, 0.02); } return; }
            if (t == STRIKE) { snake.flag(Snake.HIDDEN, false); snake.place(h.add(way[0].scale(-0.5)), a, 0); snake.act("bite"); sound(BossSounds.SNAKE_ROAR, h, 1, 1.6f); }
            if (t < STRIKE + 9) { snake.aim(a, 0); keepInside(0.95 * pace, mid.y + 0.8); if (!hit[0]) for (ServerPlayer q : active()) if (q.position().distanceTo(snake.position().add(0, -0.7, 0)) < 1.5) { hit[0] = true; if (hurt(q, 6, h, false)) { poison(q); shove(q, way[0], 0.5, 0.25); } } return; }
            // out in the open for a moment
            if (t == STRIKE + 9) { snake.loop("idle"); tell(Tell.OPEN, snake.position(), 40); } if (t > STRIKE + 12) { snake.aimAt(new Vec3(h.x, snake.getY(), h.z), 2.5f); snake.swim(0.03, mid.y + 0.7, 0.05); }
        });
    }
    private void back() { Vec3 h = holes.get(hole); int[] n = {0}; act("back", 70, t -> { snake.aimAt(h, 14); snake.swim(0.36, h.y, 0.1); if (Math.hypot(snake.getX() - h.x, snake.getZ() - h.z) < 0.7 || t == 70) { if (n[0]++ == 0) { stop(); vanish(); rest(26 + random.nextInt(24)); sound(BossSounds.WALL, h, 0.8f, 0.8f); } } }); }
    private void bite(ServerPlayer p) {
        snake.loop("open"); tell(Tell.STEP, snake.position(), BITE); Vec3[] at = {p.position()}; Mark m = mark(Mark.Shape.CIRCLE, at[0], 1.4, 0, 0, BITE, Tell.STEP.color); sound(BossSounds.HISS, snake.position(), 1.2f, 1);
        act("bite", BITE + 24, t -> { if (t < 9) { at[0] = new Vec3(p.getX(), mid.y, p.getZ()); m.setPos(at[0].x, at[0].y + 0.06, at[0].z); } if (t < BITE) { snake.aimAt(at[0], 12); keepInside(-0.05, mid.y + 1.9); } else if (t < BITE + 4) { Vec3 d = at[0].add(0, 0.6, 0).subtract(snake.position()); snake.setPos(snake.position().add(d.scale(0.4))); } if (t == BITE) snake.act("bite"); if (t == BITE + 3) { snake.loop("idle"); for (ServerPlayer q : within(at[0], 1.4, 2)) if (hurt(q, 6, snake.position(), false)) poison(q); } });
    }
    // ---------- the coil
    private void wrap(ServerPlayer p) {
        tell(Tell.STEP, snake.position(), 20); mark(Mark.Shape.RING, p.position(), 2.4, 1.5, 0, 20, 0xFFB03A5C); sound(BossSounds.HISS, snake.position(), 1.6f, 0.7f); Vec3 at = p.position();
        act("wrap", 34, t -> { if (t < 20) { snake.aimAt(at.add(0, 0.7, 0), 14); keepInside(0.16, mid.y + 0.6); return; } if (t == 20) { ServerPlayer q = nearest(at); if (q != null && q.position().distanceTo(at) < 2.4 && !shielded(q, snake.position())) { coiled = q; coilAt = time; taps = 0; swung = true; stop(); hint(q, "coil_you"); for (ServerPlayer o : players()) if (o != q) hint(o, "coil_friend"); sound(BossSounds.SNAKE_ROAR, at, 1.2f, 1.1f); } else { snake.loop("idle"); open(30); rest(30); stop(); } } });
    }
    private void coil() {
        if (coiled == null) return; ServerPlayer p = coiled; rest(4); if (kneels(p) || !p.isAlive() || p.level() != level) { release(false); return; } int t = time - coilAt; double a = t * 0.26, r = 1.15; Vec3 c = p.position(), h = c.add(Math.cos(a) * r, 0.5 + Math.min(1.5, t * 0.03), Math.sin(a) * r); snake.aim((float) Math.toDegrees(a), 0); snake.setPos(h); p.addEffect(quiet(MobEffects.SLOWNESS, 6, 9)); p.setDeltaMovement(0, Math.min(0, p.getDeltaMovement().y), 0);
        if (t % 20 == 10) { drain(p, 2); sound(BossSounds.CHAIN, c, 0.7f, 0.5f); Fx.screen(p, "vision", 22); } boolean s = p.isSwinging(); if (s && !swung) { taps++; dev.saga.bosses.Note.live(p, net.minecraft.network.chat.Component.translatable("bosses.hogwarts_saga.hint.taps", taps, 6)); } swung = s; if (taps >= 6) release(true); else if (t > 240) release(false);
    }
    private void release(boolean open) { ServerPlayer p = coiled; coiled = null; if (p != null) { p.removeEffect(MobEffects.SLOWNESS); Vec3 out = flat(p.position(), mid); snake.setPos(snake.position().add(out.scale(1.6))); } snake.act("pain"); if (open) { snake.loop("stunned"); open(50); rest(50); after(50, () -> { if (!dying) snake.loop("idle"); }); } else rest(20); }
    @Override protected float blow(BossBody on, ServerPlayer by, Kind kind, String spell, float amount) {
        if (dying || snake.flag(Snake.HIDDEN) || phase == 1 && known && !isOpen()) return 0; if (coiled != null && by != null && by != coiled) release(true);
        if (phase == 2 && hp - amount <= max * PHASES[2]) after(1, () -> { if (phase == 2) phase(3); }); return amount;
    }
    @Override protected boolean borrows() { return phase > 1 && !dying && coiled == null; }
    @Override protected void stagger() { snake.act("pain"); }

    // ---------- the Sword
    @Override protected void beaten() { if (dying) return; dying = true; dyingAt = time; hp = 0; if (coiled != null) release(false); stop(); lower(); snake.flag(Snake.HIDDEN, false); snake.loop("stunned"); hint("sever"); tell(Tell.OPEN, snake.position(), 200); }
    private void lower() { snake.setPos(Mth.clamp(snake.getX(), mid.x - 5, mid.x + 5), mid.y + 0.4, Mth.clamp(snake.getZ(), mid.z - 5, mid.z + 5)); }
    private void end() {
        rest(20); int t = time - dyingAt; if (t % 30 == 0) tell(Tell.OPEN, snake.position(), 30); if (t == 100) { boolean any = false; for (ServerPlayer p : players()) any |= p.getInventory().hasAnyMatching(s -> s.is(SWORD.get())); if (!any) for (ServerPlayer p : active()) { Lent.give(p, new ItemStack(SWORD.get())); Fx.burst(level, "sun", p.position().add(0, 2, 0), 0xFFFFB84A, 1); say("sword", "ottilie", "warm"); hint(p, "sever"); break; } } if (t > 900) severed(null);
    }
    @Override protected boolean sword(BossBody on, ServerPlayer p) { if (dying) { severed(p); return true; } if (isOpen() && p.getAttackStrengthScale(0.5f) > 0.8f) { Fx.burst(level, "cut_strokes", on.position(), 0xFFF2C14E, 1.2f); deal(snake, p, Kind.PROP, "sword", 12); return true; } return false; }
    private void severed(ServerPlayer p) {
        if (state != State.FIGHT) return; Vec3 s = snake.position(); won(rematch ? 80 : 170); if (p != null) SagaEvents.happened(p, "nagini.severed"); snake.act("death"); Fx.burst(level, "cut_strokes", s.add(0, 0.5, 0), 0xFFF4F6FF, 2); Fx.burst(level, "relic_scream", s, 0xFF1B1B22, 2); Fx.shake(level, s, 0.9f, 20); dots(ParticleTypes.SQUID_INK, s, 90, 0.5, 0.3); sound(BossSounds.SNAKE_ROAR, s, 2, 0.8f); sound(BossSounds.COLD_LAUGH, s, 1.2f, 1.6f);
        after(60, () -> say("line", "voice", "cold"));
    }
    /** The real one comes through the door, the first time she shouts, and stays. */
    private void arrive() { if (rematch || arrived) return; arrived = true; Vec3 at = mid.add(-6, 0.1, 0); Npcs.place(level.getServer(), "ottilie", BlockPos.containing(at), -90); Fx.burst(level, "dust", at, 0xFFD9D4E8, 1); }
    @Override protected void cleanup() { if (!victory && (arrived || girl != null)) Npcs.hide(level.getServer(), "ottilie"); for (ServerPlayer p : players()) p.removeEffect(MobEffects.SLOWNESS); }
}
