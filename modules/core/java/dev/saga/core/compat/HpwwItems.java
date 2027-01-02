package dev.saga.core.compat;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import dev.saga.core.api.Saga;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.NbtOps;
import net.minecraft.nbt.TagParser;
import net.minecraft.world.item.ItemStack;

import java.nio.file.Files;
import java.util.ArrayList;
import java.util.List;

/**
 * HPWW's items as stacks, read at runtime from the installed jar: letter, guide, table and cores from its loot tables, the 27 wands from the lines that summon them.
 * Works on client and server alike, because loot tables are not sent to clients.
 */
public final class HpwwItems {
    private HpwwItems() {}
    private static final String[] LOOT = {"items/mail", "items/field_guide", "wand_crafting_table", "cores/unicorn_hair", "cores/dragon_heart_string", "cores/phoenix_feather"};
    private static final String[] WOODS = {"oak", "spruce", "birch", "jungle", "acacia", "dark_oak", "mangrove", "cherry", "pale_oak"}, CORES = {"unicorn_hair", "dragon_heartstring", "phoenix_feather"};
    private static List<String> loot, wands;

    public static List<ItemStack> all(HolderLookup.Provider registries) {
        List<ItemStack> out = new ArrayList<>();
        if (!WheelGuard.INSTALLED) return out;
        if (loot == null) read();
        DynamicOps<JsonElement> json = registries.createSerializationContext(JsonOps.INSTANCE); var nbt = registries.createSerializationContext(NbtOps.INSTANCE);
        for (String s : loot) add(out, ItemStack.CODEC.parse(json, JsonParser.parseString(s)), s);
        for (String s : wands) try { add(out, ItemStack.CODEC.parse(nbt, TagParser.parseCompoundFully(s)), s); } catch (com.mojang.brigadier.exceptions.CommandSyntaxException e) { Saga.LOG.warn("HPWW wand not readable: {}", e.getMessage()); }
        return out;
    }
    private static void add(List<ItemStack> out, com.mojang.serialization.DataResult<ItemStack> r, String source) {
        r.ifSuccess(out::add).ifError(e -> Saga.LOG.warn("HPWW item left out of the creative tab: {} ({})", e.message(), source.substring(0, Math.min(80, source.length()))));
    }

    private static void read() {
        loot = new ArrayList<>(); wands = new ArrayList<>();
        for (String t : LOOT) try {
            JsonObject entry = JsonParser.parseString(file("data/hpww/loot_table/" + t + ".json")).getAsJsonObject().getAsJsonArray("pools").get(0).getAsJsonObject().getAsJsonArray("entries").get(0).getAsJsonObject();
            JsonObject stack = new JsonObject(); stack.addProperty("id", entry.get("name").getAsString()); stack.addProperty("count", 1);
            JsonObject components = new JsonObject();
            for (JsonElement f : entry.getAsJsonArray(entry.has("functions") ? "functions" : "modifier")) if (f.getAsJsonObject().get("components") instanceof JsonObject c) c.entrySet().forEach(e -> components.add(e.getKey(), e.getValue()));
            stack.add("components", components); loot.add(stack.toString());
        } catch (Exception e) { Saga.LOG.warn("HPWW loot table {} not readable: {}", t, e.toString()); }
        for (String w : WOODS) for (String c : CORES) try {
            String item = item(file("data/hpww/function/main/wand_crafting/detect/function/" + w + "/" + c + ".mcfunction"));
            if (item != null) wands.add(item); else Saga.LOG.warn("HPWW function for {} + {} summons no item", w, c);
        } catch (Exception e) { Saga.LOG.warn("HPWW wand {} + {} not found: {}", w, c, e.toString()); }
    }
    private static String file(String path) throws java.io.IOException {
        return Files.readString(FabricLoader.getInstance().getModContainer(WheelGuard.HPWW).orElseThrow().findPath(path).orElseThrow(() -> new java.io.FileNotFoundException(path)));
    }
    /** The compound after "Item:" in "summon item ... {Item:{...}}". */
    static String item(String function) {
        int summon = function.indexOf("summon item "), from = summon < 0 ? -1 : function.indexOf("Item:{", summon);
        if (from < 0) return null;
        from += 5;
        char quote = 0;
        for (int i = from, depth = 0; i < function.length(); i++) {
            char c = function.charAt(i);
            if (quote != 0) { if (c == '\\') i++; else if (c == quote) quote = 0; continue; }
            if (c == '"' || c == '\'') quote = c;
            else if (c == '{') depth++;
            else if (c == '}' && --depth == 0) return function.substring(from, i + 1).replace("swing_animation", "attack_animation");      // renamed in 26.3, as in ServerFunctionLibraryMixin
        }
        return null;
    }
}
