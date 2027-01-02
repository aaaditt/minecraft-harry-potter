package dev.saga.core.api;

import net.minecraft.server.level.ServerPlayer;

/** A duel between two players who both agreed to it. Touches are counted, nobody is hurt. magic runs it. */
public final class FriendDuel {
    private FriendDuel() {}
    public interface Provider { void ask(ServerPlayer from, ServerPlayer to); boolean active(ServerPlayer p); }
    private static Provider impl;
    public static void provide(Provider p) { impl = p; }
    /** Asks the other one; the duel starts when he says yes. Tells the first one why if it cannot be. */
    public static void ask(ServerPlayer from, ServerPlayer to) { if (impl != null) impl.ask(from, to); }
    public static boolean active(ServerPlayer p) { return impl != null && impl.active(p); }
}
