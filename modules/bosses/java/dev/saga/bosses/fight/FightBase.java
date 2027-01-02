package dev.saga.bosses.fight;

import com.magicwizard.entity.SpellProjectileEntity;
import dev.saga.bosses.BossSounds;
import dev.saga.bosses.Lent;
import dev.saga.bosses.Music;
import dev.saga.bosses.Note;
import dev.saga.bosses.entity.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.effect.MobEffect;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.Consumer;
import java.util.function.IntConsumer;

/**
 * What all seven fights share: who takes part, phases, the kneeling, the arena's edge, tells, damage in both directions, borrowed things,
 * changed blocks and cleaning up. A fight adds `begin(phase)`, `think()` and what its blows do. Server thread only.
 */
public abstract class FightBase implements Bosses.Fight {
    protected enum State { INTRO, FIGHT, WIPE, OUTRO, OVER }
    /** What struck the boss. PROP: something of the room or the marked moment of a sword. */
    public enum Kind { SPELL, BOLT, MELEE, PROP }
    /** The three words of the language of tells: step aside, ward, open. */
    public enum Tell {
        STEP(Mark.Sense.STEP.color, BossEvent.BossBarColor.WHITE), WARD(Mark.Sense.WARD.color, BossEvent.BossBarColor.BLUE), OPEN(Mark.Sense.STRIKE.color, BossEvent.BossBarColor.YELLOW);
        public final int color; final BossEvent.BossBarColor bar; Tell(int c, BossEvent.BossBarColor b) { color = c; bar = b; }
    }
    private static final class Down { int left = Rules.KNEEL, raised, seen; }
    private record Later(int at, Runnable run) {}
    protected record Hazard(Vec3 at, double radius, int until, float damage, int color) {}

    public final ServerLevel level; protected final BossId id; protected final Vec3 mid; protected final RandomSource random = RandomSource.create();
    protected final ServerBossEvent bar; private final BossEvent.BossBarColor color; private int barUntil;
    private final LinkedHashSet<UUID> who = new LinkedHashSet<>(); private final Map<UUID, Down> down = new HashMap<>(); private final Map<UUID, Integer> away = new HashMap<>();
    private final Set<UUID> wind = new HashSet<>(); private final Map<UUID, List<ItemStack>> drunk = new HashMap<>(); private final Map<UUID, float[]> budget = new HashMap<>(); private final Set<UUID> hinted = new HashSet<>();
    private final Map<UUID, Integer> warded = new HashMap<>(); private final Map<UUID, String> lastSpell = new HashMap<>(); private final Map<UUID, Integer> lastSpellAt = new HashMap<>();
    private final List<Entity> things = new ArrayList<>(); private final List<Later> later = new ArrayList<>(); protected final List<Hazard> hazards = new ArrayList<>();
    protected State state = State.INTRO; protected int phase = 1, attempt = 1, time, phaseTime; private int stateTime; protected final int started; protected final boolean rematch;
    /** The story in which it is fought: that of whoever began it. Friends from other stories may join. */
    public final SagaState tale;
    protected float hp, max; protected BossBody boss; private int staggerRest, openLeft, goldLeft; private boolean goldUsed;
    // the current movement
    private String doing; private int doingLength, doingTick; private double doingClock; private IntConsumer doingStep; protected double pace = 1;
    private int restLeft; private DamageSource lastBlow; private int lastBlowAt; private boolean aborted; protected boolean victory; private boolean moody;

    protected FightBase(BossId id, ServerLevel level, List<ServerPlayer> players, float health, BossEvent.BossBarColor color, BossEvent.BossBarOverlay notches, int shortestTell) {
        this.id = id; this.level = level; this.color = color; BlockPos b = Markers.pos(id.marker, id.anchor); mid = new Vec3(b.getX() + 0.5, b.getY(), b.getZ() + 0.5); started = level.getServer().getTickCount();
        tale = SagaState.current() != null ? SagaState.current() : SagaState.get(players.getFirst()); rematch = tale.stage() == Stage.C8_AFTER || players.stream().noneMatch(StoryMode::follows); for (ServerPlayer p : players) who.add(p.getUUID());
        int chapter = switch (id) { case TROLL -> 1; case BASILISK -> 2; case DEMENTORS -> 3; case DRAGON, VOLDEMORT_RETURN -> 4; case NAGINI -> 6; case VOLDEMORT_FINAL -> 7; };
        base = id == BossId.DEMENTORS ? health : (float) (health * Skills.strength(players, chapter)); max = hp = Rules.health(base, players.size());
        double seer = 1; for (ServerPlayer p : players) seer = Math.max(seer, Skills.statFactor(p, "tell", "duration_seconds"));
        pace = Rules.pace(modifier("faster_tells"), seer, shortestTell, chapter);
        bar = new ServerBossEvent(UUID.randomUUID(), title(), color, notches); bar.setDarkenScreen(false);
    }
    // ---------- what a fight writes itself
    /** Puts everything of this phase in place. Called at the start, at every new phase and again after a defeat. */
    protected abstract void begin(int phase);
    /** Nothing is going on: choose the next movement. */
    protected abstract void think();
    /** Every tick of the fight, movement or not. */
    protected void tick() {}
    /** A blow on the boss itself was accepted: return what is left of it (0 = nothing happens). */
    protected float blow(BossBody on, ServerPlayer by, Kind kind, String spell, float amount) { return amount; }
    /** A blow on a thing in the room. */
    protected void touched(BossPart part, ServerPlayer by, Kind kind, String spell) {}
    /** Somebody cast a spell: cast says whether it was only cast (target null) or landed. */
    protected void magic(ServerPlayer p, String spell, LivingEntity target, BlockPos block, boolean landed) {}
    public void turned(Curse c, ServerPlayer by) {}
    /** Health reached zero. */
    protected abstract void beaten();
    protected Vec3 entrance() { return mid; }
    protected abstract List<Fx.CamKey> opening();
    private String music = "";
    protected final void music(String name) { music = name; Music.play(players(), name); }
    protected String track() { return id.id(); }
    /** Outside of the arena; the default is a circle around the marker. */
    protected boolean inside(Vec3 p, double more) { double r = id.radius + more; return Math.abs(p.y - mid.y) < 24 && (p.x - mid.x) * (p.x - mid.x) + (p.z - mid.z) * (p.z - mid.z) < r * r; }
    public boolean stops(AABB way) { return false; }

