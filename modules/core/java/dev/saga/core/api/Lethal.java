package dev.saga.core.api;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * What happens when a player in Hogwarts would die. Core owns the only ServerLivingEntityEvents.ALLOW_DEATH listener for players and asks here.
 * If nobody handles the hit, core wakes the player in the hospital wing or at Hagrid's fire.
 */
public final class Lethal {
    private Lethal() {}
    /** Asked in this order; the first handler that returns true wins. */
    public enum Order { SCENE, BOSS, LESSON }
    /** Return true if you dealt with it. Set the player's health above 0 before returning. */
    @FunctionalInterface public interface Handler { boolean handle(ServerPlayer p, DamageSource source); }
    private static final Map<Order, List<Handler>> HANDLERS = new EnumMap<>(Order.class);

    public static void register(Order order, Handler h) { HANDLERS.computeIfAbsent(order, o -> new ArrayList<>()).add(h); }

    /** Core only. */
    public static boolean handled(ServerPlayer p, DamageSource source) {
        for (List<Handler> l : HANDLERS.values()) for (Handler h : l) {
            boolean done = false;
            try { done = h.handle(p, source); } catch (RuntimeException | LinkageError e) { SagaEvents.fault("Lethal", h, e); }
            if (done) { if (p.getHealth() <= 0) p.setHealth(1); return true; }
        }
        return false;
    }
}
