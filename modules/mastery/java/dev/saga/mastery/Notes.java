package dev.saga.mastery;

import com.magicwizard.entity.*;
import dev.saga.core.api.*;
import dev.saga.mastery.lesson.V;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.*;

import java.util.*;

/** The Field Notes this module watches for (design/notes.json, by = mastery). Each fires Skills.note once; repeats cost nothing. */
final class Notes {
    private Notes() {}
    private static final class Watch { double skimUp;
        int lumos = -9999, sky, gaze, mark, wing, ride, dived = -1; double skim; V last; boolean flew, onFoot; double top; int left = -1; int hurt = -9999; final Map<UUID, Integer> eaters = new HashMap<>(), spiders = new HashMap<>(); double flown;
    }
    private static final Map<UUID, Watch> WATCH = new HashMap<>(); private static LessonProp chart;
    private static Watch of(ServerPlayer p) { return WATCH.computeIfAbsent(p.getUUID(), u -> new Watch()); }
    static void forget(ServerPlayer p) { WATCH.remove(p.getUUID()); }
    static void clear() { WATCH.clear(); if (chart != null) chart.discard(); chart = null; LAST_USE.clear(); }
    private static int now(ServerPlayer p) { return p.level().getServer().getTickCount(); }
    private static void note(ServerPlayer p, Subject s, String id) { if ((Data.of(p).get(s).notes & 1 << Tables.NOTES.get(s).indexOf(id)) == 0) Skills.note(p, s, id); }
    private static boolean night(ServerPlayer p) { int t = SchoolTime.get(p); return t >= 13000 && t <= 23000; }
    private static final Map<UUID, Integer> LAST_USE = new HashMap<>();

