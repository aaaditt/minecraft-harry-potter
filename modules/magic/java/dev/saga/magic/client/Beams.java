package dev.saga.magic.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.saga.magic.client.ui.HudView;
import net.minecraft.client.Minecraft;
import net.minecraft.nbt.CompoundTag;

import java.util.List;

/** Our half of a beam struggle: turns the way of pressing the player chose into a number of presses. */
final class Beams {
    private Beams() {}
    static final int PULSE = 20, WINDOW = 4; private static HudView.Beam now; private static int tick, flash, lastPulse; private static long heard;
    static boolean on() { return now != null; }
    static void hear(CompoundTag t) { if (!t.getBooleanOr("on", false)) { now = null; return; } if (now == null) { now = new HudView.Beam(); tick = 0; lastPulse = -99; String m = System.getProperty("saga.opt.struggle", "tap"); now.mode = List.of("tap", "pulse", "hold").contains(m) ? m : "tap"; } heard = System.currentTimeMillis(); now.balance += (t.getFloatOr("balance", 0.5f) - now.balance) * 0.6f; now.left = t.getIntOr("left", 0); now.ready = t.getIntOr("ready", 0); }
    /** Presses worth sending for one pulse or one tick of holding: together below what a hand can do. */
    static int pulse(int tick, int last) { int off = Math.min(tick % PULSE, PULSE - tick % PULSE); return tick - last < PULSE / 2 ? 0 : off <= WINDOW ? 8 : 1; }
    static void tick(Minecraft mc) {
        if (now == null) return; if (System.currentTimeMillis() - heard > 2000) { now = null; return; } tick++; if (flash > 0) flash--; int clicks = 0; while (mc.options.keyAttack.consumeClick()) clicks++; while (mc.options.keyUse.consumeClick()) clicks++; if (now.ready > 0) return;
        int n = switch (now.mode) { case "tap" -> clicks; case "hold" -> (mc.options.keyUse.isDown() || mc.options.keyAttack.isDown()) && tick % 5 != 0 && tick % 2 == 0 ? 1 : 0; default -> { if (clicks == 0) yield 0; int v = pulse(tick, lastPulse); if (v > 0) lastPulse = tick; if (v > 1) flash = 6; yield v; } };
        if (n > 0) { CompoundTag t = new CompoundTag(); t.putInt("n", n); ViewScreen.send("beam", t); }
    }
    static void hud(HudView.State s, float pt) { s.beam = now; if (now != null) { now.beat = (tick % PULSE + pt) / PULSE; now.good = flash > 0; now.key = Minecraft.getInstance().options.keyUse.getTranslatedKeyMessage().getString(); } }
    static void clear() { now = null; }
}
