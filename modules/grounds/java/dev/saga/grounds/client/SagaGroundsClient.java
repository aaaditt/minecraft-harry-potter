package dev.saga.grounds.client;

import dev.saga.grounds.Carriages;
import dev.saga.grounds.PropParts;
import dev.saga.grounds.Props;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import java.util.List;
import net.fabricmc.fabric.api.client.rendering.v1.BlockColorRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.BlockEntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.ModelLayerRegistry;
import net.minecraft.client.color.block.BlockTintSources;

public final class SagaGroundsClient {
    private SagaGroundsClient() {}
    public static void initClient() {
        ModelLayerRegistry.registerModelLayer(CarriageModel.BODY, CarriageModel::body); ModelLayerRegistry.registerModelLayer(CarriageModel.LAMPS, CarriageModel::lamps);
        EntityRendererRegistry.register(Carriages.TYPE, CarriageRenderer::new);
        BlockColorRegistry.register(List.of(BlockTintSources.grassBlock()), Props.get("turf_slab"));
        BlockEntityRendererRegistry.register(PropParts.type(), MovingPropRenderer::new);
        ClientTickEvents.END_CLIENT_TICK.register(EdgeWind::tick);
    }
}
