package dev.saga.story.server;

import com.magicwizard.entity.ModEntities;
import com.magicwizard.house.*;
import com.magicwizard.wandmaker.FirstMeetings;
import dev.saga.core.api.*;
import dev.saga.story.*;
import dev.saga.story.script.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.IntConsumer;

/** Does in the game what the scripts ask for. One for each company whose players are online; everything that must survive a restart is in its SagaState. */
public final class Stagehand implements World {
    private static final double SEEN = 80, GONE = 104;
    final MinecraftServer server; final SagaState tale; final People people; private final SharedBlocks blocks; Story story;
    private final Random random = new Random(); int now;
    /** The hour of the scene, or -1; see Director.clock. */
    int hour = -1, fade = 60;
    Encounters encounters;
    Stagehand(MinecraftServer s, SagaState tale, SharedBlocks blocks) { server = s; this.tale = tale; this.blocks = blocks; people = new People(this); }

    ServerLevel level() { return Saga.hogwarts(server); }
    private SagaState st() { return tale; }
    CompoundTag data() { return st().data("story"); }
    void dirty() { st().setDirty(); }

    // ---- players
    private final Map<UUID, Player1> heroes = new HashMap<>(); private List<Hero> party = List.of(), here = List.of(); private int partyAt = -1;
    private void look() {
        if (partyAt == server.getTickCount()) return; partyAt = server.getTickCount();
        List<Hero> l = new ArrayList<>(), all = new ArrayList<>(); for (ServerPlayer p : Saga.party(server)) { if (SagaState.get(p) != tale) continue; Hero h = hero(p); all.add(h); if (StoryMode.follows(p)) l.add(h); } party = List.copyOf(l); here = List.copyOf(all);
    }
    @Override public List<Hero> party() { look(); return party; }
    @Override public List<Hero> here() { look(); return here; }
    /** Lines, cards and pictures of a scene are for those who are in it, not for a friend at the other end of the map. */
    private static boolean inScene(Hero h) { Track t = Track.scene(); return t == null || t.heroes().stream().noneMatch(x -> x.id().equals(h.id())) || t.audience().stream().anyMatch(x -> x.id().equals(h.id())); }
    Player1 hero(ServerPlayer p) { Player1 h = heroes.computeIfAbsent(p.getUUID(), k -> new Player1(p)); h.p = p; return h; }
    static ServerPlayer of(Hero h) { return ((Player1) h).p; }
    private static List<ServerPlayer> of(List<Hero> l) { return l.stream().map(Stagehand::of).toList(); }
    private boolean here(Hero h) { ServerPlayer p = of(h); return !p.hasDisconnected() && Saga.inHogwarts(p); }
    void changed() { partyAt = -1; }
    void left(ServerPlayer p) { changed(); Runnable r = talks.remove(p.getUUID()); if (r != null) r.run(); spoken.remove(p.getUUID()); seats.remove(p.getUUID()); heroes.remove(p.getUUID()); }

    // ---- time and memory
    @Override public int now() { return now; }
    @Override public Random rng() { return random; }
    @Override public Stage stage() { return st().stage(); }
    @Override public boolean flag(String n) { return st().flag(n); }
    @Override public void flag(String n, boolean on) { if (st().flag(n) != on) st().setFlag(n, on); }
    private CompoundTag nums() { CompoundTag d = data(); if (!d.contains("num")) d.put("num", new CompoundTag()); return d.getCompoundOrEmpty("num"); }
    @Override public int num(String n) { return nums().getIntOr(n, 0); }
    @Override public void num(String n, int v) { CompoundTag t = nums(); if (t.getIntOr(n, 0) == v) return; if (v == 0) t.remove(n); else t.putInt(n, v); dirty(); }
    @Override public void forget(String prefix) { CompoundTag t = nums(); for (String k : List.copyOf(t.keySet())) if (k.startsWith(prefix)) t.remove(k); dirty(); }
    @Override public boolean goalDone(String g) { return st().goalDone(stage(), g); }
    @Override public void goal(String g) { st().completeGoal(stage(), g); }
    @Override public void finish() { Stage s = stage(); if (s.next() != s) st().setStage(s.next()); }
    /** What earlier stages handed out at their start and what one keeps (spells, the first broom), for those who were not there. Each once. */
    void arrears(Hero h) {
        for (Stage s : Stage.values()) { if (s == stage()) break; String mark = "enter_" + s.id(); if (Lines.enter(s).isEmpty() || h.flag(mark)) continue; h.flag(mark, true);
            for (String r : Lines.enter(s)) if (r.startsWith("spell:") ? !h.has(r) : r.contains(":shooting_star") && !h.has("broom")) h.give(r); }
    }
    @Override public void supply(Hero h) {
        if (!Lines.enter(stage()).isEmpty()) h.flag("enter_" + stage().id(), true);
        for (String r : Lines.enter(stage())) {
            int star = r.lastIndexOf('*'), n = star > 0 ? Integer.parseInt(r.substring(star + 1)) : 1; String id = star > 0 ? r.substring(0, star) : r;
            if (id.startsWith("item:")) { int more = n - ((Player1) h).count(id.substring(5)); if (more > 0) h.give(id + "*" + more); } else if (!id.startsWith("spell:") || !h.has(id)) h.give(r);
        }
    }

