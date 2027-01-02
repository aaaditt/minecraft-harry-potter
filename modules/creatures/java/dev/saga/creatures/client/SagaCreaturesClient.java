package dev.saga.creatures.client;

import dev.saga.creatures.Creature;
import dev.saga.creatures.Kinds;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.world.entity.EntityType;

public final class SagaCreaturesClient {
    private SagaCreaturesClient() {}
    public static void initClient() { GhostDepth.init(); Kinds.ALL.forEach((id, type) -> one(id, type)); EntityRendererRegistry.register(Kinds.MISSILE, MissileRenderer::new); EntityRendererRegistry.register(com.magicwizard.entity.ModEntities.HIPPOGRIFF, GriffRenderer::new); }
    private static <T extends Creature> void one(String id, EntityType<T> type) { EntityRendererRegistry.register(type, c -> new CreatureRenderer<>(c, id)); }
}
