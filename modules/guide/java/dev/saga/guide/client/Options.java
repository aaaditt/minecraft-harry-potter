package dev.saga.guide.client;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import dev.saga.core.api.Saga;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/**
 * Comfort settings, saved in config/hogwarts_saga.json. Other modules cannot name this class, so each value is also a system property
 * "saga.opt.&lt;name in the file&gt;" that changes at once: Integer.getInteger("saga.opt.camera_shake", 100). Amounts are percent.
 */
public final class Options {
    public int hud_size = 100, subtitle_size = 100, text_speed = 2, camera_roll = 100, camera_shake = 100, fov_change = 100, flashes = 100, blur = 100, particles = 100, dread_screen = 100;
    public boolean waypoint = true, motion = true, tasks_outside = true, jump_scares = true, whispers = true;
    /** tap, pulse or hold. */
    public String struggle = "tap";

    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().create();
    private static Options now = new Options(); private static Path file;
    public static Options get() { return now; }

    public static void load(Path path) {
        file = path;
        try { if (Files.exists(path)) { Options o = GSON.fromJson(Files.readString(path), Options.class); if (o != null) now = o.clean(); } }
        catch (IOException | com.google.gson.JsonParseException e) { Saga.LOG.warn("{} cannot be read, using normal settings", path, e); }
        publish();
    }
    private Options clean() {
        hud_size = Math.clamp(hud_size, 75, 150); subtitle_size = Math.clamp(subtitle_size, 75, 200); text_speed = Math.clamp(text_speed, 0, 3);
        camera_roll = Math.clamp(camera_roll, 0, 100); camera_shake = Math.clamp(camera_shake, 0, 100); fov_change = Math.clamp(fov_change, 0, 100); flashes = Math.clamp(flashes, 0, 100); blur = Math.clamp(blur, 0, 100); particles = Math.clamp(particles, 25, 100); dread_screen = Math.clamp(dread_screen, 0, 100);
        if (struggle == null || !java.util.List.of("tap", "pulse", "hold").contains(struggle)) struggle = "tap";
        return this;
    }
    public static void reset() { now = new Options(); save(); }
    public static void save() {
        now.clean(); publish(); if (file == null) return;
        try {
            // Keys that another module wrote into the same file stay.
            JsonObject o = Files.exists(file) ? readObject() : new JsonObject();
            for (var e : GSON.toJsonTree(now).getAsJsonObject().entrySet()) o.add(e.getKey(), e.getValue());
            Files.createDirectories(file.getParent()); Path tmp = file.resolveSibling(file.getFileName() + ".tmp"); Files.writeString(tmp, GSON.toJson(o)); Files.move(tmp, file, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        } catch (IOException e) { Saga.LOG.warn("Settings could not be saved to {}", file, e); }
    }
    private static JsonObject readObject() throws IOException {
        try { JsonElement e = GSON.fromJson(Files.readString(file), JsonElement.class); return e != null && e.isJsonObject() ? e.getAsJsonObject() : new JsonObject(); } catch (com.google.gson.JsonParseException e) { return new JsonObject(); }
    }
    private static void publish() { for (var e : GSON.toJsonTree(now).getAsJsonObject().entrySet()) System.setProperty("saga.opt." + e.getKey(), e.getValue().getAsString()); }
}
