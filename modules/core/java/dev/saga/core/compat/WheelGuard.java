package dev.saga.core.compat;

import com.magicwizard.duel.DuelService;
import dev.saga.core.api.Bosses;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Skills;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.permissions.LevelBasedPermissionSet;

/**
 * While HPWW's spell wheel is open, the player's real hotbar exists only in HPWW's storage. Its own close function puts it back, but must only run on an open wheel.
 */
public final class WheelGuard {
    private WheelGuard() {}
    public static final String HPWW = "mr_harry_potterwizardingworld";
    public static final boolean INSTALLED = FabricLoader.getInstance().isModLoaded(HPWW);
    private static final Identifier CLOSE = Identifier.fromNamespaceAndPath("hpww", "main/spellwheel/wheel/function/close_wheel");

    public static void init() {
        if (!INSTALLED) return;
        ServerPlayerEvents.LEAVE.register(WheelGuard::close);
        net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents.SERVER_STARTED.register(WheelGuard::quiet);
        SagaTick.every("core", "spell wheel", 5, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) if (open(p) && (Bosses.fightOf(p) != null || Skills.busy(p) || DuelService.isDueling(p))) close(p); });
    }
    /** HPWW greets everybody in chat each time a world loads. It has a switch for that (startup_message_disable); this uses it once per world, before its load function runs in the first tick. Whoever turns it on again keeps it. */
    private static void quiet(net.minecraft.server.MinecraftServer s) {
        var board = s.getScoreboard(); var o = board.getObjective("startup_message");
        if (o == null) o = board.addObjective("startup_message", net.minecraft.world.scores.criteria.ObjectiveCriteria.DUMMY, net.minecraft.network.chat.Component.literal("startup_message"), net.minecraft.world.scores.criteria.ObjectiveCriteria.RenderType.INTEGER, true, null);
        var done = net.minecraft.world.scores.ScoreHolder.forNameOnly("#hogwarts_saga"); if (board.getPlayerScoreInfo(done, o) != null) return;
        board.getOrCreatePlayerScore(done, o).set(1); board.getOrCreatePlayerScore(net.minecraft.world.scores.ScoreHolder.forNameOnly("#startup_message_player"), o).set(0);
    }
    public static boolean open(ServerPlayer p) {
        if (!INSTALLED) return false;
        var board = p.level().getServer().getScoreboard(); var o = board.getObjective("SpellWheelStatus");
        var score = o == null ? null : board.getPlayerScoreInfo(p, o);
        return score != null && score.value() == 1;
    }
    /** Safe to call at any time. */
    public static void close(ServerPlayer p) {
        if (!open(p)) return;
        var functions = p.level().getServer().getFunctions();
        functions.get(CLOSE).ifPresent(f -> functions.execute(f, p.createCommandSourceStack().withSuppressedOutput().withPermission(LevelBasedPermissionSet.GAMEMASTER)));
    }
}
