package dev.saga.vfx.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.core.api.Fx;
import dev.saga.vfx.Net;
import dev.saga.vfx.SagaVfx;
import dev.saga.vfx.engine.Bursts;
import dev.saga.vfx.engine.Looks;
import dev.saga.vfx.engine.V3;
import io.netty.buffer.Unpooled;
import java.lang.reflect.Field;
import java.util.List;
import net.minecraft.SharedConstants;
import net.minecraft.core.BlockPos;
import net.minecraft.core.RegistryAccess;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.phys.Vec3;

/** Checks that need the game's classes but not the game. */
public final class VfxProbe {
    static int bad;
    static void check(String what, boolean ok) { System.out.println((ok ? "PASS " : "FAIL ") + what); if (!ok) bad++; }
    public static void run() throws Exception {
        SharedConstants.tryDetectVersion(); Class<?> cam = Class.forName("net.minecraft.client.Camera"), probe = Class.forName("net.minecraft.world.attribute.EnvironmentAttributeProbe");
        check("camera mixin applied", CameraFx.Access.class.isAssignableFrom(cam) && has(cam, "saga$move")); check("mood mixin applied", has(probe, "saga$mood"));
        Bootstrap.bootStrap(); 
        try { SagaVfx.init(); check("server part starts", true); } catch (Throwable t) { t.printStackTrace(System.out); check("server part starts", false); }
        round(Net.Burst.class, new Net.Burst("impact", new Vec3(1, 2, 3), 0xFF123456, 1.5f)); round(Net.Trail.class, new Net.Trail("flipendo", 77, 2, -1)); round(Net.Beam.class, new Net.Beam("rope", Vec3.ZERO, new Vec3(1, 1, 1), 5, 40)); round(Net.Attach.class, new Net.Attach(4, "lumos", 0)); round(Net.Shake.class, new Net.Shake(Vec3.ZERO, .5f, 9)); round(Net.ScreenFx.class, new Net.ScreenFx("cold", 80)); round(Net.Sky.class, new Net.Sky("storm", 100, 5, .5f));
        round(Net.Reflect.class, new Net.Reflect(9, List.of(new BlockPos(1, 2, 3), new BlockPos(-4, 60, 7)), 200)); round(Net.Scene.class, new Net.Scene(3, List.of(new Fx.CamKey(new Vec3(1, 2, 3), 90, 10, 40), new Fx.CamKey(new Vec3(4, 5, 6), -90, 0, 60)))); round(Net.SceneOver.class, new Net.SceneOver(3)); round(Net.Struggle.class, new Net.Struggle(1, 2, .3f, true));
        try { Layers.init(); Field g = Layers.class.getDeclaredField("glow"), s = Layers.class.getDeclaredField("soft"); g.setAccessible(true); s.setAccessible(true); System.out.println("     " + g.get(null) + " | " + s.get(null)); check("own render types exist", g.get(null) != s.get(null)); Field mm = Layers.class.getDeclaredField("solid"); mm.setAccessible(true); System.out.println("     " + mm.get(null)); check("render type for matter exists", mm.get(null) != null && mm.get(null).toString().contains("vfx_solid")); } catch (Throwable t) { t.printStackTrace(System.out); check("own render types exist", false); }
        float[] in = new float[96], out = new float[96]; float[][] q = {{-4, 0}, {4, 0}, {4, 1}, {-4, 1}}; for (int i = 0; i < 4; i++) { in[i * 8] = q[i][0]; in[i * 8 + 2] = q[i][1]; in[i * 8 + 3] = i == 0 || i == 3 ? 0 : 1; } int n = Reflections.cut(in, 4, out, 0, 1, 0); int m = Reflections.cut(out, n, in, 0, -1, 0); float lo = 9, hi = -9; for (int i = 0; i < m; i++) { lo = Math.min(lo, in[i * 8]); hi = Math.max(hi, in[i * 8]); } check("pool clipping " + m + " " + lo + ".." + hi + " u " + in[3], m == 4 && lo == -2.5f && hi == 2.5f);
        // a wall of 6 x 2 blocks, 1 to 3 above the water, seen from 3 above it: what is drawn must lie in the pool, hardly above the water, on the line from the eye to the mirrored point
        var mesh = new Reflections.Mesh(null); float w = -3; float[][] wall = {{-3, w + 1, -9}, {3, w + 1, -9}, {3, w + 3, -9}, {-3, w + 3, -9}}; for (float[] v : wall) mesh.addVertex(v[0], v[1], v[2]).setColor(-1).setUv(v[0], v[1]); var drawn = new Reflections.Mesh(null); Reflections.pool(new PoseStack().last(), drawn, mesh, new V3(0, 0, 0), w, 0, -6, 0);
        boolean inside = drawn.n > 3; for (int i = 0; i <= drawn.n; i++) { float x = drawn.v[i * 8], y = drawn.v[i * 8 + 1], z = drawn.v[i * 8 + 2]; inside &= Math.abs(x) < 2.51 && z > -8.51 && z < -3.49 && y > w && y < w + .06; } check("mirror in a pool: " + (drawn.n + 1) + " vertices, first at " + drawn.v[0] + " " + drawn.v[1] + " " + drawn.v[2], inside);
        // camera path: passes every key at its time, turns the short way, never jumps
        var keys = List.of(new Fx.CamKey(new Vec3(0, 0, 0), 170, 0, 10), new Fx.CamKey(new Vec3(10, 5, 0), -170, 20, 40), new Fx.CamKey(new Vec3(20, 0, 10), -90, 0, 60), new Fx.CamKey(new Vec3(0, 9, 0), 0, 5, 20)); Field path = CameraFx.class.getDeclaredField("path"); path.setAccessible(true); path.set(null, keys); var at = CameraFx.class.getDeclaredMethod("at", float.class); at.setAccessible(true);
        boolean hit = true; float time = 0; for (Fx.CamKey k : keys) { time += k.ticks(); var c = (Fx.CamKey) at.invoke(null, time); hit &= c.pos().distanceTo(k.pos()) < .01 && Math.abs(net.minecraft.util.Mth.wrapDegrees(c.yaw() - k.yaw())) < .1; } double jump = 0; Fx.CamKey last = null; for (float t = 0; t <= time; t += .25f) { var c = (Fx.CamKey) at.invoke(null, t); if (last != null) jump = Math.max(jump, Math.max(c.pos().distanceTo(last.pos()), Math.abs(net.minecraft.util.Mth.wrapDegrees(c.yaw() - last.yaw())) / 10)); last = c; } path.set(null, List.of()); check("camera path, largest step in a quarter tick " + jump, hit && jump < .8);
        for (Looks.Look l : Looks.ALL.values()) if (!Bursts.NAMES.contains(l.impact())) check("impact of " + l.id() + ": " + l.impact(), false);
        System.out.println(bad == 0 ? "ALL PASS" : bad + " FAILED");
    }
    private static boolean has(Class<?> c, String part) { for (var m : c.getDeclaredMethods()) if (m.getName().contains(part)) return true; return false; }
    @SuppressWarnings("unchecked") private static <T> void round(Class<T> c, T v) throws Exception {
        Field f = c.getDeclaredField("CODEC"); f.setAccessible(true); var codec = (StreamCodec<RegistryFriendlyByteBuf, T>) f.get(null); var b = new RegistryFriendlyByteBuf(Unpooled.buffer(), RegistryAccess.EMPTY); codec.encode(b, v); int size = b.readableBytes(); T w = codec.decode(b); check("packet " + c.getSimpleName() + " " + size + " bytes", v.equals(w) && b.readableBytes() == 0);
    }
}