    // ---- places
    private final Map<String, List<Vec3>> paths = new HashMap<>();
    void mapChanged() { paths.clear(); }
    @Override public List<Vec3> path(String m) {
        return paths.computeIfAbsent(m, k -> {
            List<BlockPos> l = Markers.path(k); if (!l.isEmpty()) return l.stream().map(Vec3::atBottomCenterOf).toList();
            Anchors a = stage().anchor == null ? Anchors.COURTYARD : stage().anchor; Saga.LOG.error("story: no marker {}, using {}", k, a.id()); return List.of(a.center());
        });
    }
    private final Map<String, Vec3> extra = new HashMap<>();
    @Override public Vec3 beside(String m, int k) { Vec3 v = extra.get(m + k); if (v == null) extra.put(m + k, v = besideNow(m, k)); return v; }
    private Vec3 besideNow(String m, int k) { return World.super.beside(m, k); }
    @Override public Vec3 ground(Vec3 v) {
        ServerLevel l = level(); BlockPos b = BlockPos.containing(v.x, v.y + .01, v.z); if (!l.isLoaded(b)) return v;
        for (int r = 0; r <= 3; r++) for (int dx = -r; dx <= r; dx++) for (int dz = -r; dz <= r; dz++) {
            if (Math.max(Math.abs(dx), Math.abs(dz)) != r) continue;
            for (int d = 0; d <= 5; d++) for (int s = 1; s >= -1; s -= 2) { BlockPos q = b.offset(dx, d * s, dz); if (d == 0 && s < 0 || !l.isLoaded(q)) continue; if (stands(l, q)) { double top = l.getBlockState(q).getCollisionShape(l, q).isEmpty() ? 0 : l.getBlockState(q).getCollisionShape(l, q).max(net.minecraft.core.Direction.Axis.Y); return r == 0 ? new Vec3(v.x, q.getY() + top, v.z) : new Vec3(q.getX() + .5, q.getY() + top, q.getZ() + .5); } }
        }
        return v;
    }
    @Override public Vec3 air(Vec3 v) { ServerLevel l = level(); if (l == null || !l.isLoaded(BlockPos.containing(v))) return v; return Beats.air(v, q -> { BlockPos b = BlockPos.containing(q); return l.isLoaded(b) && !l.getBlockState(b).getCollisionShape(l, b).isEmpty(); }); }
    @Override public boolean room(Vec3 v) { ServerLevel l = level(); BlockPos b = BlockPos.containing(v); return l != null && l.isLoaded(b) && l.getBlockState(b.above()).getCollisionShape(l, b.above()).isEmpty() && !l.getBlockState(b.below()).getCollisionShape(l, b.below()).isEmpty(); }
    @Override public boolean outside(Vec3 v) { return level().canSeeSky(BlockPos.containing(v).above()); }
    /** Two blocks of air (a carpet or slab may lie there) over something firm. */
    private static boolean stands(ServerLevel l, BlockPos q) {
        var in = l.getBlockState(q).getCollisionShape(l, q); if (!in.isEmpty() && in.max(net.minecraft.core.Direction.Axis.Y) > .6 || !l.getBlockState(q.above()).getCollisionShape(l, q.above()).isEmpty() || !l.getFluidState(q).isEmpty()) return false;
        var under = l.getBlockState(q.below()).getCollisionShape(l, q.below()); return !in.isEmpty() || !under.isEmpty() && under.max(net.minecraft.core.Direction.Axis.Y) >= .5 && under.max(net.minecraft.core.Direction.Axis.Y) <= 1;
    }

