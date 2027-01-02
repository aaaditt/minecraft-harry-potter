package dev.saga.core.world;

import dev.saga.core.TravelImpl;
import dev.saga.core.api.Anchors;
import dev.saga.core.api.Fx;
import dev.saga.core.api.Lethal;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Saga;
import dev.saga.core.Later;
import dev.saga.core.compat.WheelGuard;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;

/** Nobody dies at Hogwarts. A deadly hit is handled by a scene, a boss or a lesson; otherwise the player wakes up in a safe bed with everything still there. */
final class DeathRule {
    private DeathRule() {}
    static void init() {
        ServerLivingEntityEvents.ALLOW_DEATH.register((e, source, amount) -> {
            if (!(e instanceof ServerPlayer p)) return true;
            WheelGuard.close(p);                        // everywhere: vanilla drops must be the player's real items
            if (!Saga.inHogwarts(p)) return true;
            if (!Lethal.handled(p, source)) wake(p, source);
            return false;
        });
    }
    private static void wake(ServerPlayer p, DamageSource source) {
        p.setHealth(p.getMaxHealth() / 2); p.removeAllEffects(); p.clearFire(); p.setAirSupply(p.getMaxAirSupply()); p.setTicksFrozen(0); p.resetFallDistance();
        p.setInvulnerableTime(60);
        Fx.screen(p, "fade", 40);
        BlockPos bed = bed(p);
        // not inside the damage code: other mods still work with the player's old place there
        Later.run(p.level().getServer(), 1, () -> {
            if (p.hasDisconnected() || !Saga.inHogwarts(p)) return;
            if (MapPlacer.built(bed)) TravelImpl.move(p, p.level(), Spots.near(p.level(), bed), 180, 0);
            else { p.setInvulnerableTime(200); TravelImpl.wake(p, bed); }                       // early in the first minutes: that part is built next, then the bed is there
            p.sendSystemMessage(Component.translatable(bed.equals(castle()) ? "hogwarts_saga.core.wake.castle" : "hogwarts_saga.core.wake.grounds"));
        });
    }
    private static BlockPos castle() { return Markers.pos("safe.castle", Anchors.HOSPITAL); }
    private static BlockPos bed(ServerPlayer p) { return Math.abs(p.getX()) <= 125 && Math.abs(p.getZ()) <= 125 ? castle() : Markers.pos("safe.grounds", Anchors.HAGRID); }
}
