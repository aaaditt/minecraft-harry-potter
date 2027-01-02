package dev.saga.magic;

import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import dev.saga.core.api.*;
import dev.saga.magic.item.*;
import dev.saga.magic.secret.*;
import dev.saga.magic.shop.Shops;
import net.minecraft.SharedConstants;
import net.minecraft.core.registries.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.*;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.item.*;

import java.io.*;
import java.util.*;

/** Checks that need the game's classes and Fabric, but not a running game. */
public final class MagicProbe {
    static int bad;
    static void check(String what, boolean ok) { System.out.println((ok ? "PASS " : "FAIL ") + what); if (!ok) bad++; }
    interface Try { void go() throws Throwable; }
    static void works(String what, Try t) { try { t.go(); check(what, true); } catch (Throwable e) { e.printStackTrace(System.out); check(what, false); } }
    static JsonObject json(String path) { try (InputStream i = MagicProbe.class.getResourceAsStream("/" + path)) { return i == null ? null : JsonParser.parseReader(new InputStreamReader(i, "UTF-8")).getAsJsonObject(); } catch (Exception e) { return null; } }
    static boolean file(String path) { return MagicProbe.class.getResource("/" + path) != null; }
    static void models(JsonElement e, Set<String> out) { if (e instanceof JsonObject o) { for (var x : o.entrySet()) if (x.getKey().equals("model") && x.getValue().isJsonPrimitive()) out.add(x.getValue().getAsString()); else models(x.getValue(), out); } else if (e instanceof JsonArray a) a.forEach(x -> models(x, out)); }
    /** Null if the model, its parents and its textures are there. */
    static String missing(String id) { Identifier i = Identifier.parse(id); if (!i.getNamespace().equals("hogwarts_saga")) return null; JsonObject m = json("assets/hogwarts_saga/models/" + i.getPath() + ".json"); if (m == null) return "model " + id; if (m.has("textures")) for (var t : m.getAsJsonObject("textures").entrySet()) { if (!t.getValue().isJsonPrimitive()) continue; String s = t.getValue().getAsString(); if (s.startsWith("hogwarts_saga:") && !file("assets/hogwarts_saga/textures/" + s.substring(14) + ".png")) return id + " texture " + s; } return m.has("parent") ? missing(m.get("parent").getAsString()) : null; }

