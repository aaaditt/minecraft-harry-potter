package dev.saga.guide;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Stage;
import dev.saga.core.api.StoryMode;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The personal pages of the journal. Saved in SagaState.Player.data("guide"): quests, cards, secrets, sketches (lists of ids), pics (who stood beside you).
 * Filled from HAPPENED, so no other module needs to know the journal.
 */
final class JournalData {
    private JournalData() {}
    /** The six moments the mirror keeps, in order. */
    static final List<Stage> PICTURES = List.of(Stage.C1_MIRROR, Stage.C2_FLIGHT, Stage.C3_LIGHTS, Stage.C3_SHORE, Stage.C4_BALL, Stage.C5_CLUB);
    /** Player flag for the picture that was given away in chapter 7: PICTURE_GIVEN + stage id. */
    static final String PICTURE_GIVEN = "picture_given.";
    private static final Map<String, String> LISTS = Map.of("sidequest.", "quests", "card.", "cards", "secret.", "secrets", "sketch.", "sketches");

    private record Node(String id, String parent) {}
    private static final List<Node> TREE = new ArrayList<>();
    static {
        try (var in = JournalData.class.getResourceAsStream("/data/hogwarts_saga/guide/tree.json")) {
            for (JsonElement e : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonArray()) {
                JsonObject o = e.getAsJsonObject(); TREE.add(new Node(o.get("id").getAsString(), o.get("parent").getAsString()));
            }
        } catch (java.io.IOException e) { throw new java.io.UncheckedIOException(e); }
    }

    static void happened(ServerPlayer p, String what) {
        for (var e : LISTS.entrySet()) if (what.startsWith(e.getKey())) {
            SagaState.Player sp = SagaState.get(p).player(p); ListTag l = list(sp.data("guide"), e.getValue()); String id = what.substring(e.getKey().length());
            for (var t : l) if (t.asString().orElse("").equals(id)) return;
            l.add(StringTag.valueOf(id)); sp.setDirty();
        }
    }
    private static ListTag list(CompoundTag t, String key) {
        if (t.get(key) instanceof ListTag l) return l;
        ListTag l = new ListTag(); t.put(key, l); return l;
    }

    /** Notes who was there when the mirror took a picture. */
    static void picture(MinecraftServer server, Stage done) {
        if (!PICTURES.contains(done)) return;
        List<ServerPlayer> party = StoryMode.followers(server);
        for (ServerPlayer p : party) {
            SagaState.Player sp = SagaState.get(p).player(p); CompoundTag pics = SpeechLog.child(sp.data("guide"), "pics");
            if (pics.contains(done.id())) continue;
            CompoundTag c = new CompoundTag();
            List<ServerPlayer> others = party.stream().filter(o -> o != p).sorted(java.util.Comparator.comparingDouble(o -> o.level() == p.level() ? o.distanceToSqr(p) : 1e12)).toList();
            others.stream().findFirst().ifPresent(o -> {                              // the nearest one is drawn, everybody is named
                c.putString("name", String.join(", ", others.stream().map(x -> x.getGameProfile().name()).toList())); c.putString("uuid", o.getStringUUID());
                var h = SagaState.get(o).player(o).house(); if (h != null) c.putString("house", h.id());
            });
            pics.put(done.id(), c); sp.setDirty();
        }
    }

    /** chapter: whose spoken lines to send along; 0 for the current one. */
    static CompoundTag build(ServerPlayer p, int chapter, String trackedQuest) {
        SagaState st = SagaState.get(p); SagaState.Player sp = st.player(p); CompoundTag saved = sp.data("guide"), out = new CompoundTag();
        for (String k : LISTS.values()) out.put(k, list(saved, k).copy());
        CompoundTag pics = new CompoundTag(), known = SpeechLog.child(saved, "pics");
        for (Stage s : PICTURES) {
            if (!sp.rewarded(s.id()) && !known.contains(s.id())) continue;
            CompoundTag c = known.getCompoundOrEmpty(s.id()).copy();
            if (sp.flag(PICTURE_GIVEN + s.id())) c.putBoolean("given", true);
            pics.put(s.id(), c);
        }
        out.put("pics", pics);
        out.putString("tracked", trackedQuest);
        int ch = chapter < 1 || chapter > st.chapter() ? st.chapter() : chapter;
        out.putInt("log_chapter", ch); out.put("log", SpeechLog.list(st, p, ch).copy());
        out.put("next", branches(p));
        ListTag mods = new ListTag(); for (String m : Rematch.MODIFIERS) if (st.flag(Rematch.FLAG + m)) mods.add(StringTag.valueOf(m));
        out.put("mods", mods);
        return out;
    }

    /** Per branch of the advancement tree: how far, and the first step that is open now. */
    private static ListTag branches(ServerPlayer p) {
        var all = p.level().getServer().getAdvancements(); Map<String, CompoundTag> out = new LinkedHashMap<>(); Set<String> done = new java.util.HashSet<>();
        for (Node n : TREE) {
            var a = all.get(Saga.id(n.id)); if (a == null) continue;
            String branch = n.id.substring(0, n.id.indexOf('/'));
            CompoundTag b = out.computeIfAbsent(branch, k -> { CompoundTag t = new CompoundTag(); t.putString("id", k); return t; });
            b.putInt("all", b.getIntOr("all", 0) + 1);
            if (p.getAdvancements().getOrStartProgress(a).isDone()) { done.add(n.id); b.putInt("done", b.getIntOr("done", 0) + 1); }
            else if (!b.contains("next") && (n.parent.isEmpty() || done.contains(n.parent))) b.putString("next", n.id);
        }
        ListTag l = new ListTag(); l.addAll(out.values()); return l;
    }
}
