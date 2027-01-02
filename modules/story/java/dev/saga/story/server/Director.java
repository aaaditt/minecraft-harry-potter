package dev.saga.story.server;

import dev.saga.core.api.*;
import dev.saga.story.Lines;
import dev.saga.story.Things;
import dev.saga.story.script.*;
import net.fabricmc.fabric.api.entity.event.v1.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.*;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.Entity;

import java.util.*;

/** Connects the game's events with the stories. Each company has its own {@link Cast}: script, people, things and enemies. */
public final class Director {
    private Director() {}
    /** The story of one company while somebody of it is online. */
    private static final class Cast {
        final Stagehand hand; Story story; boolean on, fresh; int played = -PAUSE;
        Cast(Stagehand h) { hand = h; }
        /** Now, or not long ago by somebody who is still here and still follows. */
        boolean playing() { return story.attended() || hand.now - played < PAUSE && !hand.party().isEmpty(); }
        void in(Runnable r) { SagaState.with(hand.tale, r); }
    }
    private static final Map<Integer, Cast> casts = new LinkedHashMap<>(); private static SharedBlocks blocks; private static final Map<UUID, List<Objectives.Objective>> shown = new HashMap<>();
    /** These go back when their stage is over, whatever happened in it. */
    private static final List<String> SHORT = List.of("maze", "ball", "memory_room", "street_all", "pool_frozen");
    /** Enemies of a scene that were saved with their chunk and come back when nobody waits for them. They go in the next tick, not while the chunk is still loading. */
    private static final List<Entity> stale = new ArrayList<>();

    static List<Stagehand> hands() { return casts.values().stream().map(c -> c.hand).toList(); }
    static Stagehand hand(ServerPlayer p) { Cast c = of(p); return c == null ? null : c.hand; }
    /** Null while the story is not running at all. */
    private static Cast of(ServerPlayer p) {
        if (blocks == null) return null; SagaState t = SagaState.get(p); Cast c = casts.get(t.company()); if (c != null && c.hand.tale == t) return c;
        if (c != null) close(t.company()); return open(new Stagehand(p.level().getServer(), t, blocks));
    }
    private static Cast now() { SagaState t = SagaState.current(); return t == null ? null : casts.get(t.company()); }
    private static Cast open(Stagehand h) {
        Cast c = new Cast(h); casts.put(h.tale.company(), c); c.in(() -> { c.story = h.story = new Story(h); h.encounters = new Encounters(h, c.story); h.people.releaseAll(); stage(c, h.stage(), true); }); return c;
    }
    private static void close(int company) { Cast c = casts.remove(company); if (c != null) c.hand.clear(); }
    /** Somebody has gone, from the server or to another story. */
    private static void left(ServerPlayer p, boolean gone) {
        shown.remove(p.getUUID()); for (Cast c : casts.values()) c.hand.left(p);
        var online = p.level().getServer().getPlayerList().getPlayers(); for (int id : List.copyOf(casts.keySet())) if (id != 0 && online.stream().noneMatch(q -> !(gone && q == p) && Company.of(q) == id)) close(id);
    }

