package dev.saga.magic.input;

import com.magicwizard.duel.DuelService;
import com.magicwizard.item.*;
import com.magicwizard.magic.*;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.broom.Brooms;
import dev.saga.magic.spell.*;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.*;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.*;

import java.util.*;

/** The wand inputs besides FH's "use": bolt, ward, quick slots, loadouts, sidestep. */
public final class Wands {
    private Wands() {}
    public static final int BOLT_TICKS = 15, SLOTS = 4; public static final double BOLT_RANGE = 24;
    public static final List<String> LOADOUTS = List.of("duel", "explore", "friend");
    private static final Map<UUID, Integer> BOLT = new HashMap<>(), STEP = new HashMap<>(), CHARGE = new HashMap<>(); private static final Set<UUID> QUICK = new HashSet<>();

    public static boolean quick(ServerPlayer p) { return QUICK.contains(p.getUUID()); }
    /** Master of Transfiguration: Bombarda has two charges. True for the first of the two. */
    public static boolean firstCharge(ServerPlayer p, int full) { int last = CHARGE.getOrDefault(p.getUUID(), -99999); if (Mag.now() - last > full) { CHARGE.put(p.getUUID(), Mag.now()); return true; } CHARGE.put(p.getUUID(), -99999); return false; }
    private static boolean busy(ServerPlayer p) { return p.isSpectator() || !p.isAlive() || p.isSleeping() || DuelService.isDueling(p) || BeamStruggle.active(p) || dev.saga.magic.animagus.Animagus.is(p); }
    private static boolean allowed(ServerPlayer p, SagaEvents.WandInput in, String id) { return SagaEvents.ALLOW_CAST.invoker().on(p, in, id, p.isShiftKeyDown()) == SagaEvents.Answer.PASS; }

    public static void ward(ServerPlayer p) {
        if (busy(p) || !Mag.wand(p) || !allowed(p, SagaEvents.WandInput.WARD, "ward")) return;
        if (Guards.ward(p)) { CompoundTag t = new CompoundTag(); t.putInt("ticks", Guards.WARD_COOLDOWN); Net.send(p, "ward", t); }
    }
    static void bolt(ServerPlayer p) {
        if (busy(p) || !Mag.wand(p) || Mag.now() < BOLT.getOrDefault(p.getUUID(), 0) || Control.has(p, Control.Kind.SILENCE)) return;
        if (com.magicwizard.zone.Zones.spellBlocked(p.level(), p.blockPosition(), Mag.spell("flipendo")) != null) return;
        BOLT.put(p.getUUID(), Mag.now() + BOLT_TICKS - 1); if (!allowed(p, SagaEvents.WandInput.BOLT, "bolt")) return;
        ServerLevel l = p.level(); Vec3 eye = p.getEyePosition(), look = p.getLookAngle(); BlockHitResult wall = Mag.aim(p, BOLT_RANGE, false); double reach = wall.getLocation().distanceTo(eye); Vec3 end = eye.add(look.scale(reach));
        LivingEntity hit = null; double best = reach; Vec3 at = wall.getLocation();
        for (LivingEntity e : Mag.near(l, eye.add(look.scale(reach / 2)), reach / 2 + 3, e -> e != p && e.isPickable() && e.broadcastToPlayer(p) && e != p.getVehicle())) { var c = e.getBoundingBox().inflate(0.25).clip(eye, end); if (e.getBoundingBox().contains(eye)) c = Optional.of(eye); if (c.isPresent() && c.get().distanceTo(eye) <= best) { best = c.get().distanceTo(eye); hit = e; at = c.get(); } }
        int color = dev.saga.magic.looks.Looks.trail(p); Fx.burst(l, "cast.bolt", Mag.tip(p), color, 1); Fx.beam(l, "spell", Mag.tip(p), at, color, 5); final LivingEntity t = hit;
        if (t != null) { if (SpellRules.canAffect(p, t, Mag.spell("flipendo")) && !Mag.friend(t, p)) Mag.hurt(l, t, p, 2 * Combos.power(p)); Fx.burst(l, "hit.bolt", at, color, 1); SagaEvents.SPELL_HIT.invoker().on(p, "bolt", t, null); }
        else if (wall.getType() == HitResult.Type.BLOCK) { Fx.burst(l, "hit.bolt", at, color, 1); BlockPos b = wall.getBlockPos(); SagaEvents.SPELL_HIT.invoker().on(p, "bolt", null, b); }
        p.swing(net.minecraft.world.InteractionHand.MAIN_HAND, net.minecraft.world.item.component.SwingAnimation.DEFAULT, true);
    }
    static void step(ServerPlayer p, float side, float front) {
        int r = Mag.rank(p, Subject.DUELLING); if (busy(p) || Mag.now() < STEP.getOrDefault(p.getUUID(), 0)) return;
        if (p.isPassenger()) { if (Brooms.roll(p, side)) STEP.put(p.getUUID(), Mag.now() + 60); return; }
        if (r < 1) { Mag.say(p, "sidestep_locked"); return; } if (!p.onGround() || Control.has(p, Control.Kind.ROOT)) return;
        Vec3 f = Mag.flat(p.getLookAngle()), s = new Vec3(-f.z, 0, f.x), d = s.scale(side).add(f.scale(front)); if (d.lengthSqr() < 0.01) d = f.scale(-1); int wait = (int) (80 * Skills.statFactor(p, "sidestep", "cooldown"));
        STEP.put(p.getUUID(), Mag.now() + wait); Guards.immune(p, 6); Mag.setMotion(p, d.normalize().scale(0.95).add(0, 0.12, 0)); Fx.burst(p.level(), "feather_light", p.position().add(0, 0.6, 0), 0xFFD9D4E8, 0.8f);
        CompoundTag t = new CompoundTag(); t.putInt("ticks", wait); Net.send(p, "step", t);
    }

