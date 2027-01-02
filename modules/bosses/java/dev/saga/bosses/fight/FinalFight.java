package dev.saga.bosses.fight;

import dev.saga.bosses.BossSounds;
import dev.saga.bosses.entity.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.BossEvent;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/**
 * The courtyard. A duel, then the school against him, then his anger, and at last a man who walks across stones with a wand that is not his.
 * Everything loud belongs to the first three parts; the fourth has only wind.
 */
public final class FinalFight extends FightBase {
    static final int CAST = 17, HEAVY = 26, AVADA = 27, CONJURE = 38, FLICK = 13, CHANGE = 25, KILL = 132; static final float[] PHASES = {1, 0.66f, 0.45f, 0.14f};
    private static final class Foe { BossMob body; float hp = 14; int busy; }
    private Gloom gloom;
    private BossMob he; private Snake fire; private float fireHp; private int doused, fountains, combo, curses, shield, shieldAt, stepped, stage4, stage4At, falls; private boolean up, saved, called, chosen; private final List<Foe> foes = new ArrayList<>(); private final List<BossMob> knights = new ArrayList<>(); private List<Vec3> wells = List.of(); private ServerPlayer rivalPlayer; private Mark aim; private int turnedAt = -9999, held, broke, strayAt, seenAt, struckAt;

    public FinalFight(ServerLevel l, List<ServerPlayer> p) { super(BossId.VOLDEMORT_FINAL, l, p, 420, BossEvent.BossBarColor.GREEN, BossEvent.BossBarOverlay.NOTCHED_20, CAST); }
    @Override protected Vec3 entrance() { return mid.add(0, 0, 13); }
    @Override protected void prepare() {
        he = mob(BossEntities.VOLDEMORT, mid.add(0, 0, -9), 0); boss = he; List<Vec3> w = new ArrayList<>(); for (BlockPos b : Markers.path("story.fountain")) w.add(center(b)); if (w.isEmpty()) { w.add(mid.add(-14, 0, 0)); w.add(mid.add(14, 0, 0)); } wells = w;
        if (!rematch) Npcs.place(level.getServer(), "crane", BlockPos.containing(mid.add(1, 0.1, 5)), 180); sky("battle", 60);
    }
    /** He says a name; somebody steps in front of it. */
    @Override protected List<Fx.CamKey> opening() {
        he.setInvisible(true); Vec3 h = he.position(); for (ServerPlayer p : players()) Fx.screen(p, "hush", 22);
        if (rematch) return List.of(cam(h.add(2.5, 0.7, 7), h.add(0, 1.6, 0), 0), cam(h.add(0.6, 1.1, 4), h.add(0, 2.1, 0), 56));
        return List.of(cam(h.add(1.5, 0.6, 9.5), h.add(0, 1.4, 0), 0), cam(h.add(0.9, 0.8, 6), h.add(0, 1.9, 0), 58), cam(h.add(0.5, 2.0, 2.6), h.add(0, 2.35, 0), 42), cam(mid.add(4, 1.4, 7.5), mid.add(1.3, 1.0, 4.5), 28), cam(mid.add(4, 1, 7.5), mid.add(1.5, 0.6, 5.5), 44));
    }
    @Override protected void intro(int t) {
        if (he == null) return; Vec3 to = mid.add(1.5, 1.1, 5.5);
        // first there is only smoke; it stands up, it has a face; then he unfolds out of it, and the head comes last
        if (t == 6) Fx.burst(level, "dark_arrival", he.position().add(0, 1.2, 0), 0xFF040406, 1); if (t == 32) { he.setInvisible(false); he.act("arrive"); dread(he, 1); } if (t == (rematch ? 40 : 84)) say("open", "voldemort", "cold");
        if (rematch) return; if (t == KILL - HEAVY) { he.act("heavy"); green(HEAVY); }
        if (t == KILL) { Vec3 from = wand(); sound(BossSounds.AVADA, from, 2, 1); beam(from, to, GREEN, 14); Fx.burst(level, "green_flash", to, GREEN, 1.6f); }
        if (t == KILL + 14) { Fx.burst(level, "dust", to.add(0, -1, 0), 0xFF8A8A7A, 1.4f); Npcs.hide(level.getServer(), "crane"); say("crane", "crane", "warm"); }
    }
    @Override protected void begin(int n) {
        if (he == null || he.isRemoved()) prepare(); if (!rematch) Npcs.hide(level.getServer(), "crane"); he.pace((float) pace); he.loop("idle"); he.flag(BossMob.WANDLESS, false); he.setInvisible(false); he.flag(BossMob.SPENT, n == 4); he.flag(BossMob.LIMP, false); if (n != 3) show(n); hp = Math.min(hp, max * PHASES[n - 1]); up = false; shield = 0; aim = null; combo = 0;
        if (gloom == null) gloom = new Gloom(level, mid, 40); gloom.share(players(), switch (n) { case 1 -> .4; case 2 -> .75; case 3 -> 1; default -> 0; });
        switch (n) {
            case 1 -> { hint("final_duel"); say("duel", "voldemort", "cold"); }
            case 2 -> { surge(); doused = fountains = 0; called = false; say("school", "voldemort", "cold"); conjure(); }
            case 3 -> { clearFoes(); say("anger", "voldemort", "stern"); hint("final_cover"); cover(); he.act("change"); for (ServerPlayer p : players()) Fx.screen(p, "hush", CHANGE); show(2); BossMob now = he; after(CHANGE, () -> { if (now.isRemoved()) return; show(3); surge(); sound(BossSounds.COLD_LAUGH, now.position(), 2, 0.8f); Fx.shake(level, now.position(), 0.8f, 40); }); sky("storm", 40); rest(56); }
            default -> { clearFoes(); hazards.clear(); Fx.burst(level, "dread_end", he.position().add(0, 1.2, 0), 0xFF040406, 1.2f); stage4 = 0; stage4At = time; falls = 0; music("wind"); sky("white", 100); for (ServerPlayer p : active()) p.heal(8); he.loop("still"); rest(60); }
        }
    }
    /** How he looks in a phase. The fourth is a thin man in a robe. */
    private void show(int n) { he.flag(BossMob.TORN, n == 2 || n == 3); he.flag(BossMob.CRACKED, n == 3); dread(he, n == 4 ? 0 : n); }
    private void surge() { Fx.burst(level, "dark_surge", he.position().add(0, 1.2, 0), 0xFF040406, phase == 3 ? 1.3f : 1); }
    @Override protected void restorePhase() { hp = max * PHASES[phase - 1]; he = null; fire = null; foes.clear(); knights.clear(); }
    private void clearFoes() { for (Foe f : foes) if (!f.body.isRemoved()) { Fx.burst(level, "smoke_apparate", f.body.position().add(0, 1, 0), 0xFF1B1B22, 1); f.body.discard(); } foes.clear(); if (fire != null) { fire.discard(); fire = null; } }

