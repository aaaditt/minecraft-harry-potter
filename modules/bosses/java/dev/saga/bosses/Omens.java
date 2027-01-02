package dev.saga.bosses;

import dev.saga.core.api.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.RandomSource;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * Before he comes back he is already there: seldom, in dark places, one player sees a tall figure at the end of a corridor, and at the second look there is nobody.
 * It cannot hurt, it takes no space and only that one player sees it. A client that has "Sudden scares" off ignores it.
 */
final class Omens {
    private Omens() {}
    /** Ticks between two for one player at least, and how likely one is at every try (one try in ten seconds): on average one in 25 minutes. */
    private static final int REST = 20 * 60 * 10, EVERY = 200; private static final double CHANCE = 1 / 90.0;
    private static final Map<UUID, Integer> LAST = new HashMap<>(); private static final RandomSource RANDOM = RandomSource.create();
    static void init() { SagaTick.every("bosses", "omens", EVERY, Omens::tick); }
    static boolean time(Stage s) { return s.ordinal() >= Stage.C4_MAZE.ordinal() && s.ordinal() < Stage.C7_FINAL.ordinal() && !s.mood.equals("white") && !s.mood.equals("truce") && !s.verb.equals("boss"); }
    private static void tick(MinecraftServer s) {
        if (!time(SagaState.get(s).stage())) return; ServerLevel l = Saga.hogwarts(s); if (l == null) return; int now = s.getTickCount();
        for (ServerPlayer p : l.players()) { if (p.isSpectator() || !p.isAlive() || Bosses.fightOf(p) != null || now - LAST.computeIfAbsent(p.getUUID(), u -> now - REST / 2) < REST || l.getMaxLocalRawBrightness(p.blockPosition()) > 11 || RANDOM.nextDouble() > CHANCE) continue; LAST.put(p.getUUID(), now); Fx.screen(p, "omen", 160); return; }
    }
}