    public static void run() throws Exception {
        SharedConstants.tryDetectVersion(); Bootstrap.bootStrap(); ClassLoader cl = MagicProbe.class.getClassLoader();
        // Fabric calls the entry points of a real start; here only FH's and ours.
        for (var e : net.fabricmc.loader.api.FabricLoader.getInstance().getEntrypointContainers("main", net.fabricmc.api.ModInitializer.class)) { String id = e.getProvider().getMetadata().getId(); if (id.equals("four_houses") || id.startsWith("fabric") || id.equals("geckolib")) works("start of " + id, () -> e.getEntrypoint().onInitialize()); }
        works("server part starts", SagaMagic::init);
        // Loading the target weaves the mixins; a target that does not fit throws.
        for (String cfg : List.of("hogwarts_saga.magic.mixins.json", "hogwarts_saga.magic.client.mixins.json")) { JsonObject c = json(cfg); for (JsonElement n : c.getAsJsonArray(c.has("client") ? "client" : "mixins")) { String name = c.get("package").getAsString() + "." + n.getAsString(); works("mixin " + n.getAsString(), () -> { for (String t : targets(name)) { Class<?> k = Class.forName(t, false, cl); boolean in = Arrays.stream(k.getDeclaredMethods()).anyMatch(m -> m.getName().contains("saga$")); if (!in) throw new IllegalStateException("nothing added to " + t); } }); } }
        JsonObject lang = json("assets/hogwarts_saga/lang/en_us.json"); int items = 0; List<String> no = new ArrayList<>(); File out = new File("items.txt"); try (PrintWriter w = new PrintWriter(out, "UTF-8")) {
            for (Item i : BuiltInRegistries.ITEM) { Identifier id = BuiltInRegistries.ITEM.getKey(i); if (!id.getNamespace().equals("hogwarts_saga") || i.getClass().getName().contains("saga$")) continue; JsonObject def = json("assets/hogwarts_saga/items/" + id.getPath() + ".json"); if (def == null) { no.add("no icon file " + id); continue; } items++; w.println(id.getPath()); Set<String> ms = new HashSet<>(); models(def, ms); for (String m : ms) { String x = missing(m); if (x != null) no.add(x); } if (!lang.has(i.getDescriptionId())) no.add("no name " + id); } }
        no.forEach(System.out::println); check(items + " items: names, models, textures", no.isEmpty() && items > 40);
        List<String> gone = new ArrayList<>(); for (var s : Shops.all()) for (var g : s.goods()) if (g.key().indexOf(58) < 0 && !BuiltInRegistries.ITEM.containsKey(Saga.id(g.key()))) gone.add(g.key()); System.out.println("goods of other modules, absent here: " + gone); gone.remove("portrait"); check("every shop item exists", gone.isEmpty());
        for (String b : List.of("dark_lantern", "house_cup", "owl_post_box", "quidditch_crate", "wandmakers_bench")) { JsonObject d = json("assets/hogwarts_saga/blockstates/" + b + ".json"); Set<String> ms = new HashSet<>(); models(d, ms); String x = d == null || !BuiltInRegistries.BLOCK.containsKey(Saga.id(b)) ? "block" : ms.stream().map(MagicProbe::missing).filter(Objects::nonNull).findFirst().orElse(null); check("block " + b + (x == null ? "" : ": " + x), x == null); }
        for (String s : SagaMagic.SOUNDS) if (!BuiltInRegistries.SOUND_EVENT.containsKey(Saga.id(s)) || !json("assets/hogwarts_saga/sounds.json").has(s)) check("sound " + s, false);
        works("loot tables", () -> { var reg = net.minecraft.data.registries.VanillaRegistries.createWorldLookup(); for (String b : List.of("dark_lantern", "house_cup", "owl_post_box", "quidditch_crate", "wandmakers_bench")) { JsonObject j = json("data/hogwarts_saga/loot_table/blocks/" + b + ".json"); var r = net.minecraft.world.level.storage.loot.LootTable.DIRECT_CODEC.parse(reg.createSerializationContext(JsonOps.INSTANCE), j); r.getOrThrow(); } });
        List<com.magicwizard.spell.Spell> spells = new ArrayList<>(); for (int i = 0; i < com.magicwizard.spell.SpellRegistry.count(); i++) spells.add(com.magicwizard.spell.SpellRegistry.byIndex(i)); int icons = 0; for (var s : spells) { if (!lang.has("spell.hogwarts_saga." + s.id())) check("name of " + s.id(), false); if (file("assets/hogwarts_saga/textures/gui/spell/" + s.id() + ".png")) icons++; } System.out.println("spells registered: " + spells.size() + ", own icons: " + icons); check("spells of design/spells.json", spells.size() >= 57);
        // Duels
        check("a tie stays a tie", dev.saga.magic.duel.Struggle.result(50) == BeamStruggle.Result.DRAW && dev.saga.magic.duel.Struggle.result(55) == BeamStruggle.Result.WON && dev.saga.magic.duel.Struggle.result(45) == BeamStruggle.Result.LOST); check("skill helps at tapping", dev.saga.magic.duel.Struggle.tap(4) > dev.saga.magic.duel.Struggle.tap(0));
        // Patronus: every animal can be somebody's, two players never share one
        Set<String> all = new HashSet<>(); boolean differ = true; for (int m = 0; m <= 4; m++) for (int h = 0; h < 4; h++) for (int c = 0; c < 6; c++) { String a = dev.saga.magic.patronus.Patronuses.pick(m, h, c, Set.of()), b = dev.saga.magic.patronus.Patronuses.pick(m, h, c, Set.of(a)); all.add(a); differ &= !a.equals(b); } check("Patronus: " + all.size() + " of " + dev.saga.magic.patronus.Patronuses.ALL.size() + " can be reached, two players differ", differ && all.size() == dev.saga.magic.patronus.Patronuses.ALL.size());
        try { for (String r : List.of("Renderers", "Marks", "Animagi", "Hud", "BroomView")) Class.forName("dev.saga.magic.client." + r, true, cl); } catch (Throwable e) { e.printStackTrace(System.out); check("client classes load", false); }
        // FH's client half needs a running game; only its HUD layer is put in its place, because ours replaces it.
        // It comes after ours here, the harder order: the layer is taken over once every mod has started.
        works("client part starts before The Four Houses", dev.saga.magic.client.SagaMagicClient::initClient);
        boolean[] kept = {false}; net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry.addLast(com.magicwizard.MagicWizard.id("spell_hud"), (g, t) -> {});
        works("HUD layer taken over late", () -> net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientLifecycleEvents.CLIENT_STARTED.invoker().onClientStarted(null));
        try { net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry.removeElement(Saga.id("magic_hud")); kept[0] = true; } catch (IllegalArgumentException none) { } check("one HUD, not two", !kept[0]);
        System.out.println(bad == 0 ? "ALL PASS" : bad + " FAILED");
    }
    static List<String> targets(String mixin) throws Exception {
        List<String> l = new ArrayList<>(); try (InputStream i = MagicProbe.class.getResourceAsStream("/" + mixin.replace('.', '/') + ".class")) { var n = new org.objectweb.asm.tree.ClassNode(); new org.objectweb.asm.ClassReader(i).accept(n, 0); for (var a : n.invisibleAnnotations) if (a.desc.endsWith("/Mixin;")) for (int k = 0; k < a.values.size(); k += 2) if (a.values.get(k).equals("value")) for (Object t : (List<?>) a.values.get(k + 1)) l.add(((org.objectweb.asm.Type) t).getClassName()); } return l;
    }
}