    // ---------- Bosses.Fight
    @Override public BossId id() { return id; }
    @Override public boolean running() { return state != State.OVER; }
    @Override public List<ServerPlayer> players() { List<ServerPlayer> l = new ArrayList<>(); for (UUID u : who) { ServerPlayer p = level.getServer().getPlayerList().getPlayer(u); if (p != null && p.level() == level) l.add(p); } return l; }
    /** Those who stand and can be struck. */
    public List<ServerPlayer> active() { List<ServerPlayer> l = players(); l.removeIf(p -> down.containsKey(p.getUUID()) || !p.isAlive() || p.isSpectator()); return l; }
    protected boolean alone() { return who.size() < 2; }
    @Override public void join(ServerPlayer p) { if (running() && state != State.OUTRO && p.level() == level && who.add(p.getUUID())) { scale(); bar.addPlayer(p); Music.play(List.of(p), music); say("joined", null, "neutral"); } }
    private final float base; private void scale() { if (id == BossId.DEMENTORS || max <= 0) return; float m = Rules.health(base, who.size()); hp = hp / max * m; max = m; }
    @Override public void abort() { aborted = true; over(); }
    public boolean modifier(String name) { return rematch && tale.flag("rematch." + name); }

    // ---------- life
    public final void start() {
        for (ServerPlayer p : players()) { bar.addPlayer(p); p.setHealth(p.getMaxHealth()); }
        music(track()); Runnable go = () -> { if (state == State.INTRO) { state = State.FIGHT; stateTime = 0; phase(1); } };
        prepare(); List<Fx.CamKey> cam = opening(); if (cam.isEmpty()) go.run(); else Fx.cinematic(players(), cam, go);
    }
    /** Every tick of the first camera moment. */
    protected void intro(int t) {}
    /** Before the first camera moment: the boss may already be seen. */
    protected void prepare() {}
    protected final void phase(int n) { phase = n; phaseTime = 0; goldUsed = false; stop(); later.clear(); restLeft = 20; begin(n); }
    public final void step() {
        if (state == State.OVER) return;
        time++; stateTime++; phaseTime++; sweep();
        List<ServerPlayer> all = players(); if (state != State.OUTRO) keepIn(all);
        if (state == State.OVER) return;
        if (all.isEmpty()) { if (state != State.OUTRO) fail(); else if (stateTime > 2400) finish(); return; }
        // somebody who came back is a new object to the game
        if (time % 20 == 0) for (ServerPlayer p : all) if (!bar.getPlayers().contains(p)) { bar.getPlayers().stream().filter(o -> o.getUUID().equals(p.getUUID())).toList().forEach(bar::removePlayer); bar.addPlayer(p); if (state != State.OUTRO) Music.play(List.of(p), music); }
        if (state == State.INTRO) { intro(stateTime); if (stateTime > 200) { state = State.FIGHT; stateTime = 0; phase(1); } return; }
        if (state == State.WIPE) { if (stateTime >= Rules.RESTART) again(); return; }
        for (int i = 0; i < later.size(); i++) { Later x = later.get(i); if (x.at <= time) { later.remove(i--); x.run.run(); if (state == State.OVER) return; } }
        if (state == State.FIGHT) { kneeling(all); if (state != State.FIGHT) return; harm(); }
        if (staggerRest > 0) staggerRest--; if (openLeft > 0) openLeft--; if (goldLeft > 0) goldLeft--;
        if (barUntil > 0 && time >= barUntil) { barUntil = 0; bar.setColor(color); }
        if (state == State.FIGHT) struggling(time);
        tick(); if (state == State.OVER) return;
        if (doing != null) {
            doingClock += pace; while (doing != null && doingTick < (int) doingClock) { IntConsumer k = doingStep; int t = doingTick++; k.accept(t); if (doingStep != k) break; if (doingTick > doingLength) { stop(); break; } }
        } else if (state == State.FIGHT) { if (restLeft > 0) restLeft--; else if (boss != null && time > borrowNext && modifier("mixed_moves") && borrows()) { borrowNext = time + 160 + random.nextInt(120); borrowed(); } else think(); }
        if (max > 0) bar.setProgress(Math.clamp(progress(), 0, 1));
    }
    /** The last moment of something that fades. */
    protected void fades(Entity e) {}
    protected float progress() { return hp / max; }
    private void sweep() { if (!fading.isEmpty()) fading.entrySet().removeIf(e -> { if (time < e.getValue()) return false; if (!e.getKey().isRemoved()) { fades(e.getKey()); e.getKey().discard(); } return true; }); things.removeIf(Entity::isRemoved); hazards.removeIf(h -> h.until < time); }

    // ---------- movements
    /** Starts a movement: `step` runs once per tick of the animation, from 0 to `length`. */
    protected final void act(String name, int length, IntConsumer step) { doing = name; doingLength = length; doingTick = 0; doingClock = 0; doingStep = step; }
    protected final void stop() { doing = null; doingStep = null; }
    protected final String doing() { return doing == null ? "" : doing; }
    protected final int doingTick() { return doingTick; }
    protected final void rest(int ticks) { restLeft = Math.max(restLeft, ticks); }
    protected final void after(int ticks, Runnable r) { later.add(new Later(time + ticks, r)); }
    /** Takes something away after a while, whatever phase it is by then. */
    protected final void fade(Entity e, int ticks) { fading.put(e, time + ticks); }
    private final Map<Entity, Integer> fading = new HashMap<>();
    protected final int ticks(int animationTicks) { return (int) Math.ceil(animationTicks / pace); }

