package dev.saga.mastery;

import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import net.minecraft.client.renderer.item.*;
import net.minecraft.client.resources.model.cuboid.CuboidModel;
import net.minecraft.client.resources.sounds.*;
import net.minecraft.server.Bootstrap;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;

/** Reads our item definitions, models and sounds.json with the game's own readers (no window, no world) and follows every reference to its file. arg: assets/hogwarts_saga */
public final class AssetCheck {
    static int good, bad; static Path root;
    static void bad(String s) { bad++; System.out.println("PROBLEM " + s); }
    static List<Path> files(String dir) throws IOException { try (Stream<Path> s = Files.walk(root.resolve(dir))) { return s.filter(f -> f.toString().endsWith(".json")).toList(); } }
    static void exists(String ref, String dir, String end, Path from) { if (!ref.startsWith("hogwarts_saga:")) return; if (!Files.exists(root.resolve(dir + "/" + ref.substring(14) + end))) bad(from + " wants " + ref); }
    public static void main(String[] a) throws Exception {
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), true); net.minecraft.SharedConstants.tryDetectVersion(); Bootstrap.bootStrap(); System.setOut(out); root = Path.of(a[0]);
        ItemModels.bootstrap(); net.minecraft.client.color.item.ItemTintSources.bootstrap();
        for (Path p : files("items")) { JsonObject j = JsonParser.parseString(Files.readString(p)).getAsJsonObject(); var r = ClientItem.CODEC.parse(JsonOps.INSTANCE, j); if (r.isError()) bad(p + ": " + r.error().get().message()); else good++; exists(j.getAsJsonObject("model").get("model").getAsString(), "models", ".json", p); }
        for (Path p : files("models")) {
            JsonObject j = JsonParser.parseString(Files.readString(p)).getAsJsonObject(); try (Reader r = Files.newBufferedReader(p)) { CuboidModel.fromStream(r); good++; } catch (RuntimeException e) { bad(p + ": " + e); }
            for (var e : j.getAsJsonObject("textures").entrySet()) exists(e.getValue().getAsString(), "textures", ".png", p);
            if (j.has("elements")) for (JsonElement e : j.getAsJsonArray("elements")) for (String k : List.of("from", "to")) for (JsonElement n : e.getAsJsonObject().getAsJsonArray(k)) if (n.getAsDouble() < -16 || n.getAsDouble() > 32) bad(p + ": box outside -16 to 32");
        }
        Gson gson = new GsonBuilder().registerTypeAdapter(SoundEventRegistration.class, new SoundEventRegistrationSerializer()).create(); JsonObject lang = JsonParser.parseString(Files.readString(root.resolve("lang/en_us.json"))).getAsJsonObject();
        for (var e : JsonParser.parseString(Files.readString(root.resolve("sounds.json"))).getAsJsonObject().entrySet()) { var s = gson.fromJson(e.getValue(), SoundEventRegistration.class); good++; for (var x : s.getSounds()) exists(x.getLocation().toString(), "sounds", ".ogg", root.resolve("sounds.json")); if (!lang.has(s.getSubtitle())) bad("no subtitle " + s.getSubtitle()); if (Things_NAMES.stream().noneMatch(n -> e.getKey().equals("mastery." + n))) bad("nobody plays " + e.getKey()); }
        System.out.println(good + " files read, " + bad + " problems"); System.exit(bad == 0 ? 0 : 1);
    }
    /** As in Things.SOUND_NAMES, read from its source because the class registers itself when touched. */
    static final List<String> Things_NAMES = names();
    private static List<String> names() { try { String s = Files.readString(Path.of("modules/mastery/java/dev/saga/mastery/Things.java")); s = s.substring(s.indexOf("SOUND_NAMES = List.of(") + 22); s = s.substring(0, s.indexOf(");")); return Arrays.stream(s.split(",")).map(x -> x.strip().replace("\"", "")).toList(); } catch (IOException e) { throw new UncheckedIOException(e); } }
}
