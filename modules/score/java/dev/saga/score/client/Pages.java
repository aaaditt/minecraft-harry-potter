package dev.saga.score.client;

import dev.saga.core.api.SagaState;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.score.SagaScore;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;

/** Screens of the saga open and close like books, and house points can be heard. Talk makes no paper sound; the map has its own. */
final class Pages {
    private Pages() {}
    private static Screen last; private static int points = -1;
    static void reset() { last = null; points = -1; }
    /** What a saga screen shows: the class of its "page" or "view", else the class of the screen; "" for all others. */
    private static String kind(Screen s) {
        if (s == null || !s.getClass().getName().startsWith("dev.saga.")) return "";
        for (String f : new String[]{"page", "view"}) try { Object o = s.getClass().getField(f).get(s); if (o != null) return o.getClass().getSimpleName(); } catch (ReflectiveOperationException e) { /* this one has no such part */ }
        return s.getClass().getSimpleName();
    }
    static boolean talking(Minecraft mc) { return kind(mc.gui.screen()).equals("DialoguePage"); }
    private static boolean paper(Screen s) { String k = kind(s); return !k.isEmpty() && !k.equals("DialoguePage") && !k.equals("MapView"); }
    static void tick(Minecraft mc) {
        Screen now = mc.gui.screen();
        if (now != last) { boolean was = paper(last), is = paper(now); if (is && was) play(mc, "ui.page", .5f); else if (is) play(mc, "ui.open", .6f); else if (was) play(mc, "ui.close", .5f); last = now; }
        SagaState.House h = ClientSaga.get().house(); if (mc.level == null || h == null) { points = -1; return; }
        int p = ClientSaga.get().points()[h.ordinal()]; if (points >= 0 && p != points && !ClientSaga.inCinematic()) play(mc, p > points ? "ui.points_up" : "ui.points_down", .45f); points = p;
    }
    private static void play(Minecraft mc, String s, float volume) { mc.getSoundManager().play(SimpleSoundInstance.forUI(SagaScore.sound(s), .97f + mc.level.getRandom().nextFloat() * .06f, volume)); }
}
