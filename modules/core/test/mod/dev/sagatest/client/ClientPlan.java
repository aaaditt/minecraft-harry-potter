package dev.sagatest.client;

import dev.saga.core.api.Saga;
import dev.saga.core.api.client.Screens;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;

import java.util.function.Consumer;

import static dev.sagatest.client.SagaTestClient.*;

/** What a player sees and presses in the first minutes. The pictures are for looking at. */
final class ClientPlan {
    private static final boolean HPWW = net.fabricmc.loader.api.FabricLoader.getInstance().isModLoaded("mr_harry_potterwizardingworld");
    private static void server(String name, Consumer<ServerPlayer> run) { once(name, () -> { var s = mc.getSingleplayerServer(); s.executeBlocking(() -> run.accept(s.getPlayerList().getPlayers().getFirst())); }); }
    private static void cmd(String line) { server(line, p -> p.level().getServer().getCommands().performPrefixedCommand(p.level().getServer().createCommandSourceStack(), line)); }
    private static int find(String item) { for (int i = 0; i < 36; i++) if (BuiltInRegistries.ITEM.getKey(mc.player.getInventory().getItem(i).getItem()).toString().equals(item)) return i; return -1; }
    private static int score(ServerPlayer p, String o) { var b = p.level().getServer().getScoreboard(); var x = b.getObjective(o); var s = x == null ? null : b.getPlayerScoreInfo(p, x); return s == null ? -99 : s.value(); }
    private static boolean press() { for (var c : mc.gui.screen().children()) if (c instanceof Button b && b.active) { b.onPress(new net.minecraft.client.input.KeyEvent(257, 0, 0)); return true; } return false; }

