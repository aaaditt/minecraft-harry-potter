package dev.saga.magic.looks;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;

/** Things that only look good. A look is owned for ever; one of each kind can be worn. trophy_ looks stand in the trophy room and need no choice. */
public final class Looks {
    private Looks() {}
    public record Look(String id, String kind, int color) {}
    private static final Map<String, Look> ALL = new LinkedHashMap<>();
    private static void add(String id, int color) { ALL.put(id, new Look(id, id.substring(0, id.indexOf('_')), color)); }
    static {
        add("trim_kitchen", 0xFFD98A3D); add("trim_gems", 0xFF5FC0E0); add("trim_jersey", 0xFFB3202C);
        add("trail_lake", 0xFF3FA7B8); add("trail_steam", 0xFFD8DCE4); add("trail_web", 0xFFB9A7E8); add("trail_cloak", 0xFFC8D2F0);
        add("twigs_gold", 0xFFE0B04A); add("trophy_chess", 0xFFE9DBB8); add("trophy_quidditch", 0xFFE0B04A);
    }
    public static Collection<Look> all() { return ALL.values(); }
    public static boolean exists(String id) { return ALL.containsKey(id); }
    private static CompoundTag own(ServerPlayer p) { return Mag.sub(Mag.data(p), "looks"); }
    public static boolean has(ServerPlayer p, String id) { return own(p).getBooleanOr(id, false); }
    public static String worn(ServerPlayer p, String kind) { String s = own(p).getStringOr("worn_" + kind, ""); return has(p, s) ? s : ""; }
    public static int trail(ServerPlayer p) { Look l = ALL.get(worn(p, "trail")); return l == null ? SpellPalette.of("bolt").main() : l.color; }
    public static void give(ServerPlayer p, String id) {
        Look l = ALL.get(id); if (l == null || has(p, id)) return; own(p).putBoolean(id, true); if (worn(p, l.kind).isEmpty()) own(p).putString("worn_" + l.kind, id); Mag.dirty(p);
        Dialogue.toast(p, Component.translatable("magic.hogwarts_saga.look_new"), Component.translatable("look.hogwarts_saga." + id), "hogwarts_saga:frog_card"); sync(p);
    }
    /** Chooses a look, or takes it off if it is worn already. */
    public static void wear(ServerPlayer p, String id) { Look l = ALL.get(id); if (l == null || !has(p, id)) return; own(p).putString("worn_" + l.kind, worn(p, l.kind).equals(id) ? "-" : id); Mag.dirty(p); sync(p); }
    public static void sync(ServerPlayer p) { CompoundTag t = own(p).copy(); Net.send(p, "looks", t); }
    public static void init() { Net.on("wear", (p, t) -> wear(p, t.getStringOr("id", ""))); net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.JOIN.register((h, s, m) -> Mag.later(20, () -> sync(h.player))); }
}
