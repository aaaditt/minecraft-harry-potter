package dev.sagatest.client;

import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPreset;
import net.minecraft.world.level.levelgen.presets.WorldPresets;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.function.BooleanSupplier;

/** The same idea as SagaTest in a real client: title screen, new world, steps, screenshots in run/screenshots. */
public final class SagaTestClient {
    private record Step(String name, int limit, BooleanSupplier run) {}
    private static final Deque<Step> STEPS = new ArrayDeque<>();
    private static int waited, passed, failed, started;
    public static final Minecraft mc = Minecraft.getInstance();

    public static void initClient() { ClientTickEvents.END_CLIENT_TICK.register(m -> tick()); }
    public static void step(String name, int limitTicks, BooleanSupplier run) { STEPS.add(new Step(name, limitTicks, run)); }
    public static void once(String name, Runnable run) { step(name, 1, () -> { run.run(); return true; }); }
    public static void pause(int ticks) { int[] n = {0}; step("pause", ticks + 2, () -> ++n[0] > ticks); }
    public static void check(boolean ok, String what) { if (ok) { passed++; Saga.LOG.info("PASS {}", what); } else { failed++; Saga.LOG.error("FAIL {}", what); } }
    public static void shot(String name) { once("shot " + name, () -> Screenshot.grab(mc.gameDirectory, name + ".png", mc.gameRenderer.mainRenderTarget(), 1, c -> {})); pause(3); }

    static void tick() {
        if (started == 0) {
            if (!(mc.gui.screen() instanceof TitleScreen) || mc.gui.overlay() != null) { if (mc.gui.screen() != null && mc.gui.overlay() == null && ++waited > 200) { waited = 0; Saga.LOG.info("title not reached: {}", mc.gui.screen().getClass()); mc.gui.setScreen(new TitleScreen()); } return; }
            started = 1; waited = 0;
            pause(60); shot("title");
            String to = System.getProperty("sagatest.connect", "");
            if (!to.isEmpty()) {
                int[] n = {0};
                step("connect", 12000, () -> {
                    if (mc.player != null && mc.level != null && mc.gui.screen() == null) return true;
                    if (n[0]++ % 400 == 0 && mc.level == null) net.minecraft.client.gui.screens.ConnectScreen.startConnecting(new TitleScreen(), mc, net.minecraft.client.multiplayer.resolver.ServerAddress.parseString(to), new net.minecraft.client.multiplayer.ServerData("test", to, net.minecraft.client.multiplayer.ServerData.Type.OTHER), false, null);
                    return false;
                });
                once("in world", () -> check(mc.player != null, "client joined the server"));
                ClientPlan.net(); return;
            }
            step("world", 2400, () -> {
                if (started == 1 && (System.getProperty("sagatest.plan", "").equals("again") || Boolean.getBoolean("sagatest.reuse"))) { started = 2; mc.createWorldOpenFlows().openWorld("SagaTest", () -> Saga.LOG.error("FAIL world did not open")); }
                if (started == 1) { started = 2; mc.createWorldOpenFlows().createFreshLevel("SagaTest", new LevelSettings("SagaTest", GameType.SURVIVAL, LevelSettings.DifficultySettings.DEFAULT, true, WorldDataConfiguration.DEFAULT),
                        new WorldOptions(42, false, false), r -> r.lookupOrThrow(net.minecraft.core.registries.Registries.WORLD_PRESET).getOrThrow(WorldPresets.FLAT).value().createWorldDimensions(), mc.gui.screen()); }
                return mc.player != null && mc.level != null && mc.gui.screen() == null;
            });
            once("in world", () -> check(true, "client reached a world"));
            ClientPlan.plan(System.getProperty("sagatest.plan", "all"));
        }
        Step st = STEPS.peek();
        if (st == null) { if (started != 9) { started = 9; Saga.LOG.info("SAGATEST passed {} failed {}", passed, failed); mc.stop(); } return; }
        try {
            if (st.run.getAsBoolean()) { STEPS.poll(); waited = 0; }
            else if (++waited > st.limit) { check(false, st.name + ": not finished after " + st.limit + " ticks"); STEPS.poll(); waited = 0; }
        } catch (Throwable e) { Saga.LOG.error("step {}", st.name, e); check(false, st.name + ": " + e); STEPS.poll(); waited = 0; }
    }
}