    // ---- people
    @Override public void place(String who, Vec3 at, Vec3 face) { people.place(who, at, face); }
    @Override public void hide(String who) { people.hide(who); }
    @Override public Vec3 where(String who) { return people.where(who); }
    @Override public void walk(String who, Vec3 to, double speed) { people.walk(who, to, speed); }
    @Override public void pose(String who, int pose) { people.pose(who, pose); }
    @Override public void release(String who) { people.release(who); }
    @Override public void releaseAll() { people.releaseAll(); }

    // ---- things
    private static final class Thing { String model, label; Vec3 at, off = Vec3.ZERO; float size, yaw; int color, flags; StoryProp body; }
    private final Map<String, Thing> things = new LinkedHashMap<>(); private final Map<UUID, String> seats = new HashMap<>();
    @Override public void prop(String id, String model, Vec3 at, float size, int color, boolean usable, String label) {
        Thing t = things.computeIfAbsent(id, k -> new Thing()); t.model = model; t.at = at; t.size = size; t.color = color; t.label = label; t.flags = usable ? StoryProp.USABLE : 0; if (t.body != null) { settle(level(), t); show(t); t.body.setYRot(t.yaw); t.body.setPos(t.at.add(t.off)); } else if (near(at) < SEEN) make(id, t);
    }
    private void show(Thing t) { t.body.show(t.model, t.label, t.color, t.size, t.flags); }
    private void make(String id, Thing t) {
        ServerLevel l = level(); if (l == null || !l.isLoaded(BlockPos.containing(t.at))) return; StoryProp p = Things.PROP.create(l, EntitySpawnReason.EVENT); if (p == null) return;
        settle(l, t); Vec3 at = t.at.add(t.off); p.id = id; p.company = tale.company(); t.body = p; show(t); p.snapTo(at.x, at.y, at.z, t.yaw, 0); if (!l.addFreshEntity(p)) t.body = null;
    }
    /** Finds the floor under it or the wall behind it. What a scene moves later keeps this distance to where the scene wants it. */
    private void settle(ServerLevel l, Thing t) { Props.Stand s = Props.stand(l, t.model, open(l, t.at)); t.off = s.at().subtract(t.at); t.yaw = s.yaw(); }
    private static boolean inside(ServerLevel l, Vec3 v) { BlockPos b = BlockPos.containing(v); for (var box : l.getBlockState(b).getCollisionShape(l, b).toAabbs()) if (box.move(b).inflate(.02).contains(v)) return true; return false; }
    /** A thing whose place is inside a block (a tap, a loose brick, a shelf) comes out on the side of the nearest player; otherwise nobody could see or touch it. */
    private Vec3 open(ServerLevel l, Vec3 v) {
        if (!inside(l, v)) return v; Vec3 best = v; double d = 1e9; ServerPlayer p = nearest(v); Vec3 eye = p == null ? v.add(0, 1, 0) : p.getEyePosition();
        for (double k = .35; k <= 2.5 && best == v; k += .3) for (Direction x : Direction.values()) { Vec3 q = v.add(x.getStepX() * k, x.getStepY() * k, x.getStepZ() * k); double e = q.distanceToSqr(eye) + (x == Direction.DOWN ? 9 : 0); if (!inside(l, q) && e < d) { d = e; best = q; } }
        return best;
    }
    private double near(Vec3 at) { double d = 1e9; for (Hero h : here()) d = Math.min(d, h.pos().distanceTo(at)); return d; }
    @Override public void aim(String id) { Thing t = things.get(id); if (t == null) return; t.flags |= StoryProp.SPELL; if (t.body != null) show(t); }
    @Override public void moveProp(String id, Vec3 to) {
        Thing t = things.get(id); if (t == null) return; Vec3 d = to.subtract(t.at); t.at = to; if (t.body == null) return;
        if (t.body.isVehicle() && d.horizontalDistanceSqr() > 1e-5) t.body.setYRot((float) Math.toDegrees(Math.atan2(-d.x, d.z))); t.body.setPos(to.add(t.off));
    }
    @Override public void lit(String id, boolean on) { Thing t = things.get(id); if (t == null) return; t.flags = on ? t.flags | StoryProp.LIT : t.flags & ~StoryProp.LIT; if (t.model.equals("gate")) t.flags = on ? t.flags & ~StoryProp.USABLE : t.flags | StoryProp.USABLE; if (t.body != null) show(t); }
    /** A gate opens for whoever comes up to it, also for a friend who has nothing to do with the scene, and closes again behind him: it can lock nobody in or out. */
    private void gates() { for (Thing t : things.values()) if (t.body != null && t.model.equals("gate") && (t.flags & StoryProp.LIT) == 0) { double d = near(t.body.position()); boolean is = (t.flags & StoryProp.AJAR) != 0, to = d < (is ? 3.2 : 1.9); if (is == to) continue; t.flags ^= StoryProp.AJAR; show(t); if (to) Fx.sound(level(), "story.door_open", t.body.position(), .8f, 1.1f); } }
    @Override public void drop(String id) { Thing t = things.remove(id); if (t != null && t.body != null) { t.body.ejectPassengers(); t.body.discard(); } }
    @Override public boolean hasProp(String id) { return things.containsKey(id); }
    @Override public void seat(Hero h, String prop) { seats.put(h.id(), prop); sit(of(h), prop); }
    private void sit(ServerPlayer p, String prop) { Thing t = things.get(prop); if (t == null) return; if (t.body == null) make(prop, t); if (t.body == null) return; if (p.getVehicle() != t.body) { p.stopRiding(); p.startRiding(t.body, true, false); } }
    @Override public void unseat(Hero h) { if (seats.remove(h.id()) == null) return; ServerPlayer p = of(h); if (p.getVehicle() instanceof StoryProp) { p.stopRiding(); p.resetFallDistance(); } }