    private int borrowNext = 200;
    /** Is this a moment for a blow of another boss? */
    protected boolean borrows() { return true; }
    /** Rematch with mixed moves: a blow of another boss. */
    private void borrowed() {
        ServerPlayer p = anyone(); if (p == null) return; Vec3 at = p.position(); int kind = random.nextInt(3); tell(kind == 2 ? Tell.WARD : Tell.STEP, at, 24);
        if (kind == 0) { mark(Mark.Shape.CIRCLE, at, 2.6, 0, 0, 24, Tell.STEP.color); act("borrowed", 34, t -> { if (t == 24) { sound(BossSounds.SLAM, at, 1, 1); Fx.shake(level, at, 0.5f, 14); dots(ParticleTypes.EXPLOSION, at, 3, 1, 0); for (ServerPlayer q : within(at, 2.6, 1.5)) hurt(q, 6, at, false); } }); }
        else if (kind == 1) { mark(Mark.Shape.CIRCLE, at, 2.2, 0, 0, 24, 0xFF8FD14A); act("borrowed", 30, t -> { if (t == 24) { sound(BossSounds.SPIT, at, 1, 1); pool(at, 2.2, 120, 2, 0xFF8FD14A); } }); }
        else act("borrowed", 34, t -> { if (t == 24 && boss != null) { Vec3 from = boss.position().add(0, boss.getBbHeight() * 0.8, 0); sound(BossSounds.CURSE, from, 1, 1); for (int i = -1; i <= 1; i++) { Vec3 d = p.getEyePosition().subtract(from).yRot(i * 0.28f); curse(boss, from, from.add(d), 0.8, GREEN, 4, 1); } } });
    }

    // ---------- tells
    protected final void tell(Tell t, Vec3 at, int ticks) { bar.setColor(t.bar); barUntil = time + ticks(ticks); sound(switch (t) { case STEP -> BossSounds.TELL_STEP; case WARD -> BossSounds.TELL_WARD; case OPEN -> BossSounds.TELL_OPEN; }, at, 1.4f, 1); if (t == Tell.OPEN && boss != null) Fx.attach(boss, "boss_stagger", ticks);
        if (t == Tell.STEP) return; boolean own = boss != null && Math.hypot(at.x - boss.getX(), at.z - boss.getZ()) < 1; if (!own && Math.abs(at.y - mid.y) > 2) return;      // blue bricks or gold teeth round the one it is about
        double r = own ? boss.getBbWidth() / 2 + 1.1 : 1.5; Vec3 g = own ? new Vec3(boss.getX(), Math.abs(boss.getY() - mid.y) < 6 ? mid.y : boss.getY(), boss.getZ()) : at; Mark m = mark(Mark.Shape.RING, g, r, r - 0.6, 0, ticks, t.color).sense(t == Tell.WARD ? Mark.Sense.WARD : Mark.Sense.STRIKE); if (own) m.follow(boss, g.y + 0.06);
    }
    /** Before a blow: step out of it. color: what the blow is made of, shown in the fill. */
    protected final Mark mark(Mark.Shape s, Vec3 at, double a, double b, float yaw, int ticks, int color) {
        Mark m = new Mark(BossEntities.MARK, level); m.setPos(at.x, at.y + 0.06, at.z); m.set(s, (float) a, (float) b, yaw, ticks(ticks), color); level.addFreshEntity(m); keep(m); return m;
    }
    /** A place to go to: never a circle of danger. */
    protected final Mark goal(Vec3 at, double radius, int ticks) { return mark(Mark.Shape.CIRCLE, at, radius, 0, 0, ticks, Mark.Sense.GOAL.color).sense(Mark.Sense.GOAL); }
    /** The boss is wide open for a while: everything counts a third more. */
    protected final void open(int ticks) { openLeft = Math.max(openLeft, ticks); if (boss != null) tell(Tell.OPEN, boss.position(), ticks); }
    protected final boolean isOpen() { return openLeft > 0; }
    /** Once in a phase it hesitates, chest glowing: the moment for a control spell. */
    protected final void hesitate() { if (goldUsed || boss == null) return; goldUsed = true; goldLeft = 50; rest(50); tell(Tell.OPEN, boss.position(), 50); hint("control"); }
    protected void stagger() {}

    // ---------- Voldemort, who is in two fights
    /** What hangs round him: 0 nothing, 1 calm, 2 torn open, 3 fury. One at a time. */
    protected static void dread(Entity he, int level) { for (int i = 1; i <= 3; i++) if (i != level) Fx.detach(he, "dread_" + i); if (level > 0) Fx.attach(he, "dread_" + level, 72000); }
    /** Everything else falls silent, and the place turns green once. blow: the tick at which it happens. */
    protected final void green(int blow) { for (ServerPlayer p : players()) { Fx.screen(p, "hush", blow); Fx.screen(p, "green_light", blow + 26); } }
    private static final Set<String> CONTROL = Set.of("petrificus_totalus", "desmaius", "wingardium_leviosa", "levicorpus", "immobulus", "glacius", "impedimenta", "locomotor_mortis", "silencio", "tarantallegra", "incarcerous", "arresto_momentum", "expelliarmus", "flipendo", "imperio", "transmute", "levioso");

