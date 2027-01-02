package dev.saga.core.world;

import dev.saga.core.api.Bosses;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;

/** Starts everything in this package. */
public final class World {
    private World() {}
    public static void init() {
        MapIndex.init(); MapPlacer.init(); Biomes.init(); Clock.init(); AnchorWatch.init(); DeathRule.init(); Protect.init();
        ServerLifecycleEvents.SERVER_STARTING.register(MapIndex::load);          // before any chunk of Hogwarts can load
        ServerLifecycleEvents.SERVER_STARTED.register(MapPlacer::scan);
        ServerLifecycleEvents.END_DATA_PACK_RELOAD.register((s, files, ok) -> { if (ok) { MapIndex.load(s); MapPlacer.scan(s); } });
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> { Bosses.abortAll(); MapPlacer.stop(s); });
    }
}
