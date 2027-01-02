package dev.saga.magic.item;

import com.magicwizard.item.ModItems;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.CustomModelData;

import java.util.*;

/** The Wandmaker's Bench: any wood, one core, three strokes. The strokes are timed on the client and only decide how fine the grain comes out. */
public final class Bench {
    private Bench() {}
    public static final Map<String, Integer> WOODS = new LinkedHashMap<>();
    static { WOODS.put("oak", 0xB08A56); WOODS.put("spruce", 0x6B4A2B); WOODS.put("birch", 0xD9C99A); WOODS.put("jungle", 0xA8764F); WOODS.put("acacia", 0xB05F32); WOODS.put("dark_oak", 0x43301C); WOODS.put("mangrove", 0x7A3532); WOODS.put("cherry", 0xE0A9A2); WOODS.put("pale_oak", 0xDDD5CB); WOODS.put("crimson", 0x7C3A56); WOODS.put("warped", 0x3A8E8C); WOODS.put("bamboo", 0xC7AF4F); WOODS.put("poplar", 0xD8BE8E); }
    private static final Map<Item, Item> CORES = new LinkedHashMap<>();
    static { CORES.put(MagicItems.CORE_UNICORN, ModItems.UNICORN_HAIR_WAND); CORES.put(MagicItems.CORE_DRAGON, ModItems.DRAGON_HEARTSTRING_WAND); CORES.put(MagicItems.CORE_PHOENIX, ModItems.PHOENIX_FEATHER_WAND); }
    /** Three good strokes: the wand of the lore line that casts 2% faster. */
    public static double cooldown(ServerPlayer p) { ItemStack s = p.getMainHandItem(); return Saga.id("bench_wand").equals(s.get(DataComponents.ITEM_MODEL)) && s.getOrDefault(DataComponents.CUSTOM_MODEL_DATA, CustomModelData.EMPTY).getFloat(1) instanceof Float f && f >= 3 ? 0.98 : 1; }
    private static final Map<UUID, BlockPos> OPEN = new HashMap<>();
    /** "oak" for an oak log, stripped log, wood or planks. */
    static String wood(ItemStack s) {
        Identifier id = BuiltInRegistries.ITEM.getKey(s.getItem()); if (!id.getNamespace().equals("minecraft")) return null; String n = id.getPath().replace("stripped_", ""); for (String e : List.of("_log", "_wood", "_stem", "_hyphae", "_planks", "_block")) if (n.endsWith(e)) { String w = n.substring(0, n.length() - e.length()); return WOODS.containsKey(w) ? w : null; } return null;
    }
    /** Our core, or the one of the Wizarding World pack, which is a vanilla item that only looks like one. */
    private static boolean core(ItemStack s, Item ours) { return s.is(ours) || !s.isEmpty() && s.get(DataComponents.ITEM_MODEL) instanceof Identifier m && m.getNamespace().equals("hpww") && BuiltInRegistries.ITEM.getKey(ours).getPath().equals("wand_core_" + m.getPath()); }
    static void open(ServerPlayer p, BlockPos at) {
        OPEN.put(p.getUUID(), at); CompoundTag t = new CompoundTag(); Set<String> w = new LinkedHashSet<>(); int cores = 0, i = 0; for (int k = 0; k < p.getInventory().getContainerSize(); k++) { String x = wood(p.getInventory().getItem(k)); if (x != null) w.add(x); } for (Item c : CORES.keySet()) { if (p.hasInfiniteMaterials() || p.getInventory().contains(x -> core(x, c))) cores |= 1 << i; i++; }
        if (p.hasInfiniteMaterials()) w.addAll(WOODS.keySet()); t.putString("woods", String.join(",", w)); t.putInt("cores", cores); Net.send(p, "bench", t);
    }
    public static ItemStack wand(int core, String wood, int fine) {
        ItemStack s = new ItemStack(List.copyOf(CORES.values()).get(core)); s.set(DataComponents.ITEM_MODEL, Saga.id("bench_wand")); s.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of((float) core, (float) fine), List.of(), List.of(wood), List.of(WOODS.get(wood) | 0xFF000000)));
        s.set(DataComponents.ITEM_NAME, Component.translatable("magic.hogwarts_saga.wand_name", Component.translatable("magic.hogwarts_saga.wood." + wood), Component.translatable("magic.hogwarts_saga.core." + core))); s.set(DataComponents.LORE, new net.minecraft.world.item.component.ItemLore(List.of(Component.translatable("magic.hogwarts_saga.grain." + fine)))); return s;
    }
    static void init() {
        Net.on("make_wand", (p, t) -> {
            BlockPos at = OPEN.get(p.getUUID()); int core = t.getIntOr("core", -1), good = Math.clamp(t.getIntOr("good", 0), 0, 3); String wood = t.getStringOr("wood", ""); if (at == null || !at.closerToCenterThan(p.position(), 8) || !p.level().getBlockState(at).is(MagicBlocks.BENCH) || core < 0 || core > 2 || !WOODS.containsKey(wood)) return;
            Item c = List.copyOf(CORES.keySet()).get(core); int cs = -1, ws = -1; for (int k = 0; k < p.getInventory().getContainerSize(); k++) { ItemStack s = p.getInventory().getItem(k); if (core(s, c)) cs = k; if (wood.equals(wood(s))) ws = k; } if (!p.hasInfiniteMaterials()) { if (cs < 0 || ws < 0) return; p.getInventory().getItem(cs).shrink(1); p.getInventory().getItem(ws).shrink(1); }
            OPEN.remove(p.getUUID()); ItemStack w = wand(core, wood, good); Rewards.deliver(p, w); Fx.burst(p.level(), "sparkle", net.minecraft.world.phys.Vec3.atCenterOf(at).add(0, 0.6, 0), 0xFFFFE9B0, 1.4f); Mag.sound(p.level(), SoundEvents.ENCHANTMENT_TABLE_USE, p.position(), 0.8f, 1.2f); SagaEvents.happened(p, "wand.made"); Saga.advance(p, "spells/bench");
        });
    }
}
