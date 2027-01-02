package dev.saga.magic.quidditch;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.broom.Brooms;
import dev.saga.magic.quidditch.Game.Role;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.*;

import java.util.*;

/** The crate on the pitch and the ladder on the changing-room wall: who plays whom, and in which place. */
public final class Lobby {
    private Lobby() {}
    private static final Map<UUID, BlockPos> OPEN = new HashMap<>();
    /** How well the bots of a house play; a house you have beaten trains harder. */
    private static double skill(ServerPlayer p, SagaState.House h) { double s = switch (h) { case HUFFLEPUFF -> 0.45; case RAVENCLAW -> 0.55; case GRYFFINDOR -> 0.6; case SLYTHERIN -> 0.65; }; return Math.min(0.9, s + (Prize.beaten(p, h) ? 0.12 : 0)); }
    private static SagaState.House house(ServerPlayer p) { SagaState.House h = SagaState.get(p).player(p).house(); return h == null ? SagaState.House.GRYFFINDOR : h; }
    private static String refusal(ServerPlayer p) {
        if (!Saga.inHogwarts(p) || !Markers.pos("quidditch.centre", Anchors.QUIDDITCH).closerToCenterThan(p.position(), 90)) return "crate_pitch";
        if (StoryMode.sceneAt(p.level().getServer(), Markers.pos("quidditch.centre", Anchors.QUIDDITCH), 90)) return "crate_story"; if (Match.running()) return "match_running"; if (Skills.busy(p) || Bosses.fightOf(p) != null) return "broom_not_now"; return null;
    }
    /** Everybody at the pitch; a match has room for ten. */
    private static List<ServerPlayer> friends(ServerPlayer p) { return p.level().players().stream().filter(o -> o != p && o.isAlive() && !o.isSpectator() && o.distanceTo(p) < 96 && !Skills.busy(o)).limit(9).toList(); }
    public static void open(ServerPlayer p, BlockPos at) {
        String no = refusal(p); if (no != null) { Mag.say(p, no); return; } OPEN.put(p.getUUID(), at); CompoundTag t = new CompoundTag(), r = Prize.record(p); SagaState.House mine = house(p); t.putInt("house", mine.ordinal()); int n = 0; for (SagaState.House h : SagaState.House.values()) { if (Prize.beaten(p, h)) n |= 1 << h.ordinal(); } t.putInt("beaten", n);
        t.putInt("played", r.getIntOr("played", 0)); t.putInt("won", r.getIntOr("won", 0)); t.putInt("best", Mag.data(p).getIntOr("snitch_best", 0)); t.putBoolean("cup", r.getBooleanOr("cup", false)); List<ServerPlayer> f = friends(p); t.putString("friend", f.isEmpty() ? "" : f.getFirst().getGameProfile().name() + (f.size() > 1 ? " +" + (f.size() - 1) : "")); t.putString("broom", Brooms.best(p).id()); Net.send(p, "lobby", t);
    }
    private static final Role[] FREE = {Role.SEEKER, Role.CHASER, Role.BEATER, Role.KEEPER, Role.CHASER};
    /** side 0: friends on the same side, 1: against it. Whoever finds his side full flies for the other one. */
    private static void begin(ServerPlayer p, SagaState.House rival, Role role, int side, boolean quick, List<ServerPlayer> friends) {
        String no = refusal(p); if (no != null) { Mag.say(p, no); friends.forEach(f -> Mag.say(f, "match_running")); return; }
        if (quick && role == Role.SEEKER) role = Role.CHASER; List<Match.Seat> seats = new ArrayList<>(List.of(new Match.Seat(p, 0, role))); int most = Match.room(quick), one = 1, two = 0;
        for (ServerPlayer f : friends) {
            boolean against = side == 1 ? two < most : one >= most; if (against ? two >= most : one >= most) { Mag.say(f, "match_full"); continue; }
            Role r = friends.size() == 1 && side == 1 ? role : FREE[against ? two : one % FREE.length]; if (!against && r == role && role != Role.CHASER) r = Role.CHASER; if (quick && r == Role.SEEKER) r = Role.CHASER;
            if (against && two == 0 && house(f) != house(p)) rival = house(f); seats.add(new Match.Seat(f, against ? 1 : 0, r)); if (against) two++; else one++;
        }
        no = Match.start(p.level(), house(p), rival, two > 0, quick, skill(p, rival), seats); if (no != null) Mag.say(p, no);
    }
    public static void init() {
        Net.on("lobby_start", (p, t) -> {
            BlockPos at = OPEN.remove(p.getUUID()); if (at == null || !at.closerToCenterThan(p.position(), 12)) return; int r = t.getIntOr("rival", -1), role = t.getIntOr("role", 3), side = t.getIntOr("side", -1); if (r < 0 || r > 3 || role < 0 || role > 3) return; SagaState.House rival = SagaState.House.values()[r]; if (rival == house(p)) return; boolean quick = t.getBooleanOr("quick", false); List<ServerPlayer> all = side < 0 ? List.of() : friends(p); Role place = Role.values()[role];
            if (all.isEmpty()) { begin(p, rival, place, side, quick, List.of()); return; } List<ServerPlayer> yes = new ArrayList<>(); int[] left = {all.size()};
            for (ServerPlayer f : all) {
                Mag.say(p, "match_asked", f.getDisplayName()); Dialogue.ask(f, Component.translatable("magic.hogwarts_saga.match_ask_" + (side == 1 ? "against" : "with"), p.getDisplayName()), 20, a -> {
                    if (a == 1 && !f.isRemoved() && f.isAlive()) yes.add(f); else Mag.say(p, all.size() == 1 ? "match_alone" : "match_without", f.getDisplayName());
                    if (--left[0] == 0 && !p.isRemoved() && p.isAlive()) begin(p, rival, place, side, quick, yes.stream().filter(q -> !q.isRemoved() && q.isAlive() && refusal(q) == null).toList());
                });
            }
        });
        Net.on("q_use", (p, t) -> Match.use(p, t.getFloatOr("power", 0.5f))); Net.on("q_pass", (p, t) -> Match.pass(p)); Net.on("q_role", (p, t) -> Match.want(p));
        Brooms.match(Match::plays); Travel.guard(p -> Match.plays(p) ? Component.translatable("magic.hogwarts_saga.match_travel") : null);
        SagaTick.every("magic", "quidditch", 1, Match::tick); SagaTick.every("magic", "pitch_board", 20, Match::tally);
        SagaEvents.ALLOW_CAST.register(SagaEvents.STATE, (p, in, id, sneak) -> Match.plays(p) ? SagaEvents.Answer.DENY : SagaEvents.Answer.PASS);
        net.fabricmc.fabric.api.event.player.UseItemCallback.EVENT.register((pl, l, h) -> pl instanceof ServerPlayer p && Match.plays(p) ? InteractionResult.FAIL : InteractionResult.PASS);
        net.fabricmc.fabric.api.event.player.AttackEntityCallback.EVENT.register((pl, l, h, e, hit) -> pl instanceof ServerPlayer p && Match.plays(p) ? InteractionResult.FAIL : InteractionResult.PASS);
        UseBlockCallback.EVENT.register((pl, l, h, hit) -> { if (h != InteractionHand.MAIN_HAND || !(pl instanceof ServerPlayer p) || !Saga.inHogwarts(p) || !p.getMainHandItem().isEmpty()) return InteractionResult.PASS; List<BlockPos> a = Markers.path("quidditch.ladder"); if (a.isEmpty() || !a.getFirst().closerThan(hit.getBlockPos(), 2.6) || hit.getBlockPos().getY() < a.getFirst().getY()) return InteractionResult.PASS; open(p, hit.getBlockPos()); return InteractionResult.SUCCESS_SERVER; });
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> OPEN.remove(h.player.getUUID()));
    }
}
