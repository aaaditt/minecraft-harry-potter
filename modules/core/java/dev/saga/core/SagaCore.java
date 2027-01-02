package dev.saga.core;

import dev.saga.core.api.Rewards;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaModules;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import dev.saga.core.command.HogwartsCommand;
import dev.saga.core.command.SagaCommand;
import dev.saga.core.compat.Letter;
import dev.saga.core.compat.WheelGuard;
import dev.saga.core.world.World;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;

import java.util.List;

/** Main entrypoint. Core first, then every other module by name. */
public final class SagaCore {
    private SagaCore() {}
    public static void init() {
        PlayerData.init(); SagaState.provide(StateImpl.STATE); dev.saga.core.api.Company.provide(new CompanyBook()); StageData.load();
        Net.init(); CoreItems.init(); PostData.init(); WheelGuard.init();
        World.init(); TravelImpl.init(); Sync.init(); Catchup.init(); Houses.init(); Letter.init(); Fallback.init();
        CreativeTab.init(); HogwartsCommand.init(); SagaCommand.init();
        ServerTickEvents.END_SERVER_TICK.register(s -> { Later.tick(s); SagaTick.run(s); });
        ServerLifecycleEvents.SERVER_STARTED.register(s -> {
            List<String> bad = Rewards.problems(StageData.allRewards());
            if (!bad.isEmpty()) Saga.LOG.error("{} stage rewards cannot be given: {}", bad.size(), bad);
        });
        ServerLifecycleEvents.SERVER_STOPPED.register(s -> { Later.clear(); Sync.clear(); TravelImpl.clear(); });
        SagaModules.initAll();
    }
}
