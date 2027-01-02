package dev.saga.magic.secret;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;

/** The board below the fluffy corridor: mate in three. */
final class Chess {
    private Chess() {}
    private static final Map<UUID, Endgame> GAMES = new HashMap<>();
    static void open(ServerPlayer p) { GAMES.put(p.getUUID(), new Endgame()); send(p, "your_move"); }
    private static void send(ServerPlayer p, String say) { Endgame g = GAMES.get(p.getUUID()); CompoundTag t = new CompoundTag(); t.putIntArray("board", new int[]{g.king, g.r1, g.r2, g.black}); t.putInt("moves", g.moves); t.putString("say", say); Net.send(p, "chess", t); }
    static void move(ServerPlayer p, CompoundTag t) {
        Endgame g = GAMES.get(p.getUUID()); if (g == null) return; int a = t.getIntOr("from", -1), b = t.getIntOr("to", -1); if (!g.legal(a, b)) { send(p, "not_that"); return; }
        g.play(a, b); Mag.sound(p.level(), "magic.chess", p.position(), 0.8f, 1); if (g.mate()) { send(p, "mate"); GAMES.remove(p.getUUID()); Mag.sound(p.level(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.chess_smash")), p.position(), 0.9f, 1); Secrets.find(p, "giant_chess"); return; }
        if (g.moves >= 3 || g.replies().isEmpty()) { GAMES.put(p.getUUID(), new Endgame()); send(p, g.replies().isEmpty() ? "stalemate" : "again"); return; } g.answer(3 - g.moves); send(p, g.r1 < 0 || g.r2 < 0 ? "lost_rook" : "your_move");
    }
}
