package dev.sagatest;

import dev.saga.core.api.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

import java.util.*;

import static dev.sagatest.SagaTest.*;

/** Plan "deeds": Quidditch to the final whistle as Chaser and as Seeker, a quick match, a match left by a journey, and a free flight. The broom moves no faster than its own top speed, throws and grabs go through the key handlers. */
final class Deeds {
    private static ServerPlayer p; private static int t, shots, last; private static Object match;
    private static final Map<String, Integer> HEARD = new TreeMap<>();
    private static Class<?> type(String n) { return Doors.type("dev.saga.magic.quidditch." + n); }
    private static Object game() { return Doors.get(match, "game"); }
    private static Object now() { return Doors.get(type("Match"), "now"); }
    private static Vec3 v(Object o) { return new Vec3((double) Doors.get(o, "x"), (double) Doors.get(o, "y"), (double) Doors.get(o, "z")); }
    private static Object me() { return Doors.call(match, "flyer", p); }
    private static int[] score() { return (int[]) Doors.get(game(), "score"); }
    private static Object seat(int role) { try { var c = Class.forName("dev.saga.magic.quidditch.Match$Seat").getDeclaredConstructors()[0]; c.setAccessible(true); return c.newInstance(p, 0, Class.forName("dev.saga.magic.quidditch.Game$Role").getEnumConstants()[role]); } catch (ReflectiveOperationException e) { throw new RuntimeException(e); } }
    private static void begin(int role, int rival, boolean quick) {
        var h = SagaState.House.values(); HEARD.clear(); t = shots = 0; Object why = Doors.call(type("Match"), "start", p.level(), h[0], h[rival], false, quick, .4, new ArrayList<>(List.of(seat(role)))); match = now();
        check(why == null && match != null && p.isPassenger(), "a match starts and the player sits on a broom: " + why + ", " + p.getVehicle());
    }
    private static void fly(Vec3 to, double stop) { Entity b = p.getVehicle(); if (b == null) return; Vec3 d = to.subtract(b.position()); double max = Math.min(.9, (double) Doors.get(me() == null ? new Object() { double max = .6; } : me(), "max")); if (d.length() > stop) b.setPos(b.position().add(d.normalize().scale(Math.min(max, d.length())))); b.positionRider(p); }
    private static void look(Vec3 at) { p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, at); }
    /** One tick of a player. True when the match is over. */
    private static boolean play() {
        t++; if (now() != match || me() == null) return true; Object g = game(), m = me(); if ((int) Doors.get(m, "daze") > 0) return false; boolean seeker = Doors.get(m, "role").toString().equals("SEEKER");
        if (seeker) { boolean out = (boolean) Doors.get(g, "out"); Vec3 s = v(Doors.get(Doors.get(g, "snitch"), "at")); if (!out) return false; look(s); fly(s.add(0, -.8, 0), .3); if (t % 15 == 0) { Doors.call(type("Match"), "use", p, 1f); shots++; } return false; }
        Object holder = Doors.get(g, "holder"); Vec3 q = v(Doors.get(Doors.get(g, "quaffle"), "at"));
        if (holder == m) { Object[] rings = (Object[]) ((Object[]) Doors.get(g, "rings"))[1]; Vec3 r = v(rings[0]); for (Object o : rings) if (v(o).distanceTo(p.position()) < r.distanceTo(p.position())) r = v(o); look(r.add(0, .8, 0)); double d = p.position().distanceTo(r); fly(r.add(0, 0, -9), 1); if (d < 14) { Doors.call(type("Match"), "use", p, .6f); shots++; } }
        else { look(q); fly(q.add(0, -.6, 0), .2); } return false;
    }
    private static void match(String name, int role, int rival, boolean quick) {
        once(name, () -> begin(role, rival, quick)); step(name, 200000, () -> { boolean end = play(); if (match != null && end == false) last = score()[0] * 1000 + score()[1]; return end; });
        once(name + " over", () -> { Object g = game(); int w = (int) Doors.get(g, "winner"); CompoundTag r = (CompoundTag) Doors.call(type("Prize"), "record", p); Saga.LOG.info("HAS match {}: {} ticks, score {}, winner {}, {} uses, record {}, heard {}", name, Doors.get(g, "time"), Arrays.toString(score()), w, shots, r, HEARD);
            check(w != -2, name + ": played to the final whistle, " + Arrays.toString(score()) + " after " + Doors.get(g, "time") + " ticks"); check(now() == null, name + ": the match is cleared away");
            check(p.level().getEntities((Entity) null, p.getBoundingBox().inflate(150), e -> e.getClass().getSimpleName().startsWith("Match")).isEmpty(), name + ": no bot and no ball stays"); }); pause(30);
        once(name + " ground", () -> { p.stopRiding(); BlockGround.put(p); }); pause(20);
    }
    private static final class BlockGround { static void put(ServerPlayer p) { var b = Anchors.QUIDDITCH.pos(); p.setHealth(20); p.removeAllEffects(); p.teleportTo(p.level(), b.getX() + .5, b.getY(), b.getZ() + .5, Set.of(), 0, 0, true); } }
    static void deeds() {
        once("player", () -> { p = Plan.p; Travel.force(p, Anchors.QUIDDITCH); }); pause(60); step("at school", 60000, () -> Saga.inHogwarts(p)); pause(40);
        once("map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, dev.saga.core.world.MapPlacer::complete);
        once("ready", () -> { StoryMode.choose(p, false); p.getInventory().clearContent(); SagaEvents.HAPPENED.register((x, what, n) -> { if (what.startsWith("quidditch")) HEARD.merge(what, 1, Integer::sum); }); BlockGround.put(p); }); pause(40);
        match("chaser", 3, 3, false); once("goals", () -> check(last >= 1000, "the Chaser's side scored: " + last));
        match("seeker", 0, 1, false); once("snitch", () -> { check(HEARD.containsKey("quidditch.snitch"), "the Seeker caught the Snitch: " + HEARD); check(HEARD.containsKey("quidditch.win." + SagaState.House.values()[1].id()), "and won: " + HEARD); });
        match("quick", 3, 2, true);
        once("keeper", () -> begin(1, 2, false)); step("some play", 400, () -> ++t > 200); once("journey", () -> { p.stopRiding(); Travel.force(p, Anchors.GREAT_HALL); }); step("away", 1200, () -> now() == null); once("left", () -> { check(now() == null, "a player who travels away leaves the match and it ends"); check(!p.isPassenger(), "and sits on no broom"); }); pause(60);
        // free flight: call the broom, rise over the castle, come down, let go
        once("broom", () -> { var b = Anchors.COURTYARD.pos(); p.teleportTo(p.level(), b.getX() + .5, b.getY(), b.getZ() + .5, Set.of(), 0, 0, true); var broom = net.minecraft.core.registries.BuiltInRegistries.ITEM.stream().filter(i -> net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(i).getPath().startsWith("nimbus")).findFirst().orElseThrow(); p.getInventory().setItem(0, broom.getDefaultInstance()); p.getInventory().setSelectedSlot(0); t = 0; }); pause(40);
        once("call", () -> Bouts.input(p, "broom", new CompoundTag())); pause(10); once("sits", () -> check(p.isPassenger(), "the key calls the broom: " + p.getVehicle()));
        step("flight", 2000, () -> { Entity b = p.getVehicle(); if (b == null) return true; Vec3 to = t < 120 ? b.position().add(0, .5, 0) : t < 400 ? b.position().add(.6, 0, .2) : b.position().add(0, -.5, 0); if (t < 400 || p.level().getBlockState(net.minecraft.core.BlockPos.containing(to)).isAir()) b.setPos(to); b.positionRider(p); return ++t > 1000 || t > 401 && !p.level().getBlockState(net.minecraft.core.BlockPos.containing(to)).isAir(); });
        once("down", () -> { check(t > 400, "a flight over the grounds: " + t + " ticks to " + p.blockPosition()); p.stopRiding(); }); pause(60); once("lands", () -> check(p.isAlive() && p.getHealth() > 15, "gets off unhurt: " + p.getHealth()));
        finds(); fights(); reach();
    }
    /** An explorer gets the treasures with Revelio, and only once. */
    private static final int[] CAST = {0};
    private static void finds() {
        once("listen", () -> SagaEvents.SPELL_CAST.register((x, id) -> { if (id.equals("revelio")) CAST[0]++; }));
        String[][] all = {{"story.still_pool", "four_houses:godric_gryffindor_sword"}, {"story.relic_locket", "four_houses:"}, {"story.relic_cup", "four_houses:"}, {"story.relic_diadem", "four_houses:"}, {"story.clearing_landing", "hogwarts_saga:resurrection_stone"}};
        for (String[] a : all) {
            once("treasure", () -> { p.getInventory().clearContent(); p.getInventory().setItem(0, Doors.wand()); p.getInventory().setSelectedSlot(0); check(Markers.has(a[0]), "the place " + a[0] + " is on the map"); var b = Markers.path(a[0]).getFirst(); p.teleportTo(p.level(), b.getX() + 2.5, b.getY() + .2, b.getZ() + 2.5, Set.of(), 135, 30, true); }); pause(100);
            once("revelio", () -> { com.magicwizard.magic.MagicManager.learn(p, com.magicwizard.spell.SpellRegistry.byId("revelio")); com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); CAST[0] = 0; Bouts.cast(p, "revelio"); check(CAST[0] == 1, "Revelio is cast"); }); pause(30);
            once("found", () -> { var l = new ArrayList<String>(); for (int i = 1; i < 36; i++) { var s = p.getInventory().getItem(i); if (!s.isEmpty()) l.add(s.toString()); } check(l.stream().anyMatch(x -> x.contains(a[1])), a[0] + ": Revelio brings out " + l); p.getInventory().clearContent(); p.getInventory().setItem(0, Doors.wand()); com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); Bouts.cast(p, "revelio"); }); pause(20);
            once("once", () -> { int n = 0; for (int i = 1; i < 36; i++) if (!p.getInventory().getItem(i).isEmpty()) n++; check(n == 0, a[0] + ": only once"); com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); });
        }
        once("hallows", () -> check(Saga.has(p, "relics/root") && !Saga.has(p, "relics/hallows"), "the sword counts, the hallows wait for cloak and wand"));
    }
    /** An explorer starts a boss from the menu. */
    private static void fights() {
        once("menu", () -> { Object no = Doors.call(Doors.type("dev.saga.guide.Rematch"), "start", p, "troll"); check(no == null, "an explorer may challenge the troll: " + no); }); step("arrives", 1600, () -> Bosses.running(BossId.TROLL) != null);
        once("fights", () -> check(Bosses.running(BossId.TROLL) != null && Bosses.fightOf(p) != null, "and the fight begins")); once("leaves", () -> Travel.force(p, Anchors.COURTYARD)); step("ends", 1200, () -> Bosses.running(BossId.TROLL) == null); pause(40);
    }
    /** On foot from the courtyard to every place, by a search through the real blocks. */
    private static void reach() {
        List<String> none = new ArrayList<>(); int[] k = {0};
        step("on foot", 400000, () -> { if (k[0] >= Anchors.values().length) return true; Anchors a = Anchors.values()[k[0]++]; long t0 = System.nanoTime(); var w = Ways.find(p.level(), Ways.ground(p.level(), Anchors.COURTYARD.pos()), Ways.ground(p.level(), a.pos()), 2.5, 900000); Saga.LOG.info("HAS way to {}: {} ({} ms)", a, w == null ? "NONE" : w.size() + " steps", (System.nanoTime() - t0) / 1000000); if (w == null) none.add(a.id()); return false; });
        once("reach", () -> Saga.LOG.info("HAS no way on foot from the courtyard: {}", none));
    }
}