    // ---------- choosing
    @Override protected void think() {
        if (phase == 4) return; ServerPlayer p = anyone(); if (p == null) return; he.loop("idle");
        if (up) { he.face(p.position(), 9); if (time - seenAt > 80 || time - struckAt > 200) { seenAt = struckAt = time; smoke(p); return; } if (time - shieldAt > 280) nova(); else if (time % 30 == 0) quick(p); return; }
        if (++stepped >= (phase == 3 ? 3 : 4)) { stepped = 0; smoke(p); return; }
        if (phaseTime > 500 && random.nextInt(6) == 0) hesitate();
        combo++; if (phase == 3) { if (combo % 4 == 2) { avada(p); return; } if (combo % 7 == 5) { raise(); return; } if (combo % 3 == 0) { heavy(p); return; } triple(p); return; }
        if (phase == 2) { if (combo % 3 == 0) heavy(p); else triple(p); return; }
        if (combo % 5 == 4) raise(); else if (combo % 3 == 0) heavy(p); else triple(p);
    }
    @Override protected boolean borrows() { return phase < 4 && !up; }
    private Vec3 wand() { return he.at(1, 0.45, 1.75); }
    /** Every fourth curse knows whose wand it is. */
    private void loose(Curse c, ServerPlayer at) {
        if (++curses % 4 != 0 || !master(at)) return; Vec3 v = c.getDeltaMovement(); c.bend = new Vec3(-v.z, 0.01, v.x).scale(0.055); sound(BossSounds.SILVER, at.position(), 0.5f, 1.8f); dots(new DustParticleOptions(0xE6C45A, 1), c.position(), 8, 0.2, 0.05);
    }
    private boolean master(ServerPlayer p) { SagaState s = SagaState.get(p); return s.player(p).flag("wand_master") || alone() && s.flag("wand_master"); }
    private void triple(ServerPlayer p) {
        tell(Tell.STEP, he.position(), CAST); Mark[] m = {mark(Mark.Shape.CONE, he.position(), 13, 20, he.getYRot(), CAST, GREEN)}; he.act("cast"); act("triple", 58, t -> {
            if (t < 12 || t > 26 && t < 38) { he.face(p.position(), 14); m[0].yaw(he.getYRot()); } if (t == 24) { he.act("cast2"); m[0] = mark(Mark.Shape.CONE, he.position(), 13, 20, he.getYRot(), CAST, GREEN); }
            if (t == CAST || t == 24 + CAST && phase > 1) { sound(BossSounds.CURSE, wand(), 1.4f, 1); Vec3 a = wand(), d = p.position().add(0, 1, 0).subtract(a); for (int i = -1; i <= 1; i++) loose(curse(he, a, a.add(d.yRot(i * 0.22f)), 0.95, GREEN, 4, 1), p); } if (t > CAST + 6 && phase == 1) { stop(); rest(16); }
        });
    }
    /** One slow, large curse: the one to ward and send back. */
    private void heavy(ServerPlayer p) { he.act("heavy"); tell(Tell.WARD, he.position(), HEAVY); act("heavy", 44, t -> { he.face(p.position(), 9); if (t < HEAVY && t % 3 == 0) dots(new DustParticleOptions(0x5AA0F0, 1.6f), wand(), 5, 0.15, 0); if (t == HEAVY) { sound(BossSounds.CURSE, wand(), 1.8f, 0.7f); loose(curse(he, wand(), p.position().add(0, 1, 0), 0.75, 0xFF5AA0F0, 8, 2), p); } }); }
    private void quick(ServerPlayer p) { he.act("quick"); mark(Mark.Shape.LINE, he.position(), 16, 0.8, he.getYRot(), CAST, GREEN); after(ticks(CAST), () -> { if (state == State.FIGHT && !he.isRemoved() && !kneels(p)) { sound(BossSounds.CURSE, wand(), 1, 1.3f); loose(curse(he, wand(), p.position().add(0, 1, 0), 0.9, GREEN, 3, 0.8f), p); } }); }
    private void smoke(ServerPlayer p) {
        he.act("flick"); act("smoke", 24, t -> { if (t != FLICK) return; Vec3 old = he.position(); Fx.burst(level, "dark_step", old.add(0, 1.2, 0), 0xFF040406, 1); dots(ParticleTypes.LARGE_SMOKE, old.add(0, 1, 0), 40, 0.5, 0.06); double near = phase == 3 ? 6 : 9; for (int i = 0; i < 14; i++) { double a = random.nextDouble() * Math.TAU; Vec3 v = new Vec3(p.getX() + Math.cos(a) * near, mid.y, p.getZ() + Math.sin(a) * near); if (inside(v, -4) && (i > 9 || clear(v, p)) && level.noCollision(new AABB(v, v).inflate(0.45, 0, 0.45).expandTowards(0, 2.6, 0))) { he.snapTo(v.x, v.y, v.z, he.getYRot(), 0); break; } } he.needsSync = true; he.face(p.position(), 360); Fx.burst(level, "dark_step", he.position().add(0, 1.2, 0), 0xFF040406, 1); });
    }
    // ---------- shield
    /** Curses fly at the height of the chest: seeing somebody over the rubble is not enough. */
    private boolean clear(Vec3 from, ServerPlayer p) { return sees(from.add(0, 1.6, 0), p.getEyePosition()) && sees(from.add(0, 1, 0), p.position().add(0, 0.9, 0)); }
    private void raise() { up = true; seenAt = struckAt = time; shield = 8; shieldAt = time; he.loop("shield"); sound(BossSounds.SHIELD, he.position(), 1.6f, 1); Fx.attach(he, "shield", 300); hint("final_shield"); }
    private void nova() { shieldAt = time; Fx.attach(he, "shield", 320); tell(Tell.STEP, he.position(), 24); mark(Mark.Shape.CIRCLE, he.position(), 6, 0, 0, 24, GREEN); act("nova", 40, t -> { if (t == 10) he.act("conjure"); if (t == 24) { Vec3 c = he.position(); Fx.burst(level, "shockring", c, GREEN, 6); sound(BossSounds.SLAM, c, 1.6f, 1.2f); Fx.shake(level, c, 0.6f, 20); for (ServerPlayer q : within(c, 6, 1.2)) if (hurt(q, 5, c)) shove(q, flat(c, q.position()), 1.1, 0.4); } }); }
    @Override protected float blow(BossBody on, ServerPlayer by, Kind kind, String spell, float amount) {
        if (on == fire) { fireHp -= amount * (kind == Kind.MELEE ? 0.3f : 0.5f); if (fireHp <= 0) dead(false); return 0; }
        for (Foe f : foes) if (f.body == on) { f.hp -= amount; f.body.act("pain"); if (f.hp <= 0) fall(f, by); return 0; } if (on != he || knights.contains(on)) return 0;
        if (phase == 4) { disarm(by == null ? nearest(he.position()) : by, by == null ? "nameless" : spell, true); return 0; }
        if (up) { int n = kind == Kind.MELEE ? 0 : Rules.shield(kind == Kind.BOLT ? "bolt" : spell); if (n == 0) { clang(he); return 0; } shield -= n; struckAt = time; Fx.burst(level, "ward_return", he.at(1, 0, 1.5), GREEN, 0.8f); if (shield <= 0) shattered(); return 0; }
        if (phase == 2 && foes.stream().anyMatch(f -> f.hp > 0) && fire != null) amount *= 0.5f;
        float floor = phase < 4 ? max * PHASES[phase] : 0; if (hp - amount <= floor && phase < 4) { int n = phase; after(1, () -> { if (phase == n) phase(n + 1); }); amount = Math.max(0.01f, hp - floor); } else if (random.nextInt(4) == 0 && doing().isEmpty()) he.act("pain"); return amount;
    }
    private void shattered() { up = false; Fx.detach(he, "shield"); Fx.burst(level, "mirror_crack", he.position().add(0, 1.4, 0), GREEN, 2); Fx.shake(level, he.position(), 0.4f, 16); stop(); he.loop("stagger"); open(60); rest(60); after(60, () -> { if (phase < 4 && !up) he.loop("idle"); }); }
    @Override protected void stagger() { he.act("pain"); }