    // ---------- blows on the boss
    /** Called by every body of the fight. */
    public final boolean struck(BossBody on, DamageSource s, float amount) {
        if (state != State.FIGHT || amount <= 0) return false;
        ServerPlayer p = s.getEntity() instanceof ServerPlayer x ? x : null; if (s.getEntity() instanceof PathfinderMob m && s.getDirectEntity() == m) return helped(on, amount); if (p != null && !who.contains(p.getUUID())) join(p); if (p != null && down.containsKey(p.getUUID())) return false;
        Entity direct = s.getDirectEntity(); if (direct instanceof Curse || p == null && (s.getEntity() != null || !nameless(s))) return false;
        // an explosion reaches several parts of one body: it counts once
        if (lastBlow != null && lastBlowAt == time && (s == lastBlow || s.getEntity() == lastBlow.getEntity() && direct == lastBlow.getDirectEntity() && s.typeHolder().equals(lastBlow.typeHolder()))) return false; lastBlow = s; lastBlowAt = time;
        String spell = p == null ? "" : recent(p); Kind k;
        boolean magic = direct instanceof SpellProjectileEntity || s.is(DamageTypes.INDIRECT_MAGIC) || s.is(DamageTypes.MAGIC) || s.is(DamageTypeTags.IS_EXPLOSION) || s.is(DamageTypeTags.IS_FIRE) || s.is(DamageTypes.GENERIC_KILL) || s.is(SPELL) || direct == null && !s.is(DamageTypes.PLAYER_ATTACK);
        if (magic) k = spell.equals("bolt") ? Kind.BOLT : Kind.SPELL; else k = Kind.MELEE;
        if (s.is(DamageTypes.GENERIC_KILL)) amount = 20;
        if (k == Kind.MELEE && p != null && p.getMainHandItem().is(SWORD.get()) && sword(on, p)) return true;
        if (on instanceof BossPart part && part.owner == null) { touched(part, p, k, spell); return true; }
        return deal(on instanceof BossPart part ? part.owner : on, p, k, spell, amount);
    }
    /** Conjured fighters and other creatures on the side of the players: together as much as steel. */
    private boolean helped(BossBody on, float amount) {
        if (on instanceof BossPart part && part.owner == null) return false; float[] b = budget.computeIfAbsent(HELPERS, u -> new float[2]); if (time - b[1] >= 20) { b[0] = 0; b[1] = time; }
        amount = Math.min(amount, Rules.MELEE_PER_SECOND - b[0]); if (amount <= 0.01f) return false; b[0] += amount; return deal(on instanceof BossPart part ? part.owner : on, null, Kind.MELEE, "", amount);
    }
    private static final UUID HELPERS = new UUID(0, 0);
    /** Spells of the wizarding datapack are commands: their harm has no sender. Water, walls, cactus and hot stone have none either, and do not count. */
    private static boolean nameless(DamageSource s) { return s.is(DamageTypes.GENERIC) || s.is(DamageTypes.MAGIC) || s.is(DamageTypes.INDIRECT_MAGIC) || s.is(DamageTypes.GENERIC_KILL) || s.is(DamageTypes.ON_FIRE) || s.is(DamageTypeTags.IS_EXPLOSION) || s.is(SPELL); }
    /** The marked moments of the Sword. Return true if this was one. */
    protected boolean sword(BossBody on, ServerPlayer p) { return false; }
    protected final boolean deal(BossBody on, ServerPlayer p, Kind k, String spell, float amount) {
        if (state != State.FIGHT) return false;
        if (modifier("bolt_only") && k != Kind.BOLT && k != Kind.PROP) { if (p != null) hint(p, "bolt_only"); clang(on); return false; }
        if (k == Kind.MELEE && p != null) {
            float[] b = budget.computeIfAbsent(p.getUUID(), u -> new float[2]); if (time - b[1] >= 20) { b[0] = 0; b[1] = time; }
            float left = Rules.MELEE_PER_SECOND - b[0]; if (left <= 0.01f) { clang(on); if (hinted.add(p.getUUID())) hint(p, "clang"); return false; } if (amount > left) clang(on); amount = Math.min(amount, left); b[0] += amount;
        }
        amount = blow(on, p, k, spell, amount); if (amount <= 0 || state != State.FIGHT) return false;
        if (openLeft > 0 && k != Kind.PROP) amount *= 1.3f;
        amount = Rules.cap(amount, max, k == Kind.PROP); hp = Math.max(0, hp - amount);
        level.broadcastEntityEvent(on, (byte) 2); on.hurtTime = on.hurtDuration = 8; sound(BossSounds.HIT, on.position(), 0.7f, k == Kind.PROP ? 0.7f : 1);
        if (amount >= 15 && k == Kind.PROP) Fx.shake(level, on.position(), 0.5f, 20);
        if (hp <= 0) beaten(); return true;
    }
    protected final void clang(BossBody on) { Vec3 a = on.position().add(0, on.getBbHeight() * 0.6, 0); Fx.burst(level, "clang", a, 0xFFFFE0A0, 1); dots(ParticleTypes.CRIT, a, 6, 0.3, 0.2); }
    private static final ResourceKey<DamageType> SPELL = ResourceKey.create(Registries.DAMAGE_TYPE, Saga.id("spell")), BOSS = ResourceKey.create(Registries.DAMAGE_TYPE, Saga.id("boss"));
    public static final com.google.common.base.Supplier<net.minecraft.world.item.Item> SWORD = com.google.common.base.Suppliers.memoize(() -> BuiltInRegistries.ITEM.getValue(net.minecraft.resources.Identifier.parse("four_houses:godric_gryffindor_sword")));

