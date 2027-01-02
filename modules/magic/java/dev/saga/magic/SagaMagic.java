package dev.saga.magic;

import dev.saga.core.api.*;
import dev.saga.magic.animagus.Animagus;
import dev.saga.magic.broom.Brooms;
import dev.saga.magic.duel.Struggle;
import dev.saga.magic.input.Wands;
import dev.saga.magic.item.MagicItems;
import dev.saga.magic.looks.Looks;
import dev.saga.magic.map.Footprints;
import dev.saga.magic.post.Post;
import dev.saga.magic.potion.SagaPotions;
import dev.saga.magic.quidditch.*;
import dev.saga.magic.reward.Gifts;
import dev.saga.magic.secret.Secrets;
import dev.saga.magic.shop.Shops;
import dev.saga.magic.spell.SagaSpells;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundEvent;

import java.util.List;

/** Spells, brooms, Quidditch, items, post, shops and rewards. Called by core. */
public final class SagaMagic {
    private SagaMagic() {}
    /** Sound events of this module; gen/sounds.py makes the files and reads this list. */
    public static final List<String> SOUNDS = List.of("magic.whistle", "magic.wind", "magic.patronus", "magic.ink", "magic.howler", "magic.frog", "magic.chess", "magic.owl", "magic.sand", "magic.secret");
    public static void init() {
        for (String s : SOUNDS) Registry.register(BuiltInRegistries.SOUND_EVENT, Saga.id(s), SoundEvent.createVariableRangeEvent(Saga.id(s)));
        Net.init(); SagaTick.every("magic", "later", 1, s -> Mag.tick());
        SagaSpells.init(); SagaPotions.init(); MagicItems.init(); Looks.init(); Gifts.init(); Struggle.init(); dev.saga.magic.duel.FriendDuels.init(); Brooms.init(); Wands.init(); Animagus.init(); Post.init(); Secrets.init(); Shops.init(); Footprints.init(); Lobby.init(); dev.saga.magic.spell.Disarmed.init();
        ServerLifecycleEvents.SERVER_STARTED.register(s -> { List<String> no = Shops.missing(); if (!no.isEmpty()) Saga.LOG.warn("Shops leave out goods of modules that are not installed: {}", no); });
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> { Match.clear(); Struggle.clear(); });
        ServerLifecycleEvents.SERVER_STOPPED.register(s -> { Mag.clear(); Brooms.clear(); Wands.clear(); SagaPotions.clear(); });
    }
}
