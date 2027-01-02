package dev.saga.core.api;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

import java.util.List;
import java.util.function.IntConsumer;

/** Dialogue, title cards and toasts. guide draws them. */
public final class Dialogue {
    private Dialogue() {}
    /** One line. mood: "neutral", "warm", "stern", "afraid", "cold" (cold = Voldemort's lettering). */
    public record Line(Component speaker, Component text, String mood) {}
    /** Lines (at most 4 before control returns), then optional choices (at most 4). */
    public record Script(List<Line> lines, List<Component> choices) {
        public static Script of(List<Line> lines) { return new Script(lines, List.of()); }
    }
    public interface Provider {
        void open(ServerPlayer p, Entity speaker, Script s, IntConsumer done);
        void subtitle(List<ServerPlayer> to, Line line, int ticks);
        void titleCard(List<ServerPlayer> to, int chapter);
        void card(List<ServerPlayer> to, Component small, Component large);
        void toast(ServerPlayer p, Component title, Component text, String icon);
        void ask(ServerPlayer p, Component question, int seconds, IntConsumer answer);
        default void withdraw(ServerPlayer p, Component question) {}
    }
    private static Provider impl = new Provider() {
        public void open(ServerPlayer p, Entity e, Script s, IntConsumer done) { s.lines().forEach(l -> p.sendSystemMessage(l.text())); done.accept(0); }
        public void subtitle(List<ServerPlayer> to, Line l, int t) { to.forEach(p -> p.sendSystemMessage(l.text())); }
        public void titleCard(List<ServerPlayer> to, int c) {}
        public void card(List<ServerPlayer> to, Component s, Component l) { to.forEach(p -> p.sendSystemMessage(l)); }
        public void toast(ServerPlayer p, Component t, Component x, String i) { p.sendSystemMessage(t); }
        public void ask(ServerPlayer p, Component q, int s, IntConsumer a) { a.accept(1); }
    };
    public static void provide(Provider p) { impl = p; }
    /** done receives the chosen index, 0 if there were no choices, -1 if the player left. It is called exactly once. */
    public static void open(ServerPlayer p, Entity speaker, Script s, IntConsumer done) { impl.open(p, speaker, s, done); }
    /** Spoken over play without taking control. */
    public static void subtitle(List<ServerPlayer> to, Line line, int ticks) { impl.subtitle(to, line, ticks); }
    public static void titleCard(List<ServerPlayer> to, int chapter) { impl.titleCard(to, chapter); }
    /** Same style for a relic, your Patronus, a rank or a stage whose real title was hidden until now. */
    public static void card(List<ServerPlayer> to, Component small, Component large) { impl.card(to, small, large); }
    public static void toast(ServerPlayer p, Component title, Component text, String iconItem) { impl.toast(p, title, text, iconItem); }
    /** Small yes/no prompt that does not stop play. 1 = yes, 0 = no or timeout. */
    public static void ask(ServerPlayer p, Component question, int seconds, IntConsumer answer) { impl.ask(p, question, seconds, answer); }
    /** This prompt has become pointless: it goes away and counts as no. Nothing happens if it is not there any more. */
    public static void withdraw(ServerPlayer p, Component question) { impl.withdraw(p, question); }
}
