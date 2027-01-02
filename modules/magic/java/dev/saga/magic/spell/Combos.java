package dev.saga.magic.spell;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;

import java.util.*;

/** Pairs of spells within three seconds, by one caster or by two. The list also feeds the spell book. */
public final class Combos {
    private Combos() {}
    public static final int WINDOW = 60;
    /** second spell -> first spell. */
    public static final Map<String, String> PAIRS = Map.of("confringo", "wingardium_leviosa", "depulso", "incendio", "diffindo", "petrificus_totalus", "glacius", "aguamenti", "patronus", "lumos");
    private record Cast(String spell, ServerPlayer by, int at) {}
    private record Hit(String spell, ServerPlayer by, int at) {}
    private static final List<Cast> CASTS = new ArrayList<>();
    private static final Map<LivingEntity, Hit> HITS = new HashMap<>();

    static void cast(ServerPlayer p, String spell) { CASTS.removeIf(c -> Mag.now() - c.at > WINDOW); if (PAIRS.containsValue(spell)) CASTS.add(new Cast(spell, p, Mag.now())); }
    static void hit(ServerPlayer p, String spell, LivingEntity t) { HITS.entrySet().removeIf(e -> Mag.now() - e.getValue().at > WINDOW || e.getKey().isRemoved()); if (PAIRS.containsValue(spell)) HITS.put(t, new Hit(spell, p, Mag.now())); }
    /** Did somebody nearby just cast the first half? Uses it up and tells the notes. */
    public static boolean afterCast(ServerPlayer p, String second) {
        String first = PAIRS.get(second);
        for (Cast c : CASTS) if (c.spell.equals(first) && Mag.now() - c.at <= WINDOW && c.by.level() == p.level() && c.by.distanceTo(p) < 12) { CASTS.remove(c); done(p, c.by, second); return true; } return false;
    }
    static boolean afterHit(ServerPlayer p, String second, LivingEntity t) {
        Hit h = HITS.get(t); if (h == null || Mag.now() - h.at > WINDOW || !h.spell.equals(PAIRS.get(second))) return false; HITS.remove(t); done(p, h.by, second); return true;
    }
    private static void done(ServerPlayer p, ServerPlayer first, String second) {
        for (ServerPlayer x : new HashSet<>(List.of(p, first))) { var d = Mag.sub(Mag.data(x), "combos"); if (!d.contains(second)) { d.putBoolean(second, true); Mag.dirty(x); dev.saga.magic.input.Wands.sync(x); } }
        for (ServerPlayer x : first == p ? List.of(p) : List.of(p, first)) { SagaEvents.happened(x, "combo"); Saga.advance(x, "spells/combo"); } Fx.burst(p.level(), "pulse", p.position().add(0, 1, 0), 0xFFFFE9B0, 1.2f);
    }
    /** A Tactician's spell right after a friend's hits harder. */
    public static float power(ServerPlayer p) { return (float) Skills.statFactor(p, "combo", "power"); }
    static void clear() { CASTS.clear(); HITS.clear(); }
}
