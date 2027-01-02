package dev.saga.core.api;

import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.fabric.api.event.EventFactory;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;

import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;

/**
 * Server side events, all on the server thread. A listener that throws is logged once and skipped, so one module cannot stop the server
 * or the listeners after it. Start the game with -Dsaga.strict=true to let the exception through in tests.
 * Listeners run in the order {@link #STATE}, {@link #REWARD}, default, {@link #SHOW}: EVENT.register(SagaEvents.STATE, listener).
 */
public final class SagaEvents {
    private SagaEvents() {}

    /** Story progress and saved state. */
    public static final Identifier STATE = Saga.id("state");
    /** Items, points, XP, advancements. */
    public static final Identifier REWARD = Saga.id("reward");
    /** Screens, cards, sound, camera. */
    public static final Identifier SHOW = Saga.id("show");

    /** What the player did with a wand. SPELL = use; BOLT = attack; WARD = sneak + use. */
    public enum WandInput { SPELL, BOLT, WARD }
    /** PASS: go on. DENY: nothing happens. CONSUMED: the listener did something itself; the wand does nothing more. */
    public enum Answer { PASS, DENY, CONSUMED }

    /** The player has left one story for another; SagaState.get(p) is the new one already. */
    public interface CompanyChanged { void on(ServerPlayer p, SagaState from, SagaState to); }
    /** Fired inside SagaState.with of the company. */
    public interface StageChanged { void on(MinecraftServer server, Stage from, Stage to); }
    /** One of several goals inside a stage is finished; ids are in design/stages.json. */
    public interface GoalDone { void on(MinecraftServer server, Stage stage, String goal); }
    public interface BossDefeated { void on(ServerLevel level, BossId boss, List<ServerPlayer> players); }
    /** Everyone died, left or ran out of time. attempt counts from 1. */
    public interface BossFailed { void on(ServerLevel level, BossId boss, List<ServerPlayer> players, int attempt); }
    public interface PointsChanged { void on(MinecraftServer server, SagaState.House house, int before, int after, String reasonKey); }
    public interface RankUp { void on(ServerPlayer p, Subject s, int from, int to); }
    /** spellId is the selected spell for SPELL, null for BOLT and WARD. The first answer other than PASS wins. */
    public interface AllowCast { Answer on(ServerPlayer p, WandInput input, String spellId, boolean sneaking); }
    /** Return false to stop a potion from being drunk (bottle limit in fights). */
    public interface AllowDrink { boolean on(ServerPlayer p, ItemStack bottle); }
    /** After a cast succeeded and its cooldown was stored; safe to change FH's MAGIC attachment here. Fired by magic. */
    public interface SpellCast { void on(ServerPlayer caster, String spellId); }
    /** target is null when a block was hit. The basic bolt reports the id "bolt". */
    public interface SpellHit { void on(ServerPlayer caster, String spellId, LivingEntity target, BlockPos block); }
    public interface SpellLearned { void on(ServerPlayer p, String spellId); }
    public interface PotionBrewed { void on(ServerPlayer p, String potionId, int strikes); }
    public interface WandChosen { void on(ServerPlayer p, String wandItemId); }
    public interface HouseChosen { void on(ServerPlayer p, SagaState.House house); }
    /** Right click on a saga NPC. Return true to stop everything else. */
    public interface NpcTalk { boolean on(ServerPlayer p, String npcId, Entity npc); }
    public interface AnchorReached { void on(ServerPlayer p, Anchors anchor, boolean firstTime); }
    /** Small named happenings that advancements, notes and side quests listen for. The names are fixed in DESIGN.md 3.3. */
    public interface Happened { void on(ServerPlayer p, String what, int amount); }
    /** The player entered Hogwarts, by travel or by logging in there. */
    public interface Entered { void on(ServerPlayer p, boolean login); }
    public interface MapReady { void on(MinecraftServer server); }
    /** follows: story or free roaming, see StoryMode; first: the choice on arrival. */
    public interface ModeChanged { void on(ServerPlayer p, boolean follows, boolean first); }

