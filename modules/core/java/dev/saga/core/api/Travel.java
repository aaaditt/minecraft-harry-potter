package dev.saga.core.api;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Function;

/** Safe travel. Core closes HPWW's wheel, dismounts, preloads chunks and stores the return position. */
public final class Travel {
    private Travel() {}
    public interface Provider {
        boolean to(ServerPlayer p, Anchors a, boolean force);
        boolean leave(ServerPlayer p);
        void hop(ServerPlayer p, String marker);
        default void visit(ServerPlayer p, ServerPlayer friend) {}
    }
    private static Provider impl = new Provider() {
        public boolean to(ServerPlayer p, Anchors a, boolean f) { return false; }
        public boolean leave(ServerPlayer p) { return false; }
        public void hop(ServerPlayer p, String m) {}
    };
    public static void provide(Provider p) { impl = p; }
    /** Travel from the menu: refused in fights, lessons, duels and scenes, and for places not visited yet. */
    public static boolean to(ServerPlayer p, Anchors a) { return impl.to(p, a, false); }
    /** Story travel: ignores the unlock list. Ask the player first (see DESIGN.md, two players). */
    public static boolean force(ServerPlayer p, Anchors a) { return impl.to(p, a, true); }
    /** Back to the exact position and dimension the player came from. */
    public static boolean leave(ServerPlayer p) { return impl.leave(p); }
    /** Short hidden hop inside Hogwarts to a marker, with a fade: willow tunnel, chamber pipe, portraits. */
    public static void hop(ServerPlayer p, String marker) { impl.hop(p, marker); }

    /** To the side of a friend at school, if he agrees; whatever chapter either of them is in. Says why if it cannot be. */
    public static void visit(ServerPlayer p, ServerPlayer friend) { impl.visit(p, friend); }

    private static final List<Function<ServerPlayer, Component>> GUARDS = new ArrayList<>();
    /** Adds a reason why a player cannot travel now (a scene, a match). Return null if there is none. Boss fights, lessons and FH duels are already checked. Forced travel ignores it. */
    public static void guard(Function<ServerPlayer, Component> reason) { GUARDS.add(reason); }
    /** The first reason that applies, or null. */
    public static Component refusal(ServerPlayer p) {
        for (var g : GUARDS) try { Component c = g.apply(p); if (c != null) return c; } catch (RuntimeException | LinkageError e) { SagaEvents.fault("Travel.guard", g, e); }
        return null;
    }
}