    // ---- loadouts
    public static CompoundTag slots(ServerPlayer p) { return Mag.sub(Mag.data(p), "loadouts"); }
    private static int current(ServerPlayer p) { return Math.clamp(slots(p).getIntOr("now", 0), 0, LOADOUTS.size() - 1); }
    private static String[] read(ServerPlayer p, int n) { String[] a = new String[SLOTS]; String[] s = slots(p).getStringOr(LOADOUTS.get(n), "").split(",", -1); for (int i = 0; i < SLOTS; i++) a[i] = i < s.length && Mag.knows(p, s[i]) ? s[i] : ""; return a; }
    private static void write(ServerPlayer p, int n, String[] a) { slots(p).putString(LOADOUTS.get(n), String.join(",", a)); Mag.dirty(p); }
    public static void sync(ServerPlayer p) {
        CompoundTag t = new CompoundTag(); t.putInt("now", current(p)); for (int i = 0; i < LOADOUTS.size(); i++) { t.putString("l" + i, String.join(",", read(p, i))); t.putString("n" + i, slots(p).getStringOr("name" + i, "")); } t.putString("notes", String.join(",", Mag.sub(Mag.data(p), "combos").keySet())); Net.send(p, "loadout", t);
    }
    /** Fills free places: fighting spells go to "duel", the rest to "explore", what helps others to "friend". */
    static void learned(ServerPlayer p, String id) {
        int n = switch (Kinds.of(id)) { case FIGHT -> 0; case FRIEND -> 2; default -> 1; }; for (int k : new int[]{n, 0}) { String[] a = read(p, k); if (Arrays.asList(a).contains(id)) break; boolean put = false; for (int i = 0; i < SLOTS && !put; i++) if (a[i].isEmpty()) { a[i] = id; put = true; } if (put) { write(p, k, a); break; } } sync(p);
    }
    private static void select(ServerPlayer p, String id) { Spell s = Mag.spell(id); MagicData d = p.getAttachedOrCreate(ModAttachments.MAGIC); if (s != null && d.knows(id) && !SpellRules.isDisabled(s)) p.setAttached(ModAttachments.MAGIC, d.withSelected(SpellRegistry.indexOf(id))); }
    /** Fighting spells first, in a sensible order: what the prompt before a boss offers. */
    public static void suggest(ServerPlayer p) {
        String[] a = new String[SLOTS]; Arrays.fill(a, ""); int n = 0; for (String s : List.of("protego", "desmaius", "confringo", "reducto", "expelliarmus", "episkey", "incendio", "glacius", "petrificus_totalus", "flipendo", "diffindo", "depulso", "wingardium_leviosa")) if (n < SLOTS && Mag.knows(p, s)) a[n++] = s; if (n == 0) return; write(p, 0, a); slots(p).putInt("now", 0); select(p, a[0]); sync(p);
    }

