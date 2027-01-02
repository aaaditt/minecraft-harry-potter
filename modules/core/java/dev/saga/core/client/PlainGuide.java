package dev.saga.core.client;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Saga;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.SagaKeys;
import dev.saga.core.api.client.Screens;
import dev.saga.core.api.client.Ui;
import dev.saga.core.StageData;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

import java.util.List;

/** A plain objective line and travel menu for a build without the guide module (which registers the screen "menu" and draws both properly). */
final class PlainGuide {
    private PlainGuide() {}
    static void initIfAlone() {
        if (Screens.has("menu")) return;
        Screens.register("menu", a -> Minecraft.getInstance().gui.setScreen(new Menu()));
        ClientTickEvents.END_CLIENT_TICK.register(mc -> { while (SagaKeys.MENU.consumeClick()) if (mc.player != null && mc.gui.screen() == null) Screens.open("menu", ""); });
        HudElementRegistry.attachElementBefore(VanillaHudElements.CHAT, Saga.id("plain_objective"), (g, dt) -> {
            if (ClientSaga.hudHidden()) return;
            var font = Minecraft.getInstance().font; var lines = font.split(objective(), 142); int n = Math.min(4, lines.size());
            Ui.strip(g, 8, 8, 150, n * 10 + 6);
            for (int i = 0; i < n; i++) g.text(font, lines.get(i), 12, 12 + i * 10, Ui.HUD_TEXT, true);
        });
    }
    private static Component objective() { var s = ClientSaga.get().stage(); return Component.literal(StageData.of(s).objective()); }

    private static final class Menu extends Screen {
        Menu() { super(Component.translatable("hogwarts_saga.core.menu.title")); }
        @Override protected void init() {
            List<Anchors> to = java.util.Arrays.stream(Anchors.values()).filter(a -> a.travel && ClientSaga.get().unlocked().contains(a)).toList();
            int cols = Math.max(1, Math.min(4, (width - 20) / 104)), left = (width - cols * 104) / 2, i = 0;
            for (Anchors a : to) { int row = i / cols; if (54 + row * 20 > height - 48) break; addRenderableWidget(Button.builder(a.title(), b -> { SagaCoreClient.act(a.id()); onClose(); }).bounds(left + i % cols * 104, 54 + row * 20, 100, 18).build()); i++; }
            if (minecraft.level.dimension() == Saga.HOGWARTS) addRenderableWidget(Button.builder(Component.translatable("hogwarts_saga.core.letter.leave"), b -> { SagaCoreClient.act("leave"); onClose(); }).bounds(width / 2 - 80, height - 24, 160, 18).build());
        }
        @Override public boolean isPauseScreen() { return false; }
        @Override public void extractRenderState(GuiGraphicsExtractor g, int mx, int my, float pt) {
            g.centeredText(font, title, width / 2, 10, Ui.HUD_TEXT); g.centeredText(font, objective(), width / 2, 26, Ui.HUD_FADED);
            super.extractRenderState(g, mx, my, pt);
        }
    }
}