    static void cast(ServerPlayer p, String spell) {
        if (Sessions.of(p) != null) return; Subject s = Tables.SPELL.get(spell); if (spell.equals("lumos")) of(p).lumos = now(p);
        // Spells that hit something are counted there; useful ones without a target count once in ten seconds.
        if (s != null && now(p) - LAST_USE.getOrDefault(p.getUUID(), -9999) > 200) { LAST_USE.put(p.getUUID(), now(p)); Skills.addXp(p, s, Xp.USE, "use"); }
    }
    static void hit(ServerPlayer p, String spell, LivingEntity t) {
        if (t == null || t instanceof LessonActor || Sessions.of(p) != null) return; Subject s = Tables.SPELL.get(spell); if (s != null) Skills.addXp(p, s, Xp.USE, "use");
        if (spell.equals("wingardium_leviosa") && (t instanceof TrollEntity || EntityType.getKey(t.getType()).getPath().contains("troll"))) note(p, Subject.CHARMS, "float_troll");
        if (spell.equals("expelliarmus") && t instanceof WizardEntity w && w.isDeathEaterLook()) note(p, Subject.DUELLING, "disarm_eater");
    }
    static void happened(ServerPlayer p, String what) {
        int i = what.lastIndexOf('.'); String tail = what.substring(i + 1);
        if (what.startsWith("secret.")) { Secrets.found(p, tail); Skills.addXp(p, Subject.ASTRONOMY, 5 * Xp.USE, "use"); switch (tail) { case "half_blood_page" -> note(p, Subject.POTIONS, "hidden_page"); case "bowtruckle_tree" -> note(p, Subject.HERBOLOGY, "bowtruckle"); case "centaur_circle" -> note(p, Subject.ASTRONOMY, "prophecy"); case "statue_alive" -> note(p, Subject.TRANSFIGURATION, "living_statue"); default -> {} } }
        else if (what.startsWith("quidditch.win.")) note(p, Subject.FLYING, "win_match");
        else if (what.startsWith("sketch.")) { Data d = Data.of(p); if (d.sketched.add(tail)) Data.save(p); if (d.sketched.size() >= 6) note(p, Subject.CREATURES, "sketch_six"); Skills.addXp(p, Subject.CREATURES, 2 * Xp.USE, "use"); }
        else if (what.startsWith("creature.") && tail.equals("fed")) { Data d = Data.of(p); if (d.fed.add(what)) Data.save(p); if (d.fed.size() >= 3) note(p, Subject.CREATURES, "feed_three"); Skills.addXp(p, Subject.CREATURES, Xp.USE, "use"); }
        else switch (what) {
            case "troll.club_lifted" -> note(p, Subject.CHARMS, "float_troll"); case "quidditch.snitch" -> note(p, Subject.FLYING, "snitch"); case "willow.frozen" -> note(p, Subject.HERBOLOGY, "willow"); case "niffler.returned" -> note(p, Subject.CREATURES, "niffler_back");
            case "creature.seen.thestral" -> note(p, Subject.CREATURES, "thestral"); case "creature.unicorn.friend" -> note(p, Subject.CREATURES, "unicorn"); case "creature.hippogriff.friend" -> { if (p.getX() < -190 && Sessions.of(p) == null) note(p, Subject.CREATURES, "wild_trust"); }
            case "passage.mirror" -> note(p, Subject.TRANSFIGURATION, "passage"); case "duel.friend" -> note(p, Subject.DUELLING, "friend_duel"); case "beam.won" -> note(p, Subject.DUELLING, "beam"); case "ward.return" -> { if (Sessions.of(p) == null) note(p, Subject.DUELLING, "return_spell"); } default -> {}
        }
    }
    /** Facts from lessons: see Machine.events. */
    static void bout(ServerPlayer p, String e) {
        if (e.equals("beam")) { note(p, Subject.DUELLING, "beam"); return; } String[] x = e.split("\\."); boolean won = x[1].equals("won"); String rival = x[2]; Data d = Data.of(p);
        if (rival.equals("friend") || rival.equals("champion")) note(p, Subject.DUELLING, "friend_duel");
        if (!won) { if (d.lostTo.add(rival)) Data.save(p); return; }
        if (d.lostTo.contains(rival)) note(p, Subject.DUELLING, "comeback"); if (e.contains(".clean")) note(p, Subject.DUELLING, "untouched"); if (e.contains(".disarm")) note(p, Subject.DUELLING, "only_disarm");
    }
    static void brewed(ServerPlayer p, String potion) {
        Data d = Data.of(p); if (Sessions.of(p) == null) Skills.addXp(p, Subject.POTIONS, 3 * Xp.USE, "use"); boolean fresh = d.freshHerbs; if (d.brewed.add(potion) || fresh) { d.freshHerbs = false; Data.save(p); } int n = d.brewed.size();
        if (n >= 4) note(p, Subject.POTIONS, "brew_4"); if (n >= 8) note(p, Subject.POTIONS, "brew_8"); if (n >= 15) note(p, Subject.POTIONS, "brew_all"); if (fresh) note(p, Subject.POTIONS, "own_herbs");
    }
    static void reached(ServerPlayer p, Anchors a) {
        if (a == Anchors.SHACK) {
            if (night(p)) note(p, Subject.DEFENCE, "shack_night"); if (p.getVehicle() instanceof BroomEntity) note(p, Subject.FLYING, "shack_flight");
            Watch w = of(p); if (w.left > 0 && w.onFoot && night(p) && now(p) - w.left < 6000) note(p, Subject.ASTRONOMY, "shack_by_stars"); w.left = -1;
        }
    }
    static void hurt(LivingEntity who, Entity by) {
        if (who instanceof ServerPlayer p) of(p).hurt = now(p);
        if (by instanceof ServerPlayer p) { Watch w = of(p); if (who instanceof LivingEntity l) Perks.fight(p, l); if (who instanceof WizardEntity e && e.isDeathEaterLook()) w.eaters.putIfAbsent(e.getUUID(), now(p)); if (who instanceof AcromantulaEntity a) { if (a.getHealth() < a.getMaxHealth() * 0.3 && a.isAlive()) w.spiders.put(a.getUUID(), now(p)); else w.spiders.remove(a.getUUID()); } }
    }
    static void killed(LivingEntity who, Entity by) { if (by instanceof ServerPlayer p && who instanceof WizardEntity e && e.isDeathEaterLook()) { Watch w = of(p); int since = Math.min(w.eaters.getOrDefault(e.getUUID(), now(p)), now(p) - 200); if (w.hurt < since) note(p, Subject.DEFENCE, "clean_duel"); w.eaters.remove(e.getUUID()); } if (by instanceof ServerPlayer p) of(p).spiders.remove(who.getUUID()); }
    static InteractionResult feed(net.minecraft.world.entity.player.Player pl, net.minecraft.world.InteractionHand hand, Entity e) {
        ItemStack s = pl.getItemInHand(hand); if (!pl.isShiftKeyDown() || !(s.is(Items.FERN) || s.is(Items.SWEET_BERRIES) || s.is(Items.POPPY)) || !(e instanceof LivingEntity t) || !(e instanceof ServerPlayer || EntityType.getKey(e.getType()).equals(Saga.id("student"))) || !(pl instanceof ServerPlayer p) || Sessions.of(p) != null) return InteractionResult.PASS;
        s.consume(1, p); t.heal(2); Fx.burst(p.level(), "heal", t.position().add(0, 1.4, 0), 0xFF8AE697, 0.8f); note(p, Subject.HERBOLOGY, "share_herb"); return InteractionResult.SUCCESS;
    }

