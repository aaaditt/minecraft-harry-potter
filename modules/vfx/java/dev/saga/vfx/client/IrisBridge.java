package dev.saga.vfx.client;

import com.mojang.renderpearl.api.pipeline.RenderPipeline;
import dev.saga.core.api.Saga;
import java.lang.reflect.Method;
import net.fabricmc.loader.api.FabricLoader;

/** Talks to Iris by reflection, so that it is neither needed to build nor to play. */
final class IrisBridge {
    private IrisBridge() {}
    private static Object api; private static Method inUse, shadow;
    static {
        if (FabricLoader.getInstance().isModLoaded("iris")) try { Class<?> c = Class.forName("net.irisshaders.iris.api.v0.IrisApi"); api = c.getMethod("getInstance").invoke(null); inUse = c.getMethod("isShaderPackInUse"); shadow = c.getMethod("isRenderingShadowPass"); }
        catch (ReflectiveOperationException | LinkageError e) { api = null; Saga.LOG.warn("vfx: this Iris version is not known; effects are drawn without it", e); }
    }
    static boolean shaderPack() { return ask(inUse); }
    static boolean shadowPass() { return ask(shadow); }
    private static boolean ask(Method m) { if (api == null) return false; try { return (Boolean) m.invoke(api); } catch (ReflectiveOperationException e) { return false; } }
    /** Tells Iris which of a shader pack's programs draw our three layers. */
    static void assign(RenderPipeline glow, RenderPipeline soft, RenderPipeline solid) {
        if (api == null) return;
        try {
            Class<?> program = Class.forName("net.irisshaders.iris.api.v0.IrisProgram"); Method m = null; for (Method x : api.getClass().getMethods()) if (x.getName().equals("assignPipeline") && x.getParameterCount() == 2) m = x;
            if (m == null) return; Method of = program.getMethod("valueOf", String.class); m.invoke(api, glow, of.invoke(null, "EMISSIVE_ENTITIES")); m.invoke(api, soft, of.invoke(null, "ENTITIES_TRANSLUCENT")); m.invoke(api, solid, of.invoke(null, "ENTITIES"));
        } catch (ReflectiveOperationException | RuntimeException e) { Saga.LOG.warn("vfx: Iris did not accept the render pipelines", e); }
    }
}
