package dev.saga.story.client;

import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import net.minecraft.client.renderer.item.*;
import net.minecraft.client.resources.model.cuboid.CuboidModel;
import net.minecraft.client.resources.sounds.*;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;

/** Item definitions, models and sounds read by the game's own readers, every reference followed to its file, every subtitle to its text, every prop name of the scripts to a model. args: assets/hogwarts_saga, java folder */
public final class AssetCheck {
    static int good, bad; static Path root;
    static void bad(String s) { bad++; System.out.println("PROBLEM " + s); }
    static List<Path> files(String dir) throws IOException { try (Stream<Path> s = Files.walk(root.resolve(dir))) { return s.filter(f -> f.toString().endsWith(".json")).toList(); } }
    static JsonObject json(Path p) throws IOException { return JsonParser.parseString(Files.readString(p)).getAsJsonObject(); }
    static void exists(String ref, String dir, String end, Object from) { if (ref.startsWith("hogwarts_saga:") && !Files.exists(root.resolve(dir + "/" + ref.substring(14) + end))) bad(from + " wants " + ref); }
    static void models(JsonElement e, Path p) { if (e instanceof JsonArray a) a.forEach(x -> models(x, p)); else if (e instanceof JsonObject o) for (var x : o.entrySet()) if (x.getKey().equals("model") && x.getValue().isJsonPrimitive()) exists(x.getValue().getAsString(), "models", ".json", p); else models(x.getValue(), p); }
    public static void main(String[] a) throws Exception {
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), true); net.minecraft.SharedConstants.tryDetectVersion(); net.minecraft.server.Bootstrap.bootStrap(); System.setOut(out); root = Path.of(a[0]);
        ItemModels.bootstrap(); net.minecraft.client.color.item.ItemTintSources.bootstrap(); net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperties.bootstrap();
        for (Path p : files("items")) { var r = ClientItem.CODEC.parse(JsonOps.INSTANCE, json(p)); if (r.isError()) bad(p + ": " + r.error().get().message()); else good++; models(json(p), p); }
        for (Path p : files("blockstates")) { models(json(p), p); good++; }
        for (Path p : files("models")) {
            try (Reader r = Files.newBufferedReader(p)) { CuboidModel.fromStream(r); good++; } catch (RuntimeException e) { bad(p + ": " + e); }
            for (var e : json(p).getAsJsonObject("textures").entrySet()) exists(e.getValue().getAsString(), "textures", ".png", p);
        }
        Gson gson = new GsonBuilder().registerTypeAdapter(SoundEventRegistration.class, new SoundEventRegistrationSerializer()).create(); JsonObject lang = json(root.resolve("lang/en_us.json"));
        for (var e : json(root.resolve("sounds.json")).entrySet()) { var s = gson.fromJson(e.getValue(), SoundEventRegistration.class); good++; for (var x : s.getSounds()) exists(x.getLocation().toString(), "sounds", ".ogg", e.getKey()); if (!lang.has(s.getSubtitle())) bad("no text " + s.getSubtitle()); }
        for (String m : a[1].split(",")) {
            m = m.trim(); if (!dev.saga.story.server.Props.known(m)) { bad("server/Props does not know how this stands: " + m); continue; } var k = dev.saga.story.server.Props.kind(m);
            if (k == dev.saga.story.server.Props.Kind.LIGHT || k == dev.saga.story.server.Props.Kind.ALIVE && !m.equals("toad") || m.contains(":") && !m.endsWith("relic_cup")) continue; String n = m.substring(m.indexOf(':') + 1); if (!Files.exists(root.resolve("items/story/" + n + ".json"))) bad("no model for the prop " + m); else good++;
        }
        System.out.println(good + " assets read, " + bad + " problems"); System.exit(bad == 0 ? 0 : 1);
    }
}
