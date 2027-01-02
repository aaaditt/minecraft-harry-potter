package dev.saga.guide.client;

import com.magicwizard.network.AbandonQuestPayload;
import com.magicwizard.network.AcceptQuestPayload;
import com.magicwizard.network.ContinueMeetingPayload;
import com.magicwizard.network.OpenDialogPayload;
import com.magicwizard.network.QuestLogPayload;
import com.magicwizard.network.RequestQuestLogPayload;
import com.magicwizard.network.TalkPingPayload;
import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Objectives.Objective;
import dev.saga.core.api.Saga;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.core.api.client.SagaKeys;
import dev.saga.core.api.client.Screens;
import dev.saga.guide.Net;
import dev.saga.guide.client.ui.Canvas;
import dev.saga.guide.client.ui.DialoguePage;
import dev.saga.guide.client.ui.Host;
import dev.saga.guide.client.ui.Hud;
import dev.saga.guide.client.ui.JournalPage;
import dev.saga.guide.client.ui.MenuPage;
import dev.saga.guide.client.ui.Page;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientLifecycleEvents;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.fabricmc.fabric.api.client.rendering.v1.hud.VanillaHudElements;
import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.advancements.AdvancementsScreen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Util;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

public final class SagaGuideClient {
    private SagaGuideClient() {}
    static final String FH_LOG = "key.four_houses.quest_log";
    /** Runs only while the HUD may be seen. */
    private static long clock, last;
    private static float yaw; private static Vec3 eye = Vec3.ZERO;