    public static void init() {
        Net.on("bolt", (p, t) -> bolt(p));
        Net.on("step", (p, t) -> step(p, Math.clamp(t.getFloatOr("side", 0), -1, 1), Math.clamp(t.getFloatOr("front", 0), -1, 1)));
        Net.on("quick", (p, t) -> {
            int i = t.getIntOr("slot", -1); String[] a = read(p, current(p));
            if (i < 0) { Spell now = Mag.magic(p).selectedSpell(); int at = now == null ? -1 : Arrays.asList(a).indexOf(now.id()); for (int k = 1; k <= SLOTS; k++) { String s = a[Math.floorMod(at + k, SLOTS)]; if (!s.isEmpty()) { select(p, s); break; } } return; }
            if (i >= SLOTS || a[i].isEmpty() || !Mag.wand(p) || busy(p)) return; select(p, a[i]); QUICK.add(p.getUUID()); try { MagicManager.castSelected(p); } finally { QUICK.remove(p.getUUID()); }
        });
        Net.on("next_loadout", (p, t) -> { slots(p).putInt("now", (current(p) + 1) % LOADOUTS.size()); Mag.dirty(p); String[] a = read(p, current(p)); for (String s : a) if (!s.isEmpty()) { select(p, s); break; } sync(p); });
        Net.on("set_slot", (p, t) -> { int n = t.getIntOr("loadout", 0), i = t.getIntOr("slot", 0); String id = t.getStringOr("spell", ""); if (n < 0 || n >= LOADOUTS.size() || i < 0 || i >= SLOTS || !id.isEmpty() && !Mag.knows(p, id)) return; String[] a = read(p, n); for (int k = 0; k < SLOTS; k++) if (!id.isEmpty() && a[k].equals(id)) a[k] = a[i]; a[i] = id; write(p, n, a); sync(p); });
        Net.on("use_loadout", (p, t) -> { int n = t.getIntOr("loadout", 0); if (n >= 0 && n < LOADOUTS.size()) { slots(p).putInt("now", n); Mag.dirty(p); sync(p); } });
        Net.on("name_loadout", (p, t) -> { int n = t.getIntOr("loadout", 0); String s = net.minecraft.util.StringUtil.filterText(t.getStringOr("name", "")).strip(); if (n >= 0 && n < LOADOUTS.size()) { slots(p).putString("name" + n, s.substring(0, Math.min(16, s.length()))); Mag.dirty(p); sync(p); } });
        Net.on("select", (p, t) -> select(p, t.getStringOr("spell", "")));
        Net.on("suggest", (p, t) -> suggest(p));
        ServerPlayConnectionEvents.JOIN.register((h, sender, s) -> Mag.later(20, () -> { if (!h.player.isRemoved()) { known(h.player); sync(h.player); } }));
        ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { UUID u = h.player.getUUID(); BOLT.remove(u); STEP.remove(u); CHARGE.remove(u); KNOWN.remove(u); });
        SagaTick.every("magic", "learned spells", 10, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) known(p); });
    }
    /** Another world counts its spells and its ticks anew. */
    public static void clear() { BOLT.clear(); STEP.clear(); CHARGE.clear(); QUICK.clear(); KNOWN.clear(); }
    private static final Map<UUID, Integer> KNOWN = new HashMap<>();
    /** Spells arrive in many ways (FH scrolls, lessons, commands); comparing the list catches all of them. */
    public static void known(ServerPlayer p) {
        List<String> now = Mag.magic(p).known(); if (KNOWN.getOrDefault(p.getUUID(), -1) == now.size()) return; KNOWN.put(p.getUUID(), now.size());
        CompoundTag seen = Mag.sub(Mag.data(p), "learned"); int mark = seen.size();
        for (String id : now) if (!seen.contains(id)) { seen.putBoolean(id, true); learned(p, id); SagaEvents.SPELL_LEARNED.invoker().on(p, id); }
        if (seen.size() != mark) Mag.dirty(p);
        int n = (int) now.stream().filter(i -> !SagaSpells.DARK.contains(i) && Mag.spell(i) != null).count(), all = SpellRegistry.count() - SagaSpells.DARK.size();
        if (n >= 5) Saga.advance(p, "spells/root"); if (n >= 10) Saga.advance(p, "spells/ten"); if (n >= 20) Saga.advance(p, "spells/twenty"); if (n >= 35) Saga.advance(p, "spells/thirty_five"); if (n >= all) Saga.advance(p, "spells/all");
    }
    /** What a spell is for; decides the loadout it goes to. */
    public enum Kinds { FIGHT, FRIEND, OTHER;
        private static final Set<String> A = Set.of("flipendo", "diffindo", "expelliarmus", "desmaius", "protego", "petrificus_totalus", "patronus", "incendio", "confringo", "sectumsempra", "crucio", "imperio", "avada_kedavra", "glacius", "reducto", "bombarda", "impedimenta", "incarcerous", "levicorpus", "tarantallegra", "silencio", "serpensortia", "avis", "depulso", "duro", "riddikulus", "lumos_solem", "immobulus"), B = Set.of("episkey", "vulnera_sanentur", "rennervate", "relashio", "protego_maxima", "finite_incantatem", "muffliato", "orchideous", "sonorus", "flagrate", "engorgio", "reducio");
        public static Kinds of(String id) { return A.contains(id) ? FIGHT : B.contains(id) ? FRIEND : OTHER; } }
}
