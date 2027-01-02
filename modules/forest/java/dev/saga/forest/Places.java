package dev.saga.forest;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Fx;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Skills;
import dev.saga.core.api.Stage;
import dev.saga.core.api.Subject;
import net.fabricmc.fabric.api.event.player.BlockEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.stream.IntStream;

/**
 * Decides when one of the ten hidden places counts as found, and fires HAPPENED "forest.&lt;id&gt;" once per player. Module magic owns the reward: it answers with
 * its own "secret.&lt;id&gt;". The flag "forest_&lt;id&gt;" on the player lets it catch up later.
 */
final class Places {
    private Places() {}
    private static final Set<UUID> RAN = new HashSet<>();

    static void init() {
        SagaTick.every("forest", "places", 10, Places::tick);
        SagaTick.every("forest", "stars", 40, s -> { ServerLevel l = Saga.hogwarts(s); if (l != null) Stars.rest(l); });
        BlockEvents.USE_ITEM_ON.register((stack, st, l, pos, p, hand, hit) -> {
            if (l.dimension() != Saga.HOGWARTS || p.isSpectator()) return null;
            if (st.is(Blocks.LECTERN) && at("forest.hermit_lectern", pos, 1)) { if (p instanceof ServerPlayer sp && hand == net.minecraft.world.InteractionHand.MAIN_HAND) read(sp); return InteractionResult.SUCCESS; }     // the client asks once for each hand
            if (stack.is(Items.STICK) && st.is(net.minecraft.tags.BlockTags.LOGS) && at("secret.bowtruckle_tree", pos, 9) && !(p instanceof ServerPlayer sp && SagaState.get(sp).player(sp).flag("forest_bowtruckle_tree"))) {
                if (p instanceof ServerPlayer sp) {
                    stack.consume(1, sp); ServerLevel sl = sp.level(); var c = hit.getLocation();
                    sl.playSound(null, pos, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.forest.moss")), SoundSource.NEUTRAL, 1, 1); sl.sendParticles(ParticleTypes.HAPPY_VILLAGER, c.x, c.y, c.z, 8, 0.3, 0.3, 0.3, 0);
                    found(sp, "bowtruckle_tree");
                }
                return InteractionResult.SUCCESS;
            }
            return null;
        });
    }
    /** On the client the markers are not known; there every lectern in reach answers and the server decides. */
    private static boolean at(String marker, BlockPos pos, double r) { return Markers.has(marker) && Markers.path(marker).getFirst().closerThan(pos, r); }

    static void found(ServerPlayer p, String id) {
        var d = SagaState.get(p).player(p); if (d.flag("forest_" + id)) return;
        d.setFlag("forest_" + id, true); SagaEvents.happened(p, "forest." + id);
    }

    private static void tick(MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s); if (l == null || l.players().isEmpty()) return;
        SagaState st = SagaState.get(s);
        for (ServerPlayer p : l.players()) {
            if (p.isSpectator() || p.getX() > -140) continue;                                       // nothing of ours is further east
            double glade = far("secret.unicorn_glade", p);
            if (glade > 24) RAN.remove(p.getUUID()); else if (glade < 18 && (p.isSprinting() || p.isPassenger())) RAN.add(p.getUUID());
            if (glade < 7 && !RAN.contains(p.getUUID())) found(p, "unicorn_glade");
            if (far("secret.thestral_clearing", p) < 8 && (SagaState.get(p).player(p).rewarded("c5_tower") || Skills.getRank(p, Subject.CREATURES) >= Skills.ADEPT)) found(p, "thestral_clearing");
            if (far("forest.aragog_floor", p) < 14) found(p, "webbed_hollow");
            if (far("secret.still_pool", p) < 1.8 && p.onGround()) found(p, "still_pool");
            if (far("secret.giant_nest", p) < 6 && p.onGround()) found(p, "giant_nest");
            if (far("secret.hollow_oak", p) < 2.7) found(p, "hollow_oak");
        }
    }
    private static double far(String marker, ServerPlayer p) { if (!Markers.has(marker)) return 999; BlockPos m = Markers.path(marker).getFirst(); return p.position().distanceTo(net.minecraft.world.phys.Vec3.atBottomCenterOf(m)); }

    /** The hermit's notes tell more as the story goes on, and never too early. */
    static int page(boolean truth, boolean mirror) { return mirror ? 3 : truth ? 2 : 1; }
    private static void read(ServerPlayer p) {
        SagaState st = SagaState.get(p); int page = page(st.reached(Stage.C4_NAMES), st.stage().ordinal() > Stage.C6_MIRROR.ordinal());
        Component who = Component.translatable("hogwarts_saga.forest.hermit.name");
        List<Dialogue.Line> lines = IntStream.rangeClosed(1, 4).mapToObj(i -> new Dialogue.Line(who, Component.translatable("hogwarts_saga.forest.hermit." + page + "." + i), i == 4 && page == 1 ? "afraid" : "neutral")).toList();
        p.level().playSound(null, p.blockPosition(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.parchment")), SoundSource.BLOCKS, 1, 0.9f); Fx.burst(p.level(), "sparkle", p.getEyePosition(), 0xFFE8622A, 0.5f);
        Dialogue.open(p, null, Dialogue.Script.of(lines), i -> { found(p, "hermit_camp"); SagaEvents.happened(p, "forest.hermit_page." + page); });
    }
}
