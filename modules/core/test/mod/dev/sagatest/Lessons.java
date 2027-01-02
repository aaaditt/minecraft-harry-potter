package dev.sagatest;

import com.google.gson.JsonParser;
import dev.saga.core.api.*;
import dev.saga.mastery.lesson.*;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.*;

import java.util.*;

import static dev.sagatest.SagaTest.*;

/** Plan "lessons": every lesson and exam in its real room, started and played with the inputs of a client. The pupil walks with the game's collision. "lessons:charms" plays only names that begin so. */
final class Lessons {
    private static ServerPlayer p; private static Object session; private static LessonBot.Mind mind; private static int t, stuck, still; private static String where = "", want = ""; private static Vec3 wanted;
    private static Object sessions(String m, Object... a) { return Doors.call(Doors.type("dev.saga.mastery.Sessions"), m, a); }
    private static Machine machine() { return (Machine) Doors.get(session, "machine"); }

    static void hear() {
        var old = (Dialogue.Provider) Doors.get(Dialogue.class, "impl");
        Dialogue.provide(new Dialogue.Provider() {
            public void open(ServerPlayer a, Entity e, Dialogue.Script s, java.util.function.IntConsumer done) { done.accept(0); }
            public void subtitle(List<ServerPlayer> to, Dialogue.Line l, int k) { heard(l); }
            public void titleCard(List<ServerPlayer> to, int c) {} public void card(List<ServerPlayer> to, Component s, Component l) { old.card(to, s, l); } public void toast(ServerPlayer a, Component s, Component l, String i) { Saga.LOG.info("HAS toast {} / {}", s.getString(), l.getString()); old.toast(a, s, l, i); }
            public void ask(ServerPlayer a, Component s, int k, java.util.function.IntConsumer d) { d.accept(0); }
        });
    }
    /** What the teacher asks for, heard from the subtitles. */
    static void heard(Dialogue.Line l) { if (l.text().getContents() instanceof TranslatableContents c && c.getKey().startsWith("lesson.hogwarts_saga.cast.") && !c.getKey().endsWith(".help")) want = c.getKey().substring(26); }
    static void ears(ServerPlayer x) { p = x; }
    static void start(ServerPlayer x, String id) { p = x; boolean ok = (boolean) sessions("start", x, id); Saga.LOG.info("HAS takes {} {}", id, ok); }
    private static LessonBot.Mind mindOf(boolean loud) {
        Object me = ((List<?>) Doors.get(session, "pupils")).getFirst(); return new LessonBot.Mind((Arena.Pupil) me, new LessonBot.Hands() {
                public void press(String i, boolean s) { turn(); p.setShiftKeyDown(s); if (i.equals("ward")) Doors.call(Doors.type("dev.saga.magic.input.Wands"), "ward", p); else if (i.equals("bolt")) Bouts.input(p, i, new net.minecraft.nbt.CompoundTag()); else Bouts.cast(p, "lumos"); }
                public void cast(String s) { turn(); Bouts.cast(p, s); if (loud && t % 100 < 21) { var x = com.magicwizard.spell.SpellRegistry.byId(s); var d = p.getAttached(com.magicwizard.magic.ModAttachments.MAGIC); Saga.LOG.info("HAS tried {} selected {} cooling {} blocked {} holds {} slot {} sneaks {}", s, d.selectedSpell() == null ? null : d.selectedSpell().id(), d.cooldownLeft(s, p.level().getGameTime()), com.magicwizard.zone.Zones.spellBlocked(p.level(), p.blockPosition(), x), p.getMainHandItem(), p.getInventory().getSelectedSlot(), p.isShiftKeyDown()); } } });
    }
    /** One tick of the lesson this player is in: for the story. */
    static void drive(ServerPlayer x) {
        p = x; Object now = sessions("of", x); if (now == null) return; if (now != session) { session = now; t = stuck = 0; want = ""; where = ""; mind = mindOf(false); Saga.LOG.info("HAS lesson {}", Doors.get(Doors.get(now, "def"), "id")); }
        Machine m = machine(); if (LessonBot.over(m)) return; if (++t % 400 == 0 && t < 900) Saga.LOG.info("HAS in class {} {} at {} to {} way {} look {} holds {} want {}", t, LessonBot.more(m), p.position(), mind.to, Ways.say(), mind.look, p.getMainHandItem(), want); mind.want = want.isEmpty() ? null : want; mind.sneak = false; LessonBot.think(m, mind, t); Vec3 was = p.position(); act(); if (goal() != null && goal().distanceTo(was) > 2.5 && was.distanceTo(p.position()) < .02 && !p.isPassenger()) { if (++still > 80) { still = 0; Vec3 n = Ways.beyond(); if (n != null) { Saga.LOG.info("HAS was caught on the furniture at {}, goes on at {}", was, n); p.setPos(n); } } } else still = 0; if (LessonBot.real(m)) pot(); if (p.getHealth() < 10) p.heal(10);
    }
    static void arm(ServerPlayer x) { x.getInventory().clearContent(); x.getInventory().setItem(0, Doors.wand()); x.getInventory().setSelectedSlot(0); for (int i = 0; i < com.magicwizard.spell.SpellRegistry.count(); i++) com.magicwizard.magic.MagicManager.learn(x, com.magicwizard.spell.SpellRegistry.byIndex(i)); com.magicwizard.magic.MagicManager.drainCooldowns(x, -(1L << 42)); }

