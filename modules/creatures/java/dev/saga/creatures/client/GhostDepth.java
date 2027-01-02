package dev.saga.creatures.client;

import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.CompareOp;
import com.mojang.renderpearl.api.pipeline.DepthStencilState;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import dev.saga.core.api.Saga;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.renderer.BindGroupLayouts;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.resources.Identifier;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;

/** The render type that draws a ghost into the depth buffer and nowhere else. Without it (a later game, a shader pack that refuses) ghosts are still drawn, only less clean. */
final class GhostDepth {
    private GhostDepth() {}
    private static RenderPipeline pipeline; private static final Map<Identifier, RenderType> TYPES = new HashMap<>();

    /** Early, so that the game compiles it with its own. */
    static void init() {
        try {
            ColorTargetState usual = ColorTargetState.DEFAULT;
            pipeline = RenderPipelines.register(RenderPipeline.builder(RenderPipelines.ENTITY_SNIPPET).withLocation(Saga.id("pipeline/ghost_depth")).withShaderDefine("ALPHA_CUTOUT", 0.1f).withShaderDefine("PER_FACE_LIGHTING").withBindGroupLayout(BindGroupLayouts.SAMPLER1)
                    .withColorTargetState(new ColorTargetState(Optional.empty(), usual.format(), ColorTargetState.WRITE_NONE)).withDepthStencilState(new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, true)).withCull(false).build());
            iris();
        } catch (RuntimeException | LinkageError e) { pipeline = null; Saga.LOG.warn("creatures: ghosts are drawn without their depth pass", e); }
    }
    /** Shader packs draw it with their program for entities. By reflection: Iris is not needed to build or to play. */
    private static void iris() {
        if (!FabricLoader.getInstance().isModLoaded("iris")) return;
        try {
            Object api = Class.forName("net.irisshaders.iris.api.v0.IrisApi").getMethod("getInstance").invoke(null); Object program = Class.forName("net.irisshaders.iris.api.v0.IrisProgram").getMethod("valueOf", String.class).invoke(null, "ENTITIES");
            for (var m : api.getClass().getMethods()) if (m.getName().equals("assignPipeline") && m.getParameterCount() == 2) { m.invoke(api, pipeline, program); return; }
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) { Saga.LOG.warn("creatures: Iris did not accept the ghosts' depth pass", e); }
    }
    static RenderType type(Identifier texture) {
        return pipeline == null ? null : TYPES.computeIfAbsent(texture, t -> RenderType.create("hogwarts_saga_ghost_depth", RenderSetup.builder(pipeline).withTexture("Sampler0", t).useLightmap().useOverlay().createRenderSetup()));
    }
}