    public static void init() {
        Npcs.provide(new Npcs.Provider() {
            private Cast cast() { Cast c = now(); return c != null ? c : casts.get(0); }
            public Entity get(MinecraftServer s, String id) { if (now() != null) return now().hand.people.body(id); for (Cast c : casts.values()) { Entity e = c.hand.people.body(id); if (e != null) return e; } return null; }
            public void place(MinecraftServer s, String id, BlockPos p, float yaw) { if (cast() != null) cast().hand.people.place(id, p, yaw); }
            public void hide(MinecraftServer s, String id) { if (cast() != null) cast().hand.people.hide(id); }
            public String idOf(Entity e) { return e instanceof SagaNpc n && !n.who().isEmpty() ? n.who() : null; }
        });
        ServerLifecycleEvents.SERVER_STARTED.register(Director::start);
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> { for (int id : List.copyOf(casts.keySet())) close(id); blocks = null; shown.clear(); stale.clear(); held = false; });
        ServerEntityEvents.ENTITY_LOAD.register((e, l) -> { if (e.entityTags().contains(Stagehand.FOE) && casts.values().stream().noneMatch(c -> c.hand.known(e))) stale.add(e); });
        SagaTick.every("story", "scenes", 2, s -> {
            if (!stale.isEmpty()) { stale.forEach(Entity::discard); stale.clear(); } if (blocks == null) return; Cast one = casts.get(0);
            if (one.story.scene() != null && one.hand.num("stage") == 0 && one.hand.stage() != Stage.C1_LETTER) start(s);                          // /saga admin reset
            blocks.changes.tick(); for (Cast c : List.copyOf(casts.values())) c.in(c.hand::tick);
        });
        SagaTick.every("story", "objectives", 10, s -> { if (blocks != null) for (ServerPlayer p : Saga.party(s)) objectives(p); });
        SagaEvents.MAP_READY.register(s -> { for (Cast c : casts.values()) { c.hand.mapChanged(); c.hand.people.releaseAll(); } });
        SagaEvents.STAGE_CHANGED.register((s, from, to) -> { if (now() != null) stage(now(), to, false); });
        SagaEvents.ENTERED.register((p, login) -> { if (of(p) != null) entered(p, login); });
        SagaEvents.COMPANY_CHANGED.register((p, from, to) -> {
            if (blocks == null) return; Cast old = casts.get(from.company()); if (old != null && Saga.inHogwarts(p)) old.hand.unseat(old.hand.hero(p)); left(p, false); Fx.sky(p, null, 60); SchoolTime.own(p, -1);
            if (Saga.inHogwarts(p)) entered(p, true);
        });
        SagaEvents.MODE_CHANGED.register((p, follows, first) -> {
            Cast c = of(p); if (c == null) return; Stagehand hand = c.hand; hand.changed(); shown.remove(p.getUUID()); if (!Saga.inHogwarts(p)) return; Hero h = hand.hero(p);
            if (follows) { if (hand.stage() == Stage.C1_LETTER) hand.tale.setStage(Stage.C1_WAND); hand.arrears(h); hand.supply(h); Fx.sky(p, sky(c), 100); return; }
            Fx.sky(p, null, 100);
            hand.unseat(h); if (h.pos().distanceTo(hand.at("story.brick_wall")) < 40) hand.change("brick_wall", true);           // the street is his at once, without the three bricks
        });
        StoryMode.provide(new StoryMode.Provider() {
            public boolean sceneAt(MinecraftServer s, BlockPos at, double r) { return casts.values().stream().anyMatch(c -> c.story.sceneAt(net.minecraft.world.phys.Vec3.atBottomCenterOf(at), r)); }
            public boolean playing(MinecraftServer s, Stage from, Stage before) { return casts.values().stream().anyMatch(c -> c.hand.stage().ordinal() >= from.ordinal() && c.hand.stage().ordinal() < before.ordinal() && c.playing()); }
            public void ask(ServerPlayer p) { choice(p, true); }
        });
        SagaTick.every("story", "blocks", 20, s -> { if (blocks != null) blocks.guard(); });
        SagaTick.every("story", "mood", 10, s -> { if (blocks != null) { casts.values().forEach(Director::mood); clock(s); } });
        SagaTick.every("story", "encounters", 20, s -> { for (Cast c : casts.values()) c.in(c.hand.encounters::tick); });
        ServerPlayerEvents.LEAVE.register(p -> left(p, true));
        ServerEntityLevelChangeEvents.AFTER_PLAYER_CHANGE_LEVEL.register((p, from, to) -> { Cast c = of(p); if (c == null) return; c.hand.changed(); if (from.dimension() == Saga.HOGWARTS) { c.hand.left(p); shown.remove(p.getUUID()); SchoolTime.own(p, -1); Objectives.set(p, List.of()); } });

