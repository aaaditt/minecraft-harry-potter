package dev.saga.guide;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.IntConsumer;

/** Conversations, prompts, cards. Each callback runs exactly once, on the server thread, whatever the client does. */
final class DialogueImpl implements Dialogue.Provider {
    private static final class Session { int id; Net.Talk talk; IntConsumer done; boolean sent; }
    private static final class Prompt { int id; Component question; int ticks, until; IntConsumer done; boolean sent; }
    private final Map<UUID, ArrayDeque<Session>> talks = new HashMap<>();
    private final Map<UUID, ArrayDeque<Prompt>> asks = new HashMap<>();
    private final Map<UUID, Map<String, Integer>> cards = new HashMap<>();
    private int next = 1;

    @Override public void open(ServerPlayer p, Entity speaker, Dialogue.Script s, IntConsumer done) {
        s.lines().forEach(l -> SpeechLog.add(p, l));
        if (!ServerPlayNetworking.canSend(p, Net.Talk.TYPE)) { s.lines().forEach(l -> p.sendSystemMessage(l.text())); call(done, 0); return; }
        List<Component> choices = s.choices().size() > 4 ? s.choices().subList(0, 4) : s.choices();
        if (s.lines().isEmpty() && choices.isEmpty()) { call(done, 0); return; }
        Session n = new Session(); n.id = next++; n.done = done;
        n.talk = new Net.Talk(n.id, speaker == null ? -1 : speaker.getId(), List.copyOf(s.lines()), List.copyOf(choices));
        talks.computeIfAbsent(p.getUUID(), k -> new ArrayDeque<>()).add(n);
        pump(p);
    }
    private void pump(ServerPlayer p) {
        var q = talks.get(p.getUUID()); if (q == null) return;
        if (q.isEmpty()) { talks.remove(p.getUUID()); return; }
        Session s = q.peek(); if (s.sent) return; s.sent = true;
        // a small question waits until the conversation is over
        var w = asks.get(p.getUUID()); Prompt a = w == null ? null : w.peek(); if (a != null && a.sent) { a.sent = false; Net.send(p, new Net.Ask(a.id, Component.empty(), 0)); }
        Net.send(p, s.talk);
    }
    void answer(ServerPlayer p, int session, int choice) {
        var q = talks.get(p.getUUID()); Session s = q == null ? null : q.peek();
        if (s == null || s.id != session) return;
        int n = s.talk.choices().size();
        if (n == 0 ? choice != 0 : choice < 0 || choice >= n) return;
        q.poll();
        if (n > 0) SpeechLog.add(p, new Dialogue.Line(p.getDisplayName(), s.talk.choices().get(choice), "neutral"));
        call(s.done, choice); pump(p); pumpAsk(p);
    }

    @Override public void ask(ServerPlayer p, Component question, int seconds, IntConsumer answer) {
        if (!ServerPlayNetworking.canSend(p, Net.Ask.TYPE)) { p.sendSystemMessage(question); call(answer, 0); return; }
        Prompt a = new Prompt(); a.id = next++; a.question = question; a.ticks = Math.clamp(seconds, 3, 300) * 20; a.done = answer;
        asks.computeIfAbsent(p.getUUID(), k -> new ArrayDeque<>()).add(a);
        pumpAsk(p);
    }
    private void pumpAsk(ServerPlayer p) {
        var q = asks.get(p.getUUID()); if (q == null || talks.containsKey(p.getUUID())) return;
        if (q.isEmpty()) { asks.remove(p.getUUID()); return; }
        Prompt a = q.peek(); if (!a.sent) { a.sent = true; a.until = p.level().getServer().getTickCount() + a.ticks; Net.send(p, new Net.Ask(a.id, a.question, a.ticks)); }
    }
    @Override public void withdraw(ServerPlayer p, Component question) {
        var q = asks.get(p.getUUID()); if (q == null) return;
        for (Prompt a : List.copyOf(q)) if (a.question.getString().equals(question.getString()) && q.remove(a)) { if (a.sent) Net.send(p, new Net.Ask(a.id, Component.empty(), 0)); call(a.done, 0); }
        pumpAsk(p);
    }
    void askAnswer(ServerPlayer p, int id, boolean yes) {
        var q = asks.get(p.getUUID()); Prompt a = q == null ? null : q.peek();
        if (a == null || a.id != id || !a.sent) return;
        q.poll(); call(a.done, yes ? 1 : 0); pumpAsk(p);
    }
    /** Every 5 ticks: prompts that ran out. The answer in flight gets half a second of grace. */
    void tick(MinecraftServer server) {
        if (asks.isEmpty()) return;
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            var q = asks.get(p.getUUID()); Prompt a = q == null ? null : q.peek();
            if (a == null || !a.sent || server.getTickCount() < a.until + 10) continue;
            q.poll(); Net.send(p, new Net.Ask(a.id, Component.empty(), 0)); call(a.done, 0); pumpAsk(p);
        }
    }

    @Override public void subtitle(List<ServerPlayer> to, Dialogue.Line line, int ticks) {
        for (ServerPlayer p : to) { SpeechLog.add(p, line); Net.send(p, new Net.Subtitle(line, Math.clamp(ticks, 20, 400))); }
    }
    @Override public void titleCard(List<ServerPlayer> to, int chapter) {
        for (ServerPlayer p : to) if (fresh(p, "chapter" + chapter)) Net.send(p, new Net.Card(chapter, Component.empty(), Component.empty()));
    }
    @Override public void card(List<ServerPlayer> to, Component small, Component large) {
        for (ServerPlayer p : to) if (fresh(p, large.getString())) Net.send(p, new Net.Card(0, small, large));
    }
    /** Story and the guide's own safety net may both ask for the same card: it shows once per half minute. */
    private boolean fresh(ServerPlayer p, String what) {
        int now = p.level().getServer().getTickCount(); var m = cards.computeIfAbsent(p.getUUID(), k -> new HashMap<>());
        m.values().removeIf(t -> now - t > 600);
        return m.putIfAbsent(what, now) == null;
    }
    @Override public void toast(ServerPlayer p, Component title, Component text, String icon) { Net.send(p, new Net.Toast(title, text, icon == null ? "" : icon)); }

    void left(ServerPlayer p) {
        var t = talks.remove(p.getUUID()); if (t != null) for (Session s : List.copyOf(t)) call(s.done, -1);
        var a = asks.remove(p.getUUID()); if (a != null) for (Prompt x : List.copyOf(a)) call(x.done, 0);
        // A callback may have opened something new for the player who is gone.
        var again = talks.remove(p.getUUID()); if (again != null) new ArrayList<>(again).forEach(s -> call(s.done, -1));
        asks.remove(p.getUUID()); cards.remove(p.getUUID());
    }
    void clear() { talks.clear(); asks.clear(); cards.clear(); }

    private static void call(IntConsumer c, int value) {
        try { c.accept(value); } catch (RuntimeException | LinkageError e) { if (Boolean.getBoolean("saga.strict")) throw e; Saga.LOG.error("A dialogue callback failed", e); }
    }
}
