package dev.saga.story.client;

import dev.saga.story.Things;
import net.fabricmc.fabric.api.client.rendering.v1.*;

/** Client side of the story: bodies for people and things. Lines, HUD and journal belong to guide. */
public final class SagaStoryClient {
    private SagaStoryClient() {}
    public static void initClient() {
        Bodies.load(); MedalLayer.init();
        EntityRendererRegistry.register(Things.PERSON, FigureRenderer::new); EntityRendererRegistry.register(Things.FOE, FigureRenderer::new); EntityRendererRegistry.register(Things.PROP, PropRenderer::new);
    }
}
