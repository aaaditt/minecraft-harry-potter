package dev.sagatest;

import com.magicwizard.entity.BroomEntity;
import dev.saga.core.api.*;
import dev.saga.story.script.Todo;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.Vec3;

import java.util.*;

import static dev.sagatest.SagaTest.*;

/**
 * Plan "story": one real player follows the line on the HUD through the whole story, on the real map: walks by ways that exist, talks, touches, casts, flies, fights the bosses and takes the lessons (Bouts, Lessons).
 * "story:c3_match,c4_names" plays only the named stages, "story:c3_match..c5_room" from one to the other. A stage that does not end in time is a failure, is described and passed over.
 */
final class Tale {
    private static ServerPlayer p; private static int t, since, cool, stuck, step, made; private static List<BlockPos> way = List.of(); private static BlockPos goal, stay; private static final Set<String> SAID = new LinkedHashSet<>(), NOWAY = new LinkedHashSet<>(); private static final Map<String, Integer> TOOK = new LinkedHashMap<>();
    private static final List<Object[]> ANSWERS = new ArrayList<>(); private static final Random R = new Random(7); private static String text = ""; private static int chose; private static Vec3 aim; private static boolean had; private static int extra, jumps; private static Vec3 last = Vec3.ZERO;
    private static Object hand() { return Doors.hand(p); }
    private static Object cast() { return Doors.call(Doors.type("dev.saga.story.server.Director"), "of", p); }
    private static Object hero() { return Doors.call(hand(), "hero", p); }
    @SuppressWarnings("unchecked") private static List<Todo> todo() { Object[] o = new Object[1]; SagaState.with(SagaState.get(p), () -> o[0] = Doors.call(Doors.get(cast(), "story"), "todo", hero())); return (List<Todo>) o[0]; }
    private static void note(String s) { if (SAID.add(s)) Saga.LOG.info("HAS note {} {}", SagaState.get(p).stage().id(), s); }

