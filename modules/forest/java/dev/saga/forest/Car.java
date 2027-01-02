package dev.saga.forest;

import com.magicwizard.entity.AcromantulaEntity;
import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Lethal;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Travel;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Keeps the car in its ditch, and sends it into the spiders' hollow once for each player who fed it. */
final class Car {
    private Car() {}
    /** It ploughed in from the east-south-east; the furrow in the ground points the same way. */
    private static final float YAW = 113;
    private static WildCar car;

    static void init() {
        SagaTick.every("forest", "car keeper", 20, Car::keep); SagaTick.every("forest", "car rescue", 10, Car::watch);
        Lethal.register(Lethal.Order.SCENE, (p, source) -> { if (!owed(p) || !hunted(p, 14)) return false; p.setHealth(Math.max(6, p.getMaxHealth() * 0.3f)); rescue(p); return true; });
    }
    private static void keep(MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s); if (l == null || l.players().isEmpty() || !Markers.has("forest.car")) return;
        if (car != null && !car.isRemoved() && car.level() == l) return;
        BlockPos at = Markers.path("forest.car").getFirst();
        if (l.players().stream().noneMatch(p -> p.blockPosition().closerThan(at, 100)) || !l.isLoaded(at) || !l.getBlockState(at.offset(-4, 1, 2)).is(Blocks.LIGHT)) return;        // its own light: the map is there
        WildCar c = new WildCar(ForestEntities.CAR, l); c.snapTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, YAW, 0); if (l.addFreshEntity(c)) car = c;
    }
    static void fed(ServerPlayer p) { boolean first = !flag(p, "car_fed"); SagaState.get(p).player(p).setFlag("car_fed", true); if (first) say(p, "fed"); Places.found(p, "flying_car"); }
    static void hint(ServerPlayer p) { if (!flag(p, "car_fed")) say(p, "hungry"); }
    private static void say(ServerPlayer p, String line) { Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.translatable("entity.hogwarts_saga.flying_car"), Component.translatable("hogwarts_saga.forest.car." + line), "neutral"), 70); }
    private static boolean flag(ServerPlayer p, String f) { return SagaState.get(p).player(p).flag(f); }

    /** Fed, not yet rescued, and in the spiders' part of the forest. */
    private static boolean owed(ServerPlayer p) {
        if (!Saga.inHogwarts(p) || p.isSpectator() || !Markers.has("forest.aragog_floor") || !p.blockPosition().closerThan(Markers.path("forest.aragog_floor").getFirst(), 45)) return false;
        return flag(p, "car_fed") && !flag(p, "car_rescued");
    }
    private static boolean hunted(ServerPlayer p, double r) { return !p.level().getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(r, 6, r), m -> m.isAlive() && (m instanceof AcromantulaEntity || m instanceof Enemy)).isEmpty(); }
    private static void watch(MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s); if (l == null) return;
        for (ServerPlayer p : l.players()) if (p.isAlive() && p.getHealth() <= p.getMaxHealth() * 0.35f && owed(p) && hunted(p, 9)) rescue(p);
    }
    private static void rescue(ServerPlayer p) {
        SagaState.get(p).player(p).setFlag("car_rescued", true); ServerLevel l = p.level(); Vec3 at = p.position();
        p.addEffect(new MobEffectInstance(MobEffects.RESISTANCE, 160, 4, false, false)); p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 160, 1, false, false));
        WildCar c = new WildCar(ForestEntities.CAR, l); c.snapTo(at.x + 9, at.y + 1.5, at.z + 2, 77, 0); c.drive(at.add(2, 0.2, 0.4), 44); l.addFreshEntity(c);
        ForestSounds.play(l, at, ForestSounds.HORN, SoundSource.NEUTRAL, 1, 1); ForestSounds.play(l, at, ForestSounds.ENGINE, SoundSource.NEUTRAL, 1, 1.1f);
        for (Mob m : l.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(10, 5, 10), m -> m instanceof AcromantulaEntity || m instanceof Enemy)) { Vec3 d = m.position().subtract(at).multiply(1, 0, 1).normalize(); m.push(d.x * 1.4, 0.5, d.z * 1.4); m.setTarget(null); }
        say(p, "rescue"); PENDING.put(p.getUUID(), l.getServer().getTickCount() + 24);
    }
    private static final java.util.Map<java.util.UUID, Integer> PENDING = new java.util.HashMap<>();
    static { SagaTick.every("forest", "car drive", 4, s -> PENDING.entrySet().removeIf(e -> { if (e.getValue() > s.getTickCount()) return false; ServerPlayer p = s.getPlayerList().getPlayer(e.getKey()); if (p != null && Saga.inHogwarts(p)) Travel.hop(p, "secret.flying_car"); return true; })); }
}
