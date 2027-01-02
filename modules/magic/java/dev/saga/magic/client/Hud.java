package dev.saga.magic.client;

import com.magicwizard.client.hud.ClientSpells;
import com.magicwizard.entity.BroomEntity;
import com.magicwizard.item.ModItems;
import com.magicwizard.magic.*;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.core.api.client.*;
import dev.saga.magic.broom.Brooms;
import dev.saga.magic.client.ui.*;
import dev.saga.magic.item.CloakItem;
import dev.saga.magic.looks.Looks;
import dev.saga.magic.spell.*;
import net.fabricmc.fabric.api.client.rendering.v1.hud.*;
import net.minecraft.client.*;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Fills HudView from the game, and keeps what the server said last. */
final class Hud {
    private Hud() {}
    static final HudView.State S = new HudView.State(); private static final HudView VIEW = new HudView();
    /** Loadout as sent by the server. */
    static final String[][] SLOTS = new String[3][4]; static final String[] NAMES = {"", "", ""}; static int now; static Set<String> combos = Set.of(), looks = Set.of(); static Map<String, String> worn = Map.of();
    static long wardFrom, wardTill, boltTill, saidAt = -99999; private static String chosen = ""; private static long chosenAt; static float cloak = -1; static long cloakAt;
    /** Needle of Point Me: places, until when, with distance. */
    static List<BlockPos> needle = List.of(); static long needleTill; static boolean distance, trail; static int needleColor = 0xFFFFE9B0;
    private static final Map<String, Integer> FH = Map.ofEntries(Map.entry("flipendo", 1), Map.entry("desmaius", 1), Map.entry("protego", 1), Map.entry("patronus", 1), Map.entry("diffindo", 7), Map.entry("expelliarmus", 8), Map.entry("petrificus_totalus", 8), Map.entry("confringo", 8), Map.entry("incendio", 0));
    static int subject(String id) { Subject s = Ours.SUBJECT.get(id); return s != null ? s.ordinal() : FH.getOrDefault(id, -1); }
    static MagicData magic(LocalPlayer p) { return p.getAttachedOrElse(ModAttachments.MAGIC, MagicData.DEFAULT); }
    static String icon(Spell s) { return s.icon().toString(); }

    static void register() {
        // The loader may start us before The Four Houses. Then its layer is not there yet, and we wait until every mod has started.
        if (!replace()) net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientLifecycleEvents.CLIENT_STARTED.register(mc -> { if (!replace()) HudElementRegistry.addLast(dev.saga.core.api.Saga.id("magic_hud"), Hud::draw); });
    }
    private static boolean replace() { try { HudElementRegistry.replaceElement(com.magicwizard.MagicWizard.id("spell_hud"), old -> Hud::draw); return true; } catch (IllegalArgumentException missing) { return false; } }
    static void loadout(CompoundTag t) { now = Math.clamp(t.getIntOr("now", 0), 0, 2); for (int i = 0; i < 3; i++) { String[] a = t.getStringOr("l" + i, "").split(",", -1); for (int k = 0; k < 4; k++) SLOTS[i][k] = k < a.length ? a[k] : ""; NAMES[i] = t.getStringOr("n" + i, ""); } String n = t.getStringOr("notes", ""); combos = n.isEmpty() ? Set.of() : Set.of(n.split(",")); book(); }
    static void looks(CompoundTag t) { Set<String> own = new HashSet<>(); Map<String, String> w = new HashMap<>(); for (String k : t.keySet()) if (k.startsWith("worn_")) w.put(k.substring(5), t.getStringOr(k, "")); else if (t.getBooleanOr(k, false)) own.add(k); looks = own; worn = w; book(); }
    /** What the spell book shows. */
    static void book() {
        LocalPlayer p = Minecraft.getInstance().player; if (p == null) return; List<BookView.Spell> l = new ArrayList<>(); MagicData d = magic(p);
        for (String id : d.known()) { Spell s = SpellRegistry.byId(id); if (s == null) continue; l.add(new BookView.Spell(id, s.displayName().getString(), net.minecraft.network.chat.Component.translatable("spell.hogwarts_saga." + id + ".desc").getString(), subject(id), Math.max(1, ClientSpells.cooldownTicks(s) / 20), ClientSpells.canCast(p.getMainHandItem(), s) || !ModItems.isWand(p.getMainHandItem()), icon(s))); }
        l.sort(Comparator.comparingInt((BookView.Spell s) -> s.subject() < 0 ? 99 : s.subject()).thenComparing(BookView.Spell::name)); Spell sel = d.selectedSpell();
        BookView.data = new BookView.Data(l, SpellRegistry.count() - SagaSpells.DARK.size(), SLOTS, NAMES, now, sel == null ? "" : sel.id(), combos, Combos.PAIRS, looks, worn, Looks.all().stream().map(Looks.Look::id).toList());
    }
    static void say(String s) { S.say = s; saidAt = System.currentTimeMillis(); }

