package dev.saga.vfx;

import dev.saga.core.api.Saga;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;

/** Sound events. Any path of our namespace may be played through Fx.sound, those of other modules too. */
public final class Sounds {
    private Sounds() {}
    static void register() { for (String s : SoundList.ALL.keySet()) { Identifier id = Saga.id(s); Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id)); } }
    public static SoundEvent event(String path) { Identifier id = Saga.id(path); return BuiltInRegistries.SOUND_EVENT.getOptional(id).orElseGet(() -> SoundEvent.createVariableRangeEvent(id)); }
    public static boolean known(String path) { return SoundList.ALL.containsKey(path); }
    public static SoundSource source(String path) { return SoundList.ALL.getOrDefault(path, SoundSource.PLAYERS); }
}