    // ---------- the school
    private void conjure() {
        he.act("conjure"); tell(Tell.STEP, he.position(), CONJURE); sound(BossSounds.INHALE, he.position(), 1.4f, 0.8f); rest(CONJURE + 30); Vec3 at = he.at(3, 0, 0);
        after(ticks(CONJURE), () -> { fire = snake(BossEntities.FIRE_SNAKE, at.add(0, 1, 0), he.getYRot(), mid.y); fireHp = Rules.health(60, players().size()); sound(BossSounds.FIRE, at, 2.4f, 0.8f); sound(BossSounds.SNAKE_ROAR, at, 2, 0.8f); Fx.burst(level, "explosion", at, 0xFFF07A1E, 2.4f); hint("final_fire"); });
        var kinds = List.of(BossEntities.DEATH_EATER, BossEntities.DEATH_EATER_1, BossEntities.DEATH_EATER_2);
        for (int i = 0; i < 3; i++) { double a = Math.toRadians(200 + i * 70); Vec3 v = mid.add(Math.cos(a) * 16, 0, Math.sin(a) * 16); int k = i; after(40 + i * 14, () -> { Foe f = new Foe(); f.body = mob(kinds.get(k), v, 0); f.hp = Rules.health(14, players().size()); f.busy = time + 30; foes.add(f); Fx.burst(level, "smoke_apparate", v.add(0, 1, 0), 0xFF1B1B22, 1.4f); }); }
        after(90, () -> { say("statues", "mcgonagall", "stern"); for (int i = -1; i <= 1; i += 2) { Vec3 v = mid.add(i * 7, 0, 13); BossMob n = mob(BossEntities.STONE_KNIGHT, v, 180); n.act("rise"); knights.add(n); sound(BossSounds.STONE, v, 2, 0.6f); Fx.burst(level, "rubble", v, 0xFF9AA0A8, 2); } });
    }
    @Override protected void fades(net.minecraft.world.entity.Entity e) { if (e instanceof BossMob) Fx.burst(level, "smoke_apparate", e.position().add(0, 0.6, 0), 0xFF1B1B22, 1); }
    private void fall(Foe f, ServerPlayer by) { if (f.body.isRemoved()) return; f.body.act("death"); BossMob b = f.body; f.hp = 0; foes.remove(f); fade(b, 34); if (by != null) SagaEvents.happened(by, "death_eater.stunned"); }
    private void dead(boolean fountain) {
        if (fire == null) return; Snake s = fire; fire = null; Vec3 at = s.position(); s.act("death"); sound(BossSounds.SPIT, at, 2, 0.5f); Fx.burst(level, "water", at, 0xFF9FD6F0, 3); for (int i = 0; i < s.chain.n; i += 2) dots(ParticleTypes.CAMPFIRE_COSY_SMOKE, new Vec3(s.chain.x[i], s.chain.y[i], s.chain.z[i]), 6, 0.4, 0.03); fade(s, 30);
        say("fire_out", "neville", "warm"); if (up) { up = false; Fx.detach(he, "shield"); he.loop("idle"); } if (phase == 2) { he.act("pain"); deal(he, null, Kind.PROP, "snake", 30); if (state == State.FIGHT && phase == 2) { open(60); rest(60); } }
    }
    private void burning() {
        if (fire == null) return; ServerPlayer p = nearest(fire.position()); if (p == null) return; double sway = Math.sin(time * 0.14) * 4; fire.aimAt(new Vec3(p.getX(), fire.getY(), p.getZ()), 3.4f); fire.aim(fire.yaw() + (float) sway, 0); fire.swim(0.2 * pace, mid.y + 1.4 + Math.sin(time * 0.1) * 0.4, 0.1);
        if (time % 2 == 0) { int i = random.nextInt(fire.chain.n); dots(ParticleTypes.FLAME, new Vec3(fire.chain.x[i], fire.chain.y[i] + 0.3, fire.chain.z[i]), 4, 0.3, 0.02); } if (time % 30 == 0) sound(BossSounds.FIRE, fire.position(), 0.8f, 0.9f);
        if (time % 14 == 0) for (ServerPlayer q : active()) if (fire.near(q.position().add(0, 0.7, 0), 0) < 1.5) { if (hurt(q, 4, fire.position())) shove(q, flat(fire.position(), q.position()), 0.6, 0.3); }
        for (Vec3 w : wells) { if (time % 20 == 0) goal(new Vec3(w.x, mid.y, w.z), 4.6, 20); if (Math.hypot(fire.getX() - w.x, fire.getZ() - w.z) < 4.4 && nearest(w) != null) { if (++fountains % 20 == 0) { sound(BossSounds.BUBBLES, w, 1.6f, 1); Fx.burst(level, "water", w.add(0, 1.4, 0), 0xFF9FD6F0, 2); } if (fountains >= 50) { dead(true); return; } } }
    }
    private void allies() {
        for (Foe f : List.copyOf(foes)) { if (f.hp <= 0 || time < f.busy) continue; ServerPlayer p = nearest(f.body.position()); if (p == null) continue; f.body.face(p.position(), 14); f.busy = time + 70 + random.nextInt(50); f.body.act("cast"); mark(Mark.Shape.LINE, f.body.position(), 18, 0.6, f.body.getYRot(), CAST, RED); after(ticks(CAST), () -> { if (f.hp > 0 && !f.body.isRemoved() && !kneels(p)) { Vec3 a = f.body.at(0.8, 0.4, 1.5); sound(BossSounds.CURSE, a, 0.8f, 1.3f); curse(f.body, a, p.position().add(0, 1, 0), 0.85, RED, 3, 0.8f); } }); }
        for (int i = 0; i < knights.size(); i++) { BossMob k = knights.get(i); if (k.isRemoved() || k.tickCount < 44) continue; Foe near = null; double b = 1e9; for (Foe f : foes) if (f.hp > 0 && f.body.distanceTo(k) < b) { b = f.body.distanceTo(k); near = f; } int beat = (time + i * 25) % 60;
            if (near == null) { k.loop("idle"); if (phase == 3) { Vec3 g = mid.add(i == 0 ? -6 : 6, 0, 3); if (k.position().distanceTo(g) > 0.6) { k.loop("walk"); k.walk(g, 0.1, 8); } else { k.loop("block"); k.face(he.position(), 10); } } continue; }
            if (b > 2.6) { k.loop("walk"); k.walk(near.body.position(), 0.13, 9); if ((time + i * 6) % 12 == 2) { debris(k.position(), Blocks.STONE.defaultBlockState(), 5, 0.3); dots(ParticleTypes.WHITE_ASH, k.position().add(0, 2, 0), 4, 0.45, 0); } } else { k.loop("idle"); k.face(near.body.position(), 12); Foe n = near; if (beat == 0) k.act("strike"); if (beat == 16) { sound(BossSounds.SLAM, n.body.position(), 0.9f, 1.3f); n.hp -= 5; n.body.act("pain"); if (n.hp <= 0) fall(n, null); } } }
        if (phase == 2 && phaseTime % 300 == 200) { String[] who = {"mcgonagall", "neville", "luna", "ottilie", "bram"}; int i = random.nextInt(who.length); say("call_" + who[i], who[i], "stern"); heal(); }
    }
    /** Somebody at the windows throws something useful. */
    private void heal() { ServerPlayer w = null; for (ServerPlayer p : active()) if (w == null || p.getHealth() < w.getHealth()) w = p; if (w != null && w.getHealth() < w.getMaxHealth()) { w.heal(5); Fx.burst(level, "heal", w.position().add(0, 1, 0), 0xFFFFE9B0, 1); } }
    @Override public boolean stops(AABB way) { for (BossMob k : knights) if (!k.isRemoved() && k.getBoundingBox().intersects(way)) { debris(k.position().add(0, 1.5, 0), Blocks.STONE_BRICKS.defaultBlockState(), 20, 0.4); return true; } return false; }