    /** Windows and questions are answered like by somebody who reads quickly: after half a second, with any of the choices. */
    private static void answers() {
        var old = (Dialogue.Provider) Doors.get(Dialogue.class, "impl");
        Dialogue.provide(new Dialogue.Provider() {
            public void open(ServerPlayer a, Entity e, Dialogue.Script s, java.util.function.IntConsumer done) { int n = s.choices().size(); ANSWERS.add(new Object[]{t + 10 + s.lines().size() * 4, done, n == 0 ? 0 : R.nextInt(n)}); }
            public void subtitle(List<ServerPlayer> to, Dialogue.Line l, int k) { Lessons.heard(l); old.subtitle(to, l, k); } public void titleCard(List<ServerPlayer> to, int c) { old.titleCard(to, c); }
            public void card(List<ServerPlayer> to, net.minecraft.network.chat.Component s, net.minecraft.network.chat.Component l) { old.card(to, s, l); } public void toast(ServerPlayer a, net.minecraft.network.chat.Component s, net.minecraft.network.chat.Component l, String i) { old.toast(a, s, l, i); }
            public void ask(ServerPlayer a, net.minecraft.network.chat.Component s, int k, java.util.function.IntConsumer d) { String q = s.getString(); note("asked: " + q); ANSWERS.add(new Object[]{t + 20, d, q.contains("take you") || q.contains("Join") ? 1 : 0}); }
        });
    }
    private static void put(Vec3 v) { p.setPos(v); p.setDeltaMovement(Vec3.ZERO); p.resetFallDistance(); p.level().getChunkSource().move(p); }
    private static void look(Vec3 at) { p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, at); }
    /** One tick on the way. True: there. */
    private static boolean walk(Vec3 to, double speed, double near) {
        if (p.getVehicle() instanceof BroomEntity b) { Vec3 d = to.subtract(b.position()); if (d.length() <= near) return true; b.setPos(b.position().add(d.normalize().scale(Math.min(.6, d.length())))); b.positionRider(p); p.level().getChunkSource().move(p); return false; }
        if (p.isPassenger()) return false; double flat = Math.hypot(to.x - p.getX(), to.z - p.getZ()); if (flat <= near && Math.abs(to.y - p.getY()) < 3) return true;
        BlockPos b = BlockPos.containing(to.x, to.y + .2, to.z); if (goal == null || goal.distSqr(b) > 4 && t - made > 20 || step >= way.size() && t - made > 20) {
            goal = b; made = t; step = 0; String key = SagaState.get(p).stage().id() + " " + text + " " + b.toShortString(); long t0 = System.nanoTime(); List<BlockPos> w = NOWAY.contains(key) ? null : Ways.find(p.level(), Ways.feet(p), near >= 2 ? b : Ways.ground(p.level(), b), near >= 2 ? 2.4 : 1.6, 250000); if (w == null && !NOWAY.contains(key)) w = Ways.find(p.level(), Ways.feet(p), b, 5, 30000); long ms = (System.nanoTime() - t0) / 1000000; if (ms > 1500) Saga.LOG.info("HAS slow search {} ms from {} to {} for {}", ms, p.blockPosition(), b, text);
            if (w != null && w.getLast().distSqr(b) > 8 && NOWAY.add(key + " near")) { stay = b; Saga.LOG.info("HAS only near {} {} {} to {}", SagaState.get(p).stage().id(), text, w.getLast(), b); map(b); }
            if (w == null) { String where = p.blockPosition().toShortString() + " to " + b.toShortString(); if (NOWAY.add(key)) Saga.LOG.info("HAS no way on foot {} {} {}", SagaState.get(p).stage().id(), text, where); map(b); jumps++; Vec3 g = Vec3.atBottomCenterOf(Ways.ground(p.level(), b)); p.teleportTo(p.level(), g.x, g.y, g.z, Set.of(), 0, 0, true); put(g); way = List.of(); return false; } way = w;
        }
        if (step >= way.size() && b.equals(stay)) return true;
        if (step >= way.size() && near >= 2 && p.getEyePosition().distanceTo(to) < 5.2) return true;
        double left = speed; while (left > 0 && step < way.size()) {
            BlockPos n = way.get(step); var s = p.level().getBlockState(n); if (s.getBlock() instanceof net.minecraft.world.level.block.DoorBlock k && !s.getValue(net.minecraft.world.level.block.DoorBlock.OPEN)) k.setOpen(p, p.level(), s, n, true); Vec3 v = new Vec3(n.getX() + .5, n.getY() + Math.max(0, Ways.high(p.level(), n)), n.getZ() + .5), d = v.subtract(p.position());
            if (d.length() <= left) { put(v); left -= d.length(); step++; } else { put(p.position().add(d.normalize().scale(left))); left = 0; }
        }
        p.setOnGround(true); return false;
    }
    /** The floor round a place nobody can walk to: o somebody can stand, # not, P the player, X the place. */
    private static void map(BlockPos b) {
        for (int z = -7; z <= 7; z++) { StringBuilder l = new StringBuilder(); for (int x = -9; x <= 9; x++) { BlockPos c = b.offset(x, 0, z); l.append(c.equals(b) ? 'X' : c.equals(p.blockPosition()) ? 'P' : Ways.high(p.level(), c) >= 0 ? 'o' : Ways.high(p.level(), c.above()) >= 0 ? '+' : Ways.high(p.level(), c.below()) >= 0 ? '-' : '#'); } Saga.LOG.info("HAS map {} z {}", l, b.getZ() + z); }
        for (int z = 0; z <= 0; z++) for (int y = -7; y <= 2; y++) { StringBuilder l = new StringBuilder(); for (int x = -2; x <= 2; x++) l.append(p.level().getBlockState(b.offset(x, y, z)).getBlock().toString().replaceAll("Block.minecraft:|Block.|}", "")).append(" | "); Saga.LOG.info("HAS map z {} y {} {}", b.getZ() + z, b.getY() + y, l); }
        for (Direction d : Direction.values()) Saga.LOG.info("HAS map {} {}", d, p.level().getBlockState(b.relative(d)));
    }
    private static Entity thing(String id) { for (Entity e : p.level().getEntities(p, p.getBoundingBox().inflate(9), e -> e.getClass().getSimpleName().equals("StoryProp") && e.broadcastToPlayer(p))) if (id.equals(Doors.get(e, "id"))) return e; return null; }
    private static String who(String id) { try { Object w = ((Map<?, ?>) Doors.get(Doors.get(hand(), "people"), "all")).get(id); return w == null ? "unknown" : "at " + Doors.get(w, "at") + " hidden " + Doors.get(w, "hidden") + " body " + Doors.get(w, "body"); } catch (RuntimeException e) { return e.toString(); } }
    private static void wand() { for (int i = 0; i < 36; i++) if (com.magicwizard.item.ModItems.isWand(p.getInventory().getItem(i))) { if (i > 8) { var a = p.getInventory().getItem(i); p.getInventory().setItem(i, p.getInventory().getItem(0)); p.getInventory().setItem(0, a); i = 0; } p.getInventory().setSelectedSlot(i); return; } note("has no wand"); }
    private static void spell(String id, Vec3 at) {
        wand(); look(at); if (id.equals("bolt")) { Bouts.input(p, "bolt", new CompoundTag()); return; } if (id.equals("ward")) { Doors.call(Doors.type("dev.saga.magic.input.Wands"), "ward", p); return; }
        if (id.equals("any") || id.isEmpty()) { Bouts.input(p, "bolt", new CompoundTag()); return; } var d = p.getAttached(com.magicwizard.magic.ModAttachments.MAGIC); if (d != null && !d.knows(id)) note("does not know " + id); Bouts.cast(p, id);
    }
    /** One tick of somebody who does what the line says. */
    private static void live() {
        t++; p.level().getChunkSource().move(p); if (cool > 0) cool--; boolean has = false; for (int i = 0; i < 42; i++) has |= com.magicwizard.item.ModItems.isWand(p.getInventory().getItem(i));
        if (had && !has) { List<String> l = new ArrayList<>(); for (int i = 0; i < 42; i++) if (!p.getInventory().getItem(i).isEmpty()) l.add(i + " " + p.getInventory().getItem(i)); Saga.LOG.info("HAS lost the wand at {} {} alive {} doing {} has {} on the ground {}", SagaState.get(p).stage().id(), p.position(), p.isAlive(), text, l, p.level().getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, p.getBoundingBox().inflate(12)).stream().map(e -> e.getItem().toString() + e.position()).toList()); } had = has; for (Object[] a : List.copyOf(ANSWERS)) if (t >= (int) a[0]) { ANSWERS.remove(a); ((java.util.function.IntConsumer) a[1]).accept((int) a[2]); }
        if (!p.isAlive()) { note("died"); server.getPlayerList().respawn(p, false, Entity.RemovalReason.KILLED); return; } if (t % 10 == 0 && p.getHealth() < 20) p.heal(2); p.getFoodData().setFoodLevel(20); p.setShiftKeyDown(false);
        if (!Saga.inHogwarts(p)) return;
        if (Bosses.fightOf(p) != null) { Bouts.drive(p); return; } if (Skills.busy(p)) { Lessons.drive(p); return; } if (!ANSWERS.isEmpty()) return;
        List<Todo> can = todo().stream().filter(x -> x.act() != Todo.Act.WAIT).toList(); if (can.stream().anyMatch(x -> !x.text().startsWith("task.late"))) can = can.stream().filter(x -> !x.text().startsWith("task.late")).toList(); if (can.isEmpty()) return; Todo d = can.getFirst(); if (t - chose < 9000 && !can.getFirst().text().startsWith("task.c6_relics")) { double nearest = 1e9; for (Todo x : can) if (x.text().equals(text)) { double k = x.at() == null || aim == null ? 0 : x.at().distanceTo(aim); if (k < nearest) { nearest = k; d = x; } } } aim = d.at(); if (!d.text().equals(text)) chose = t; Vec3 at = d.at(); text = d.text(); SAID.add(d.act() + " " + d.id()); double v = .27;
        switch (d.act()) {
            case GO, BOSS, CHOOSE, FOLLOW -> { if (at != null) { walk(at, v, d.act() == Todo.Act.FOLLOW ? 3 : .3); if (p.distanceToSqr(at) > 1) look(at); } }
            case FLY -> { if (!(p.getVehicle() instanceof BroomEntity) && !p.isPassenger() && t % 30 == 0) Bouts.input(p, "broom", new CompoundTag()); if (at == null) return; if (p.getVehicle() instanceof BroomEntity) walk(at, v, .3); else if (!p.isPassenger() && t % 200 > 160) walk(at, v, 1); look(at); if (cool == 0 && p.position().distanceTo(at) < 26 && d.id().endsWith("match")) { cool = 15; spell("bolt", at); } }
            case LOOK -> { if (at != null) look(at); }
            case SNEAK -> { p.setShiftKeyDown(true); walk(at, .09, .3); }
            case LESSON -> { if (d.id().equals("door")) { if (walk(at, v, 3) && cool == 0) { cool = 200; String[] more = {"charms_2", "charms_3", "charms_exam_2", "charms_exam_3", "defence_2", "defence_3", "defence_exam_2", "defence_exam_3", "herbology_2", "herbology_3", "herbology_exam_2"}; Lessons.start(p, more[extra++ % more.length]); } } else if (at != null) walk(at, v, 2); }
            case TALK -> { Entity e = Npcs.get(p, d.id()); if (!walk(e == null ? at : e.position(), v, 2.2)) return; if (cool > 0) return; cool = 15; look(at.add(0, 1.4, 0)); if (e == null) { note("nobody there to talk to: " + d.id()); if (t % 1000 < 15) Saga.LOG.info("HAS near him {} who {}", p.level().getEntities(p, p.getBoundingBox().inflate(8)), who(d.id())); } else p.interactOn(e, InteractionHand.MAIN_HAND, e.getBoundingBox().getCenter()); }
            case USE -> { if (!walk(at.add(0, -1, 0), v, 2)) return; if (cool > 0) return; cool = 12; look(at); Entity e = thing(d.id()); if (e == null) { note("nothing to touch: " + d.id() + " at " + at); Doors.call(Doors.type("dev.saga.story.server.Director"), "use", p, d.id()); } else { double far = Math.sqrt(e.getBoundingBox().distanceToSqr(p.getEyePosition())); if (far > p.entityInteractionRange()) note("out of reach of a hand: " + d.id() + " " + Math.round(far * 10) / 10. + " from " + p.position()); if (!e.isPickable()) note("cannot be touched: " + d.id()); p.interactOn(e, InteractionHand.MAIN_HAND, e.getBoundingBox().getCenter()); } }
            case CAST -> { if (p.position().distanceTo(at) > 9) { walk(at, v, 8); return; } look(at); if (cool == 0) { cool = 15; if (p.level().clip(new net.minecraft.world.level.ClipContext(p.getEyePosition(), at, net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, p)).getType() != net.minecraft.world.phys.HitResult.Type.MISS) walk(at, v, 2); spell(d.id(), at); } }
            case FIGHT -> { Object m = ((Map<?, ?>) Doors.get(hand(), "foes")).get(Integer.parseInt(d.id())); if (t % 600 == 0) Saga.LOG.info("HAS ticking {} section {} chunk {} foe ticks {} here {}", m instanceof Entity q && p.level().isPositionEntityTicking(q.blockPosition()), p.getLastSectionPos(), p.chunkPosition(), m instanceof Entity q ? q.tickCount : -1, p.level().isPositionEntityTicking(p.blockPosition())); if (t % 600 == 0) Saga.LOG.info("HAS foe {} at {} me {} sees {} way {} step {} {} holds {}", m, at, p.position(), m instanceof Entity q && p.hasLineOfSight(q), way.size(), step, way.isEmpty() ? null : way.getLast(), p.getMainHandItem()); if (m instanceof LivingEntity e) { if (p.distanceTo(e) > 12 || !p.hasLineOfSight(e)) walk(e.position(), v, p.hasLineOfSight(e) ? 4 : 1); Bouts.shoot1(p, e, t); } else if (at != null) walk(at, v, 6); }
            default -> {}
        }
    }
    static void story(String which) {
        String arg = which.contains(":") ? which.substring(which.indexOf(':') + 1) : ""; List<Stage> all = new ArrayList<>(); for (Stage s : Stage.values()) if (s != Stage.C1_LETTER && s != Stage.C8_AFTER) all.add(s);
        boolean chain = arg.isEmpty() || arg.contains(".."); if (arg.contains("..")) { Stage a = Stage.byId(arg.substring(0, arg.indexOf("..")).trim()), b = Stage.byId(arg.substring(arg.indexOf("..") + 2).trim()); all.removeIf(s -> s.ordinal() < a.ordinal() || s.ordinal() > b.ordinal()); } else if (!arg.isEmpty()) { List<String> l = List.of(arg.split("[,+]")); all.removeIf(s -> !l.contains(s.id())); }
        once("go", () -> { p = Plan.p; StoryMode.choose(p, true); Travel.force(p, Anchors.DIAGON); }); pause(60); step("at school", 60000, () -> Saga.inHogwarts(p)); pause(40); once("map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, dev.saga.core.world.MapPlacer::complete);
        once("ready", () -> { com.magicwizard.magic.MagicManager.drainCooldowns(p, -(1L << 42)); server.getPlayerList().setViewDistance(8); server.getPlayerList().setSimulationDistance(6); answers(); Lessons.ears(p); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); });
        Stage[] was = {null}; int[] bad = {0};
        for (Stage s : all) {
            once("stage " + s.id(), () -> { SAID.clear(); since = t; goal = null; jumps = 0; if (!chain || SagaState.get(p).stage() != s) { if (s.ordinal() > Stage.C1_SORTING.ordinal()) ready(); server.getCommands().performPrefixedCommand(server.createCommandSourceStack(), "saga admin setstage " + s.id()); Saga.LOG.info("HAS set to {}", s.id()); List<String> l = new ArrayList<>(); for (int i = 0; i < 42; i++) if (!p.getInventory().getItem(i).isEmpty()) l.add(i + " " + p.getInventory().getItem(i)); Saga.LOG.info("HAS in the bag {}", l); } });
            step(s.id(), 26000, () -> { live(); if (SagaState.get(p).stage() != s) return true; if ((t - since) % 4000 == 0) Saga.LOG.info("HAS busy lesson {} fight {} answers {}", Skills.busy(p), Bosses.fightOf(p), ANSWERS.size()); if ((t - since) % 4000 == 0) Saga.LOG.info("HAS still {} after {} at {} on {} todo {} running {}", s.id(), t - since, p.position(), p.getVehicle(), todo(), Doors.call(Doors.get(cast(), "story"), "running")); return t - since > (s == Stage.C6_RELICS ? 60000 : 24000); });
            once("end " + s.id(), () -> { boolean ok = SagaState.get(p).stage().ordinal() > s.ordinal(); if (!ok) bad[0]++; TOOK.put(s.id(), t - since); if (ok) { check(Saga.has(p, "story/" + s.id()), s.id() + ": its advancement is there"); int n = s.ordinal() + 1; if (chain && n < Stage.values().length - 1 && SagaState.get(p).stage().ordinal() == n) check(!Saga.has(p, "story/" + Stage.values()[n].id()), s.id() + ": and not yet the next one"); } check(ok, s.id() + ": " + (ok ? "played through in " + (t - since) / 20 + " s, by " + SAID + (jumps > 0 ? ", no way on foot " + jumps + " times" : "") : "does not end: at " + p.position() + " todo " + todo() + " did " + SAID)); ANSWERS.clear(); });
        }
        once("whole", () -> { Saga.LOG.info("HAS seconds {}", TOOK); Saga.LOG.info("HAS no ways {}", NOWAY); check(bad[0] == 0, "stages played by following the line: " + (all.size() - bad[0]) + " of " + all.size()); });
    }
    /** Plan "quests": an explorer plays all side quests by following their own line, one after another, and is paid for each. "quests:sleepwalker,..." plays only these. */
    @SuppressWarnings("unchecked") static void quests(String which) {
        List<String> ids = new ArrayList<>(((Map<String, ?>) Doors.get(Doors.type("dev.saga.story.script.Story"), "QUESTS")).keySet()); if (which.contains(":")) ids.retainAll(List.of(which.substring(which.indexOf(':') + 1).split("[,+]")));
        once("go", () -> { p = Plan.p; Travel.force(p, Anchors.COURTYARD); }); pause(60); step("at school", 60000, () -> Saga.inHogwarts(p)); pause(40); once("map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, dev.saga.core.world.MapPlacer::complete);
        once("ready", () -> { StoryMode.choose(p, false); Lessons.arm(p); server.getPlayerList().setViewDistance(8); server.getPlayerList().setSimulationDistance(6); answers(); Lessons.ears(p); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); ready(); }); pause(40);
        List<String> bad = new ArrayList<>();
        for (String id : ids) { Map<String, Object> run = new HashMap<>();
            once("quest " + id, () -> { SAID.clear(); since = t; goal = null; stay = null; way = List.of(); p.stopRiding(); ANSWERS.clear(); Travel.force(p, Anchors.COURTYARD); }); pause(40); once("begin " + id, () -> Doors.begin(p, id));
            step(id, 20000, () -> { live(); boolean on = ((Map<?, ?>) Doors.get(Doors.get(cast(), "story"), "running")).containsKey(id); if (on && (t - since) % 3000 == 0) Saga.LOG.info("HAS still {} after {} at {} todo {}", id, t - since, p.position(), todo()); return !on; });
            once("end " + id, () -> { Object st = Doors.get(cast(), "story"); boolean over = !((Map<?, ?>) Doors.get(st, "running")).containsKey(id), paid = (boolean) Doors.call(hero(), "flag", "paid.side." + id); if (!over || !paid) { bad.add(id); Saga.LOG.info("HAS stuck {} at {} todo {} said {}", id, p.position(), todo(), SAID); } check(over && paid, "side quest " + id + ": played by its line and paid, " + (t - since) / 20 + " s " + SAID); });
            for (int k = 0; k < 1; k++) step("quiet", 400, () -> { live(); return ANSWERS.isEmpty() && !Skills.busy(p) && Bosses.fightOf(p) == null; });
        }
        once("side", () -> { check(Saga.has(p, "side/root") && (ids.size() < 5 || Saga.has(p, "side/five")) && (ids.size() < 15 || Saga.has(p, "side/all")), "the advancements for side quests, " + ids.size() + " played, not finished: " + bad); Saga.LOG.info("HAS no ways {}", NOWAY); });
    }
    /** For a stage taken out of its order: what somebody has by then. */
    private static void ready() { for (int i = 0; i < 36; i++) { var q = p.getInventory().getItem(i); if (!q.isEmpty() && !com.magicwizard.item.ModItems.isWand(q) && !BuiltInRegistries.ITEM.getKey(q.getItem()).getPath().matches("nimbus.*|.*gryffindor_sword|mirror_shard|deluminator")) p.getInventory().setItem(i, net.minecraft.world.item.ItemStack.EMPTY); } if (SagaState.get(p).player(p).house() == null) com.magicwizard.house.HouseManager.set(p, com.magicwizard.house.House.values()[0]); boolean w = false; for (int i = 0; i < 36; i++) w |= com.magicwizard.item.ModItems.isWand(p.getInventory().getItem(i)); if (!w) p.getInventory().add(Doors.wand()); for (String x : List.of("lumos", "incendio", "revelio", "diffindo", "expelliarmus", "reparo", "riddikulus", "patronus", "protego", "desmaius", "wingardium_leviosa", "depulso", "alohomora", "aguamenti")) { var s = com.magicwizard.spell.SpellRegistry.byId(x); if (s != null) com.magicwizard.magic.MagicManager.learn(p, s); } }
}