    public static void initClient() {
        Options.load(FabricLoader.getInstance().getConfigDir().resolve("hogwarts_saga.json"));
        Host.HOLDER[0] = new GameHost();
        Screens.register("menu", a -> show(new MenuPage()));
        Screens.register("journal", a -> show(new JournalPage(a)));
        JournalPage.giveUp = id -> send(new AbandonQuestPayload(id));

        ClientPlayNetworking.registerGlobalReceiver(Net.Goals.TYPE, (p, c) -> { boolean news = !p.list().equals(State.goals); State.goals(p, clock); if (news && !p.list().isEmpty()) play(net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.ui.task")), 1); refresh(MenuPage.class); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Talk.TYPE, (p, c) -> { State.talk = p; if (mayTalk()) talk(); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Subtitle.TYPE, (p, c) -> { State.subtitles.add(new State.Shown<>(p, p.ticks() * 50)); Host.get().narrate(Component.empty().append(p.line().speaker()).append(": ").append(p.line().text())); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Card.TYPE, (p, c) -> State.cards.add(new State.Shown<>(p, p.chapter() > 0 ? Hud.CARD_MS : Hud.SMALL_MS)));
        ClientPlayNetworking.registerGlobalReceiver(Net.Toast.TYPE, (p, c) -> { if (p.icon().endsWith(":quill") && p.text().getString().isEmpty()) State.remembered = clock; else if (State.toasts.size() < 12) State.toasts.add(new State.Shown<>(p, Hud.toastMillis(p.title(), p.text()))); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Ask.TYPE, (p, c) -> { if (p.ticks() > 0) { State.ask = new State.Shown<>(p, p.ticks() * 50); play(net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.ui.ask")), 1); Host.get().narrate(p.question()); } else if (State.ask != null && State.ask.what.id() == p.id()) State.ask = null; });
        ClientPlayNetworking.registerGlobalReceiver(Net.Ping.TYPE, (p, c) -> { State.pings.removeIf(m -> m.ping().name().getString().equals(p.name().getString())); State.pings.add(new State.Mark(p, clock)); play(net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.ui.ping")), 1); });
        ClientPlayNetworking.registerGlobalReceiver(Net.Journal.TYPE, (p, c) -> { State.journal = p.tag(); refresh(Page.class); });
        ClientPlayConnectionEvents.DISCONNECT.register((h, c) -> c.execute(() -> { State.clear(); JournalPage.errands = List.of(); }));
        ClientSaga.onChange(() -> { State.flags(clock); refresh(MenuPage.class); refresh(JournalPage.class); });

        // The Four Houses' talk window and quest log are replaced by ours. After all mods have started, so theirs is registered by then.
        ClientLifecycleEvents.CLIENT_STARTED.register(mc -> {
            ClientPlayNetworking.unregisterGlobalReceiver(OpenDialogPayload.TYPE.id());
            ClientPlayNetworking.registerGlobalReceiver(OpenDialogPayload.TYPE, (p, c) -> show(foreign(p)));
            ClientPlayNetworking.unregisterGlobalReceiver(QuestLogPayload.TYPE.id());
            ClientPlayNetworking.registerGlobalReceiver(QuestLogPayload.TYPE, (p, c) -> { JournalPage.errands = List.copyOf(p.entries()); refresh(JournalPage.class); });
        });

        // While a question is on screen, Y and N answer it, before any other module looks at these keys. A plain ping comes last, so that a
        // match can use the same key for a pass.
        Identifier first = Saga.id("guide_first"), late = Saga.id("guide_last");
        ClientTickEvents.START_CLIENT_TICK.addPhaseOrdering(first, Event.DEFAULT_PHASE); ClientTickEvents.START_CLIENT_TICK.register(first, SagaGuideClient::keys);
        ClientTickEvents.END_CLIENT_TICK.addPhaseOrdering(Event.DEFAULT_PHASE, late); ClientTickEvents.END_CLIENT_TICK.register(late, SagaGuideClient::ping);
        ClientTickEvents.END_CLIENT_TICK.register(mc -> dev.saga.core.api.client.ClientSaga.setSpeaker(mc.gui.screen() instanceof SagaScreen s && s.page instanceof DialoguePage d ? d.speaker() : -1));
        ClientTickEvents.END_CLIENT_TICK.register(mc -> { if (State.talk != null && mc.player != null && mc.gui.screen() == null && mc.gui.overlay() == null) talk(); });

        HudElementRegistry.attachElementBefore(VanillaHudElements.CROSSHAIR, Saga.id("guide_marks"), SagaGuideClient::marks);
        HudElementRegistry.attachElementBefore(VanillaHudElements.CHAT, Saga.id("guide_hud"), SagaGuideClient::hud);
        // Speech and cards also belong to camera scenes; only F1 and a duel hide them.
        HudElementRegistry.attachElementAfter(VanillaHudElements.CHAT, Saga.id("guide_words"), SagaGuideClient::words);
    }

    // ---- input

    private static void keys(Minecraft mc) {
        if (mc.player == null) return;
        KeyMapping log = KeyMapping.get(FH_LOG); boolean free = mc.gui.screen() == null;
        while (log != null && log.consumeClick()) if (free) { show(new JournalPage("")); free = false; }
        while (SagaKeys.MENU.consumeClick()) if (free) { show(new MenuPage()); free = false; }
        var ask = State.ask;
        if (ask != null && ask.from >= 0 && clock - ask.from > ask.millis) ask = State.ask = null;
        if (ask != null && !ClientSaga.hudHidden()) {
            boolean yes = false, no = false; while (SagaKeys.PING.consumeClick()) yes = true; while (SagaKeys.LOADOUT.consumeClick()) no = true;
            if (yes || no) { send(new Net.AskAnswer(ask.what.id(), yes)); State.ask = null; play(SoundEvents.UI_BUTTON_CLICK.value(), 1); }
        }
    }
    private static void ping(Minecraft mc) {
        boolean ping = false; while (SagaKeys.PING.consumeClick()) ping = true;
        if (ping && mc.player != null) send(new Net.Action("ping", ""));
    }

    // ---- drawing

    private static void tickClock(Minecraft mc) {
        long now = Util.getMillis(); if (last == 0 || now - last > 1000) last = now;
        if (!mc.gui.hud.isHidden() && !com.magicwizard.client.hud.DuelClient.isActive()) clock += now - last;
        last = now;
    }
    private static boolean here(Minecraft mc) { return mc.level != null && mc.level.dimension() == Saga.HOGWARTS; }

    private static void marks(GuiGraphicsExtractor g, DeltaTracker dt) {
        if (ClientSaga.hudHidden()) return;
        Minecraft mc = Minecraft.getInstance(); GameCanvas c = new GameCanvas(g);
        if (here(mc) && Options.get().waypoint) {
            Vec3 me = mc.player.position(); int a = State.active(me.x, me.z);
            if (a >= 0) mark(mc, c, State.goals.get(a), false);
            if (State.side != null) mark(mc, c, State.side, true);
        }
        State.pings.removeIf(m -> clock - m.from() > State.PING_MS);
        for (State.Mark m : State.pings) {
            Entity e = m.ping().entity() < 0 ? null : mc.level.getEntity(m.ping().entity());
            Vec3 at = e == null ? m.ping().at() : e.getPosition(dt.getGameTimeDeltaPartialTick(true)).add(0, e.getBbHeight() + 0.4, 0); float[] s = project(mc, c, at);
            if (s != null) Hud.ping(c, s[0], s[1], m.ping(), (int) at.distanceTo(mc.player.position()), clock - m.from());
        }
    }
    private static void mark(Minecraft mc, Canvas c, Objective o, boolean side) {
        if (o.target() == null || State.finished(o)) return;
        Vec3 at = Vec3.atBottomCenterOf(o.target()).add(0, 1.8, 0); float[] s = project(mc, c, at);
        if (s != null) Hud.waypoint(c, s[0], s[1], (int) Math.round(at.distanceTo(mc.player.getEyePosition())), side);
    }
    /** Screen position in GUI pixels, or null if it is behind the camera or outside the picture. */
    private static float[] project(Minecraft mc, Canvas c, Vec3 at) {
        var cam = mc.gameRenderer.mainCamera(); Vec3 d = at.subtract(cam.position()); var f = cam.forwardVector();
        if (d.x * f.x() + d.y * f.y() + d.z * f.z() < 0.1) return null;
        Vec3 n = mc.gameRenderer.projectPointToScreen(at);
        if (Math.abs(n.x) > 0.98 || Math.abs(n.y) > 0.96) return null;
        return new float[]{(float) ((n.x + 1) / 2 * c.w()), (float) ((1 - n.y) / 2 * c.h())};
    }

    private static void hud(GuiGraphicsExtractor g, DeltaTracker dt) {
        if (ClientSaga.hudHidden()) return;
        Minecraft mc = Minecraft.getInstance(); if (mc.gui.hud.getDebugOverlay().showDebugScreen()) return;       // F3 writes in the same corners
        float pt = dt.getGameTimeDeltaPartialTick(true); Vec3 p = mc.player.getPosition(pt); GameCanvas c = new GameCanvas(g);
        if (here(mc) || Options.get().tasks_outside) Hud.objective(c, p.x, p.y, p.z, mc.player.getViewYRot(pt), here(mc), clock); else Hud.noTasks();
        Hud.toast(c, clock); Hud.ask(c, clock);
    }
    private static void words(GuiGraphicsExtractor g, DeltaTracker dt) {
        Minecraft mc = Minecraft.getInstance(); if (mc.player == null) return;
        tickClock(mc); if (ClientSaga.hudHidden()) Hud.noTasks();
        if (mc.gui.hud.isHidden() || com.magicwizard.client.hud.DuelClient.isActive()) return;
        GameCanvas c = new GameCanvas(g); Hud.card(c, clock); if (!(mc.gui.screen() instanceof SagaScreen s && s.page instanceof DialoguePage)) Hud.subtitle(c, clock);
    }

    // ---- screens

    static void show(Page p) { Minecraft.getInstance().gui.setScreen(p == null ? null : new SagaScreen(p)); }
    private static void refresh(Class<? extends Page> kind) { if (Minecraft.getInstance().gui.screen() instanceof SagaScreen s && kind.isInstance(s.page) && !(s.page instanceof DialoguePage)) s.refresh(); }

    /** A chest, the chat or the death screen is not torn away; the conversation opens when it closes. */
    private static boolean mayTalk() { var s = Minecraft.getInstance().gui.screen(); return s == null || s instanceof SagaScreen; }
    /** Opens the waiting conversation. If something closed it (a death screen, another mod), it comes back, because the story waits for the answer. */
    private static void talk() {
        Net.Talk t = State.talk;
        show(new DialoguePage(t.entity(), t.lines(), t.choices(), n -> answer(t.session(), n), () -> answer(t.session(), 0), null));
    }
    private static void answer(int session, int choice) { if (State.talk != null && State.talk.session() == session) State.talk = null; send(new Net.Answer(session, choice)); }

    /** People of The Four Houses talk in the same window. The answers are the packets its own window sends. */
    private static DialoguePage foreign(OpenDialogPayload p) {
        List<Dialogue.Line> lines = new ArrayList<>(); for (String s : p.pages()) lines.add(new Dialogue.Line(p.npcName(), Component.literal(s), "neutral"));
        boolean quest = !p.offerQuestId().isEmpty(), meeting = p.meeting() != OpenDialogPayload.NO_MEETING;
        List<Component> choices = quest ? List.of(tr("dialogue.accept"), tr("dialogue.decline")) : meeting ? List.of(tr("dialogue.follow"), tr("dialogue.decline")) : List.of();
        return new DialoguePage(p.entityId(), lines, choices, n -> {
            if (n != 0 || !quest && !meeting) return;
            if (quest) send(new AcceptQuestPayload(p.entityId(), p.offerQuestId())); else send(new ContinueMeetingPayload(p.entityId()));
        }, () -> {}, p.entityId() < 0 ? null : () -> send(new TalkPingPayload(p.entityId())));
    }
    private static Component tr(String k) { return Component.translatable("guide.hogwarts_saga." + k); }

    static void send(CustomPacketPayload p) { if (Minecraft.getInstance().getConnection() != null && ClientPlayNetworking.canSend(p.type())) ClientPlayNetworking.send(p); }
    private static void play(SoundEvent s, float pitch) { Minecraft.getInstance().getSoundManager().play(SimpleSoundInstance.forUI(s, pitch, 0.6f)); }

    private static final class GameHost implements Host {
        private final Minecraft mc = Minecraft.getInstance();
        @Override public void send(String action, String arg) { SagaGuideClient.send(new Net.Action(action, arg)); if (action.equals("journal")) SagaGuideClient.send(new RequestQuestLogPayload()); }
        @Override public void answer(int session, int choice) { SagaGuideClient.answer(session, choice); }
        @Override public void open(Page p) { show(p); }
        @Override public void refresh() { if (mc.gui.screen() instanceof SagaScreen s) s.refresh(); }
        @Override public void other(String screen, String arg) {
            if (screen.equals("advancements")) { if (mc.getConnection() != null) mc.gui.setScreen(new AdvancementsScreen(mc.getConnection().getAdvancements(), mc.gui.screen())); return; }
            mc.gui.setScreen(null); Screens.open(screen, arg);
        }
        @Override public boolean has(String screen) { return Screens.has(screen); }
        @Override public Component key(String name) { return (name.equals("menu") ? SagaKeys.MENU : name.equals("ping") ? SagaKeys.PING : SagaKeys.LOADOUT).getTranslatedKeyMessage(); }
        @Override public void sound(String id, float pitch) { play(SoundEvent.createVariableRangeEvent(Identifier.parse(id)), pitch); }
        @Override public void narrate(Component text) { mc.getNarrator().saySystemNow(text); }
        @Override public boolean inHogwarts() { return here(mc); }
        @Override public double x() { return mc.player == null ? 0 : mc.player.getX(); }
        @Override public double y() { return mc.player == null ? 64 : mc.player.getY(); }
        @Override public double z() { return mc.player == null ? 0 : mc.player.getZ(); }
        @Override public float yaw() { return mc.player == null ? 0 : mc.player.getYRot(); }
        @Override public Canvas.Face self() { return mc.player == null ? Canvas.Face.NOBODY : new Canvas.Face(mc.player.getStringUUID(), mc.player.getGameProfile().name()); }
        @Override public void saveOptions() { Options.save(); }
    }
}
