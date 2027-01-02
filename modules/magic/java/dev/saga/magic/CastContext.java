package dev.saga.magic;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

/** Who is casting right now on this thread. Every use is a nested set and restore, so an exception cannot leave it set. */
public final class CastContext {
    private CastContext() {}
    private static final ThreadLocal<ServerPlayer> CASTER = new ThreadLocal<>();
    public static ServerPlayer caster() { return CASTER.get(); }
    public static void with(Entity owner, Runnable r) {
        ServerPlayer old = CASTER.get(); CASTER.set(owner instanceof ServerPlayer p ? p : null);
        try { r.run(); } finally { if (old == null) CASTER.remove(); else CASTER.set(old); }
    }
}
