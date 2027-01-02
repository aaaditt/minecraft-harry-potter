package dev.saga.castle;

import dev.saga.core.api.Protection;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SchoolTime;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.state.BlockState;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Twice a second the portraits close to a player turn their heads. A bounded box is read around each player; nothing is remembered but the last place. */
final class Portraits {
    private Portraits() {}
    private static final int WIDE = 7, DOWN = 2, UP = 6, MOST = 24;
    private static final Map<UUID, Long> LAST = new HashMap<>();
    static void tick(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); if (l == null) return;
        int t = SchoolTime.get(server); boolean night = t > 14500 && t < 23000;
        LAST.keySet().removeIf(u -> server.getPlayerList().getPlayer(u) == null);
        for (ServerPlayer p : l.players()) {
            if (p.isSpectator()) continue;
            BlockPos c = p.blockPosition(); long key = c.asLong() * 2 + (night ? 1 : 0);
            if (Math.abs(c.getX()) > 128 || Math.abs(c.getZ()) > 128 || Long.valueOf(key).equals(LAST.put(p.getUUID(), key))) continue;      // standing still costs nothing
            int left = MOST;
            for (BlockPos q : BlockPos.betweenClosed(c.offset(-WIDE, -DOWN, -WIDE), c.offset(WIDE, UP, WIDE))) {
                BlockState s = l.getBlockState(q); if (!s.is(SagaCastle.PORTRAIT) || s.getValue(PortraitBlock.PICTURE) > 15) continue;
                PortraitBlock.Pose want = PortraitBlock.towards(s, q, p.getX(), p.getZ(), night);
                if (s.getValue(PortraitBlock.POSE) == want) continue;
                BlockPos at = q.immutable(); Protection.bypass(() -> l.setBlock(at, s.setValue(PortraitBlock.POSE, want), 2 | 16));
                if (--left == 0) { LAST.remove(p.getUUID()); break; }
            }
        }
    }
}
