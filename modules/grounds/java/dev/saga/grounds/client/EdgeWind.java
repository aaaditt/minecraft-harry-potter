package dev.saga.grounds.client;

import dev.saga.core.api.Saga;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.grounds.Edge;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.phys.Vec3;

/** The wind over the hills that turns riders and walkers back. It runs on the client because players and brooms are moved by their own client. */
final class EdgeWind {
    private EdgeWind() {}
    private static int howl;
    static void tick(Minecraft mc) {
        LocalPlayer p = mc.player;
        if (p == null || mc.isPaused() || p.level().dimension() != Saga.HOGWARTS || p.isSpectator() || p.isCreative() || ClientSaga.inCinematic()) return;
        double s = Edge.strength(p.getX(), p.getZ()); if (s <= 0) { howl = 0; return; }
        Entity moved = p.isPassenger() ? p.getControlledVehicle() : p;                        // a passenger is carried by whoever steers
        double[] w = Edge.push(p.getX(), p.getZ(), p.isPassenger());
        if (moved != null) { boolean ground = moved.onGround(); moved.move(MoverType.SELF, new Vec3(w[0], 0, w[1])); moved.setOnGround(ground); }      // a level move clears the flag, and with it the jump
        double len = Math.hypot(w[0], w[1]); if (len < 1e-6) return;
        double dx = w[0] / len, dz = w[1] / len; var r = p.getRandom();
        if (r.nextDouble() < .25 + s) for (int i = 0; i < 1 + (int) (s * 3); i++)
            p.level().addParticle(ParticleTypes.CLOUD, p.getX() - dx * 5 + r.nextGaussian() * 4, p.getY() + 1 + r.nextGaussian() * 2.5, p.getZ() - dz * 5 + r.nextGaussian() * 4, dx * (.4 + s), 0, dz * (.4 + s));
        if (howl-- <= 0) { howl = 45; p.level().playLocalSound(p.getX(), p.getY(), p.getZ(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.grounds.edge_wind")), SoundSource.WEATHER, .4f + (float) s * .6f, .92f + r.nextFloat() * .15f, false); }
    }
}
