package dev.sagatest;

import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.*;

import java.util.*;
import java.util.function.BiConsumer;

import static dev.sagatest.SagaTest.*;

/**
 * Plan "boss": one player fights all seven, one after the other, with the inputs a client would send: aimed spells from the wand, bolts, blows, presses of a key.
 * He walks with the game's own collision. He is healed a little all the time, so that what is tested is the way through a fight and not his skill. "boss:troll,nagini" plays only those, "boss2" with a friend.
 */
final class Bouts {
    private static ServerPlayer p, q; private static final List<String> SEEN = new ArrayList<>();
    private static final Map<BossId, Integer> WON = new EnumMap<>(BossId.class), LOST = new EnumMap<>(BossId.class);
    /** Who walks against something for a second goes round it. */
    private static final Map<UUID, int[]> ROUND = new HashMap<>();
    private static Object fight; private static int t, last, wipes, falls; private static String note = ""; private static Map<BlockPos, BlockState> before;

    // ---------- hands
    private static Object f(String n) { return Doors.get(fight, n); }
    private static String state() { return f("state").toString(); }
    private static int phase() { return (int) f("phase"); }
    private static String doing() { return (String) Doors.call(fight, "doing"); }
    private static boolean open() { return (boolean) Doors.call(fight, "isOpen"); }
    private static ServerLevel level() { return p.level(); }
    private static void look(ServerPlayer x, Vec3 at) { x.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, at); }
    @SuppressWarnings("unchecked") static void input(ServerPlayer x, String op, CompoundTag tag) { ((Map<String, BiConsumer<ServerPlayer, CompoundTag>>) Doors.get(Doors.type("dev.saga.magic.Net"), "SERVER")).get(op).accept(x, tag); }
    private static void bolt(ServerPlayer x) { input(x, "bolt", new CompoundTag()); }
    static void cast(ServerPlayer x, String id) { Doors.call(Doors.type("dev.saga.magic.input.Wands"), "select", x, id); com.magicwizard.spell.Spell s = com.magicwizard.spell.SpellRegistry.byId(id); if (s == null) { if (SEEN.add("no spell " + id)) Saga.LOG.info("HAS no spell {}", id); return; } com.magicwizard.magic.MagicManager.castSelected(x); }
    private static void hold(ServerPlayer x, java.util.function.Predicate<ItemStack> is) { for (int i = 0; i < 9; i++) if (is.test(x.getInventory().getItem(i))) { x.getInventory().setSelectedSlot(i); return; } for (int i = 9; i < 36; i++) if (is.test(x.getInventory().getItem(i))) { ItemStack a = x.getInventory().getItem(i); x.getInventory().setItem(i, x.getInventory().getItem(1)); x.getInventory().setItem(1, a); x.getInventory().setSelectedSlot(1); return; } }
    private static boolean wand(ItemStack s) { return com.magicwizard.item.ModItems.isWand(s); }
    private static boolean sword(ItemStack s) { return BuiltInRegistries.ITEM.getKey(s.getItem()).getPath().equals("godric_gryffindor_sword"); }
    private static boolean has(ServerPlayer x, java.util.function.Predicate<ItemStack> is) { return x.getInventory().hasAnyMatching(is); }
    /** As the keys W and space would do it: 0.25 blocks a tick, falling, steps, a hop if something is in the way. */
    private static boolean walk(ServerPlayer x, Vec3 to, double near) {
        int[] k = ROUND.computeIfAbsent(x.getUUID(), u -> new int[2]); if (k[1] > 0) { k[1]--; Vec3 s = new Vec3(to.z - x.getZ(), 0, x.getX() - to.x).normalize().scale(.25); x.move(MoverType.SELF, new Vec3(s.x, x.onGround() ? -.08 : -.4, s.z)); return false; }
        Vec3 d = new Vec3(to.x - x.getX(), 0, to.z - x.getZ()); double l = d.length(); Vec3 was = x.position(); Vec3 go = l <= near ? Vec3.ZERO : d.normalize().scale(Math.min(.25, l));
        x.move(MoverType.SELF, new Vec3(go.x, x.onGround() ? -.08 : -.4, go.z)); if (l > near && was.distanceTo(new Vec3(x.getX(), was.y, x.getZ())) < .05) { x.move(MoverType.SELF, new Vec3(0, 1.25, 0)); x.move(MoverType.SELF, new Vec3(go.x * 3, 0, go.z * 3)); }
        if (l > near && was.distanceTo(x.position()) < .05) { if (++k[0] > 20) { k[0] = 0; k[1] = 30; } } else k[0] = 0; return l <= near;
    }
    private static void attack(ServerPlayer x, Entity e) { if (x.getAttackStrengthScale(.5f) > .9f) { look(x, e.getBoundingBox().getCenter()); x.attack(e); x.swing(InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, true); } }
    private static LivingEntity boss() { return (LivingEntity) f("boss"); }
    private static Vec3 centre(Entity e) { return e.getBoundingBox().getCenter(); }
    private static final List<String> HARM = List.of("desmaius", "confringo", "reducto", "incendio", "diffindo", "expelliarmus");
    private static void shoot(ServerPlayer x, Entity e) { if (e == null || !wand(x.getMainHandItem())) hold(x, Bouts::wand); if (e == null) return; look(x, centre(e)); if (t % 16 == 0) bolt(x); else if (t % 30 == 7) cast(x, HARM.get(t / 30 % HARM.size())); }

    static void shoot1(ServerPlayer x, Entity e, int now) { t = now; shoot(x, e); }
    /** One tick of whatever fight this player is in: for the story. */
    static void drive(ServerPlayer x) {
        Object now = Bosses.fightOf(x); if (now != fight) { fight = now; p = x; q = null; t = 0; } t++; x.level().getChunkSource().move(x); String s = state() + phase(); if (!s.equals(note)) { Saga.LOG.info("HAS fight {} {} at {}", fight.getClass().getSimpleName(), s, t); note = s; }
        if (t % 1000 == 0) { Entity b = (Entity) f("boss"); StringBuilder v = new StringBuilder(); for (String n : List.of("hp", "attempt", "time", "phaseTime", "restLeft", "doing", "up", "shield", "stepped", "combo", "foes", "fire", "down", "later")) try { v.append(n).append('=').append(f(n)).append(' '); } catch (RuntimeException e) { } Saga.LOG.info("HAS inside health {} sees {} {} boss {} gone {} me {} magic {}", x.getHealth(), b != null && x.hasLineOfSight(b), v, b == null ? null : b.position(), b != null && b.isRemoved(), x.position(), x.getMainHandItem()); }
        if (Integer.getInteger("sagatest.weak", 0) == phase() && (int) f("attempt") < 6 && state().equals("FIGHT") && x.getHealth() > 2) x.setHealth(2);
        if (Integer.getInteger("sagatest.wipe", 0) == phase() && (int) f("phaseTime") == 90 + 37 * (int) f("attempt") && (int) f("attempt") < 8) Doors.call(fight, "wipe");
        String keep = note; if (state().equals("FIGHT") || state().equals("OUTRO")) for (BossId id : BossId.values()) if (Bosses.running(id) == now) play(id, x); note = keep;
    }

    // ---------- how each of them is fought
    private static void play(BossId id, ServerPlayer x) {
        Vec3 mid = (Vec3) f("mid"); LivingEntity b = boss(); if (b == null) return; double d = Math.hypot(b.getX() - x.getX(), b.getZ() - x.getZ());
        switch (id) {
            case TROLL -> { walk(x, b.position(), 7); if (List.of("slam", "sweep").contains(doing()) && t % 5 == 0) { look(x, centre(b)); cast(x, "wingardium_leviosa"); } else shoot(x, b); }
            case BASILISK -> {
                if (Boolean.TRUE.equals(f("diary"))) { BlockPos m = Markers.has("story.diary") ? Markers.path("story.diary").getFirst() : new BlockPos(0, 30, 11); walk(x, Vec3.atBottomCenterOf(m), 1.4); return; }
                if (phase() == 2 && has(x, Bouts::sword)) { hold(x, Bouts::sword); walk(x, b.position(), 2); if (open() && d < 5) attack(x, b); else if (t % 40 == 0) { hold(x, Bouts::wand); look(x, centre(b)); bolt(x); } return; }
                walk(x, phase() == 2 ? b.position() : mid, phase() == 2 ? 4 : 5); if (phase() == 1 && !open()) { Vec3 v = Vec3.directionFromRotation(0, b.getYRot()); look(x, centre(b).add(0, -1.5, 0)); if (t % 16 == 0) bolt(x); else if (t % 30 == 7) cast(x, HARM.get(t / 30 % HARM.size())); } else shoot(x, b);
            }
            case DEMENTORS -> { List<?> ones = (List<?>) f("ones"); Entity near = null; for (Object o : ones) if (!(boolean) Doors.get(o, "gone")) { Entity e = (Entity) Doors.get(o, "body"); if (near == null || e.distanceTo(x) < near.distanceTo(x)) near = e; } walk(x, mid, 2); if (near == null) return; hold(x, Bouts::wand); look(x, centre(near)); if (t % 25 == 3) cast(x, "patronus"); else if (t % 25 == 13) cast(x, "lumos_solem"); else if (t % 12 == 0) bolt(x); }
            case DRAGON -> {
                Vec3 nest = (Vec3) f("nest"); if (phase() < 3) { if (phase() == 2 && ((Map<?, ?>) f("carries")).containsKey(x.getUUID())) { look(x, centre(b)); x.swing(InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, true); walk(x, x.position(), 1); return; }
                    if (phase() == 2 && (int) f("baitLeft") == 0) { Entity r = ((List<?>) f("roasts")).stream().map(o -> (Entity) o).filter(e -> !e.isRemoved()).min(Comparator.comparingDouble(e -> e.distanceTo(x))).orElse(null); if (r != null) { if (walk(x, r.position(), .5)) note = "roast"; return; } } walk(x, nest, 1); if (t % 20 == 0) { look(x, centre(b)); bolt(x); } return; }
                if (!x.isPassenger()) { hold(x, s -> BuiltInRegistries.ITEM.getKey(s.getItem()).getPath().startsWith("nimbus")); if (t % 20 == 0) { Saga.LOG.info("HAS calls the broom: {} holds {}", x.position(), x.getMainHandItem()); input(x, "broom", new CompoundTag()); } return; }
                Entity v = x.getVehicle(); Vec3 to = nest.add(0, 1.5, 0).subtract(v.position()); v.setPos(v.position().add(to.normalize().scale(Math.min(.45, to.length())))); v.positionRider(x); note = "rides"; if (t % 100 == 0) Saga.LOG.info("HAS rides {} at {} to {}", v, v.position(), nest);
            }
            case NAGINI -> {
                boolean dying = (boolean) f("dying"); if (dying) { if (has(x, Bouts::sword)) { hold(x, Bouts::sword); if (walk(x, b.position(), 2)) attack(x, b); } return; }
                if (phase() == 1) { hold(x, Bouts::wand); Entity g = (Entity) f("girl"); if (g != null && t > 60) { look(x, centre(g)); if (t % 20 == 0) cast(x, "revelio"); } walk(x, x.position(), 1); return; }
                if (f("coiled") == x) { note = "coiled"; if (t % 9 == 0) x.swing(InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, true); return; }
                boolean hidden = (boolean) Doors.call(b, "flag", Doors.get(b.getClass(), "HIDDEN")); walk(x, hidden ? mid : b.position(), 4); if (!hidden) { if (t % 120 == 0) { look(x, centre(b)); cast(x, "lumos_solem"); } else shoot(x, b); }
            }
            case VOLDEMORT_RETURN -> {
                if (phase() == 4) { walk(x, (Vec3) f("cup"), .8); return; } if (f("chained") == x) { note = "chained"; if (q != null && x == p) return; if (t % 15 == 0) cast(x, "relashio"); return; } if (BeamStruggle.active(x)) { tap(x); return; }
                walk(x, mid, 3); shoot(x, b);
            }
            case VOLDEMORT_FINAL -> {
                if (BeamStruggle.active(x)) { tap(x); return; } hold(x, Bouts::wand);
                if (phase() == 4) { walk(x, b.position(), 7); if ((int) f("stage4") == 3) { look(x, centre(b)); if (t % 15 == 0) { cast(x, "expelliarmus"); } } return; }
                Entity fire = (Entity) f("fire"); if (fire != null) { note = "fire snake"; walk(x, fire.position(), 6); look(x, centre(fire)); if (t % 25 == 0) cast(x, "aguamenti"); else if (t % 16 == 0) bolt(x); return; }
                Entity foe = null; for (Object o : (List<?>) f("foes")) foe = (Entity) Doors.get(o, "body"); if (foe != null) { walk(x, foe.position(), x.hasLineOfSight(foe) ? 8 : 2); shoot(x, foe); return; } walk(x, b.position(), 7); shoot(x, b);
            }
        }
    }
    /** Seven presses a second. */
    private static void tap(ServerPlayer x) { note = "beam"; if (t % 3 == 0) { CompoundTag c = new CompoundTag(); c.putInt("n", 1); input(x, "beam", c); } }

    /** Every dialogue and question is answered at once with the first choice, every camera run ends at once. */
    private static void answers() {
        var old = (Dialogue.Provider) Doors.get(Dialogue.class, "impl");
        Dialogue.provide(new Dialogue.Provider() {
            public void open(ServerPlayer a, Entity e, Dialogue.Script s, java.util.function.IntConsumer done) { Saga.LOG.info("HAS said {} choices {}", s.lines().size(), s.choices().size()); done.accept(0); }
            public void subtitle(List<ServerPlayer> to, Dialogue.Line l, int k) { old.subtitle(to, l, k); } public void titleCard(List<ServerPlayer> to, int c) { old.titleCard(to, c); }
            public void card(List<ServerPlayer> to, net.minecraft.network.chat.Component s, net.minecraft.network.chat.Component l) { old.card(to, s, l); } public void toast(ServerPlayer a, net.minecraft.network.chat.Component s, net.minecraft.network.chat.Component l, String i) { old.toast(a, s, l, i); }
            public void ask(ServerPlayer a, net.minecraft.network.chat.Component s, int k, java.util.function.IntConsumer d) { d.accept(1); }
        });
    }
    private static Map<BlockPos, BlockState> blocks(BossId id) { BlockPos m = Markers.pos(id.marker, id.anchor); int r = Math.min(40, id.radius + 4); Map<BlockPos, BlockState> out = new HashMap<>(); for (BlockPos b : BlockPos.betweenClosed(m.offset(-r, -8, -r), m.offset(r, 18, r))) if (p.level().isLoaded(b)) out.put(b.immutable(), p.level().getBlockState(b)); return out; }

    static void bouts(String which) {
        boolean two = which.startsWith("boss2"); Set<String> only = which.contains(":") ? Set.of(which.substring(which.indexOf(':') + 1).split("[,+]")) : Set.of();
        once("fighters", () -> { p = Plan.p; if (two) q = join("Friend"); }); pause(two ? 140 : 5);
        once("go", () -> { for (ServerPlayer x : us()) Travel.force(x, Anchors.GREAT_HALL); }); pause(60); step("at school", 60000, () -> us().stream().allMatch(Saga::inHogwarts)); pause(40);
        once("map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, dev.saga.core.world.MapPlacer::complete); once("map", () -> check(dev.saga.core.world.MapPlacer.complete(), "the map is built"));
        once("ready", () -> { answers(); SagaEvents.BOSS_DEFEATED.register((s, id, l) -> WON.merge(id, 1, Integer::sum)); SagaEvents.BOSS_FAILED.register((s, id, l, k) -> LOST.merge(id, 1, Integer::sum));
            SagaEvents.SPELL_CAST.register((x, id) -> { if (fight != null && fight.getClass().getSimpleName().equals("FinalFight") && phase() == 4) Saga.LOG.info("HAS cast {} at {}", id, t); });
            for (ServerPlayer x : us()) { StoryMode.choose(x, false); x.getInventory().clearContent(); x.getInventory().setItem(0, Doors.wand()); x.getInventory().setSelectedSlot(0); for (int i = 0; i < com.magicwizard.spell.SpellRegistry.count(); i++) com.magicwizard.magic.MagicManager.learn(x, com.magicwizard.spell.SpellRegistry.byIndex(i)); com.magicwizard.magic.MagicManager.drainCooldowns(x, -(1L << 42)); } });
        for (BossId id : BossId.values()) if (only.isEmpty() || only.contains(id.id())) { bout(id, two); if (!two) beaten(id); }
        once("done", () -> Saga.LOG.info("HAS won {} lost {}", WON, LOST));
    }
    /** Nobody fights back: whoever falls kneels, wakes up and may try again, and who goes away ends it. */
    private static void beaten(BossId id) {
        int[] n = {0, 0, 0}; once("again " + id, () -> { LOST.clear(); BlockPos m = Markers.pos(id.marker, id.anchor); p.setHealth(20); p.teleportTo(Saga.hogwarts(server), m.getX() + .5, m.getY() + .1, m.getZ() + 3.5, Set.of(), 180, 0, true); p.level().getChunkSource().move(p); fight = Bosses.start(id, Saga.hogwarts(server), us()); check(fight != null, id.id() + ": it can be fought again"); });
        step(id.id() + " lost", 9000, () -> { if (!((Bosses.Fight) fight).running()) return true; if (!p.isAlive()) n[1]++; if (state().equals("WIPE")) n[0]++; LivingEntity b = boss(); if (state().equals("FIGHT") && b != null && p.isAlive() && id != BossId.DRAGON) walk(p, b.position(), 2); else if (id == BossId.DRAGON) walk(p, b == null ? p.position() : b.position(), 5); p.setHealth(Math.min(p.getHealth(), 8)); return n[0] > 0 && state().equals("FIGHT") && ++n[2] > 60 || ++t > 400000; });
        once("after the defeat", () -> { check(n[0] > 0 && n[1] == 0 && p.isAlive() && ((Bosses.Fight) fight).running(), id.id() + ": a defeat is a pause and a new attempt, nobody dies: pause " + n[0] + " ticks, dead " + n[1] + ", attempt " + f("attempt")); BlockPos g = Anchors.GREAT_HALL.pos(); p.setHealth(20); p.teleportTo(Saga.hogwarts(server), g.getX() + .5, g.getY(), g.getZ() + .5, Set.of(), 180, 0, true); p.level().getChunkSource().move(p); });
        step(id.id() + " left", 600, () -> !((Bosses.Fight) fight).running()); once("left", () -> { check(!((Bosses.Fight) fight).running() && LOST.getOrDefault(id, 0) == 2, id.id() + ": who goes away ends it (one event for the defeat, one for leaving): " + LOST); p.removeAllEffects(); }); pause(40);
    }
    private static List<ServerPlayer> us() { return q == null ? List.of(p) : List.of(p, q); }
    private static void bout(BossId id, boolean two) {
        int[] top = {0}; StringBuilder way = new StringBuilder(); int[] n = {0, 0};
        once("walk to " + id, () -> { BlockPos m = Markers.pos(id.marker, id.anchor); for (ServerPlayer x : us()) { x.teleportTo(Saga.hogwarts(server), m.getX() + .5, m.getY() + .1, m.getZ() + 3.5, Set.of(), 180, 0, true); x.level().getChunkSource().move(x); } }); pause(160);
        once("begin " + id, () -> { before = blocks(id); t = wipes = falls = last = 0; top[0] = 0; note = ""; for (ServerPlayer x : us()) x.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); fight = Bosses.start(id, Saga.hogwarts(server), us()); check(fight != null && ((Bosses.Fight) fight).running(), id.id() + ": the fight begins"); });
        step(id.id() + " to the end", 9000, () -> {
            if (fight == null || !((Bosses.Fight) fight).running()) return true; t++; int ph = phase(); String s = state() + ph; if (!way.toString().endsWith(s + " ")) { way.append(t).append(':').append(s).append(' '); if (state().equals("WIPE")) wipes++; } top[0] = Math.max(top[0], ph);
            if (!note.isEmpty()) { if (way.indexOf(note) < 0) way.append('(').append(note).append(") "); note = ""; }
            for (ServerPlayer x : us()) { if (!x.isAlive()) { falls++; continue; } if (t % 10 == 0 && !x.isCreative()) x.heal(2); if (state().equals("FIGHT") || state().equals("OUTRO")) play(id, x); }
            if (id == BossId.DRAGON && t % 40 == 0 && t < 400) Saga.LOG.info("HAS dragon {} player {} nest {} doing {} rides {}", t, p.position(), f("nest"), doing(), p.getVehicle());
            if (id == BossId.VOLDEMORT_FINAL && ph == 4 && t % 60 == 0) Saga.LOG.info("HAS last {} stage {} falls {} far {} sees {} he {} player {} struggle {}", t, f("stage4"), f("falls"), boss().distanceTo(p), p.hasLineOfSight(boss()), boss().position(), p.position(), BeamStruggle.active(p));
            if (id == BossId.VOLDEMORT_FINAL && ph == 2 && t % 300 == 0 && t < 9000) Saga.LOG.info("HAS school {} hp {} up {} shield {} he {} fire {} foes {} busy {} p {} q {} health {}", t, f("hp"), f("up"), f("shield"), boss().position(), f("fire"), ((List<?>) f("foes")).stream().map(o -> Doors.get(o, "hp") + "@" + ((Entity) Doors.get(o, "body")).position() + ((Entity) Doors.get(o, "body")).isRemoved()).toList(), doing(), p.position(), q == null ? null : q.position(), p.getHealth());
            if (t % 1200 == 0 && t < 12000) Saga.LOG.info("HAS {} at {} hp {} of {} doing '{}' player {} at {}", id.id(), way, f("hp"), f("max"), doing(), p.getHealth(), p.position());
            return false;
        });
        once("after " + id, () -> { Saga.LOG.info("HAS {} way {} ticks {} wipes {} real deaths {}", id.id(), way, t, wipes, falls); check(WON.getOrDefault(id, 0) == 1, id.id() + ": won once, in " + t + " ticks (" + t / 20 + " s), phases " + top[0]); if (fight != null && ((Bosses.Fight) fight).running()) ((Bosses.Fight) fight).abort(); }); pause(120);
        once("clean " + id, () -> {
            BlockPos m = Markers.pos(id.marker, id.anchor); var left = Saga.hogwarts(server).getEntities((Entity) null, new AABB(m).inflate(id.radius + 20), e -> e.getClass().getName().startsWith("dev.saga.bosses")); check(left.isEmpty(), id.id() + ": nothing of the fight stays: " + left.stream().map(e -> e.getType().toShortString()).toList());
            Map<BlockPos, BlockState> now = blocks(id); List<String> other = new ArrayList<>(); before.forEach((b, s) -> { BlockState x = now.get(b); if (x != null && x != s && s.getBlock() != x.getBlock() && !(s.is(net.minecraft.world.level.block.Blocks.GRASS_BLOCK) && x.is(net.minecraft.world.level.block.Blocks.DIRT))) other.add(b.toShortString() + " under " + p.level().getBlockState(b.above()).getBlock().getDescriptionId() + " " + s.getBlock().getDescriptionId() + ">" + x.getBlock().getDescriptionId()); }); check(other.isEmpty(), id.id() + ": the place is as before: " + other.size() + " " + other.stream().limit(6).toList());
            for (ServerPlayer x : us()) { check(x.isAlive() && !x.isPassenger(), id.id() + ": the player stands"); var odd = x.getActiveEffects().stream().filter(e -> !e.getEffect().value().isBeneficial()).map(e -> e.getEffect().getRegisteredName()).toList(); check(odd.isEmpty(), id.id() + ": no bad effect stays: " + odd); check(!has(x, i -> i.toString().contains("nimbus")), id.id() + ": the lent broom is gone"); }
        });
    }
}
