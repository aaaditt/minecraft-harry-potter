package dev.saga.guide;

import dev.saga.core.api.SagaState;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySelector;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Y points something out to everybody near. The server does the looking, so a client cannot point through walls. */
final class Pings {
    private Pings() {}
    static final double RANGE = 96, HEARD = 256;
    private static final Map<UUID, Integer> LAST = new HashMap<>();

    static void ping(ServerPlayer p) {
        int now = p.level().getServer().getTickCount(); Integer last = LAST.get(p.getUUID());
        if (p.isSpectator() || (last != null && now - last < 15 && now >= last)) return;
        LAST.put(p.getUUID(), now);
        HitResult h = ProjectileUtil.getHitResultOnViewVector(p, EntitySelector.NO_SPECTATORS.and(e -> e != p && e.isPickable() && !e.isInvisible()), RANGE);
        if (h.getType() == HitResult.Type.MISS) return;
        Entity e = h instanceof EntityHitResult eh ? eh.getEntity() : null;
        Vec3 at = e == null ? h.getLocation() : e.position().add(0, e.getBbHeight() * 0.6, 0);
        SagaState.Player sp = SagaState.get(p).player(p); var house = sp.house();
        // The last ping is kept for the Patronus, which carries it to a friend.
        var d = sp.data("guide"); d.putDouble("ping_x", at.x); d.putDouble("ping_y", at.y); d.putDouble("ping_z", at.z); d.putLong("ping_time", p.level().getGameTime());
        Net.Ping out = new Net.Ping(at, e == null ? -1 : e.getId(), p.getDisplayName(), house == null ? 0xFFF3E9D2 : house.color);
        for (ServerPlayer o : p.level().players()) if (o.position().closerThan(p.position(), HEARD)) Net.send(o, out);
    }
    static void forget(ServerPlayer p) { LAST.remove(p.getUUID()); }
}
