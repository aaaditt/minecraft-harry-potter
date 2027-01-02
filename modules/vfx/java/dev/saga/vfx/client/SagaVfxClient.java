package dev.saga.vfx.client;

import dev.saga.core.api.Saga;
import dev.saga.vfx.Net;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderEvents;
import net.minecraft.client.Minecraft;

public final class SagaVfxClient {
    private SagaVfxClient() {}
    public static void initClient() {
        Layers.init();
        ClientPlayNetworking.registerGlobalReceiver(Net.Burst.TYPE, (m, c) -> { Effects.checkLevel(); Effects.burst(m); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Trail.TYPE, (m, c) -> { Effects.checkLevel(); Effects.trail(m); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Beam.TYPE, (m, c) -> { Effects.checkLevel(); Effects.beam(m); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Attach.TYPE, (m, c) -> { Effects.checkLevel(); Effects.attach(m); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Shake.TYPE, (m, c) -> CameraFx.shake(EntityBody.v(m.at()), m.strength(), m.radius()));
        ClientPlayNetworking.registerGlobalReceiver(Net.ScreenFx.TYPE, (m, c) -> { Effects.checkLevel(); ScreenFx.set(m); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Sky.TYPE, (m, c) -> { Effects.checkLevel(); Mood.set(m); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Reflect.TYPE, (m, c) -> { Effects.checkLevel(); Reflections.set(m); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Scene.TYPE, (m, c) -> { Effects.checkLevel(); CameraFx.start(m); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Struggle.TYPE, (m, c) -> { Effects.checkLevel(); Effects.struggle(m); });
        ClientTickEvents.END_CLIENT_TICK.register(SagaVfxClient::tick);
        ClientPlayConnectionEvents.DISCONNECT.register((h, mc) -> mc.execute(Effects::checkLevel));
        LevelRenderEvents.COLLECT_SUBMITS.register(Effects::draw);
        CameraFx.hideHud(); HudElementRegistry.addFirst(Saga.id("vfx_screen"), ScreenFx::draw);
    }
    private static void tick(Minecraft mc) {
        Effects.checkLevel(); if (mc.level == null || mc.isPaused()) return;
        CameraFx.tick(mc); Presence.tick(mc); ScreenFx.tick(mc); Mood.tick(mc); Effects.tick(mc); Reflections.tick(mc.level); Ambience.tick(mc); if (mc.player != null && mc.level.getGameTime() % 4 == 0) Phantoms.carry(mc.level, mc.player);
    }
}
