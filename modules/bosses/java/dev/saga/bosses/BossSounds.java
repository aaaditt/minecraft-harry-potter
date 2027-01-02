package dev.saga.bosses;

import dev.saga.core.api.Saga;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvent;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** All made by gen/sounds.py. */
public final class BossSounds {
    private BossSounds() {}
    public static final SoundEvent HIT = s("hit"), DOWN = s("down"), CURSE = s("curse"),
            SLAM = s("slam"), WHOOSH = s("whoosh"), CRASH = s("crash"), CHAIN = s("chain"), TROLL_ROAR = s("troll_roar"), TROLL_GRUNT = s("troll_grunt"), HISS = s("hiss"), SNAKE_ROAR = s("snake_roar"), BUBBLES = s("bubbles"), PHOENIX = s("phoenix"), SPIT = s("spit"), STONE = s("stone"),
            RATTLE = s("rattle"), GASP = s("gasp"), SILVER = s("silver"), DRAGON_ROAR = s("dragon_roar"), INHALE = s("inhale"), FIRE = s("fire"), WING = s("wing"), COLD_LAUGH = s("cold_laugh"), AVADA = s("avada"), SHIELD = s("shield"), BEAM = s("beam"), HEART = s("heart"), WIND = s("wind"), WALL = s("wall");
    /** The three signs sound as they do in class: module vfx owns these. */
    public static final SoundEvent TELL_STEP = theirs("vfx.tell.step"), TELL_WARD = theirs("vfx.tell.ward"), TELL_OPEN = theirs("vfx.tell.open"), RETURN = theirs("vfx.burst.ward_return"), BELL = theirs("vfx.mood.bell");
    private static SoundEvent theirs(String path) { return SoundEvent.createVariableRangeEvent(Saga.id(path)); }
    public static final List<String> TRACKS = List.of("troll", "basilisk", "dementors", "dragon", "voldemort_return", "nagini", "voldemort_final", "wind");
    public static final Map<String, SoundEvent> MUSIC = new LinkedHashMap<>();
    static { for (String t : TRACKS) MUSIC.put(t, s("music." + t)); }
    private static SoundEvent s(String name) { var id = Saga.id("bosses." + name); return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id)); }
    static void init() {}
}
