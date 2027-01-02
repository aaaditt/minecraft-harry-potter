package dev.saga.forest;

import dev.saga.core.api.Saga;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

public final class ForestSounds {
    private ForestSounds() {}
    public static final SoundEvent GROAN = sound("willow_groan"), CREAK = sound("willow_creak"), WHOOSH = sound("willow_whoosh"), SLAM = sound("willow_slam"), RUMBLE = sound("willow_rumble"), KNOT = sound("willow_knot"),
            STAR_TURN = sound("star_turn"), STAR_SOLVE = sound("star_solve"), COUGH = sound("car_cough"), ENGINE = sound("car_engine"), HORN = sound("car_horn");
    private static SoundEvent sound(String name) { var id = Saga.id("forest." + name); return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id)); }
    static void init() {}
    /** Heard by everybody near. Server only. The range is in sounds.json; volume above 1 would widen it. */
    static void play(Level l, Vec3 at, SoundEvent s, SoundSource source, float volume, float pitch) { l.playSound(null, at.x, at.y, at.z, s, source, volume, pitch); }
}
