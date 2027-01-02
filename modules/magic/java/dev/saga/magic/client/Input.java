package dev.saga.magic.client;

import com.magicwizard.client.hud.DuelClient;
import com.magicwizard.item.ModItems;
import dev.saga.core.api.Saga;
import dev.saga.core.api.client.*;
import dev.saga.magic.client.ui.BookView;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.*;
import net.fabricmc.fabric.api.event.client.player.ClientPreAttackCallback;
import net.fabricmc.fabric.api.event.player.*;
import net.minecraft.client.*;
import net.minecraft.client.input.KeyEvent;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.phys.HitResult;

/** Keys and clicks of this module. */
final class Input {
    private Input() {}
    private static int held, gesture; private static boolean used, was; static boolean carrying;
    static boolean bookKey(KeyEvent e) { KeyMapping k = KeyMapping.get("key.four_houses.open_menu"); return k != null && k.matches(e); }
    static void init() {
        ClientTickEvents.START_CLIENT_TICK.register(Input::early);
        // The guide asks its yes and no with these keys; it registers its handler at start, so ours comes after it.
        ClientLifecycleEvents.CLIENT_STARTED.register(m -> ClientTickEvents.END_CLIENT_TICK.register(Input::late));
        ClientPreAttackCallback.EVENT.register(Input::attack);
        UseItemCallback.EVENT.register((p, l, h) -> l.isClientSide() && busy() ? InteractionResult.FAIL : InteractionResult.PASS); UseBlockCallback.EVENT.register((p, l, h, r) -> l.isClientSide() && busy() ? InteractionResult.FAIL : InteractionResult.PASS); UseEntityCallback.EVENT.register((p, l, h, e, r) -> l.isClientSide() && busy() ? InteractionResult.FAIL : InteractionResult.PASS);
    }
    private static boolean busy() { return Quidditch.now != null || Beams.on(); }
    private static void send(String op) { ViewScreen.send(op, new CompoundTag()); }

    private static void early(Minecraft mc) {
        LocalPlayer p = mc.player; if (p == null) return; Quidditch.keys(mc); Beams.tick(mc); if (mc.gui.screen() != null) { held = 0; was = false; return; }
        boolean down = SagaKeys.QUICK.isDown(); while (SagaKeys.QUICK.consumeClick()) if (!was) { held = 0; used = false; was = true; }
        if (was) { held++; for (int i = 0; i < 4; i++) while (mc.options.keyHotbarSlots[i].consumeClick()) { used = true; if (ModItems.isWand(p.getMainHandItem()) && !DuelClient.isActive()) { CompoundTag t = new CompoundTag(); t.putInt("slot", i); ViewScreen.send("quick", t); } } if (!down) { if (!used && held < 8) send("quick"); was = false; } }
        gesture = p.getMainHandItem().isEmpty() && p.isShiftKeyDown() && mc.options.keyUse.isDown() && (!Animagi.mine.isEmpty() || Animagi.own() != null) ? gesture + 1 : 0; if (gesture == 20) send("animagus");
    }
    private static void late(Minecraft mc) {
        LocalPlayer p = mc.player; boolean b = false, n = false, s = false; while (SagaKeys.BROOM.consumeClick()) b = true; while (SagaKeys.LOADOUT.consumeClick()) n = true; while (SagaKeys.SIDESTEP.consumeClick()) s = true; if (p == null || mc.gui.screen() != null || DuelClient.isActive()) return;
        if (b) send("broom"); if (n) send(Quidditch.now != null ? "q_role" : "next_loadout"); if (s) { var k = p.input.keyPresses; float side = (k.right() ? 1 : 0) - (k.left() ? 1 : 0), front = (k.forward() ? 1 : 0) - (k.backward() ? 1 : 0); if (p.isPassenger() && side == 0) side = 1; CompoundTag t = new CompoundTag(); t.putFloat("side", side); t.putFloat("front", front); ViewScreen.send("step", t); }
    }
    /** Attack with a wand is the bolt. Away from school it stays out of the way of digging. */
    private static boolean attack(Minecraft mc, LocalPlayer p, int clicks) {
        if (busy()) return true; if (!ModItems.isWand(p.getMainHandItem()) || DuelClient.isActive() || p.isSpectator() || Animagi.own() != null) return false; if (!p.level().dimension().equals(Saga.HOGWARTS) && mc.hitResult != null && mc.hitResult.getType() == HitResult.Type.BLOCK) return false;
        long t = p.level().getGameTime(); if (t >= Hud.boltTill) { Hud.boltTill = t + 15; send("bolt"); } return true;
    }
    /** Mouse wheel while something hangs on the wand. True if we took it. */
    static boolean wheel(double dy) { Minecraft mc = Minecraft.getInstance(); if (!carrying || mc.gui.screen() != null || mc.player == null || !ModItems.isWand(mc.player.getMainHandItem())) return false; CompoundTag t = new CompoundTag(); t.putDouble("by", Math.signum(dy)); ViewScreen.send("lift", t); return true; }
    static void clear() { carrying = false; was = false; gesture = 0; }
}