    // ---------- spells
    /** From SPELL_CAST (landed false) and SPELL_HIT (landed true). */
    public final void spell(ServerPlayer p, String spell, LivingEntity target, BlockPos block, boolean landed) {
        if (state != State.FIGHT || spell == null || !who.contains(p.getUUID()) || down.containsKey(p.getUUID())) return;
        lastSpell.put(p.getUUID(), spell); lastSpellAt.put(p.getUUID(), time);
        if (spell.equals("rennervate")) for (ServerPlayer o : players()) if (o != p && down.containsKey(o.getUUID()) && o.distanceTo(p) < 12) { up(o, 0.5f); break; }
        if (landed && target instanceof BossBody b && b.fight() == this && CONTROL.contains(spell)) {
            if (goldLeft > 0) { goldLeft = 0; stop(); open(30); stagger(); } else if (staggerRest == 0) { staggerRest = Rules.STAGGER_REST; if (doing == null) { rest(Rules.STAGGER); stagger(); } }
        }
        magic(p, spell, target, block, landed);
    }
    protected final String recent(ServerPlayer p) { return time - lastSpellAt.getOrDefault(p.getUUID(), -999) <= 60 ? lastSpell.get(p.getUUID()) : ""; }
    protected final boolean cast(ServerPlayer p, int within, String... names) { return time - lastSpellAt.getOrDefault(p.getUUID(), -999) <= within && List.of(names).contains(lastSpell.get(p.getUUID())); }
    protected final boolean castAny(ServerPlayer p, int within) { return time - lastSpellAt.getOrDefault(p.getUUID(), -999) <= within; }
    /** True if the player looks at a place within `degrees`. */
    protected static boolean looksAt(ServerPlayer p, Vec3 at, double degrees) { Vec3 d = at.subtract(p.getEyePosition()); return d.lengthSqr() < 1 || p.getViewVector(1).dot(d.normalize()) > Math.cos(Math.toRadians(degrees)); }
    public final void ward(ServerPlayer p) { if (who.contains(p.getUUID()) && time - warded.getOrDefault(p.getUUID(), -999) > 60) warded.put(p.getUUID(), time); }
    /** For a blow that a late ward does not stop. */
    protected final void lower(ServerPlayer p) { warded.remove(p.getUUID()); }
    private static boolean facing(ServerPlayer p, Vec3 from) { Vec3 d = from.subtract(p.position()); return d.x * p.getLookAngle().x + d.z * p.getLookAngle().z > 0; }
    public final boolean perfectWard(ServerPlayer p, Vec3 from) { return time - warded.getOrDefault(p.getUUID(), -999) <= Rules.PERFECT && facing(p, from); }
    protected final boolean shielded(ServerPlayer p, Vec3 from) { var r = p.getEffect(MobEffects.RESISTANCE); return r != null && r.getAmplifier() >= 2 || time - warded.getOrDefault(p.getUUID(), -999) <= Rules.WARD && facing(p, from); }
    /** A perfect ward sends the curse back to where it came from. */
    public final void reflect(Curse c, ServerPlayer p) { Vec3 to = boss == null ? mid : boss.position().add(0, boss.getBbHeight() * 0.6, 0); c.setOwner(p); c.setDeltaMovement(to.subtract(c.position()).normalize().scale(Math.max(0.9, c.getDeltaMovement().length() * 1.2))); c.needsSync = true; Fx.burst(level, "ward_return", c.position(), Tell.WARD.color, 1); }
    public final BossBody touches(AABB way) { for (Entity e : things) if (e instanceof BossBody b && !b.isRemoved() && b.getBoundingBox().intersects(way) && (!(b instanceof BossPart q) || q.owner != null)) return b; return null; }
    public final void returned(Curse c, BossBody on, ServerPlayer p) { deal(on instanceof BossPart q && q.owner != null ? q.owner : on, p, Kind.SPELL, "ward", 8); }
    public final void splash(Vec3 at, int color, float size) { Fx.burst(level, "impact", at, color, size); dots(new DustParticleOptions(color & 0xFFFFFF, 1.4f), at, 10, 0.25, 0.1); }
    protected final Curse curse(Entity from, Vec3 at, Vec3 to, double speed, int color, float damage, float size) {
        Curse c = new Curse(BossEntities.CURSE, level); c.setup(this, from, at, to.subtract(at).normalize().scale(speed * Math.max(1, pace)), color, damage, size); level.addFreshEntity(c); keep(c); Fx.trail(level, color == GREEN || color == 0xFF38FF6A ? "avada_kedavra" : color == RED ? "crucio" : "desmaius", c, 3, color); return c;
    }
    protected static final int GREEN = 0xFF38E05A, RED = 0xFFC2183A, PALE = 0xFFB9C6D6;