    /** Every ten ticks. */
    static void tick(MinecraftServer server) {
        chart(server);
        for (ServerPlayer p : Saga.party(server)) {
            Watch w = of(p); V at = Sessions.v(p.position()); ServerLevel l = p.level(); boolean lesson = Sessions.of(p) != null;
            if (now(p) - w.lumos < 1200 && at.dist(ServerArena.place("story.diary", ServerArena.floor(Anchors.CHAMBER.pos())).get(0)) < 6) note(p, Subject.CHARMS, "lumos_chamber");
            boolean broom = p.getVehicle() instanceof BroomEntity; V step = w.last == null ? V.ZERO : at.sub(w.last); w.last = at; boolean jumped = step.len() > 30; if (jumped) step = V.ZERO;
            if (broom) {
                if (w.dived < 0) { w.top = at.y(); w.dived = 0; } if (step.y() > 0.1) { if (w.top - (at.y() - step.y()) >= 60) w.dived = 1; if (w.dived == 0) w.top = at.y(); else if (step.y() > 0 && at.y() > w.top - 200 && (w.skimUp += step.y()) >= 5) { note(p, Subject.FLYING, "big_dive"); w.dived = -1; w.skimUp = 0; } } else w.skimUp = 0;
                BlockPos b = p.blockPosition(); boolean water = false; for (int i = 0; i < 4 && !water; i++) water = l.getFluidState(b.below(i)).is(FluidTags.WATER); w.skim = water ? w.skim + step.flat().len() : 0; if (w.skim >= 60) note(p, Subject.FLYING, "lake_skim");
                List<V> gates = ServerArena.place("path.flying.circuit", at); V bridge = ServerArena.place("story.gate_bridge", ServerArena.floor(Anchors.ARRIVAL.pos())).get(0); V under = null; for (V g : gates) if (g.y() < bridge.y() && (under == null || g.dist(bridge) < under.dist(bridge))) under = g; if (under != null && under.flatDist(bridge) < 24 && under.dist(at) < 7) note(p, Subject.FLYING, "under_bridge");
                boolean beside = false; for (ServerPlayer q : l.players()) if (q != p && q.getVehicle() instanceof BroomEntity && q.distanceTo(p) < 8) beside = true; Entity h = Npcs.get(p, "hooch"); if (h != null && h.isPassenger() && h.distanceTo(p) < 8) beside = true; w.wing = beside ? w.wing + 1 : 0; if (w.wing >= 60) note(p, Subject.FLYING, "wingman");
                if (!lesson && (w.flown += step.len()) >= 200) { w.flown = 0; Skills.addXp(p, Subject.FLYING, Xp.USE, "use"); }
            } else { if (w.flew && p.onGround() && Anchors.ASTRONOMY.contains(p.position())) note(p, Subject.FLYING, "tower_landing"); w.dived = -1; w.skim = 0; w.wing = 0; }
            w.flew = broom || w.flew && !p.onGround();
            if (p.getVehicle() instanceof HippogriffEntity) { boolean beside = false; for (ServerPlayer q : l.players()) if (q != p && q.isPassenger() && q.distanceTo(p) < 10) beside = true; Entity h = Npcs.get(p, "hagrid"); if (h != null && h.distanceTo(p) < 10) beside = true; w.ride = beside ? w.ride + 1 : 0; if (w.ride >= 40) note(p, Subject.CREATURES, "ride_together"); } else w.ride = 0;
            boolean up = p.getXRot() < -30, tower = Anchors.ASTRONOMY.contains(p.position()); w.sky = tower && up && night(p) ? w.sky + 1 : 0; if (w.sky >= 120) note(p, Subject.ASTRONOMY, "full_night");
            boolean beside = false; if (tower && up) { for (ServerPlayer q : l.players()) if (q != p && q.distanceTo(p) < 5 && q.getXRot() < -30) beside = true; Entity luna = Npcs.get(p, "luna"); if (luna != null && luna.distanceTo(p) < 6) beside = true; } w.gaze = beside ? w.gaze + 1 : 0; if (w.gaze >= 20) note(p, Subject.ASTRONOMY, "stargaze");
            // After that night, and for those who never went through it, its outline is still there for whoever looks up long enough from the tower in the dark.
            Stage told = SagaState.get(p).stage(); boolean later = tower && night(p) && (told.ordinal() > Stage.C5_TOWER.ordinal() || !StoryMode.follows(p));
            boolean mark = (told.mood.equals("dark_mark") || later) && V.angle(Sessions.v(p.getLookAngle()), new V(90.5, 241, 0.5).sub(Sessions.v(p.getEyePosition()))) < 14; w.mark = mark ? w.mark + 1 : 0; if (mark && later && w.mark % 3 == 1) { V a = Sessions.v(p.getEyePosition()).add(new V(90.5, 241, 0.5).sub(Sessions.v(p.getEyePosition())).norm().mul(24)); Fx.burst(l, "sparkle", new net.minecraft.world.phys.Vec3(a.x(), a.y(), a.z()), 0xFF4FD67A, 2.5f); } if (w.mark >= 10) note(p, Subject.ASTRONOMY, "dark_mark");
            if (Anchors.FOREST.contains(p.position()) && night(p)) { w.left = now(p); w.onFoot = true; } if (p.isPassenger() || jumped) w.onFoot = false;
            if (!w.spiders.isEmpty()) w.spiders.entrySet().removeIf(e -> { if (now(p) - e.getValue() < 200) return false; if (l.getEntity(e.getKey()) instanceof AcromantulaEntity a && a.isAlive() && a.getTarget() != p) { note(p, Subject.CREATURES, "spare_spider"); return true; } return now(p) - e.getValue() > 1200; });
        }
    }
    /** The wrong chart hangs in the library: four constellations, one of them does not exist. */
    private static void chart(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); if (l == null) return; V at = ServerArena.floor(Anchors.LIBRARY.pos()).add(3, 1.5, -2); boolean near = false; for (ServerPlayer p : l.players()) if (Sessions.v(p.position()).dist(at) < 24 && Data.of(p).get(Subject.ASTRONOMY).rank > 0) near = true;
        if (chart != null && (chart.isRemoved() || !near)) { chart.discard(); chart = null; } if (chart != null || !near) return;
        chart = new LessonProp(Things.PROP, l); chart.kind("item:wrong_chart"); chart.size(1.4f); chart.setPos(at.x(), at.y(), at.z()); chart.setCustomName(Component.translatable("mastery.hogwarts_saga.wrong.name")); LessonProp me = chart;
        chart.onUse(p -> { List<Component> c = new ArrayList<>(); for (int i = 0; i < 4; i++) c.add(Component.translatable("mastery.hogwarts_saga.wrong." + i)); Dialogue.open(p, me, new Dialogue.Script(List.of(new Dialogue.Line(Component.translatable("mastery.hogwarts_saga.wrong.name"), Component.translatable("mastery.hogwarts_saga.wrong.ask"), "neutral")), c), i -> { if (i < 0) return; if (i == 2) { Skills.note(p, Subject.ASTRONOMY, "chart"); Sessions.play(p.level(), "mastery.good", p.position(), 1, 1); } p.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.wrong." + (i == 2 ? "yes" : "no"))); }); });
        l.addFreshEntity(chart);
    }
}
