package dev.saga.magic.spell;

import com.magicwizard.item.WandSpells;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.Mag;
import dev.saga.magic.spell.Control.Kind;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.*;
import net.fabricmc.fabric.api.event.player.*;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.registries.Registries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.block.Block;

import java.util.*;

/** All our spells, in the order of design/spells.json. FH stores the selected spell as an index, so new ones are only ever added at the end. */
public final class SagaSpells {
    private SagaSpells() {}
    public static final TagKey<Block> FRAGILE = TagKey.create(Registries.BLOCK, Saga.id("fragile"));
    public static final Set<String> DARK = Set.of("sectumsempra", "crucio", "imperio", "avada_kedavra");
    private static final List<Spell> ALL = List.of(Charms.LUMOS, Charms.WINGARDIUM, Charms.DEPULSO, Charms.ACCIO, Charms.REVELIO, Charms.ALOHOMORA, Charms.COLLOPORTUS, Hexes.SILENCIO, Charms.FINITE, Charms.AGUAMENTI, Charms.GLACIUS, Mend.LUMOS_SOLEM,
            Mend.HERBIVICUS, Conjured.ORCHIDEOUS, Charms.SCOURGIFY, Charms.MUFFLIATO, Charms.ARRESTO, Charms.ASCENDIO, Charms.CARPE, Charms.DISILLUSIONMENT, Charms.APPARATE, Mend.POINT_ME, Mend.REPARO, Hexes.VERA_VERTO, Conjured.DURO, Conjured.GEMINIO,
            Hexes.ENGORGIO, Hexes.REDUCIO, Hexes.BOMBARDA, Hexes.REDUCTO, Hexes.IMPEDIMENTA, Hexes.INCARCEROUS, Hexes.RELASHIO, Hexes.RIDDIKULUS, Hexes.OBLIVIATE, Hexes.LEVICORPUS, Hexes.TARANTALLEGRA, Conjured.SERPENSORTIA, Conjured.PROTEGO_MAXIMA,
            Conjured.PIERTOTUM, Mend.EPISKEY, Mend.VULNERA, Mend.RENNERVATE, Conjured.IMMOBULUS, Conjured.AVIS, Conjured.FLAGRATE, Conjured.SONORUS, Conjured.EVANESCO);
    public static List<Spell> ours() { return ALL; }
    /** FH's own spells and the class that improves them. */
    private static final Map<String, Subject> FH = Map.of("flipendo", Subject.DEFENCE, "diffindo", Subject.TRANSFIGURATION, "expelliarmus", Subject.DUELLING, "desmaius", Subject.DEFENCE, "protego", Subject.DEFENCE, "petrificus_totalus", Subject.DUELLING, "patronus", Subject.DEFENCE, "incendio", Subject.CHARMS, "confringo", Subject.DUELLING);
    /** Null for the dark spells. */
    public static Subject subject(String id) { Subject s = Ours.SUBJECT.get(id); return s != null ? s : FH.get(id); }

    /** What a wand can cast with our spells added; wands that cast everything stay as they are. */
    public static Map<String, WandSpells> onWands(Map<String, WandSpells> now) {
        Map<String, WandSpells> m = new LinkedHashMap<>(now);
        m.replaceAll((w, s) -> { if (s.all()) return s; Set<String> l = new LinkedHashSet<>(s.spells()); for (Spell x : ALL) l.add(x.id()); l.addAll(FH.keySet()); return WandSpells.of(l.toArray(String[]::new)); });
        return Map.copyOf(m);
    }

    public static void init() {
        for (Spell s : ALL) SpellRegistry.register(s);
        com.magicwizard.item.WandData.resetToDefaults();
        Control.init(); Summons.init(); Guards.init(); Hexes.Turned.init(); Conjured.initChat(); FhRanks.init();
        SagaEvents.SPELL_CAST.register(SagaEvents.STATE, (p, id) -> { Combos.cast(p, id); Control.end(p, Kind.SHIMMER); });
        SagaEvents.SPELL_HIT.register(SagaEvents.STATE, (p, id, t, b) -> { if (t != null) { Combos.hit(p, id, t); Control.end(p, Kind.SHIMMER); } });
        ServerLivingEntityEvents.AFTER_DAMAGE.register((e, src, base, taken, blocked) -> { if (src.getEntity() instanceof ServerPlayer p && e != p) Control.end(p, Kind.SHIMMER); });
        UseBlockCallback.EVENT.register((p, l, hand, h) -> !l.isClientSide() && Charms.shut(l, h.getBlockPos(), p.getUUID()) ? InteractionResult.FAIL : InteractionResult.PASS);
        SagaTick.every("magic", "spells", 1, s -> { Control.tick(); Flung.tick(); Lift.tick(); Charms.jets(); Charms.zones(); Hexes.lines(); Hexes.Turned.tick(); Conjured.flocks(); Conjured.wards(); Mend.songs(); FhRanks.tick(); Summons.tick(); for (ServerPlayer p : s.getPlayerList().getPlayers()) { Charms.light(p); Guards.tick(p); } });
        SagaTick.every("magic", "doors", 5, s -> Charms.doors());
        SagaTick.every("magic", "unseen", 10, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) Charms.unseen(p); });
        SagaTick.every("magic", "temporary blocks", 10, TempBlocks::tick);
        ServerLifecycleEvents.SERVER_STARTED.register(TempBlocks::load); ServerLifecycleEvents.SERVER_STOPPING.register(TempBlocks::save);
        net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents.BEFORE.register((l, p, pos, state, be) -> !(l instanceof net.minecraft.server.level.ServerLevel s && TempBlocks.dug(s, pos)));
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> { Lift.clear(); Hexes.clear(); Control.clear(); Summons.clear(); Flung.clear(); Charms.clear(); Conjured.clear(); Mend.clear(); Combos.clear(); FhRanks.clear(); });
        ServerLifecycleEvents.SERVER_STOPPED.register(s -> { TempBlocks.clear(); Guards.clear(); });
        ServerPlayConnectionEvents.JOIN.register((h, sender, s) -> Mag.later(20, () -> Conjured.signs(h.player)));
        ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> forget(h.player));
        dev.saga.magic.Net.on("lift", (p, t) -> Lift.nearer(p, t.getDoubleOr("by", 0)));
    }
    private static void forget(ServerPlayer p) { Lift.release(p); Summons.leave(p); Control.release(p); Charms.forget(p); Conjured.forget(p); Guards.forget(p); }
    public static boolean oppugno(ServerPlayer p) { return Conjured.oppugno(p); }
    public static boolean lit(ServerPlayer p) { return Charms.lit(p); }
    public static boolean carrying(ServerPlayer p) { return Lift.carrying(p); }
    public static void covered(net.minecraft.server.level.ServerLevel l, net.minecraft.core.BlockPos b, net.minecraft.world.entity.Entity shooter) { Conjured.covered(l, b, shooter); }
    public static boolean dismiss(net.minecraft.world.entity.Entity e) { return Summons.dismiss(e); }
}
