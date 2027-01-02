package dev.saga.vfx.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.renderpearl.api.pipeline.BlendFunction;
import com.mojang.renderpearl.api.pipeline.ColorTargetState;
import com.mojang.renderpearl.api.pipeline.CompareOp;
import com.mojang.renderpearl.api.pipeline.DepthStencilState;
import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import dev.saga.core.api.Saga;
import dev.saga.vfx.engine.Painter;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.client.renderer.RenderPipelines;
import net.minecraft.client.renderer.fog.FogData;
import net.minecraft.client.renderer.oit.OitPipelineSet;
import net.minecraft.client.renderer.rendertype.RenderSetup;
import net.minecraft.client.renderer.rendertype.RenderType;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import net.minecraft.util.LightCoordsUtil;

/** The three render types of all effects and the hand-over of a frame's quads to the game: at most three draw calls. Matter comes first and writes depth, so that light and smoke are hidden behind it. */
final class Layers {
    private Layers() {}
    static final Identifier ATLAS = Saga.id("textures/fx/atlas.png");
    private static RenderType glow, soft, solid;

    /** Early, so that the pipelines exist before the game compiles its shaders. If a later version of the game refuses them, a vanilla type is used. */
    static void init() {
        try { RenderPipeline g = pipeline("glow", BlendFunction.LIGHTNING), s = pipeline("soft", BlendFunction.TRANSLUCENT); glow = type("glow", g, true); soft = type("soft", s, false); RenderPipeline m = matter(); solid = RenderType.create("hogwarts_saga_vfx_solid", RenderSetup.builder(m).withTexture("Sampler0", ATLAS).createRenderSetup()); IrisBridge.assign(g, s, m); }
        catch (RuntimeException | LinkageError e) { Saga.LOG.warn("vfx: own render types are not available, using vanilla ones", e); glow = soft = RenderTypes.eyes(ATLAS); solid = RenderTypes.entityCutout(ATLAS); }
    }
    /** Opaque, with depth. Its light has already been worked out per corner, so it needs no light map. */
    private static RenderPipeline matter() {
        return RenderPipelines.register(RenderPipeline.builder(RenderPipelines.ENTITY_NO_LIGHTMAP_SNIPPET, RenderPipelines.EYES_SNIPPET).withLocation(Saga.id("pipeline/vfx_solid")).withShaderDefine("ALPHA_CUTOUT", .1f).withColorTargetState(ColorTargetState.DEFAULT)
                .withDepthStencilState(new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, true)).withCull(false).build());
    }
    private static RenderPipeline pipeline(String name, BlendFunction blend) {
        return RenderPipelines.register(RenderPipeline.builder(RenderPipelines.ENTITY_NO_LIGHTMAP_SNIPPET, RenderPipelines.EYES_SNIPPET).withLocation(Saga.id("pipeline/vfx_" + name)).withColorTargetState(new ColorTargetState(blend))
                .withDepthStencilState(new DepthStencilState(CompareOp.GREATER_THAN_OR_EQUAL, false)).withCull(false).build());
    }
    private static RenderType type(String name, RenderPipeline p, boolean add) {
        RenderPipeline.Builder o = RenderPipeline.builder(RenderPipelines.OIT_ENTITY_SNIPPET, RenderPipelines.EYES_SNIPPET).withCull(false); if (add) o.withShaderDefine("OIT_ADDITIVE");
        OitPipelineSet oit = RenderPipelines.register(OitPipelineSet.builder("hogwarts_saga_vfx_" + name, o).build());
        return RenderType.create("hogwarts_saga_vfx_" + name, RenderSetup.builder(p).setOitPipelines(oit).withTexture("Sampler0", ATLAS).sortOnUpload().createRenderSetup());
    }

    static void submit(LevelRenderContext c, Painter p) {
        FogData fog = c.levelState().cameraRenderState.fogData;
        for (int layer : new int[]{Painter.SOLID, Painter.SOFT, Painter.GLOW}) {
            int n = p.quads[layer]; if (n == 0) continue; float[] v = p.v[layer]; int[] col = p.c[layer];
            // without a fixed order the game may lay smoke that stands far behind over a light that is near
            c.submitNodeCollector().order(layer == Painter.SOLID ? 0 : layer == Painter.SOFT ? 1 : 2).submitCustomGeometry(c.poseStack(), layer == Painter.GLOW ? glow : layer == Painter.SOFT ? soft : solid, (pose, out) -> emit(pose, out, v, col, n, layer == Painter.GLOW ? fog : null));
        }
    }
    private static void emit(PoseStack.Pose pose, VertexConsumer out, float[] v, int[] col, int n, FogData fog) {
        for (int i = 0, k = 0; k < n * 4; k++, i += 5) {
            int c = col[k];
            // added light must fade out in fog; the shader would turn it into fog colour
            if (fog != null) { float d = (float) Math.sqrt(v[i] * v[i] + v[i + 1] * v[i + 1] + v[i + 2] * v[i + 2]), f = Math.max(part(d, fog.environmentalStart, fog.environmentalEnd), part(d, fog.renderDistanceStart, fog.renderDistanceEnd)); if (f > 0) c = Math.round((c >>> 24) * (1 - f)) << 24 | c & 0xFFFFFF; }
            out.addVertex(pose, v[i], v[i + 1], v[i + 2]).setColor(c).setUv(v[i + 3], v[i + 4]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightCoordsUtil.FULL_BRIGHT).setNormal(pose, 0, 1, 0);
        }
    }
    static float part(float d, float a, float b) { return b <= a ? d >= b ? 1 : 0 : Math.clamp((d - a) / (b - a), 0, 1); }
}
