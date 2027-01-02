package dev.sagatest;

import dev.saga.core.api.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.AABB;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntConsumer;

import static dev.sagatest.SagaTest.*;

/** Up to eight players, several stories at once: plans "friends", "friends2" (after it, with --keep) and "crowd" (tick times, with -D sagatest.real=true). */
final class Friends {
    static final List<ServerPlayer> all = new ArrayList<>();
    static final List<String> happened = new ArrayList<>(), left = new ArrayList<>();
    static ServerPlayer add(String n) { ServerPlayer p = join(n); p.setGameMode(GameType.SURVIVAL); all.add(p); return p; }
    static ServerPlayer p(int i) { return all.get(i); }
    static void start(int n) {
        once("everybody joins", () -> { all.clear(); all.add(Plan.p); for (int i = 1; i < n; i++) add("Friend" + i); }); pause(140);
        once("and travels", () -> { for (ServerPlayer x : all) Travel.force(x, Anchors.GREAT_HALL); });
        step("all at school", 60000, () -> all.stream().allMatch(Saga::inHogwarts)); pause(40);
    }
    /** Every question gets a yes: a player without a client never answers. */
    private static void yes() {
        try {
            var f = Dialogue.class.getDeclaredField("impl"); f.setAccessible(true); Object old = f.get(null);
            Dialogue.provide((Dialogue.Provider) java.lang.reflect.Proxy.newProxyInstance(Friends.class.getClassLoader(), new Class<?>[]{Dialogue.Provider.class}, (o, m, a) -> { if (m.getName().equals("ask")) { ((IntConsumer) a[3]).accept(1); return null; } return m.invoke(old, a); }));
        } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); }
    }
    /** Of the story people near a player: how many he sees, and how many only others see. */
    private static int[] people(ServerPlayer x) { int[] n = new int[2]; for (Entity e : x.level().getEntities(x, AABB.ofSize(x.position(), 200, 120, 200), e -> e.getClass().getSimpleName().equals("SagaNpc"))) n[e.broadcastToPlayer(x) ? 0 : 1]++; return n; }

    static void friends() {
        start(8);
        once("companies", () -> {
            SagaEvents.HAPPENED.register((x, what, more) -> happened.add(x.getScoreboardName() + ":" + what));
            check(Company.all(server).size() == 1 && all.stream().allMatch(x -> Company.of(x) == 0), "who comes new is in the first company");
            for (int i = 0; i < 4; i++) StoryMode.choose(p(i), true); StoryMode.choose(p(4), false);
            SagaState.get(p(0)).setStage(Stage.C3_LIGHTS);
            check(Company.begin(p(5), false) > 0, "a story of his own"); StoryMode.choose(p(5), true);
            check(SagaState.get(p(5)).stage().ordinal() <= Stage.C1_WAND.ordinal() && SagaState.get(p(0)).stage() == Stage.C3_LIGHTS, "from the first scene, while the others stay where they are: " + SagaState.get(p(5)).stage() + " " + SagaState.get(p(0)).stage());
            Company.begin(p(3), true); check(SagaState.get(p(3)).stage() == Stage.C3_LIGHTS && !Company.together(p(3), p(0)), "one from where the others are");
            check(Company.join(p(6), Company.of(p(5))) && Company.together(p(5), p(6)), "a friend joins the second story"); StoryMode.choose(p(6), true);
            check(Company.all(server).size() == 3, "three stories at once: " + Company.all(server));
            SagaState.get(p(0)).setFlag("only_first", true); check(!SagaState.get(p(5)).flag("only_first") && !SagaState.get(p(3)).flag("only_first") && SagaState.get(p(1)).flag("only_first"), "a choice belongs to the company that made it");
            int points = SagaState.get(server).points(SagaState.House.RAVENCLAW); SagaState.get(p(5)).addPoints(SagaState.House.RAVENCLAW, 25, "x"); check(SagaState.get(p(0)).points(SagaState.House.RAVENCLAW) == points + 25, "house points are the school's");
        });
        pause(200);
        once("a stage of one story", () -> {
            left.clear(); SagaEvents.STAGE_CHANGED.register((s, a, b) -> left.add(b.id() + " " + StoryMode.followers(s).stream().map(ServerPlayer::getScoreboardName).sorted().toList()));
            SagaState.get(p(5)).setStage(Stage.C2_DEFENCE); check(left.toString().contains("[Friend5, Friend6]]"), "a new stage is told to those who play it: " + left);
            check(SagaState.get(p(0)).stage() == Stage.C3_LIGHTS && SagaState.get(p(5)).player(p(5)).rewarded("c1_station") && !SagaState.get(p(0)).player(p(4)).rewarded("c1_station"), "and paid to them only");
        });
        pause(200);
        once("people", () -> {
            int[] a = people(p(0)), b = people(p(5)), c = people(p(4)); check(a[0] > 0 && b[0] > 0 && a[1] > 0 && b[1] > 0, "each story has its own people, unseen by the others: " + a[0] + "/" + a[1] + " " + b[0] + "/" + b[1]); check(c[0] == a[0], "who explores sees people too: " + c[0]);
            Entity m = Npcs.get(p(0), "mcgonagall"), n = Npcs.get(p(5), "mcgonagall"); check(m != null && n != null && m != n && m.broadcastToPlayer(p(0)) && !m.broadcastToPlayer(p(5)), "a teacher is there for both: " + m + " " + n);
        });
        once("changing", () -> { int k = Company.of(p(3)); check(Company.join(p(3), 0) && Company.together(p(3), p(0)), "and back to the friends"); check(Company.all(server).stream().noneMatch(i -> i.id() == k), "an empty company is forgotten"); check(!Company.join(p(3), 999), "a company that does not exist is refused"); });
        once("somebody leaves", () -> { ServerPlayer x = p(6); server.getPlayerList().remove(x); all.set(6, join("Friend6")); check(Company.of(p(6)) == Company.of(p(5)) && StoryMode.follows(p(6)), "who leaves and comes back is where he was"); }); pause(60);

        // ---- meeting
        once("far away", () -> { yes(); check(Travel.force(p(5), Anchors.HAGRID), "goes to the hut"); }); step("at the hut", 60000, () -> p(5).position().distanceTo(Anchors.HAGRID.center()) < 20);
        once("visit", () -> Travel.visit(p(0), p(5))); step("visited", 6000, () -> p(0).distanceTo(p(5)) < 6); once("", () -> check(p(0).distanceTo(p(5)) < 6, "friends of different stories visit each other"));
        once("duel", () -> { for (ServerPlayer x : all) if (x.getInventory().getNonEquipmentItems().stream().noneMatch(com.magicwizard.item.ModItems::isWand)) for (var it : net.minecraft.core.registries.BuiltInRegistries.ITEM) { var w = new net.minecraft.world.item.ItemStack(it); if (com.magicwizard.item.ModItems.isWand(w)) { x.getInventory().setItem(8, w); break; } } FriendDuel.ask(p(0), p(5)); check(FriendDuel.active(p(0)) && FriendDuel.active(p(5)), "both agreed to a duel"); happened.clear(); });
        pause(70); int[] n = {0}; float[] hp = {0};
        step("touches", 400, () -> { if (n[0]++ == 0) hp[0] = p(5).getHealth(); if (n[0] % 15 == 0) SagaEvents.SPELL_HIT.invoker().on(p(0), "bolt", p(5), null); return !FriendDuel.active(p(0)); });
        once("won", () -> check(happened.contains(p(0).getScoreboardName() + ":duel.friend") && p(5).getHealth() >= hp[0] - .1f && !FriendDuel.active(p(5)), "five touches win, and nobody is hurt: " + happened));

        // ---- eight in one place
        once("to the classroom", () -> { for (ServerPlayer x : all) Travel.force(x, Anchors.CHARMS); }); step("in the classroom", 60000, () -> all.stream().allMatch(x -> x.position().distanceTo(Anchors.CHARMS.center()) < 20)); pause(20);
        once("lessons", () -> { try { var c = Class.forName("dev.saga.mastery.Sessions"); var m = c.getDeclaredMethod("start", ServerPlayer.class, String.class); m.setAccessible(true); m.invoke(null, p(0), "charms_1"); var l = c.getDeclaredField("ALL"); l.setAccessible(true); check(((List<?>) l.get(null)).size() == 4, "pairs: " + ((List<?>) l.get(null)).size()); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); }
            check(all.stream().allMatch(Skills::busy), "eight have a lesson in the same room at once: " + all.stream().filter(Skills::busy).count()); }); pause(200);
        once("a pupil leaves", () -> { ServerPlayer x = p(7); server.getPlayerList().remove(x); all.set(7, join("Friend7")); check(all.subList(0, 7).stream().filter(Skills::busy).count() >= 6, "the lessons of the others go on: " + all.stream().filter(Skills::busy).count()); });
        step("lessons end", 40000, () -> { if (n[0]++ % 200 == 0) for (ServerPlayer x : all) if (Skills.busy(x)) { x.teleportTo(x.level(), 0, 81, 60, java.util.Set.of(), 0, 0, true); } return all.stream().noneMatch(Skills::busy); }); pause(20);
        once("to the dungeon", () -> { for (ServerPlayer x : all) Travel.force(x, Anchors.POTIONS); }); step("in the dungeon", 60000, () -> all.stream().allMatch(x -> x.position().distanceTo(Anchors.POTIONS.center()) < 20)); pause(20);
        Bosses.Fight[] f = {null};
        once("boss", () -> {
            for (ServerPlayer x : all) x.setHealth(x.getMaxHealth()); happened.clear();
            f[0] = Bosses.start(BossId.TROLL, p(0).level(), List.of(p(0), p(1), p(2), p(3))); check(f[0] != null && f[0].players().size() == 4, "a fight for four");
            Bosses.start(BossId.TROLL, p(5).level(), List.of(p(5), p(6), p(7))); check(f[0].players().size() == 7 && Bosses.running(BossId.TROLL) == f[0], "friends of another story join the running one: " + f[0].players().size());
        }); pause(100);
        once("one goes", () -> { server.getPlayerList().remove(p(1)); }); pause(40);
        once("", () -> { check(f[0].running() && f[0].players().size() <= 6, "who leaves does not end the fight: " + f[0].players().size()); all.set(1, join("Friend1")); f[0].abort(); check(all.stream().allMatch(x -> Bosses.fightOf(x) == null), "all are free again"); });
        once("keep", () -> { SagaState.get(p(5)).setFlag("kept", true); SagaState.get(p(5)).setCounter("n", 5); Saga.LOG.info("companies: {}", Company.all(server)); });
    }
    static void friends2() {
        once("after a restart", () -> { all.clear(); all.add(Plan.p); for (int i = 1; i < 8; i++) all.add(join("Friend" + i)); });
        pause(100);
        once("", () -> {
            SagaState b = SagaState.get(p(5)), a = SagaState.get(p(0)); check(a != b && Company.together(p(5), p(6)) && Company.together(p(0), p(3)), "the companies survive a restart: " + Company.all(server));
            check(b.stage() == Stage.C2_DEFENCE && b.flag("kept") && b.counter("n") == 5 && !a.flag("kept"), "with stage, flags and counters: " + b.stage()); check(a.stage() == Stage.C3_LIGHTS && a.flag("only_first"), "each its own: " + a.stage()); check(!StoryMode.follows(p(4)), "who explores still does");
        });
    }

    private static void say(String what, int players) {
        var t = new ArrayList<>(SagaTest.TICKS); SagaTest.TICKS.clear(); t.sort(null); double mid = t.get(t.size() / 2) / 1000.0, most = t.get(t.size() * 99 / 100) / 1000.0;
        Saga.LOG.info("HAS {}: {} ticks, ms per tick: middle {}, 95 of 100 below {}, 99 of 100 below {}, longest {}; {} MB used", what, t.size(), mid, t.get(t.size() * 95 / 100) / 1000.0, most, t.getLast() / 1000.0, (Runtime.getRuntime().totalMemory() - Runtime.getRuntime().freeMemory()) >> 20); check(mid < 50, players + " players: a tick takes " + mid + " ms in the middle, 50 are allowed");
    }
    static void crowd() {
        once("go", () -> { all.clear(); all.add(Plan.p); Travel.force(Plan.p, Anchors.GREAT_HALL); dev.saga.core.world.MapPlacer.start(server); });
        step("whole map", 120000, () -> dev.saga.core.world.MapPlacer.complete()); once("four", () -> { for (int i = 1; i < 4; i++) add("Friend" + i); }); pause(100);
        List<Anchors> where = List.of(Anchors.GREAT_HALL, Anchors.HOGSMEADE, Anchors.FOREST, Anchors.QUIDDITCH, Anchors.LAKE, Anchors.HAGRID, Anchors.GRYFFINDOR, Anchors.COURTYARD);
        for (int n : new int[]{4, 8}) {
            if (n == 8) once("eight", () -> { for (int i = 4; i < 8; i++) add("Friend" + i); }); pause(60);
            once("spread", () -> { for (int i = 0; i < n; i++) { ServerPlayer x = p(i); if (i % 2 == 1 && Company.of(x) == 0) Company.begin(x, false); StoryMode.choose(x, true); if (i % 2 == 0) SagaState.get(x).setStage(Stage.C3_LIGHTS); Travel.force(x, where.get(i)); } });
            step("there", 60000, () -> all.stream().allMatch(x -> x.position().distanceTo(where.get(all.indexOf(x)).center()) < 60)); pause(400);
            once("", () -> SagaTest.TICKS.clear()); pause(1200); once("", () -> { say(n + " players in " + n + " places, " + Company.all(server).size() + " stories", n); });
            once("together", () -> { for (ServerPlayer x : all) Travel.force(x, Anchors.GREAT_HALL); }); pause(300); once("", () -> SagaTest.TICKS.clear()); pause(600); once("", () -> say(n + " players in the Great Hall", n));
        }
    }
}
