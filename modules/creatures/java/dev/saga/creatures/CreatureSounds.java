package dev.saga.creatures;

import dev.saga.core.api.Saga;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvent;

public final class CreatureSounds {
    private CreatureSounds() {}
    public static final SoundEvent THESTRAL = s("thestral"), FLAP = s("thestral_flap"), SNORT = s("snort"), UNICORN = s("unicorn"), CENTAUR = s("centaur"), BOW = s("centaur_bow"), BOWTRUCKLE = s("bowtruckle"), PIXIE = s("pixie"), PIXIE_BUZZ = s("pixie_buzz"),
            BOGGART = s("boggart"), BOGGART_CHANGE = s("boggart_change"), BOGGART_POP = s("boggart_pop"), PHOENIX_SONG = s("phoenix_song"), PHOENIX = s("phoenix"), ELF = s("house_elf"), SNAP = s("elf_snap"), GHOST = s("ghost"), SOB = s("myrtle_sob"), OWL = s("owl"), SCREECH = s("owl_screech"),
            STUDENT = s("student"), MERPERSON = s("merperson"), GRINDYLOW = s("grindylow"), FUSE = s("fuse"), BLAST = s("blast"), GROWL = s("fluffy_growl"), BARK = s("fluffy_bark"), SNORE = s("fluffy_snore"), YAWN = s("fluffy_yawn"), FANG = s("fang"), WHINE = s("fang_whine"),
            SQUID = s("squid"), SPLASH = s("squid_splash"), PEEVES = s("peeves"), RASPBERRY = s("peeves_raspberry"), SKREWT = s("skrewt"), ARAGOG = s("aragog"), WHISTLE = s("whistle"), BUTTON = s("button"), SKETCH = s("sketch"), FRIEND = s("friend");
    private static SoundEvent s(String n) { var id = Saga.id("creatures." + n); return Registry.register(BuiltInRegistries.SOUND_EVENT, id, SoundEvent.createVariableRangeEvent(id)); }
    static void init() {}
}