    private static void draw(GuiGraphicsExtractor g, DeltaTracker dt) {
        Minecraft mc = Minecraft.getInstance(); LocalPlayer p = mc.player; if (ClientSaga.hudHidden() || p == null) return; long t = p.level().getGameTime(), ms = System.currentTimeMillis(); float pt = dt.getGameTimeDeltaPartialTick(false);
        S.slots = List.of(); if (ModItems.isWand(p.getMainHandItem()) && Quidditch.now == null && Animagi.own() == null) {
            MagicData d = magic(p); Spell sel = d.selectedSpell(); List<HudView.Slot> l = new ArrayList<>(); boolean in = false; for (int i = 0; i < 4; i++) { Spell s = SLOTS[now][i] == null || SLOTS[now][i].isEmpty() ? null : SpellRegistry.byId(SLOTS[now][i]); boolean on = s != null && s == sel; in |= on; l.add(slot(p, d, s, on, t, pt)); }
            if (!in && sel != null) l.set(3, slot(p, d, sel, true, t, pt)); S.slots = l; S.disabled = sel != null && ClientSpells.isDisabled(sel); String id = sel == null ? "" : sel.id(); if (!id.equals(chosen)) { chosen = id; chosenAt = ms; S.spell = sel == null ? "" : sel.displayName().getString(); } S.digits = SagaKeys.QUICK.isDown(); S.named = S.digits ? 1 : Math.clamp((2500 - (ms - chosenAt)) / 400f, 0, 1);
            S.ward = wardTill <= t ? 1 : (float) (t - wardFrom) / Math.max(1, wardTill - wardFrom); S.bolt = boltTill <= t ? 1 : 1 - (boltTill - t) / 15f;
        }
        BroomEntity b = BroomView.broom(); if (b != null) { var s = ((Brooms.Flying) b).saga$state(); S.stamina = (float) s.stamina; S.boosting = s.boosting; } else S.stamina = -1;
        S.cloak = cloak >= 0 && ms - cloakAt < 1200 && (cloak < 1 || CloakItem.hidden(p)) ? cloak : -1; S.sayAge = (ms - saidAt) / 1000f; List<HudView.Arrow> arrows = new ArrayList<>(); if (needleTill > t) for (BlockPos a : needle) { Vec3 v = Vec3.atCenterOf(a); arrows.add(arrow(p, v, needleColor, distance ? (int) Math.sqrt(a.distSqr(p.blockPosition())) + " m" : "", pt)); } Quidditch.hud(S, arrows, p, pt); Beams.hud(S, pt); S.arrows = arrows;
        VIEW.draw(new GameCanvas(g, mc.font), g.guiWidth(), g.guiHeight(), S, ms / 1000f);
    }
    private static HudView.Slot slot(LocalPlayer p, MagicData d, Spell s, boolean on, long t, float pt) { if (s == null) return new HudView.Slot(null, 1, true, false); float left = Math.max(0, d.cooldownLeft(s.id(), t) - pt); return new HudView.Slot(icon(s), left <= 0 ? 1 : 1 - left / Math.max(1, ClientSpells.cooldownTicks(s)), ClientSpells.canCast(p.getMainHandItem(), s), on); }
    /** Up = straight ahead; above and below count only when the thing is nearly over or under you. */
    static HudView.Arrow arrow(LocalPlayer p, Vec3 to, int color, String label, float pt) { Vec3 d = to.subtract(p.getEyePosition(pt)); double a = Math.toRadians(p.getViewYRot(pt)), side = -d.x * Math.cos(a) - d.z * Math.sin(a), front = -d.x * Math.sin(a) + d.z * Math.cos(a); return new HudView.Arrow((float) Math.atan2(side, front), color, label); }
    /** Is it in view, about? Then an arrow is only in the way. */
    static boolean inView(LocalPlayer p, Vec3 to, float pt) { return to.subtract(p.getEyePosition(pt)).normalize().dot(p.getViewVector(pt)) > 0.86; }
    static void clear() { cloak = -1; needleTill = 0; saidAt = -99999; wardTill = boltTill = 0; for (String[] a : SLOTS) Arrays.fill(a, ""); }
}