        SagaEvents.ALLOW_CAST.register(SagaEvents.SHOW, (p, input, spell, sneaking) -> {
            Cast c = here(p); if (c == null) return SagaEvents.Answer.PASS; Hero h = c.hand.hero(p); if (c.story.quiet(h)) return SagaEvents.Answer.DENY;
            if (input == SagaEvents.WandInput.BOLT) cast(c, h, "bolt"); else if (input == SagaEvents.WandInput.WARD) c.in(() -> c.story.cast(h, "ward")); return SagaEvents.Answer.PASS;
        });
        SagaEvents.SPELL_CAST.register((p, spell) -> { Cast c = here(p); if (c != null) cast(c, c.hand.hero(p), spell.substring(spell.indexOf(':') + 1)); });
        SagaEvents.HAPPENED.register((p, what, n) -> { if (here(p) != null) event(p, what); if (blocks != null && what.startsWith("sidequest.")) side(p); });
        SagaEvents.HOUSE_CHOSEN.register((p, h) -> { if (of(p) != null) of(p).hand.heard = true; });
        SagaEvents.BOSS_DEFEATED.register((l, boss, players) -> {
            if (blocks == null) return; Set<ServerPlayer> all = new LinkedHashSet<>(players); if (all.isEmpty()) all.addAll(StoryMode.followers(l.getServer()));
            for (ServerPlayer p : all) event(p, "boss." + boss.id());
        });
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e, source, amount) -> {
            if (!(source.getEntity() instanceof ServerPlayer p) || e == p) return true; Cast c = of(p); if (c == null) return true; int f = c.hand.foeId(e); if (f < 0) return true;
            boolean[] taken = new boolean[1]; c.in(() -> taken[0] = c.story.hit(c.hand.hero(p), f)); return !taken[0];
        });
        Lethal.register(Lethal.Order.SCENE, (p, source) -> {
            Cast c = of(p); if (c == null || Skills.busy(p) || Bosses.fightOf(p) != null) return false; boolean[] saved = new boolean[1]; c.in(() -> saved[0] = c.story.deadly(c.hand.hero(p))); if (!saved[0]) return false;
            p.setHealth(p.getMaxHealth()); p.clearFire(); p.removeAllEffects(); p.getFoodData().eat(6, .5f); return true;
        });
        Travel.guard(p -> { Cast c = here(p); return c != null && c.story.holds(c.hand.hero(p)) ? Lines.text("ui.hold") : null; });
    }
    /** His story, if he is at school. */
    private static Cast here(ServerPlayer p) { return Saga.inHogwarts(p) ? of(p) : null; }
    private static void start(MinecraftServer s) {
        if (blocks != null) blocks.changes.rescue(); for (int id : List.copyOf(casts.keySet())) close(id); shown.clear(); blocks = null;
        if (Saga.hogwarts(s) == null) { Saga.LOG.error("story: the Hogwarts dimension is missing, no story"); return; }
        blocks = new SharedBlocks(b -> new Stagehand(s, SagaState.get(s), b)); blocks.changes.resume(); held = false; SchoolTime.hold(s, false); open(blocks.first());
        for (ServerPlayer p : s.getPlayerList().getPlayers()) of(p);
    }
    private static void entered(ServerPlayer p, boolean fresh) {
        Cast c = of(p); Stagehand hand = c.hand; hand.changed(); shown.remove(p.getUUID()); Hero h = hand.hero(p); c.in(() -> { c.story.entered(h); if (StoryMode.follows(p)) { hand.arrears(h); hand.supply(h); } });
        if (fresh) Fx.sky(p, StoryMode.follows(p) ? sky(c) : null, 100); if (!StoryMode.chosen(p)) hand.later(80, () -> choice(p, false));
    }
    private static void stage(Cast c, Stage to, boolean resumed) {
        if (!resumed) { for (String x : SHORT) c.hand.change(x, false); if (to == Stage.C8_AFTER) for (String x : SharedBlocks.STREETS) c.hand.change(x, false); }
        c.fresh = true; if (resumed) c.on = false;
    }
    /** The sky belongs to those who play the scene and on the way to the next one; otherwise day and night go on, bells and all. */
    private static final int PAUSE = 2400;
    private static String sky(Cast c) { return c.on || c.hand.stage() == Stage.C8_AFTER ? c.hand.stage().mood : null; }
    private static void mood(Cast c) {
        if (!c.story.attended()) { if (c.on && !c.playing()) { c.on = false; c.hand.sky(sky(c), 200); } return; }
        c.played = c.hand.now; if (c.on && !c.fresh) return; c.on = true; c.fresh = false; c.hand.sky(c.hand.stage().mood, 100);
        Stage s = c.hand.stage(); if (s != Stage.C8_AFTER && s.time >= 0) hour(c.hand, s.time, 100); else c.hand.hour = -1;
    }
    /**
     * The clock is common. While there is only one story at school and nobody who explores it stops for its scenes. Otherwise day and night go on for all, and the followers of each company see the hour of its own scene.
     */
    private static boolean held; private static int heldAt = -1;
    static void hour(Stagehand h, int time, int fade) { h.hour = time; h.fade = fade; clock(h.server); }
    private static void clock(MinecraftServer s) {
        List<Cast> there = casts.values().stream().filter(c -> !c.hand.here().isEmpty()).toList(); boolean alone = there.size() == 1 && there.getFirst().hand.here().size() == there.getFirst().hand.party().size();
        for (Cast c : there) {
            int t = c.on ? c.hand.hour : -1;
            if (alone) { if (t >= 0) { if (!held || heldAt != t) { SchoolTime.set(s, t, c.hand.fade); SchoolTime.hold(s, held = true); heldAt = t; } } else if (held) SchoolTime.hold(s, held = false); }
            for (Hero h : c.hand.here()) SchoolTime.own(Stagehand.of(h), alone || !c.hand.party().contains(h) ? -1 : t);
        }
        if (held && !alone) SchoolTime.hold(s, held = false);
    }

    // ---- with whom
    /** Asked once at every arrival until there is an answer, and again from the menu; until then the story line is shown. */
    private static void choice(ServerPlayer p, boolean again) {
        if (p.hasDisconnected() || here(p) == null || !again && StoryMode.chosen(p)) return; Cast c = of(p); Hero h = c.hand.hero(p); if (c.hand.talking(h) || h.busy()) { if (!again) c.hand.later(100, () -> choice(p, false)); return; }
        List<Company.Info> all = Company.all(p.level().getServer()); List<Company.Info> others = all.stream().filter(i -> i.id() != Company.of(p)).sorted(Comparator.comparing(i -> i.online().isEmpty())).toList();
        boolean company = all.stream().anyMatch(i -> i.id() == Company.of(p) && i.names().size() > 1);
        if (!again && others.isEmpty() && !company) { c.hand.open(h, "", "mode.ask", i -> { if (i >= 0 && !p.hasDisconnected()) StoryMode.choose(p, i == 0); }); return; }
        List<Component> say = new ArrayList<>(); List<Runnable> then = new ArrayList<>();
        if (!StoryMode.chosen(p) || !StoryMode.follows(p)) { all.stream().filter(i -> i.id() == Company.of(p)).findFirst().ifPresent(i -> say.add(company ? with(i, p) : Lines.text("mode.go_on", i.stage().chapter))); then.add(() -> StoryMode.choose(p, true)); }
        if (!others.isEmpty()) { say.add(others.size() == 1 ? with(others.getFirst(), p) : Lines.text("mode.others")); then.add(() -> { if (others.size() == 1) join(p, others.getFirst().id()); else others(p, others, 0); }); }
        say.add(Lines.text("mode.own")); then.add(() -> own(p, company));
        if (!StoryMode.chosen(p) || StoryMode.follows(p)) { say.add(Lines.text("mode.explore")); then.add(() -> StoryMode.choose(p, false)); }
        if (again && say.size() < 4 && !around(p).isEmpty()) { say.add(Lines.text("mode.meet")); then.add(() -> meet(p, around(p), 0)); }
        ask(p, again ? "mode.again" : "mode.friends", say, then);
    }
    private static Component with(Company.Info i, ServerPlayer p) { List<String> n = i.names().stream().filter(x -> !x.equals(p.getGameProfile().name())).toList(); return Lines.text("mode.with", n.size() == 1 ? Component.literal(n.getFirst()) : n.size() > 3 ? Lines.text("mode.many", n.getFirst(), n.size() - 1) : Stagehand.names(n.getFirst(), n.subList(1, n.size())), i.stage().chapter); }
    /** Everybody else at school, whatever his story: the nearest first. */
    private static List<ServerPlayer> around(ServerPlayer p) { return Saga.party(p.level().getServer()).stream().filter(o -> o != p && Saga.inHogwarts(o)).sorted(Comparator.comparingDouble(p::distanceToSqr)).toList(); }
    private static void meet(ServerPlayer p, List<ServerPlayer> l, int from) {
        List<Component> say = new ArrayList<>(); List<Runnable> then = new ArrayList<>(); int to = Math.min(l.size(), from + 3);
        for (ServerPlayer o : l.subList(from, to)) { say.add(o.getDisplayName()); then.add(() -> ask(p, "mode.with_friend", List.of(Lines.text("mode.visit"), Lines.text("mode.duel"), Lines.text("mode.back")), List.of(() -> Travel.visit(p, o), () -> FriendDuel.ask(p, o), () -> choice(p, true)))); }
        say.add(Lines.text(to < l.size() ? "mode.more" : "mode.back")); then.add(() -> { if (to < l.size()) meet(p, l, to); else choice(p, true); }); ask(p, "mode.meet_whom", say, then);
    }
    /** Three stories on a page. */
    private static void others(ServerPlayer p, List<Company.Info> l, int from) {
        List<Component> say = new ArrayList<>(); List<Runnable> then = new ArrayList<>(); int to = Math.min(l.size(), from + 3);
        for (Company.Info i : l.subList(from, to)) { say.add(with(i, p)); then.add(() -> join(p, i.id())); }
        say.add(Lines.text(to < l.size() ? "mode.more" : "mode.back")); then.add(() -> { if (to < l.size()) others(p, l, to); else choice(p, true); }); ask(p, "mode.which", say, then);
    }
    /** From the first scene; or, for somebody who leaves a company, also from where it is. */
    private static void own(ServerPlayer p, boolean company) {
        boolean far = of(p).hand.stage().ordinal() > Stage.C1_WAND.ordinal(); if (!far && !company) { StoryMode.choose(p, true); return; }
        List<Component> say = new ArrayList<>(List.of(Lines.text("mode.begin"))); List<Runnable> then = new ArrayList<>(List.of(() -> { Company.begin(p, false); StoryMode.choose(p, true); }));
        if (company && far) { say.add(Lines.text("mode.from_here", of(p).hand.stage().chapter)); then.add(() -> { Company.begin(p, true); StoryMode.choose(p, true); }); }
        say.add(Lines.text("mode.back")); then.add(() -> choice(p, true)); ask(p, "mode.which_own", say, then);
    }
    private static void join(ServerPlayer p, int id) { if (Company.join(p, id)) StoryMode.choose(p, true); }
    private static void ask(ServerPlayer p, String scene, List<Component> say, List<Runnable> then) {
        Lines.Scene s = Lines.scene(scene); List<Dialogue.Line> l = new ArrayList<>(); for (int i = 0; i < s.who().size(); i++) l.add(new Dialogue.Line(Lines.name(s.who().get(i)), Lines.text(scene + "." + i), s.mood().get(i)));
        Dialogue.open(p, null, new Dialogue.Script(l, say), i -> { if (i >= 0 && i < then.size() && !p.hasDisconnected() && here(p) != null && Bosses.fightOf(p) == null && !Skills.busy(p)) then.get(i).run(); });
    }
    private static void side(ServerPlayer p) {
        long n = Story.finishedQuests(hand(p).hero(p)); if (!Saga.has(p, "side/root")) Saga.advance(p, "side/root"); if (n >= 5) Saga.advance(p, "side/five"); if (n >= Story.quests().size()) Saga.advance(p, "side/all");
    }

    // ---- input
    private static void cast(Cast c, Hero h, String spell) { c.in(() -> { if (!c.story.cast(h, spell)) c.hand.encounters.cast(h); }); }
    static void talk(ServerPlayer p, String who, SagaNpc n) {
        Cast c = here(p); if (c == null || Skills.busy(p)) return;
        c.in(() -> {
            Hero h = c.hand.hero(p); n.lookUntil = c.hand.now + 60;
            if (c.hand.talking(h) || c.hand.encounters.talk(h, who) || c.story.talk(h, who)) return;
            if (SagaEvents.NPC_TALK.invoker().on(p, who, n)) return;
            c.story.idle(h, who);
        });
    }
    static void use(ServerPlayer p, String prop) { Cast c = here(p); if (c == null || Skills.busy(p)) return; Hero h = c.hand.hero(p); c.in(() -> { if (!c.story.use(h, prop)) c.hand.encounters.use(h, prop); }); }

    // ---- the line on the HUD
    private static void objectives(ServerPlayer p) {
        Cast c = of(p); Hero h = c.hand.hero(p); List<Objectives.Objective> l = new ArrayList<>();
        for (Todo t : c.story.hud(h)) { if (!Lines.has(t.text())) continue; BlockPos at = t.at() == null ? null : BlockPos.containing(t.at()); l.add(new Objectives.Objective(Lines.text(t.text(), c.hand.args(h)), at == null ? Component.empty() : place(at), at, t.done(), t.goal())); }
        if (l.equals(shown.get(p.getUUID()))) return; shown.put(p.getUUID(), l); Objectives.set(p, l);
    }
    private static Component place(BlockPos at) {
        Anchors best = null; double d = 1e9; for (Anchors a : Anchors.values()) { double k = at.distSqr(a.pos()) + Math.pow(at.getY() - a.y, 2) * 6; if (k < d) { d = k; best = a; } } return d < 70 * 70 && best != null ? best.title() : Component.empty();
    }
    // ---- for items
    public static void event(ServerPlayer p, String what) { Cast c = of(p); if (c != null) c.in(() -> c.story.event(c.hand.hero(p), what)); }
}