    public static final Event<StageChanged> STAGE_CHANGED = event(StageChanged.class, l -> (s, a, b) -> each("STAGE_CHANGED", l, x -> x.on(s, a, b)));
    public static final Event<CompanyChanged> COMPANY_CHANGED = event(CompanyChanged.class, l -> (p, a, b) -> each("COMPANY_CHANGED", l, x -> x.on(p, a, b)));
    public static final Event<GoalDone> GOAL_DONE = event(GoalDone.class, l -> (s, a, b) -> each("GOAL_DONE", l, x -> x.on(s, a, b)));
    public static final Event<BossDefeated> BOSS_DEFEATED = event(BossDefeated.class, l -> (a, b, c) -> each("BOSS_DEFEATED", l, x -> x.on(a, b, c)));
    public static final Event<BossFailed> BOSS_FAILED = event(BossFailed.class, l -> (a, b, c, d) -> each("BOSS_FAILED", l, x -> x.on(a, b, c, d)));
    public static final Event<PointsChanged> POINTS_CHANGED = event(PointsChanged.class, l -> (a, b, c, d, e) -> each("POINTS_CHANGED", l, x -> x.on(a, b, c, d, e)));
    public static final Event<RankUp> RANK_UP = event(RankUp.class, l -> (a, b, c, d) -> each("RANK_UP", l, x -> x.on(a, b, c, d)));
    public static final Event<AllowCast> ALLOW_CAST = event(AllowCast.class, l -> (p, i, s, k) -> {
        for (var x : l) try { Answer a = x.on(p, i, s, k); if (a != Answer.PASS) return a; } catch (RuntimeException | LinkageError e) { fault("ALLOW_CAST", x, e); }
        return Answer.PASS;
    });
    public static final Event<AllowDrink> ALLOW_DRINK = event(AllowDrink.class, l -> (p, s) -> {
        for (var x : l) try { if (!x.on(p, s)) return false; } catch (RuntimeException | LinkageError e) { fault("ALLOW_DRINK", x, e); }
        return true;
    });
    public static final Event<SpellCast> SPELL_CAST = event(SpellCast.class, l -> (a, b) -> each("SPELL_CAST", l, x -> x.on(a, b)));
    public static final Event<SpellHit> SPELL_HIT = event(SpellHit.class, l -> (a, b, c, d) -> each("SPELL_HIT", l, x -> x.on(a, b, c, d)));
    public static final Event<SpellLearned> SPELL_LEARNED = event(SpellLearned.class, l -> (a, b) -> each("SPELL_LEARNED", l, x -> x.on(a, b)));
    public static final Event<PotionBrewed> POTION_BREWED = event(PotionBrewed.class, l -> (a, b, c) -> each("POTION_BREWED", l, x -> x.on(a, b, c)));
    public static final Event<WandChosen> WAND_CHOSEN = event(WandChosen.class, l -> (a, b) -> each("WAND_CHOSEN", l, x -> x.on(a, b)));
    public static final Event<HouseChosen> HOUSE_CHOSEN = event(HouseChosen.class, l -> (a, b) -> each("HOUSE_CHOSEN", l, x -> x.on(a, b)));
    public static final Event<NpcTalk> NPC_TALK = event(NpcTalk.class, l -> (a, b, c) -> {
        for (var x : l) try { if (x.on(a, b, c)) return true; } catch (RuntimeException | LinkageError e) { fault("NPC_TALK", x, e); }
        return false;
    });
    public static final Event<AnchorReached> ANCHOR_REACHED = event(AnchorReached.class, l -> (a, b, c) -> each("ANCHOR_REACHED", l, x -> x.on(a, b, c)));
    public static final Event<Happened> HAPPENED = event(Happened.class, l -> (a, b, c) -> each("HAPPENED", l, x -> x.on(a, b, c)));
    public static final Event<Entered> ENTERED = event(Entered.class, l -> (a, b) -> each("ENTERED", l, x -> x.on(a, b)));
    public static final Event<ModeChanged> MODE_CHANGED = event(ModeChanged.class, l -> (p, f, i) -> each("MODE_CHANGED", l, x -> x.on(p, f, i)));
    public static final Event<MapReady> MAP_READY = event(MapReady.class, l -> s -> each("MAP_READY", l, x -> x.on(s)));

    public static void happened(ServerPlayer p, String what) { HAPPENED.invoker().on(p, what, 1); }

    private static <T> Event<T> event(Class<T> type, java.util.function.Function<T[], T> invoker) {
        return EventFactory.createWithPhases(type, invoker, STATE, REWARD, Event.DEFAULT_PHASE, SHOW);
    }
    private static <T> void each(String event, T[] listeners, Consumer<T> call) {
        for (T x : listeners) try { call.accept(x); } catch (RuntimeException | LinkageError e) { fault(event, x, e); }
    }
    private static final boolean STRICT = Boolean.getBoolean("saga.strict");
    private static final Set<String> LOGGED = ConcurrentHashMap.newKeySet();
    /** Also used by SagaTick and Lethal. Logs each kind of fault once. */
    static void fault(String where, Object listener, Throwable e) {
        if (STRICT) { if (e instanceof RuntimeException r) throw r; throw (Error) e; }
        if (LOGGED.add(where + '|' + listener.getClass().getName() + '|' + e.getClass().getName()))
            Saga.LOG.error("{}: {} failed and was skipped (logged once)", where, listener.getClass().getName(), e);
    }
}