    // ---------- anger
    /** Pieces of the cloister come down: something to stand behind. */
    private void cover() { int[][] at = {{-8, -5}, {8, -5}, {-5, 7}, {6, 8}, {0, 1}}; for (int[] c : at) { BlockPos b = BlockPos.containing(mid.add(c[0], 0, c[1])); after(20 + random.nextInt(20), () -> { boolean free = true; AABB box = new AABB(b).expandTowards(1, 2, 1); for (ServerPlayer p : players()) free &= !p.getBoundingBox().inflate(0.4).intersects(box); if (!free || he.getBoundingBox().inflate(0.4).intersects(box)) return; for (int x = 0; x < 2; x++) for (int z = 0; z < 2; z++) for (int y = 0; y < 2 + random.nextInt(2); y++) if (level.getBlockState(b.offset(x, y, z)).canBeReplaced()) change(b.offset(x, y, z), (y == 0 ? Blocks.STONE_BRICKS : random.nextBoolean() ? Blocks.CRACKED_STONE_BRICKS : Blocks.STONE_BRICKS).defaultBlockState()); sound(BossSounds.CRASH, center(b), 1.2f, 0.9f); debris(center(b), Blocks.STONE_BRICKS.defaultBlockState(), 40, 0.9); }); } }
    private void avada(ServerPlayer p) {
        he.act("avada"); tell(Tell.STEP, he.position(), AVADA); sound(BossSounds.INHALE, he.position(), 2, 0.6f); aim = mark(Mark.Shape.LINE, he.position(), 34, 1.5, he.getYRot(), AVADA, 0xFF38FF6A); green(ticks(AVADA)); hint(p, "avada");
        act("avada", 52, t -> { if (t < AVADA - 10) { he.face(p.position(), 7); aim.yaw(he.getYRot()); } if (t < AVADA && t % 2 == 0) dots(new DustParticleOptions(0x38FF6A, 2), wand(), 6, 0.2, 0); if (t != AVADA) return; Vec3 a = wand(), f = he.forward(); sound(BossSounds.AVADA, a, 3, 1); Fx.shake(level, a, 0.5f, 30);
            double drop = (a.y - (p.getY() + 1)) / Math.max(3, Math.hypot(p.getX() - a.x, p.getZ() - a.z)); Vec3 to = a.add(f.x * 30, -Math.clamp(drop, -0.3, 0.4) * 30, f.z * 30); Curse c = curse(he, a, to, 1.7, 0xFF38FF6A, 1000, 2.4f); loose(c, p); c.onHit = this::killing; });
    }
    private void killing(Curse c, ServerPlayer p) {
        Vec3 from = c.position().subtract(c.getDeltaMovement().scale(3)); if (shielded(p, from) && p.hasEffect(net.minecraft.world.effect.MobEffects.RESISTANCE)) { Fx.burst(level, "ward_return", p.position().add(0, 1, 0), GREEN, 2); Skills.note(p, Subject.DEFENCE, "block_curse"); return; }
        // the friend you helped most, once
        if (alone() && !saved) { saved = true; SagaState s = SagaState.get(p); String who = s.flag("bram_forgiven") || s.flag("helped_bram") ? "bram" : "ottilie"; Fx.burst(level, "ward_return", p.position().add(0, 1, 0), 0xFFE6C45A, 2.4f); sound(BossSounds.SHIELD, p.position(), 1.6f, 1.2f); say("saved_" + who, who, "warm"); return; }
        Fx.burst(level, "green_flash", p.position().add(0, 1, 0), GREEN, 2); p.setInvulnerableTime(0); lower(p); hurt(p, 1000, from.add(p.getLookAngle().scale(-0.01)));
    }
    @Override protected void magic(ServerPlayer p, String spell, LivingEntity target, BlockPos block, boolean landed) {
        if (spell.equals("aguamenti") && fire != null && (landed && target instanceof BossBody || fire.near(p.getEyePosition().add(p.getLookAngle().scale(5)), 0) < 5)) { if (time - doused(p) > 15) { dousedAt.put(p.getUUID(), time); fire.act("pain"); Fx.burst(level, "water", fire.position(), 0xFF9FD6F0, 1.4f); if (++doused >= 3) dead(false); } }
        if (phase == 4 && spell.equals("expelliarmus") && (target == he || looksAt(p, he.position().add(0, 1.4, 0), 14) && p.distanceTo(he) < 20)) disarm(p, spell, landed);
    }
    private final Map<UUID, Integer> dousedAt = new HashMap<>(); private int doused(ServerPlayer p) { return dousedAt.getOrDefault(p.getUUID(), -999); }

