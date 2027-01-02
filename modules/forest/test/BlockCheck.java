import com.google.gson.*;
import com.mojang.serialization.JsonOps;
import dev.saga.forest.*;
import net.minecraft.SharedConstants;
import net.minecraft.core.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.nbt.*;
import net.minecraft.resources.*;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.level.storage.loot.LootTable;

import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;

/** Registers the module's blocks, items, sounds and entity types for real and compares the map, block states, models, loot, texts and sounds with them. Argument: the forest module's folder. */
public class BlockCheck {
    static int bad; static final Set<String> SEEN = new HashSet<>();
    static void fail(String s) { if (SEEN.add(s)) { bad++; System.out.println("FAIL " + s); } }
    static JsonObject json(Path p) throws Exception { return JsonParser.parseString(Files.readString(p)).getAsJsonObject(); }
    /** The game froze its registries in bootStrap; open them again as Fabric does. */
    static void thaw(Registry<?> r) throws Exception { var f = MappedRegistry.class.getDeclaredField("frozen"); f.setAccessible(true); f.set(r, false); var h = MappedRegistry.class.getDeclaredField("unregisteredIntrusiveHolders"); h.setAccessible(true); if (r != BuiltInRegistries.SOUND_EVENT) h.set(r, new IdentityHashMap<>()); }
    static <T extends Comparable<T>> String name(BlockState s, Property<T> p) { return p.getName(s.getValue(p)); }
    static List<Path> files(Path d, String end) throws Exception { try (Stream<Path> s = Files.walk(d)) { return s.filter(p -> p.toString().endsWith(end)).sorted().toList(); } }

    public static void main(String[] a) throws Exception {
        SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
        for (Registry<?> r : List.of(BuiltInRegistries.BLOCK, BuiltInRegistries.ITEM, BuiltInRegistries.SOUND_EVENT, BuiltInRegistries.ENTITY_TYPE)) thaw(r);
        for (String c : new String[]{"ForestSounds", "ForestBlocks", "ForestEntities"}) { var m = Class.forName("dev.saga.forest." + c).getDeclaredMethod("init"); m.setAccessible(true); m.invoke(null); }
        for (String c : new String[]{"WhompingWillow", "WildCar", "Willow", "Passage", "Places", "Stars", "Car"}) Class.forName("dev.saga.forest." + c);
        Path root = Path.of(a[0]), as = root.resolve("assets/hogwarts_saga"), da = root.resolve("data/hogwarts_saga"); JsonObject lang = json(as.resolve("lang/en_us.json"));

        Map<String, Block> ours = new TreeMap<>(); BuiltInRegistries.BLOCK.forEach(b -> { var id = BuiltInRegistries.BLOCK.getKey(b); if (id.getNamespace().equals("hogwarts_saga")) ours.put(id.getPath(), b); });
        int states = 0;
        for (var e : ours.entrySet()) {
            if (!lang.has("block.hogwarts_saga." + e.getKey())) fail("no name for " + e.getKey());
            Path f = as.resolve("blockstates/" + e.getKey() + ".json"); if (!Files.exists(f)) { fail("no blockstates for " + e.getKey()); continue; }
            JsonObject v = json(f).getAsJsonObject("variants"); if (v == null) { fail(e.getKey() + " has no variants"); continue; }
            for (BlockState s : e.getValue().getStateDefinition().getPossibleStates()) {
                states++; int n = 0; s.getShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO); s.getLightEmission();
                for (var k : v.entrySet()) if (k.getKey().isEmpty() || Arrays.stream(k.getKey().split(",")).allMatch(q -> { String[] x = q.split("="); Property<?> p = e.getValue().getStateDefinition().getProperty(x[0]); if (p == null || p.getValue(x[1]).isEmpty()) { fail(e.getKey() + ": unknown variant " + q); return false; } return name(s, p).equals(x[1]); })) {
                    n++; for (JsonElement m : k.getValue().isJsonArray() ? k.getValue().getAsJsonArray() : List.of(k.getValue())) { String id = m.getAsJsonObject().get("model").getAsString(); if (id.startsWith("hogwarts_saga:") && !Files.exists(as.resolve("models/" + id.substring(14) + ".json"))) fail("no model " + id); }
                }
                if (n != 1) fail(s + " matches " + n + " variants");
            }
        }
        int used = 0;
        for (Path p : files(da.resolve("structure/forest"), ".nbt")) for (Tag t : NbtIo.readCompressed(p, NbtAccounter.unlimitedHeap()).getListOrEmpty("palette")) {
            CompoundTag c = (CompoundTag) t; String id = c.getStringOr("id", ""); if (!id.startsWith("hogwarts_saga:")) continue;
            Block b = ours.get(id.substring(14)); if (b == null) { fail("the map uses " + id + ", which does not exist"); continue; }
            used++; CompoundTag q = c.getCompoundOrEmpty("properties"); for (String k : q.keySet()) { Property<?> pr = b.getStateDefinition().getProperty(k); if (pr == null || pr.getValue(q.getStringOr(k, "?")).isEmpty()) fail(id + " has no " + k + "=" + q.getStringOr(k, "?") + " (" + p.getFileName() + ")"); }
        }
        // data files with the game's own codecs
        var ops = VanillaRegistries.createWorldLookup().createSerializationContext(JsonOps.INSTANCE); int loot = 0;
        for (Path p : files(da.resolve("loot_table"), ".json")) { loot++; LootTable.DIRECT_CODEC.parse(ops, json(p)).ifError(x -> fail(p.getFileName() + ": " + x.message())); }
        DamageType.DIRECT_CODEC.parse(ops, json(da.resolve("damage_type/willow.json"))).ifError(x -> fail("damage type: " + x.message()));
        // sounds
        JsonObject snd = json(as.resolve("sounds.json")); int sounds = 0;
        for (Identifier id : BuiltInRegistries.SOUND_EVENT.keySet()) if (id.getNamespace().equals("hogwarts_saga")) { sounds++; if (!snd.has(id.getPath())) fail("no sound " + id); }
        for (var e : snd.entrySet()) { JsonObject o = e.getValue().getAsJsonObject(); if (!lang.has(o.get("subtitle").getAsString())) fail("no subtitle for " + e.getKey()); for (JsonElement s : o.getAsJsonArray("sounds")) if (!Files.exists(as.resolve("sounds/" + s.getAsJsonObject().get("name").getAsString().substring(14) + ".ogg"))) fail("no file for " + e.getKey()); }
        System.out.println(ours.size() + " blocks with " + states + " states, " + used + " uses in the map, " + loot + " loot tables, " + sounds + " sounds: " + (bad == 0 ? "all match" : bad + " faults")); System.exit(bad == 0 ? 0 : 1);
    }
}
