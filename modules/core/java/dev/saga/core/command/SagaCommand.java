package dev.saga.core.command;

import com.mojang.brigadier.arguments.BoolArgumentType;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import com.mojang.brigadier.suggestion.SuggestionProvider;
import dev.saga.core.Admin;
import dev.saga.core.CoreItems;
import dev.saga.core.PlayerData;
import dev.saga.core.api.Anchors;
import dev.saga.core.api.BossId;
import dev.saga.core.api.Company;
import dev.saga.core.api.Bosses;
import dev.saga.core.api.Objectives;
import dev.saga.core.api.Rewards;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Skills;
import dev.saga.core.api.Stage;
import dev.saga.core.api.Subject;
import dev.saga.core.api.Travel;
import dev.saga.core.world.MapPlacer;
import dev.saga.core.world.Protect;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.Arrays;
import java.util.List;
import java.util.function.Function;

import static net.minecraft.commands.Commands.argument;
import static net.minecraft.commands.Commands.literal;

/** /saga objective and /saga letter for everyone; /saga admin ... for operators (testing and repair). */
public final class SagaCommand {
    private SagaCommand() {}
    private static <T> SuggestionProvider<CommandSourceStack> ids(T[] all, Function<T, String> id) { return (c, b) -> SharedSuggestionProvider.suggest(Arrays.stream(all).map(id), b); }
    private static String word(CommandContext<CommandSourceStack> c, String n) { return StringArgumentType.getString(c, n); }
    /** The story of the player who asks; from the console the first one. "execute as" reaches the others. */
    private static SagaState state(CommandContext<CommandSourceStack> c) { ServerPlayer p = c.getSource().getPlayer(); return p == null ? SagaState.get(c.getSource().getServer()) : SagaState.get(p); }
    private static int say(CommandContext<CommandSourceStack> c, String text) { c.getSource().sendSuccess(() -> Component.literal(text), true); return 1; }
    private static int no(CommandContext<CommandSourceStack> c, String text) { c.getSource().sendFailure(Component.literal(text)); return 0; }

    public static void init() {
        CommandRegistrationCallback.EVENT.register((d, ctx, sel) -> d.register(literal("saga")
            .then(literal("objective").executes(SagaCommand::objective))
            .then(literal("letter").executes(SagaCommand::letter))
            .then(literal("admin").requires(Commands.hasPermission(Commands.LEVEL_GAMEMASTERS))
                .then(literal("setstage").then(argument("stage", StringArgumentType.word()).suggests(ids(Stage.values(), Stage::id)).executes(c -> stage(c, false)).then(literal("rewards").executes(c -> stage(c, true)))))
                .then(literal("setchapter").then(argument("chapter", IntegerArgumentType.integer(1, 8)).executes(c -> { Stage s = Stage.firstOf(IntegerArgumentType.getInteger(c, "chapter")); Admin.setStage(c.getSource().getServer(), c.getSource().getPlayer(), s, false); return say(c, "Story is at " + s.id()); })))
                .then(literal("goal").then(argument("goal", StringArgumentType.word()).executes(c -> { SagaState st = state(c); st.completeGoal(st.stage(), word(c, "goal")); return say(c, "Goal done: " + st.stage().id() + "/" + word(c, "goal")); })))
                .then(literal("flag").then(argument("flag", StringArgumentType.word()).then(argument("value", BoolArgumentType.bool()).executes(c -> { state(c).setFlag(word(c, "flag"), BoolArgumentType.getBool(c, "value")); return say(c, word(c, "flag") + " = " + BoolArgumentType.getBool(c, "value")); }))))
                .then(literal("companies").executes(c -> { var l = Company.all(c.getSource().getServer()); l.forEach(i -> say(c, i.id() + ": " + i.stage().id() + " " + String.join(", ", i.names()))); return l.size(); }))
                .then(literal("company").then(argument("player", EntityArgument.player()).then(literal("new").executes(c -> say(c, "Company " + Company.begin(EntityArgument.getPlayer(c, "player"), false)))).then(argument("id", IntegerArgumentType.integer(0)).executes(c -> Company.join(EntityArgument.getPlayer(c, "player"), IntegerArgumentType.getInteger(c, "id")) ? say(c, "Joined") : no(c, "No such company, or he is in it")))))
                .then(literal("reset").executes(c -> { Bosses.abortAll(); Admin.reset(c.getSource().getServer()); return say(c, "The story starts again. Items and the map were kept."); }))
                .then(literal("start").then(argument("boss", StringArgumentType.word()).suggests(ids(BossId.values(), BossId::id)).executes(SagaCommand::boss)))
                .then(literal("abort").executes(c -> { Bosses.abortAll(); return say(c, "All fights stopped"); }))
                .then(literal("rank").then(argument("subject", StringArgumentType.word()).suggests(ids(Subject.values(), Subject::id)).then(argument("rank", IntegerArgumentType.integer(0, 4))
                        .executes(c -> rank(c, c.getSource().getPlayerOrException())).then(argument("player", EntityArgument.player()).executes(c -> rank(c, EntityArgument.getPlayer(c, "player")))))))
                .then(literal("unlock").then(literal("all").executes(c -> { PlayerData p = PlayerData.of(c.getSource().getPlayerOrException()); for (Anchors a : Anchors.values()) p.unlock(a); return say(c, "Every place unlocked"); }))
                        .then(argument("place", StringArgumentType.word()).suggests(ids(Anchors.values(), Anchors::id)).executes(c -> { Anchors a = Anchors.byId(word(c, "place")); if (a == null) return no(c, "No such place"); PlayerData.of(c.getSource().getPlayerOrException()).unlock(a); return say(c, a.id() + " unlocked"); })))
                .then(literal("goto").then(argument("place", StringArgumentType.word()).suggests(ids(Anchors.values(), Anchors::id)).executes(c -> { Anchors a = Anchors.byId(word(c, "place")); return a == null ? no(c, "No such place") : Travel.force(c.getSource().getPlayerOrException(), a) ? 1 : 0; })))
                .then(literal("give").then(argument("reward", StringArgumentType.greedyString()).executes(SagaCommand::give)))
                .then(literal("points").then(argument("house", StringArgumentType.word()).suggests(ids(SagaState.House.values(), SagaState.House::id)).then(argument("amount", IntegerArgumentType.integer(-10000, 10000)).executes(c -> { var h = SagaState.House.byId(word(c, "house")); if (h == null) return no(c, "No such house"); var st = SagaState.get(c.getSource().getServer()); st.addPoints(h, IntegerArgumentType.getInteger(c, "amount"), "hogwarts_saga.core.points.admin"); return say(c, h.id() + ": " + st.points(h)); }))))
                .then(literal("place").executes(c -> say(c, "Map: " + MapPlacer.status(c.getSource().getServer())))
                        .then(literal("start").executes(c -> { MapPlacer.start(c.getSource().getServer()); return say(c, "Map: " + MapPlacer.status(c.getSource().getServer())); }))
                        .then(literal("again").executes(c -> { MapPlacer.again(c.getSource().getServer(), ""); return say(c, "Placing the whole map again. Chests keep their contents."); })
                                .then(argument("part", StringArgumentType.greedyString()).executes(c -> { MapPlacer.again(c.getSource().getServer(), word(c, "part")); return say(c, "Placing " + word(c, "part") + " again"); }))))
                .then(literal("perf").executes(c -> { List<String> l = SagaTick.report(); l.forEach(x -> say(c, x)); return l.size(); }))
                .then(literal("selftest").executes(SagaCommand::selftest)))));
    }

