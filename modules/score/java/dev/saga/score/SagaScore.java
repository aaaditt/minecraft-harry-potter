package dev.saga.score;

import dev.saga.core.api.Saga;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvent;

/** Music, the sound of places, and sounds for what used to be silent. Everything that plays by itself is in client/. */
public final class SagaScore {
    private SagaScore() {}
    public static void init() {
        ScoreSounds.ALL.keySet().forEach(s -> Registry.register(BuiltInRegistries.SOUND_EVENT, Saga.id(s), SoundEvent.createVariableRangeEvent(Saga.id(s))));
        Touch.init();
    }
    /** One of our sounds, by its name without "score.". */
    public static SoundEvent sound(String name) { return BuiltInRegistries.SOUND_EVENT.getValue(Saga.id("score." + name)); }
}