    // ---- enemies
    private final Map<Integer, Mob> foes = new LinkedHashMap<>(); private int lastFoe;
    static final String FOE = "hogwarts_saga.scene_foe";
    @Override public int foe(String kind, Vec3 at, double health) {
        ServerLevel l = level(); if (l == null || !l.isLoaded(BlockPos.containing(at)) || foes.size() >= 24) return -1;
        health *= Skills.strength(of(party()), Math.max(1, stage().chapter));
        Mob m = body(kind, l, health); if (m == null) return -1;
        m.snapTo(at.x, at.y, at.z, random.nextFloat() * 360, 0); m.addTag(FOE); m.setPersistenceRequired();
        var hp = m.getAttribute(Attributes.MAX_HEALTH); if (hp != null) { hp.setBaseValue(Math.max(2, health)); m.setHealth(m.getMaxHealth()); }
        var far = m.getAttribute(Attributes.FOLLOW_RANGE); if (far != null) far.setBaseValue(40);
        foes.put(++lastFoe, m); if (!l.addFreshEntity(m)) { foes.remove(lastFoe); return -1; }                                 // known before it is in the world, see Director.stale
        ServerPlayer p = nearest(at); if (p != null) m.setTarget(p); Fx.burst(l, "smoke_apparate", at.add(0, 1, 0), 0xFF20202A, .8f); return lastFoe;
    }
    private Mob body(String kind, ServerLevel l, double health) {
        EntityType<?> t = switch (kind) { case "spider" -> ModEntities.ACROMANTULA; case "troll" -> ModEntities.TROLL; case "dementor" -> ModEntities.DEMENTOR; case "pixie" -> type("cornish_pixie"); case "grindylow" -> type("grindylow"); case "skrewt" -> type("blast_ended_skrewt"); default -> null; };
        if (t != null && t.create(l, EntitySpawnReason.EVENT) instanceof Mob m) return m;
        StoryFoe f = Things.FOE.create(l, EntitySpawnReason.EVENT); if (f != null) f.become(kind.equals("eater") || kind.equals("duellist") ? kind : "shade", health); return f;
    }
    private static EntityType<?> type(String id) { return BuiltInRegistries.ENTITY_TYPE.getOptional(Saga.id(id)).orElse(null); }
    /** Enemies of a scene go for those who play it; an explorer who comes close is only their second choice. */
    private ServerPlayer nearest(Vec3 at) { ServerPlayer p = nearest(party(), at); return p != null ? p : nearest(here(), at); }
    private static ServerPlayer nearest(List<Hero> l, Vec3 at) { ServerPlayer best = null; double d = 1600; for (Hero h : l) { if (h.busy() || of(h).isCreative()) continue; double k = h.pos().distanceToSqr(at); if (k < d) { d = k; best = of(h); } } return best; }
    int foeId(Entity e) { for (var x : foes.entrySet()) if (x.getValue() == e) return x.getKey(); return -1; }
    @Override public boolean alive(int f) { Mob m = foes.get(f); if (m == null) return false; if (m.isAlive() && m.level() == level()) return true; foes.remove(f); return false; }
    @Override public void hold(int f, int ticks) { Mob m = foes.get(f); if (m == null) return; m.getNavigation().stop(); m.setDeltaMovement(0, Math.min(0, m.getDeltaMovement().y), 0); m.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOWNESS, ticks, 9, false, false)); }
    @Override public Vec3 foeAt(int f) { Mob m = foes.get(f); return m == null ? Vec3.ZERO : m.position(); }
    @Override public void dismiss(int f) { Mob m = foes.remove(f); if (m == null || !m.isAlive()) return; if (m.level() instanceof ServerLevel l) Fx.burst(l, "smoke_apparate", m.position().add(0, 1, 0), 0xFF20202A, .8f); m.discard(); }

    @Override public void shine(int f) { Mob m = foes.get(f); if (m != null) m.setGlowingTag(true); }
    private record Dive(Mob m, Vec3 over, Vec3 way, int[] age) {}
    private final List<Dive> dives = new ArrayList<>();
    @Override public void swoop(Vec3 at) {
        ServerLevel l = level(); if (l == null || !l.isLoaded(BlockPos.containing(at)) || dives.size() > 3) return; Mob m = ModEntities.HIPPOGRIFF.create(l, EntitySpawnReason.EVENT); if (m == null) return;
        double a = random.nextDouble() * Math.PI * 2; Dive d = new Dive(m, at, new Vec3(Math.cos(a), 0, Math.sin(a)), new int[1]); m.setNoAi(true); m.setNoGravity(true); m.setPermanentlyInvulnerable(true); m.addTag(FOE); fly(d); divers.add(m);
        if (!l.addFreshEntity(m)) { divers.remove(m); return; } dives.add(d); Fx.sound(l, "minecraft:entity.phantom.flap", at, 1.5f, .7f);
    }
    private final Set<Entity> divers = new HashSet<>();
    boolean known(Entity e) { return foeId(e) >= 0 || divers.contains(e); }
    /** Down from one side, low over the place and up again on the other. */
    private static void fly(Dive d) { double t = d.age[0] / 20.0 - 1; Vec3 p = d.over.add(d.way.scale(t * 16)).add(0, 1.2 + t * t * 13, 0); float yaw = (float) Math.toDegrees(Math.atan2(-d.way.x, d.way.z)); d.m.setPos(p); d.m.setYRot(yaw); d.m.setYBodyRot(yaw); d.m.setYHeadRot(yaw); d.m.setXRot((float) (-t * -30)); }
    private void dive() { dives.removeIf(d -> { d.age[0] += 2; if (d.age[0] == 20) Fx.burst(level(), "dust", d.over, 0xFFC8B090, 2); if (d.age[0] <= 40 && d.m.isAlive()) { fly(d); return false; } d.m.discard(); divers.remove(d.m); return true; }); }

    // ---- words
    /** Lines wait for each other, for each player alone. */
    private record Spoken(String scene, int line) {}
    private final Map<UUID, ArrayDeque<Spoken>> spoken = new HashMap<>(); private final Map<UUID, Integer> free = new HashMap<>();
    Object[] args(Hero h) {
        List<String> other = party().stream().filter(x -> !x.id().equals(h.id())).sorted(Comparator.comparingDouble(x -> x.pos().distanceToSqr(h.pos()))).map(Hero::name).toList();
        return new Object[]{h.name(), other.isEmpty() ? Lines.name("ottilie") : Component.literal(other.getFirst()), other.isEmpty() ? Component.literal(h.name()) : names(h.name(), other)};
    }
    /** The nearest friend is {friend}; {both} is everybody: "A, B and C". */
    static Component names(String first, List<String> others) { StringBuilder b = new StringBuilder(first); for (String o : others.subList(0, others.size() - 1)) b.append(", ").append(o); return Lines.text("ui.both", b.toString(), others.getLast()); }
    private Dialogue.Line line(Hero h, String scene, int i) { Lines.Scene s = Lines.scene(scene); return new Dialogue.Line(Lines.name(s.who().get(i)), Lines.text(scene + "." + i, args(h)), s.mood().get(i)); }
    @Override public void say(List<Hero> to, String scene) {
        Lines.Scene s = Lines.scene(scene); if (s == null) { Saga.LOG.error("story: no text for {}", scene); return; }
        for (Hero h : to) { if (!here(h) || !inScene(h)) continue; var q = spoken.computeIfAbsent(h.id(), k -> new ArrayDeque<>()); if (q.size() > 8) q.clear(); for (int i = 0; i < s.who().size(); i++) q.add(new Spoken(scene, i)); }
    }
    private void speak() {
        for (Hero h : here()) {
            var q = spoken.get(h.id()); if (q == null || q.isEmpty() || now < free.getOrDefault(h.id(), 0) || talking(h)) continue;
            Spoken s = q.poll(); int t = Lines.ticks(Lines.scene(s.scene).len()[s.line]); Dialogue.subtitle(List.of(of(h)), line(h, s.scene, s.line), t); free.put(h.id(), now + t);
            SagaNpc n = people.body(Lines.scene(s.scene).who().get(s.line)); if (n != null && n.distanceToSqr(of(h)) < 400) { n.lookUntil = now + t; n.talk(Lines.scene(s.scene).mood().get(s.line), t * 7 / 10); }
        }
    }
    @Override public int length(String scene) { return Lines.length(scene); }
    @Override public boolean has(String id) { return Lines.has(id); }
    private final Map<UUID, Runnable> talks = new HashMap<>();
    @Override public boolean talking(Hero h) { return talks.containsKey(h.id()); }
    @Override public void open(Hero h, String who, String scene, IntConsumer then) {
        Track at = Track.scene(); IntConsumer done = i -> Track.in(at, () -> then.accept(i));
        Lines.Scene s = Lines.scene(scene); if (s == null) { Saga.LOG.error("story: no text for {}", scene); done.accept(0); return; }
        if (talking(h) || !here(h)) { done.accept(-1); return; }
        List<Dialogue.Line> l = new ArrayList<>(); for (int i = 0; i < s.who().size(); i++) l.add(line(h, scene, i));
        List<Component> c = new ArrayList<>(); for (int i = 0; i < s.choices(); i++) c.add(Lines.text(scene + ".c" + i, args(h)));
        UUID id = h.id(); boolean[] once = new boolean[1]; IntConsumer end = i -> { if (once[0]) return; once[0] = true; talks.remove(id); SagaNpc n = people.body(who); if (n != null) { n.lookUntil = now + 30; n.talk("", 0); } done.accept(i); };
        talks.put(id, () -> end.accept(-1)); SagaNpc n = people.body(who); if (n != null) { n.lookUntil = now + 2400; int own = s.who().indexOf(who); if (own >= 0) n.talk(s.mood().get(own), Lines.length(scene) * 7 / 10); }
        Dialogue.open(of(h), n, new Dialogue.Script(l, c), end);
    }
    @Override public void ask(Hero h, String q, int seconds, IntConsumer then) { Track at = Track.scene(); IntConsumer a = i -> Track.in(at, () -> then.accept(i)); if (here(h)) Dialogue.ask(of(h), Lines.text(q, args(h)), seconds, a); else a.accept(0); }
    @Override public void unask(Hero h, String q) { if (here(h)) Dialogue.withdraw(of(h), Lines.text(q, args(h))); }
    @Override public void lend(Hero h) {
        ServerPlayer p = of(h); if (!here(h) || p.isPassenger() || p.isShiftKeyDown() || h.busy() || h.has("broom")) return;
        var t = com.magicwizard.entity.BroomType.SHOOTING_STAR; var b = new com.magicwizard.entity.BroomEntity(com.magicwizard.entity.ModEntities.BROOMS.get(t), p.level(), t);
        b.setPos(p.getX(), p.getY() + .3, p.getZ()); b.setYRot(p.getYRot()); p.level().addFreshEntity(b); if (p.startRiding(b)) tell(h, "tell.lent_broom", null); else b.discard();
    }
    @Override public void tell(Hero h, String text, String spell) {
        if (!here(h)) return; var s = spell == null || spell.equals("any") ? null : com.magicwizard.spell.SpellRegistry.byId(spell); Component name = spell == null ? Component.empty() : s != null ? s.displayName() : Lines.text("tell.any_spell");
        Dialogue.subtitle(List.of(of(h)), new Dialogue.Line(Component.empty(), Lines.text(text, name), "neutral"), 60); Fx.sound(level(), "mastery.miss", h.pos(), .35f, 1.5f);
    }
    @Override public void card(String small, String large) { List<Hero> l = Track.scene() == null ? party() : Track.scene().audience(); Dialogue.card(of(l), Lines.text("card." + small), Lines.text("card." + large)); }
    @Override public void toast(Hero h, String text, String icon) { Dialogue.toast(of(h), Lines.text(text, args(h)), Component.empty(), icon); }

    // ---- show
    @Override public void fx(String b, Vec3 at, int color, float size) { Fx.burst(level(), b, at, color, size); }
    @Override public void beam(String k, Vec3 a, Vec3 b, int color, int ticks) { Fx.beam(level(), k, a, b, color, ticks); }
    @Override public void hush(String id) { var stop = new net.minecraft.network.protocol.game.ClientboundStopSoundPacket(Saga.id(id), null); for (ServerPlayer p : of(here())) p.connection.send(stop); }
    @Override public void sound(String id, Vec3 at, float v, float p) { Fx.sound(level(), id, at, v, p); }
    @Override public void screen(Hero h, String e, int t) { if (inScene(h)) Fx.screen(of(h), e, t); }
    @Override public void shake(Vec3 at, float s, float r) { Fx.shake(level(), at, s, r); }
    @Override public void sky(String mood) { sky(mood, 60); }
    /** Over those who follow. Somebody who explores on his own has the sky of the day. */
    void sky(String mood, int fade) { for (Hero h : here()) Fx.sky(of(h), party().contains(h) ? mood : null, fade); }
    @Override public void time(int t) { Director.hour(this, t, 60); }
    @Override public void camera(List<Hero> who, double[]... keys) { List<ServerPlayer> l = of(who.stream().filter(h -> !h.busy()).toList()); if (!l.isEmpty()) Fx.cinematic(l, Arrays.stream(keys).map(k -> new Fx.CamKey(new Vec3(k[0], k[1], k[2]), (float) k[3], (float) k[4], (int) k[5])).toList(), () -> {}); }
    /** What this story wants of the blocks of the world; whether it is done is decided for all stories together, see {@link SharedBlocks}. */
    @Override public void change(String what, boolean on) { num("want." + what, on ? 1 : 0); blocks.look(what); }

    // ---- moving players
    @Override public void hop(Hero h, String marker) { if (marker.indexOf('#') < 0 && Markers.has(marker)) Travel.hop(of(h), marker); else hopTo(h, ground(at0(marker))); }
    @Override public void hopTo(Hero h, Vec3 to) { ServerPlayer p = of(h); if (!here(h)) return; if (inside(level(), to.add(0, 1.2, 0))) to = ground(to); p.stopRiding(); p.teleportTo(level(), to.x, to.y, to.z, Set.of(), p.getYRot(), p.getXRot(), true); p.resetFallDistance(); }
    @Override public void push(Hero h, Vec3 from, double strength) {
        ServerPlayer p = of(h); Vec3 d = p.position().subtract(from).multiply(1, 0, 1); d = d.lengthSqr() < .001 ? p.getLookAngle().multiply(-1, 0, -1) : d.normalize(); p.setDeltaMovement(d.x * strength, .32, d.z * strength); p.connection.send(new ClientboundSetEntityMotionPacket(p));
    }

    // ---- other modules
    @Override public boolean lesson(Hero h, Subject s, int n) { return Skills.startLesson(of(h), s, n); }
    @Override public boolean exam(Hero h, Subject s, int r) { return Skills.startExam(of(h), s, r); }
    @Override public boolean passed(Hero h, Subject s, int n) { return Skills.passed(of(h), s, n); }
    @Override public Subject favourite(Hero h) { return st().player(of(h)).favourite(); }
    @Override public void favourite(Hero h, Subject s) { var d = st().player(of(h)); d.setFavourite(s); d.setDirty(); }
    @Override public String teacher(Subject s) { return switch (s) { case CHARMS -> "flitwick"; case DEFENCE -> stage().ordinal() < Stage.C3_LAKE.ordinal() ? "crane" : "lupin"; case FLYING -> "hooch"; case POTIONS -> "snape"; case HERBOLOGY -> "sprout"; case CREATURES -> "hagrid"; case ASTRONOMY -> "sinistra"; case TRANSFIGURATION -> "mcgonagall"; case DUELLING -> "caspian"; }; }
    private static BossId bossOf(String id) { for (BossId b : BossId.values()) if (b.id().equals(id)) return b; return null; }
    @Override public boolean boss(String id, List<Hero> who) { BossId b = bossOf(id); List<ServerPlayer> l = of(who); return b != null && !l.isEmpty() && Bosses.registered(b) && Bosses.start(b, level(), l) != null; }
    @Override public boolean bossExists(String id) { BossId b = bossOf(id); return b != null && Bosses.registered(b); }
    @Override public boolean bossRunning(String id) { BossId b = bossOf(id); return b != null && Bosses.running(b) != null; }
    @Override public void xp(Hero h, Subject s, String source) { Skills.addXp(of(h), s, 25, source); }
    @Override public void happened(Hero h, String what) { SagaEvents.happened(of(h), what); }
    @Override public void points(Hero h, int n, String reason) { if (h.house() != null) st().addPoints(h.house(), n, "points.hogwarts_saga." + reason); else if (n > 0) h.give("points*" + n); }
    @Override public int rank(Hero h, Subject s) { return Skills.getRank(of(h), s); }
    @Override public void wand(Hero h, String item) { ServerPlayer p = of(h); Rewards.deliver(p, new ItemStack(Player1.item(item))); FirstMeetings.markDone(p, "wand_ceremony"); SagaEvents.WAND_CHOSEN.invoker().on(p, item); }
    /** Set by the listener in Director: magic announces a sorting that goes through FH; without magic we do. */
    boolean heard;
    @Override public void sort(Hero h, String house) {
        ServerPlayer p = of(h); heard = false; for (House x : House.values()) if (x.id().equals(house)) HouseManager.set(p, x);
        if (!heard) SagaEvents.HOUSE_CHOSEN.invoker().on(p, SagaState.House.byId(house));
    }

    private record Later(int at, Runnable run) {}
    private final List<Later> later = new ArrayList<>();
    void later(int ticks, Runnable r) { later.add(new Later(now + ticks, r)); }

    // ---- every two ticks
    void tick() {
        now += 2; ServerLevel l = level(); if (l == null) return; List<Hero> here = here();
        if (!later.isEmpty()) for (Later x : List.copyOf(later)) if (now >= x.at) { later.remove(x); x.run.run(); }
        story.tick(); people.tick(l, of(here), now); speak(); gates(); if (!dives.isEmpty()) dive();
        if (now % 10 < 2) {
            for (var e : things.entrySet()) { Thing t = e.getValue(); if (t.body != null && !t.body.isAlive()) t.body = null; double d = near(t.at); if (t.body == null) { if (d < SEEN) make(e.getKey(), t); } else if (d > GONE) { t.body.discard(); t.body = null; } }
            for (Hero h : here) { String s = seats.get(h.id()); if (s != null) sit(of(h), s); }
            for (Mob m : foes.values()) if (m.isAlive() && (m.getTarget() == null || !m.getTarget().isAlive() || m.getTarget() instanceof Player p && p.isCreative())) { ServerPlayer p = nearest(m.position()); if (p != null) m.setTarget(p); }
        }
    }
    void clear() { people.clear(); for (Thing t : things.values()) if (t.body != null) t.body.discard(); things.clear(); for (Mob m : foes.values()) m.discard(); foes.clear(); for (Entity e : divers) e.discard(); divers.clear(); dives.clear(); }
}