    // ---------- every tick
    @Override protected void tick() {
        if (state != State.FIGHT || he == null) return;
        // behind the rubble nobody can hurt anybody: with no clear line for four seconds, or a shield nobody has hit for ten, he steps elsewhere
        if (time % 5 == 0) for (ServerPlayer p : active()) if (clear(he.position(), p)) seenAt = time;
        if (phase == 2 || phase == 3) { allies(); burning(); } if (phase == 4) alone4();
        if (phase == 1 || phase == 3) { if (doing().isEmpty() && time % 40 == 0 && !up && !isOpen()) { ServerPlayer p = nearest(he.position()); if (p != null && p.distanceTo(he) > 12) { he.loop("walk"); after(20, () -> { if (!up && phase < 4) he.loop("idle"); }); } } if (he.loop().equals("walk")) { ServerPlayer p = nearest(he.position()); if (p != null) he.walk(p.position(), 0.12, 8); } }
    }
    @Override public void turned(Curse c, ServerPlayer by) { if (phase == 4) { if (stage4 == 2) held(by); return; } if (time - turnedAt < 500) return; turnedAt = time; say("turned", "voldemort", "cold"); }

    /** No music, no smoke. Steps. */
    private void alone4() {
        int t = time - stage4At; ServerPlayer p = rivalPlayer != null && active().contains(rivalPlayer) ? rivalPlayer : null; if (p == null) { for (ServerPlayer q : active()) if (master(q)) p = q; if (p == null) p = nearest(he.position()); rivalPlayer = p; } if (p == null) return;
        switch (stage4) {
            case 0 -> { he.face(p.position(), 4); if (t == 20) sound(BossSounds.WIND, he.position(), 1.4f, 1); if (t == 40) say("man", "voldemort", "neutral"); if (t > 80) next(1); }
            case 1 -> { double d = he.position().distanceTo(p.position()); if (d > 6.5 && t < 260) { he.loop("stride"); he.walk(p.position(), 0.075, 5); if (t % 16 == 0) sound(BossSounds.STONE, he.position(), 0.25f, 1.6f); if (t % 60 == 30) sound(BossSounds.HEART, p.position(), 0.7f, 0.8f); } else { he.loop("beam"); he.face(p.position(), 360); next(2); ServerPlayer q = p; tell(Tell.WARD, he.position(), 24); sound(BossSounds.BEAM, he.position(), 2, 0.8f); held = broke = 0; strayAt = time + 50; if (active().size() > 1) for (ServerPlayer o : active()) if (o != q) hint(o, "final_friend"); struggle(q, he, BeamStruggle.Rules.FINAL, won -> wandTurns(q, won || held >= 3 && broke < 3)); } }
            case 2 -> { if (time >= strayAt) stray(p); if (t > 700) wandTurns(p, true); }
            case 3 -> { if (t % 20 == 0) { tell(Tell.OPEN, he.position(), 20); hint("disarm"); } if (t > (falls > 1 ? 400 : 200)) { falls++; he.loop("still"); say("again", "voldemort", "stern"); next(0); } }
            default -> {}
        }
    }
    /** The spells he let loose all night have not gone home. They want the one who cannot look round; the friend stands in between or wards. */
    private void stray(ServerPlayer p) {
        strayAt = time + 44; if (active().stream().noneMatch(q -> q != p)) return; double back = Math.atan2(p.getZ() - he.getZ(), p.getX() - he.getX());
        for (int i = 0; i < 12; i++) {
            double a = back + (random.nextDouble() - 0.5) * 3; Vec3 v = new Vec3(p.getX() + Math.cos(a) * 11, mid.y + 1.2, p.getZ() + Math.sin(a) * 11); if (!inside(v, -1) || !sees(v, p.getEyePosition())) continue;
            Vec3 d = flat(v, p.position()); mark(Mark.Shape.LINE, new Vec3(v.x, mid.y, v.z), 11, 0.7, (float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90, 20, PALE).sense(Mark.Sense.WARD); sound(BossSounds.TELL_WARD, v, 1.2f, 0.8f); dots(new DustParticleOptions(PALE & 0xFFFFFF, 1.8f), v, 20, 0.3, 0);
            after(20, () -> { if (stage4 != 2 || phase != 4 || kneels(p)) return; sound(BossSounds.CURSE, v, 0.9f, 1.4f); Curse c = curse(he, v, p.position().add(0, 1, 0), 0.5, PALE, 3, 0.9f); c.onHit = (x, q) -> strayed(x, q, p); }); return;
        }
    }
    private void strayed(Curse c, ServerPlayer q, ServerPlayer duellist) {
        if (stage4 != 2) return; if (q != duellist) { hurt(q, c.damage, c.position()); held(q); return; }
        Fx.burst(level, "hex_flash", q.position().add(0, 1, 0), PALE, 1); Fx.screen(q, "hurt_magic", 12); if (++broke >= 3) endStruggle(q, false);
    }
    private void held(ServerPlayer by) { held++; Fx.burst(level, "ward_return", by.position().add(0, 1, 0), 0xFFE6C45A, 1 + held * 0.3f); sound(BossSounds.SHIELD, by.position(), 1, 1 + held * 0.12f); if (held >= 3 && rivalPlayer != null) endStruggle(rivalPlayer, true); }
    private void next(int s) { stage4 = s; stage4At = time; }
    private void wandTurns(ServerPlayer p, boolean won) {
        if (stage4 != 2) return; if (!won) { he.loop("still"); if (falls++ < 1) { next(0); return; } }
        next(3); he.loop("stagger"); Fx.burst(level, "hex_flash", wand(), 0xFFE6C45A, 1.6f); for (int i = 0; i < 26; i++) { double a = i * 0.5; dots(new DustParticleOptions(0xE6C45A, 1.2f), wand().add(Math.cos(a) * i * 0.05, i * 0.05, Math.sin(a) * i * 0.05), 1, 0, 0); } say(master(p) ? "wand" : "wand_other", "voldemort", "afraid");
    }
    /** While he staggers: the charm that takes a wand and nothing else. After two failed chances any spell will do. */
    private void disarm(ServerPlayer p, String spell, boolean landed) {
        if (stage4 != 3 || p == null || state != State.FIGHT) return; if (!spell.equals("expelliarmus") && (falls < 2 || spell.isEmpty())) return; stage4 = 4; Vec3 a = wand(), b = p.getEyePosition().add(p.getLookAngle().scale(0.6)); he.flag(BossMob.WANDLESS, true); he.loop("still"); he.stopAct();
        for (int i = 0; i <= 30; i++) { double k = i / 30.; Vec3 v = a.lerp(b, k).add(0, Math.sin(k * Math.PI) * 3.4, 0); after(i, () -> { dots(ParticleTypes.END_ROD, v, 2, 0.02, 0); dots(new DustParticleOptions(0xD8CDB4, 0.9f), v, 2, 0.03, 0); }); }
        after(30, () -> sound(BossSounds.SILVER, b, 0.8f, 1.5f)); sound(BossSounds.WIND, he.position(), 1, 1.2f); hp = 0; rivalPlayer = p; after(56, this::beaten);
    }
    // ---------- the end
    @Override protected void beaten() {
        if (state != State.FIGHT || phase < 4) return; for (ServerPlayer p : players()) SagaEvents.happened(p, "boss.wand_taken"); won(rematch ? 120 : 1500); he.loop("still"); he.flag(BossMob.LIMP, true); he.act("death"); Vec3 h = he.position(), l = h.add(0, 0.5, 0);
        Fx.cinematic(players(), List.of(cam(h.add(he.forward().scale(4)).add(0, 1.6, 0), h.add(0, 1.6, 0), 0), cam(h.add(he.forward().scale(5)).add(1.6, 1.2, 0), l, 60), cam(h.add(1, 9, 1), l, 60)), () -> {});
        after(52, () -> { sound(BossSounds.HIT, h, 0.6f, 0.5f); Fx.burst(level, "dust", h, 0xFFB8B4A8, 1); }); if (rematch) return;
        after(130, () -> Dialogue.card(players(), Component.empty(), Component.empty())); after(190, () -> { sound(BossSounds.BELL, h.add(0, 6, 0), 2, 1); sky("dawn", 200); }); after(260, this::elder);
    }
    private void elder() {
        ServerPlayer p = rivalPlayer != null && players().contains(rivalPlayer) ? rivalPlayer : players().isEmpty() ? null : players().get(0); if (p == null || chosen) { finish(); return; }
        String k = "bosses.hogwarts_saga.voldemort_final."; Dialogue.open(p, null, new Dialogue.Script(List.of(new Dialogue.Line(Component.empty(), Component.translatable(k + "elder1"), "neutral"), new Dialogue.Line(Component.empty(), Component.translatable(k + "elder2"), "neutral")), List.of(Component.translatable(k + "keep"), Component.translatable(k + "break"), Component.translatable(k + "return"))), i -> choose(p, i));
    }
    private void choose(ServerPlayer p, int i) {
        if (chosen || state == State.OVER) return; chosen = true; i = Math.clamp(i, 0, 2); SagaState s = tale; String[] names = {"kept", "broken", "returned"}; s.setFlag("elder_wand." + names[i], true); s.setCounter("elder_wand", i + 1); for (ServerPlayer q : players()) SagaEvents.happened(q, "elder_wand.chosen");
        if (i == 0) Rewards.deliver(p, new ItemStack(BuiltInRegistries.ITEM.getValue(Identifier.parse("four_houses:elder_wand")))); else if (i == 1) { sound(BossSounds.CHAIN, p.position(), 0.8f, 1.8f); debris(p.getEyePosition().add(p.getLookAngle()), Blocks.STRIPPED_DARK_OAK_LOG.defaultBlockState(), 16, 0.1); } else Fx.burst(level, "sparkle", p.position().add(0, 1, 0), 0xFFF4F1E6, 1.4f);
        for (ServerPlayer q : players()) dev.saga.bosses.Note.show(q, Component.translatable("bosses.hogwarts_saga.voldemort_final." + names[i])); after(70, this::finish);
    }
    @Override protected void cleanup() { if (gloom != null) gloom.share(players(), 0); if (!chosen && state == State.OVER && phase == 4 && stage4 == 4 && !rematch && !aborted()) { chosen = true; tale.setFlag("elder_wand.returned", true); tale.setCounter("elder_wand", 3); } }
}