    private static int objective(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException(); var l = Objectives.get(p);
        if (l.isEmpty()) { c.getSource().sendSuccess(() -> Component.translatable("hogwarts_saga.core.objective.none"), false); return 0; }
        for (var o : l) {
            var line = Component.empty().append(o.text());
            if (o.goal() > 0) line.append(" " + o.done() + "/" + o.goal());
            if (o.target() != null && Saga.inHogwarts(p)) line.append(Component.translatable("hogwarts_saga.core.objective.where", o.where(), (int) Math.sqrt(o.target().distSqr(p.blockPosition()))).withStyle(net.minecraft.ChatFormatting.GRAY));
            c.getSource().sendSuccess(() -> line, false);
        }
        return l.size();
    }
    private static int letter(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        ServerPlayer p = c.getSource().getPlayerOrException();
        if (p.getInventory().contains(s -> s.is(CoreItems.LETTER))) { c.getSource().sendFailure(Component.translatable("hogwarts_saga.core.letter.have")); return 0; }
        Admin.letter(p); return 1;
    }
    private static int stage(CommandContext<CommandSourceStack> c, boolean rewards) {
        Stage s = Stage.byId(word(c, "stage")); if (s == null) return no(c, "No such stage");
        Admin.setStage(c.getSource().getServer(), c.getSource().getPlayer(), s, rewards); return say(c, "Story is at " + s.id());
    }
    private static int boss(CommandContext<CommandSourceStack> c) {
        BossId id = Arrays.stream(BossId.values()).filter(b -> b.id().equals(word(c, "boss"))).findFirst().orElse(null);
        if (id == null) return no(c, "No such boss");
        var party = Saga.party(c.getSource().getServer());
        if (party.isEmpty()) return no(c, "Nobody is in Hogwarts");
        return Bosses.start(id, Saga.hogwarts(c.getSource().getServer()), party) == null ? no(c, id.id() + " cannot start now" + (Bosses.registered(id) ? "" : ": it is not installed")) : say(c, id.id() + " started");
    }
    private static int rank(CommandContext<CommandSourceStack> c, ServerPlayer p) {
        Subject s = Subject.byId(word(c, "subject")); if (s == null) return no(c, "No such subject");
        Skills.setRank(p, s, IntegerArgumentType.getInteger(c, "rank")); return say(c, p.getScoreboardName() + ": " + s.id() + " " + Skills.getRank(p, s));
    }
    private static int give(CommandContext<CommandSourceStack> c) throws CommandSyntaxException {
        String id = word(c, "reward"); if (!Rewards.problems(List.of(id)).isEmpty()) return no(c, "Unknown reward " + id);
        Rewards.give(c.getSource().getPlayerOrException(), id); return say(c, "Given: " + id);
    }
    private static int selftest(CommandContext<CommandSourceStack> c) {
        var l = Saga.hogwarts(c.getSource().getServer()); if (l == null) return no(c, "The dimension hogwarts_saga:hogwarts is missing");
        List<String> r = Protect.selftest(l); r.forEach(x -> say(c, x));
        long bad = r.stream().filter(x -> x.startsWith("BROKEN")).count(); say(c, bad == 0 ? "Protection holds" : bad + " problems"); return bad == 0 ? 1 : 0;
    }
}
