package dev.saga.core.api;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.LivingEntity;

import java.util.function.Consumer;

/** Wand locked against wand. magic runs the rules; bosses, lessons and friend duels use it. FH's own version kills the loser, ours never does. */
public final class BeamStruggle {
    private BeamStruggle() {}
    public enum Result { WON, LOST, DRAW, CANCELLED }
    /** push = rival strength per second (FH: 9), growth = extra per second (FH: 0.8), ticks = length (FH: 200). */
    public record Rules(double push, double growth, int ticks) {
        public static final Rules LESSON = new Rules(6, 0.3, 160), NORMAL = new Rules(8, 0.6, 180), FINAL = new Rules(9, 0.8, 200);
    }
    public interface Provider {
        boolean start(ServerPlayer p, LivingEntity rival, Rules r, Consumer<Result> done);
        boolean active(ServerPlayer p);
        void cancel(ServerPlayer p);
    }
    private static Provider impl;
    public static void provide(Provider p) { impl = p; }
    /** False if it cannot start (creative, already in one, no magic module). done is called once if it returns true. */
    public static boolean start(ServerPlayer p, LivingEntity rival, Rules r, Consumer<Result> done) { return impl != null && impl.start(p, rival, r, done); }
    public static boolean active(ServerPlayer p) { return impl != null && impl.active(p); }
    public static void cancel(ServerPlayer p) { if (impl != null) impl.cancel(p); }
}