    // ---------- blows on players
    /** One real hit. False if it was warded or could not be. */
    public final boolean hurt(ServerPlayer p, float amount, Vec3 from) { return hurt(p, amount, from, true); }
    protected final boolean hurt(ServerPlayer p, float amount, Vec3 from, boolean spellOrFire) {
        if (state != State.FIGHT || down.containsKey(p.getUUID()) || p.isCreative()) return false;
        if (time - warded.getOrDefault(p.getUUID(), -999) <= Rules.WARD && facing(p, from)) { sound(BossSounds.RETURN, p.position(), 0.6f, 1.3f); return false; }
        if (spellOrFire && BuiltInRegistries.ITEM.getKey(p.getItemBySlot(EquipmentSlot.CHEST).getItem()).equals(Saga.id("dragonhide_coat"))) amount *= 0.8f;
        p.setInvulnerableTime(0); return p.hurtServer(level, level.damageSources().source(BOSS, boss), amount);
    }
    /** Small steady harm: cold, poison, a coil. Wards do not help. */
    protected final void drain(ServerPlayer p, float amount) { if (state == State.FIGHT && !down.containsKey(p.getUUID()) && !p.isCreative()) { p.setInvulnerableTime(0); p.hurtServer(level, level.damageSources().source(BOSS), amount); } }
    protected static void shove(ServerPlayer p, Vec3 way, double strength, double up) { p.setDeltaMovement(way.x * strength, up, way.z * strength); p.connection.send(new ClientboundSetEntityMotionPacket(p)); }
    protected static Vec3 flat(Vec3 from, Vec3 to) { Vec3 d = new Vec3(to.x - from.x, 0, to.z - from.z); return d.lengthSqr() < 1e-4 ? new Vec3(1, 0, 0) : d.normalize(); }
    /** Everybody inside a shape on the ground. */
    protected final List<ServerPlayer> within(Vec3 at, double radius, double up) { List<ServerPlayer> l = active(); l.removeIf(p -> p.getY() > at.y + up || p.getY() < at.y - 3 || (p.getX() - at.x) * (p.getX() - at.x) + (p.getZ() - at.z) * (p.getZ() - at.z) > radius * radius); return l; }
    protected final void pool(Vec3 at, double radius, int ticks, float perSecond, int color) { hazards.add(new Hazard(at, radius, time + ticks, perSecond, color)); mark(Mark.Shape.CIRCLE, at, radius, 0, 0, (int) (ticks * pace), color); }
    private void harm() { if (time % 20 != 0) return; for (Hazard h : hazards) { dots(new DustParticleOptions(h.color & 0xFFFFFF, 1.6f), h.at.add(0, 0.2, 0), 12, h.radius * 0.5, 0); for (ServerPlayer p : within(h.at, h.radius, 0.8)) drain(p, h.damage); } }
    protected final ServerPlayer nearest(Vec3 to) { ServerPlayer b = null; double d = 1e9; for (ServerPlayer p : active()) { double x = p.position().distanceToSqr(to); if (x < d) { d = x; b = p; } } return b; }
    protected final ServerPlayer anyone() { List<ServerPlayer> l = active(); return l.isEmpty() ? null : l.get(random.nextInt(l.size())); }
    protected final boolean sees(Vec3 a, Vec3 b) { return level.clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, net.minecraft.world.phys.shapes.CollisionContext.empty())).getType() == HitResult.Type.MISS; }

    // ---------- kneeling
    /** From Lethal. */
    public final boolean lethal(ServerPlayer p) {
        if (!who.contains(p.getUUID()) || state == State.OVER) return false;
        p.setHealth(1); if (state != State.FIGHT || down.containsKey(p.getUUID())) return true;
        down.put(p.getUUID(), new Down()); BeamStruggle.cancel(p); sound(BossSounds.DOWN, p.position(), 1, 1); Fx.screen(p, "low_light", 60); return true;
    }
    public final boolean kneels(ServerPlayer p) { return down.containsKey(p.getUUID()); }
    /** Use on a kneeling friend; the game repeats this every 4 ticks while the key is held. */
    public final boolean raise(ServerPlayer helper, ServerPlayer p) {
        Down d = down.get(p.getUUID()); if (d == null || down.containsKey(helper.getUUID())) return false; if (time - d.seen > 12) d.raised = 0; d.raised += Math.min(5, Math.max(1, time - d.seen)); d.seen = time;
        dots(ParticleTypes.HAPPY_VILLAGER, p.position().add(0, 1, 0), 2, 0.4, 0); Note.live(helper, Component.translatable("bosses.hogwarts_saga.raising", Math.min(100, d.raised * 100 / Rules.RAISE))); if (d.raised >= Rules.RAISE) up(p, 0.4f); return true;
    }
    private void up(ServerPlayer p, float share) { if (down.remove(p.getUUID()) == null) return; p.removeEffect(MobEffects.SLOWNESS); p.setHealth(Math.max(6, p.getMaxHealth() * share)); Fx.burst(level, "heal", p.position().add(0, 1, 0), 0xFFFFE9B0, 1); raised(p); }
    protected void raised(ServerPlayer p) {}
    private void kneeling(List<ServerPlayer> all) {
        for (ServerPlayer p : all) {
            Down d = down.get(p.getUUID()); if (d == null) continue; d.left--;
            if (time % 5 == 0) { p.addEffect(new MobEffectInstance(MobEffects.SLOWNESS, 12, 9, true, false, false)); p.setSprinting(false); p.setHealth(1); }
            // nobody else is up: one second wind for each attempt
            boolean helpless = active().isEmpty();
            if (helpless && all.size() == 1 && d.left < Rules.KNEEL - 60 && !modifier("no_second_wind") && wind.add(p.getUUID())) { up(p, 0.5f); hint(p, "second_wind"); return; }
            if (d.left <= 0 && !helpless) { up(p, 0.25f); continue; }
            if (time % 10 == 0) Note.live(p, Component.translatable(all.size() > 1 && !helpless ? "bosses.hogwarts_saga.kneel" : "bosses.hogwarts_saga.kneel_alone", d.left / 20));
        }
        if (!all.isEmpty() && active().isEmpty() && down.values().stream().allMatch(d -> d.left <= Rules.KNEEL - 70)) wipe();
    }
    /** Everybody is down, or something that had to be protected is lost: the phase starts again. */
    protected final void wipe() {
        if (state != State.FIGHT) return; state = State.WIPE; stateTime = 0; duellist = null; stop(); later.clear(); hazards.clear();
        for (ServerPlayer p : players()) { BeamStruggle.cancel(p); Fx.screen(p, "fade", Rules.RESTART); } hint("again"); SagaEvents.BOSS_FAILED.invoker().on(level, id, players(), attempt);
    }
    private void again() {
        attempt++; down.clear(); wind.clear(); warded.clear(); Vec3 e = entrance();
        for (ServerPlayer p : players()) { p.removeAllEffects(); p.setHealth(p.getMaxHealth()); p.getFoodData().eat(20, 1); p.clearFire(); p.teleportTo(e.x + random.nextDouble() - 0.5, e.y, e.z + random.nextDouble() - 0.5); }
        drunk.forEach((u, l) -> { ServerPlayer p = level.getServer().getPlayerList().getPlayer(u); if (p != null) for (ItemStack s : l) Rewards.deliver(p, s); }); drunk.clear();
        clearThings(); restore(); state = State.FIGHT; stateTime = 0; if (!music.equals(track())) music(track()); restorePhase(); phase(phase);
    }
    /** Health at which the current phase began. */
    protected void restorePhase() {}
    public final boolean drink(ServerPlayer p, ItemStack s) {
        if (!who.contains(p.getUUID()) || state == State.OVER) return true; if (down.containsKey(p.getUUID())) return false;
        List<ItemStack> l = drunk.computeIfAbsent(p.getUUID(), u -> new ArrayList<>()); if (l.size() >= Rules.BOTTLES) { hint(p, "bottles"); return false; } l.add(s.copyWithCount(1)); return true;
    }

    // ---------- the edge
    private void keepIn(List<ServerPlayer> all) {
        for (UUID u : List.copyOf(who)) {
            ServerPlayer p = level.getServer().getPlayerList().getPlayer(u); boolean here = p != null && p.level() == level && inside(p.position(), 14);
            if (here) { away.remove(u); continue; } if (away.merge(u, 1, Integer::sum) < 200) continue;
            away.remove(u); who.remove(u); down.remove(u); if (!who.isEmpty()) scale(); if (p != null) { bar.removePlayer(p); Music.stop(List.of(p)); Lent.take(p); }
        }
        if (who.isEmpty()) { fail(); return; }
        if (time % 5 != 0) return;
        for (ServerPlayer p : all) if (!inside(p.position(), 0) && !p.isSpectator()) { Vec3 in = flat(p.position(), mid); Fx.burst(level, "mist_ring", p.position(), 0xFFB9C6D6, 1); dots(ParticleTypes.CLOUD, p.position().add(in.scale(-0.8)).add(0, 1, 0), 14, 0.7, 0.02); if (!p.isPassenger()) shove(p, in, 0.55, 0.12); else if (p.getVehicle() != null) p.getVehicle().setDeltaMovement(in.scale(0.6)); }
        if (time % 10 == 0) for (int i = 0; i < 6; i++) { double a = random.nextDouble() * Math.TAU, r = id.radius + 0.5; dots(ParticleTypes.CLOUD, new Vec3(mid.x + Math.cos(a) * r, mid.y + random.nextDouble() * 2, mid.z + Math.sin(a) * r), 2, 0.6, 0.01); }
    }

    // ---------- the end
    /** Won: `ticks` for the last picture, then the result. */
    protected final void won(int ticks) {
        if (state != State.FIGHT) return; state = State.OUTRO; stateTime = 0; stop(); later.clear(); hazards.clear(); Music.stop(players()); bar.setProgress(0);
        for (ServerPlayer p : List.copyOf(players())) if (down.containsKey(p.getUUID())) up(p, 0.3f);
        later.add(new Later(time + ticks, this::finish));
    }
    protected final void finish() {
        if (state == State.OVER) return; victory = true; List<ServerPlayer> l = players(); if (rematch) Trophies.record(this, l, time); over(); SagaEvents.BOSS_DEFEATED.invoker().on(level, id, l);
    }
    private void fail() { List<ServerPlayer> l = players(); int n = attempt; over(); SagaEvents.BOSS_FAILED.invoker().on(level, id, l, n); }
    /** Leaves nothing behind. Safe to call twice. */
    private void over() {
        if (state == State.OVER) return; state = State.OVER; stop(); later.clear(); hazards.clear();
        try { cleanup(); } catch (RuntimeException e) { Saga.LOG.error("Cleaning up {} failed", id, e); }
        if (moody) for (ServerPlayer p : players()) if (!victory || rematch || SagaState.get(p) != tale || !StoryMode.follows(p)) Fx.sky(p, StoryMode.follows(p) && !SagaState.get(p).reached(Stage.C8_AFTER) ? SagaState.get(p).stage().mood : null, 60);
        List<ServerPlayer> l = players(); for (ServerPlayer p : l) { BeamStruggle.cancel(p); if (down.containsKey(p.getUUID())) { p.removeEffect(MobEffects.SLOWNESS); p.setHealth(Math.max(6, p.getHealth())); } Lent.take(p); }
        Music.stop(l); down.clear(); bar.removeAllPlayers(); clearThings(); restore();
    }
    protected void cleanup() {}
    /** The sky of the fight; without a victory of the story it goes back to the one of the stage. */
    protected final void sky(String mood, int ticks) { moody = true; for (ServerPlayer p : players()) Fx.sky(p, mood, ticks); }
    public final boolean aborted() { return aborted; }

    // ---------- wand against wand
    private ServerPlayer duellist; private float balance; private int struggleLeft; private boolean swung; private Consumer<Boolean> struggleDone; private LivingEntity rival; private BeamStruggle.Rules rules;
    /** Beam against beam; the loser is hurt and thrown back once, by whoever runs it. Uses the struggle of module magic; where that cannot start, a plain one: swing the wand in time. */
    protected final void struggle(ServerPlayer p, LivingEntity rival, BeamStruggle.Rules r, Consumer<Boolean> done) {
        if (BeamStruggle.start(p, rival, r, x -> { if (state == State.FIGHT && x != BeamStruggle.Result.CANCELLED) done.accept(x == BeamStruggle.Result.WON || x == BeamStruggle.Result.DRAW); else if (state == State.FIGHT) done.accept(false); })) return;
        duellist = p; this.rival = rival; rules = r; balance = 0; struggleLeft = r.ticks(); struggleDone = done; hint(p, "struggle"); Fx.struggle(p, rival, .5f, true);
    }
    protected final boolean struggling() { return duellist != null; }
    /** Something from outside decides the beam. The struggle of magic only knows "cancelled", which arrives as not won: the fight looks at its own count. */
    protected final void endStruggle(ServerPlayer p, boolean won) { if (duellist == p) balance = won ? 1 : -1; else BeamStruggle.cancel(p); }
    private void struggling(int t) {
        if (duellist == null) return; ServerPlayer p = duellist; boolean s = p.isSwinging(); if (s && !swung || cast(p, 0, "bolt")) balance += 0.085f; swung = s; balance -= (float) (0.009 + rules.growth() * 0.004 * (rules.ticks() - struggleLeft) / 60.);
        if (t % 4 == 0) Fx.struggle(p, rival, .5f + balance / 2, true); if (t % 2 == 0) { Vec3 a = p.getEyePosition().add(0, -0.3, 0), b = rival.position().add(0, rival.getBbHeight() * 0.7, 0), m = a.lerp(b, 0.5 + balance / 2); beamDots(a, m, 0xFFE6C45A); beamDots(b, m, GREEN); dots(ParticleTypes.END_ROD, m, 3, 0.12, 0.04); }
        boolean end = --struggleLeft <= 0 || Math.abs(balance) >= 1 || kneels(p) || !p.isAlive(); if (!end) return; Consumer<Boolean> c = struggleDone; Fx.struggle(p, rival, .5f + balance / 2, false); duellist = null; struggleDone = null; boolean won = balance > 0 && !kneels(p); if (!won) { hurt(p, 6, rival.position()); shove(p, flat(rival.position(), p.position()), 0.8, 0.25); } c.accept(won);
    }
    private void beamDots(Vec3 a, Vec3 b, int color) { Vec3 d = b.subtract(a); int n = (int) Math.min(24, d.length() * 1.6); for (int i = 0; i <= n; i++) dots(new DustParticleOptions(color & 0xFFFFFF, 1.1f), a.add(d.scale(i / (double) Math.max(1, n))), 1, 0.04, 0); }

    // ---------- things and blocks
    public final <T extends Entity> T keep(T e) { things.add(e); return e; }
    protected final void clearThings() { for (Entity e : List.copyOf(things)) if (!e.isRemoved()) e.discard(); things.clear(); fading.clear(); boss = null; }
    protected final BossMob mob(EntityType<BossMob> t, Vec3 at, float yaw) { BossMob m = new BossMob(t, level); spawn(m, at, yaw); return m; }
    protected final Snake snake(EntityType<Snake> t, Vec3 at, float yaw, double floor) { Snake s = new Snake(t, level); s.bind(this); s.floor(floor); s.addTag("saga_boss"); s.addTag("saga_fight_" + id.id()); s.setPos(at.x, at.y, at.z); level.addFreshEntity(s); keep(s); s.place(at, yaw, 0); return s; }
    protected final BossPart part(String what, int index, Vec3 at, float w, float h) { BossPart p = new BossPart(BossEntities.PART, level); p.what = what; p.index = index; p.size(w, h); spawn(p, at, 0); return p; }
    private void spawn(BossBody m, Vec3 at, float yaw) { m.bind(this); m.addTag("saga_boss"); m.addTag("saga_fight_" + id.id()); m.snapTo(at.x, at.y, at.z, yaw, 0); m.setYBodyRot(yaw); m.setYHeadRot(yaw); level.addFreshEntity(m); keep(m); }
    protected final Prop prop(EntityType<Prop> t, Vec3 at, float yaw) { Prop p = new Prop(t, level); p.bind(this); p.snapTo(at.x, at.y, at.z, yaw, 0); level.addFreshEntity(p); keep(p); return p; }
    protected final void change(BlockPos p, BlockState to) { Ledger.change(level, id, p, to); }
    protected final void restore() { Ledger.restore(level, id); }

    // ---------- words, sounds, sparks
    /** A line of the story, heard over the fight; there are none in a rematch. who: key of the speaker. */
    protected final void say(String line, String speaker, String mood) { if (rematch) return; Dialogue.subtitle(players(), new Dialogue.Line(speaker == null ? Component.empty() : Component.translatable("bosses.hogwarts_saga.who." + speaker), Component.translatable("bosses.hogwarts_saga." + id.id() + "." + line), mood), 70); }
    /** A short hint about rules: also in a rematch. */
    protected final void hint(String key) { for (ServerPlayer p : players()) hint(p, key); }
    protected final void hint(ServerPlayer p, String key) { Note.show(p, Component.translatable("bosses.hogwarts_saga.hint." + key)); }
    protected final void sound(SoundEvent s, Vec3 at, float volume, float pitch) { level.playSound(null, at.x, at.y, at.z, s, net.minecraft.sounds.SoundSource.HOSTILE, volume, pitch); }
    protected final void dots(ParticleOptions o, Vec3 at, int n, double spread, double speed) { level.sendParticles(o, at.x, at.y, at.z, n, spread, spread, spread, speed); }
    protected final void debris(Vec3 at, BlockState b, int n, double spread) { level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, b), at.x, at.y, at.z, n, spread, 0.3, spread, 0.12); }
    protected final void beam(Vec3 a, Vec3 b, int color, int ticks) { Fx.beam(level, "spell", a, b, color, ticks); Vec3 d = b.subtract(a); int n = (int) Math.min(40, d.length() * 2); for (int i = 0; i <= n; i++) dots(new DustParticleOptions(color & 0xFFFFFF, 1f), a.add(d.scale(i / (double) Math.max(1, n))), 1, 0.03, 0); }
    protected static MobEffectInstance quiet(net.minecraft.core.Holder<MobEffect> e, int ticks, int level) { return new MobEffectInstance(e, ticks, level, true, false, true); }
    protected static Fx.CamKey cam(Vec3 from, Vec3 look, int ticks) { Vec3 d = look.subtract(from); return new Fx.CamKey(from, (float) Math.toDegrees(Math.atan2(d.z, d.x)) - 90, (float) -Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z))), ticks); }
    protected final Component title() { return Component.translatable("bosses.hogwarts_saga." + id.id()); }
    protected static Vec3 center(BlockPos b) { return new Vec3(b.getX() + 0.5, b.getY(), b.getZ() + 0.5); }
}
