package dev.saga.forest.client;

import dev.saga.forest.ForestEntities;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;

public final class SagaForestClient {
    private SagaForestClient() {}
    public static void initClient() { EntityRendererRegistry.register(ForestEntities.WILLOW, WillowRenderer::new); EntityRendererRegistry.register(ForestEntities.CAR, CarRenderer::new); }
}