    /** One of two clients on a server: letter, signing, then pictures while the server moves both around. */
    static void net() {
        step("letter in the bag", 400, () -> find("hogwarts_saga:acceptance_letter") >= 0);
        once("letter", () -> { check(find("hogwarts_saga:acceptance_letter") >= 0, "the letter arrived"); int i = find("hogwarts_saga:acceptance_letter"); if (i >= 0 && i < 9) mc.player.getInventory().setSelectedSlot(i); });
        pause(10); once("open it", () -> mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND)); step("letter screen", 100, () -> mc.gui.screen() != null); pause(15);
        once("sign", () -> check(press(), "the letter can be signed"));
        step("Hogwarts", 6000, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS && mc.gui.screen() == null);
        once("there", () -> check(dev.saga.core.api.client.ClientSaga.get().stage() != dev.saga.core.api.Stage.C1_LETTER, "in Hogwarts, story known: " + dev.saga.core.api.client.ClientSaga.get().stage()));
        pause(40); shot("n00_arrived"); once("menu", () -> Screens.open("menu", "")); pause(10); shot("n01_menu"); once("close", () -> mc.gui.setScreen(null));
        for (int i = 2; i < 40; i++) { String n = String.format("n%02d", i); step(n, 200, new java.util.function.BooleanSupplier() { int t; public boolean getAsBoolean() { return ++t > 100 || mc.level == null; } }); once(n, () -> { if (mc.level != null) { net.minecraft.client.Screenshot.grab(mc.gameDirectory, n + ".png", mc.gameRenderer.mainRenderTarget(), 1, c -> {}); Saga.LOG.info("{} at {} sees {} players, friend known {}", n, mc.player.blockPosition(), mc.level.players().size(), dev.saga.core.api.client.ClientSaga.get().friendRanks() != null); } }); }
    }

    static void plan(String which) {
        if (which.equals("play") || which.equals("chapter") || which.equals("bodies") || which.equals("stages") || which.equals("seats") || which.startsWith("look") || which.equals("again")) { PlayPlan.plan(which); return; }
        if (which.equals("views")) { PolishPlan.plan(which); return; }
        pause(140);
        once("letter in the bag", () -> check(find("hogwarts_saga:acceptance_letter") >= 0, "the letter arrived"));
        shot("1_world");
        once("hold it", () -> { int i = find("hogwarts_saga:acceptance_letter"); if (i >= 0 && i < 9) mc.player.getInventory().setSelectedSlot(i); });
        pause(5);
        once("open it", () -> mc.gameMode.useItem(mc.player, InteractionHand.MAIN_HAND));
        step("letter screen", 60, () -> mc.gui.screen() != null);
        pause(15); shot("2_letter");
        once("sign", () -> check(mc.gui.screen() != null && press(), "the letter can be signed"));
        pause(20); shot("3_signing");
        step("Hogwarts", 1200, () -> mc.level != null && mc.level.dimension() == Saga.HOGWARTS);
        pause(60); shot("3b_question");
        // the question how one wants to play is open now: explore freely
        server("explore", p -> dev.saga.core.api.StoryMode.choose(p, false)); int[] quiet = {0}; step("no window", 400, () -> { if (mc.gui.screen() != null) { quiet[0] = 0; mc.gui.setScreen(null); } return ++quiet[0] > 60; });
        once("there", () -> check(mc.level.dimension() == Saga.HOGWARTS, "signing takes you to Hogwarts, " + mc.player.position()));
        shot("4_hogwarts");
        once("menu", () -> Screens.open("menu", "")); pause(10); shot("5_menu"); once("close", () -> { check(mc.gui.screen() != null, "the menu opens"); mc.gui.setScreen(null); });
        if (HPWW) {
            server("give wand", p -> { p.getInventory().clearContent(); for (ItemStack s : dev.saga.core.compat.HpwwItems.all(p.registryAccess())) if (Identifier.parse("wands:cherry_wand").equals(s.get(DataComponents.ITEM_MODEL))) { p.getInventory().setItem(0, s); break; } p.getInventory().setSelectedSlot(0); });
            once("slot", () -> mc.player.getInventory().setSelectedSlot(0)); pause(20); shot("6_wand");
            once("hold use", () -> mc.options.keyUse.setDown(true)); pause(4); once("let go", () -> mc.options.keyUse.setDown(false));
            pause(25);
            server("wheel", p -> check(score(p, "SpellWheelStatus") == 1, "a real right click opens HPWW's spell wheel: " + score(p, "SpellWheelStatus")));
            shot("7_wheel");
            once("wheel dialog", () -> { Saga.LOG.info("screen after the wheel: {}", mc.gui.screen() == null ? "none" : mc.gui.screen().getClass()); mc.gui.setScreen(null); });
            pause(10); shot("8_wheel_free");
            server("close wheel", dev.saga.core.compat.WheelGuard::close); pause(10);
            once("wand back", () -> check(Identifier.parse("wands:cherry_wand").equals(mc.player.getInventory().getItem(0).get(DataComponents.ITEM_MODEL)), "the wand is back after closing"));
        }
        cmd("gamemode creative @a"); pause(20);
        once("creative", () -> mc.gui.setScreen(new CreativeModeInventoryScreen(mc.player, mc.level.enabledFeatures(), true))); pause(10);
        once("our tab", () -> {
            var tab = BuiltInRegistries.CREATIVE_MODE_TAB.stream().filter(t -> t.getDisplayItems().stream().anyMatch(s -> BuiltInRegistries.ITEM.getKey(s.getItem()).toString().equals("hogwarts_saga:acceptance_letter")) && t.getType() == net.minecraft.world.item.CreativeModeTab.Type.CATEGORY).findFirst();
            check(tab.isPresent(), "the creative tab is there: " + tab.map(t -> t.getDisplayItems().size()).orElse(0) + " stacks");
            tab.ifPresent(t -> { try { var m = CreativeModeInventoryScreen.class.getDeclaredMethod("selectTab", net.minecraft.world.item.CreativeModeTab.class); m.setAccessible(true); if (mc.gui.screen() instanceof net.fabricmc.fabric.api.client.creativetab.v1.FabricCreativeModeInventoryScreen f) f.switchToPage(f.getPage(t)); m.invoke(mc.gui.screen(), t); } catch (ReflectiveOperationException e) { check(false, "tab: " + e); } });
        });
        pause(10); shot("9_tab");
        once("done", () -> mc.gui.setScreen(null)); pause(5);
    }
}
