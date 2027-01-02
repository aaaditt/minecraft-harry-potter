package dev.saga.core.api;

import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.List;

/**
 * Friends who play one story together share a company: stage, goals, choices, scenes. Every player is in exactly one, also while exploring; several can be in different chapters at the same time.
 * Who comes new is in the first company until he chooses. COMPANY_CHANGED fires after each move. An empty company is forgotten.
 */
public final class Company {
    private Company() {}
    /** names: everybody who belongs to it, also those who are offline. */
    public record Info(int id, Stage stage, List<String> names, List<ServerPlayer> online) {}
    public interface Provider {
        List<Info> all(MinecraftServer server);
        boolean join(ServerPlayer p, int id);
        int begin(ServerPlayer p, boolean fromHere);
    }
    private static Provider impl;
    public static void provide(Provider p) { impl = p; }
    public static int of(ServerPlayer p) { return SagaState.get(p).company(); }
    public static boolean together(ServerPlayer a, ServerPlayer b) { return of(a) == of(b); }
    /** Those that have members, the first one first. */
    public static List<Info> all(MinecraftServer server) { return impl.all(server); }
    /** False if there is no such company or he is in it. */
    public static boolean join(ServerPlayer p, int id) { return impl.join(p, id); }
    /** A story of his own: from the first scene, or from where his company is now. Returns its number. */
    public static int begin(ServerPlayer p, boolean fromHere) { return impl.begin(p, fromHere); }
}