    static void lessons(String which) {
        String only = which.contains(":") ? which.substring(which.indexOf(':') + 1) : "";
        once("go", () -> { p = Plan.p; Travel.force(p, Anchors.GREAT_HALL); }); pause(60); step("at school", 60000, () -> Saga.inHogwarts(p)); pause(40); once("map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, dev.saga.core.world.MapPlacer::complete);
        once("ready", () -> { hear(); SagaEvents.SPELL_CAST.register((x, id) -> { if (session != null && t % 1 == 0 && only.length() > 9) Saga.LOG.info("HAS cast {} at {}", id, t); }); net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents.ALLOW_DAMAGE.register((e, src, n) -> { if (e == p && session != null) Saga.LOG.info("HAS hurt {} by {} from {} direct {} at {} time {}", n, src.getMsgId(), src.getEntity(), src.getDirectEntity(), p.position(), SchoolTime.get(server)); return true; }); StoryMode.choose(p, false); arm(p); p.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); });
        once("list", () -> { Map<?, ?> all = (Map<?, ?>) Doors.get(Doors.type("dev.saga.mastery.Lessons"), "ALL"); Saga.LOG.info("HAS lessons {}", all.keySet()); }); pause(1);
        List<String> ids = new ArrayList<>(); try (var f = java.nio.file.Files.list(java.nio.file.Path.of(System.getProperty("sagatest.modules"), "mastery/data/hogwarts_saga/lessons"))) { f.sorted().forEach(x -> ids.add(x.getFileName().toString().replace(".json", ""))); } catch (java.io.IOException e) { throw new java.io.UncheckedIOException(e); }
        int[] won = {0, 0}; for (String id : ids) if (id.startsWith(only)) lesson(id, won, only);
        once("all", () -> check(won[0] == won[1], "lessons and exams passed in their rooms: " + won[0] + " of " + won[1]));
    }
    private static void lesson(String id, int[] won, String only) {
        Vec3[] at = {null}; StringBuilder way = new StringBuilder();
        // the room must be loaded as it is when one walks in to the teacher
        once("walk in " + id, () -> { Object d = Doors.call(Doors.type("dev.saga.mastery.Lessons"), "get", id); Object[] r = (Object[]) sessions("room", p, d); at[0] = (Vec3) sessions("vec", r[0]); stand(at[0]); }); pause(60);
        once("begin " + id, () -> { won[1]++; t = stuck = 0; session = null; want = ""; where = ""; if (!com.magicwizard.item.ModItems.isWand(p.getInventory().getItem(0))) arm(p); p.getInventory().setSelectedSlot(0); boolean ok = (boolean) sessions("start", p, id); session = sessions("of", p); if (!ok || session == null) { check(false, id + ": cannot be started"); return; }
            mind = mindOf(only.length() > 9); });
        step(id, 20 * 60 * 9, () -> {
            if (session == null) return true; Machine m = machine(); if (LessonBot.over(m) || sessions("of", p) == null) return true; t++; String n = LessonBot.now(m); if (!n.equals(where)) { where = n; way.append(t).append(' ').append(n).append("; "); }
            mind.want = want.isEmpty() ? null : want; mind.sneak = false; LessonBot.think(m, mind, t); act(); if (t % 200 == 0) Saga.LOG.info("HAS {} {} {} at {} to {} way {} look {}", id, t, LessonBot.more(m), p.position(), mind.to, Ways.say(), mind.look); if (LessonBot.real(m)) pot(); if (p.getHealth() < 10) p.heal(10); return false;
        });
        once("end " + id, () -> { if (session == null) return; Machine m = machine(); boolean ok = LessonBot.passed(m); if (ok) won[0]++; check(ok, id + ": " + (ok ? "passed in " + t / 20 + " s, mistakes " + LessonBot.mistakes(m) : "NOT passed at " + where + " after " + t / 20 + " s, mistakes " + LessonBot.mistakes(m) + ", stands at " + p.position() + " wants " + wanted + " stuck " + stuck)); if (!ok) Saga.LOG.info("HAS way {} {}", id, way); if (sessions("of", p) != null) sessions("leave", p, ""); });
        pause(70); once("after " + id, () -> { if (p.isPassenger()) { check(false, id + ": still on " + p.getVehicle()); p.stopRiding(); } List<String> lent = new ArrayList<>(); for (int i = 0; i < p.getInventory().getContainerSize(); i++) { var s = p.getInventory().getItem(i); if (!s.isEmpty() && (boolean) Doors.call(Doors.type("dev.saga.mastery.ServerPupil"), "isLent", s)) lent.add(s.toString()); } check(lent.isEmpty(), id + ": lent things go back " + lent); p.removeAllEffects(); });
    }
    private static void stand(Vec3 v) { p.teleportTo(Saga.hogwarts(server), v.x, v.y + .05, v.z, Set.of(), 0, 0, true); p.setDeltaMovement(Vec3.ZERO); p.level().getChunkSource().move(p); }
    private static void turn() { V l = mind.look; if (l != null && l.len() > .01) { double f = Math.hypot(l.x(), l.z()); p.forceSetRotation((float) Math.toDegrees(Math.atan2(-l.x(), l.z())), false, (float) -Math.toDegrees(Math.atan2(l.y(), f)), false); p.setYHeadRot(p.getYRot()); } }
    /** What the mind wants, done by a body: legs on the ground, or whatever it rides. */
    private static void act() {
        turn(); p.setShiftKeyDown(mind.sneak); Entity v = p.getVehicle(); Vec3 now = (v == null ? p : v).position(), to = wanted = new Vec3(mind.pos.x(), mind.pos.y(), mind.pos.z()), d = to.subtract(now);
        if (v != null) { if (d.length() > .01) v.setPos(now.add(d)); p.setPos(v.position()); v.positionRider(p); return; }
        // the wits only know where to; the way round walls comes from Ways
        boolean led = false; Vec3 far = goal(); if (far != null && far.distanceTo(now) > 2.5) { Vec3 n = Ways.next(p, far, t); if (n != null) { led = true; double k = Math.hypot(n.x - now.x, n.z - now.z); d = k < .01 ? Vec3.ZERO : new Vec3(n.x - now.x, 0, n.z - now.z).scale(Math.min(.22, k) / k); } }
        for (BlockPos b : BlockPos.betweenClosed(BlockPos.containing(now.add(-1, .2, -1)), BlockPos.containing(now.add(1, .2, 1)))) { var s = p.level().getBlockState(b); if (s.getBlock() instanceof net.minecraft.world.level.block.DoorBlock k && !s.getValue(net.minecraft.world.level.block.DoorBlock.OPEN)) { Saga.LOG.info("HAS opens a door at {}", b); k.setOpen(p, p.level(), s, b.immutable(), true); } }
        double l = Math.hypot(d.x, d.z); if (l < .01) { p.move(MoverType.SELF, new Vec3(0, p.onGround() ? -.08 : -.4, 0)); return; }
        p.move(MoverType.SELF, new Vec3(d.x, p.onGround() ? -.08 : -.4, d.z)); if (Math.hypot(p.getX() - now.x, p.getZ() - now.z) < l * .3) { stuck++; if (led && !Ways.up(p)) return; p.move(MoverType.SELF, new Vec3(0, 1.25, 0)); p.move(MoverType.SELF, new Vec3(d.x * 3, 0, d.z * 3)); }
    }
    /** Further than one step: where the wits are going at all. */
    private static Vec3 goal() { V v = mind.to; return v == null ? null : new Vec3(v.x(), v.y(), v.z()); }
    /** The real cauldron: every lent herb goes in, one after the other. */
    private static void pot() {
        if (t % 10 != 0) return; BlockPos c = null; for (BlockPos b : BlockPos.betweenClosed(p.blockPosition().offset(-7, -2, -7), p.blockPosition().offset(7, 3, 7))) if (p.level().getBlockState(b).is(com.magicwizard.block.ModBlocks.CAULDRON)) { c = b.immutable(); break; }
        if (c == null) return; Vec3 m = Vec3.atCenterOf(c); if (p.position().distanceTo(m) > 3) { Vec3 d = m.subtract(p.position()).multiply(1, 0, 1).normalize().scale(.9); p.move(MoverType.SELF, d); } 
        // as the screen of the cauldron does it: choose the recipe, then follow the arrows
        var all = (Map<?, ?>) Doors.get(Doors.type("com.magicwizard.potion.CauldronService"), "SESSIONS"); Object now = all.get(p.getUUID()); var r = com.magicwizard.potion.PotionRecipes.byId("wiggenweld_potion");
        if (now == null) { if (t % 40 == 0) com.magicwizard.potion.CauldronService.start(p, c, r.id()); } else com.magicwizard.potion.CauldronService.turn(p, r.clockwise((int) Doors.get(now, "done")));
    }
}
