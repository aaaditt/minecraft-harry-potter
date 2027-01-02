package dev.saga.forest;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Travel;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;

/** The tunnel to the shack: 45 blocks here, a squeeze between roots, the rest under the village. A straight one would cut through the Chamber. */
final class Passage {
    private Passage() {}
    private static final String HERE = "story.tunnel_a", THERE = "story.tunnel_b";
    private static final Ends ENDS = new Ends();

    static void init() { SagaTick.every("forest", "tunnel", 5, Passage::tick); }
    private static void tick(MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s); if (l == null || !Markers.has(HERE) || !Markers.has(THERE)) return;
        BlockPos a = Markers.pos(HERE, Anchors.WILLOW), b = Markers.pos(THERE, Anchors.SHACK), room = Markers.pos("forest.tunnel_room", Anchors.WILLOW), trunk = Markers.pos("story.willow_trunk", Anchors.WILLOW);
        double[] ma = mid(a), mb = mid(b); ENDS.keep(id -> s.getPlayerList().getPlayer(id) instanceof ServerPlayer p && p.level() == l);
        for (ServerPlayer p : l.players()) {
            if (p.isSpectator() || !p.isAlive()) continue;
            double x = p.getX(), y = p.getY(), z = p.getZ();
            // Coming up: anyone at the inner side of the roots is let out.
            if (y < trunk.getY() - 1.5 && y > room.getY() - 1.5 && Math.abs(x - trunk.getX() - 0.5) < 2.5 && z < trunk.getZ() + 4 && z > trunk.getZ() + 1.5) Willow.letOut(l);
            switch (ENDS.step(p.getUUID(), new double[]{x, y, z}, ma, mb)) {
                case HOP_TO_B -> Travel.hop(p, THERE);
                case HOP_TO_A -> Travel.hop(p, HERE);
                case ARRIVED -> SagaEvents.happened(p, "forest.tunnel");       // also when the story brought them through
                case NOTHING -> {}
            }
        }
    }
    private static double[] mid(BlockPos q) { return new double[]{q.getX() + 0.5, q.getY(), q.getZ() + 0.5}; }
}
