package dev.saga.core.api;

import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.function.Supplier;

/** Contents of the one "Hogwarts Saga" creative tab, in section order. Suppliers run when the tab is built. */
public final class Creative {
    private Creative() {}
    public enum Section { STORY, WANDS, SCROLLS, BROOMS, RELICS, POTIONS, PLANTS, CREATURES, COINS, CLOTHES, FURNITURE, HPWW, ADMIN }
    private static final Map<Section, List<Supplier<ItemStack>>> ITEMS = new EnumMap<>(Section.class);
    public static void add(Section s, Supplier<ItemStack> stack) { ITEMS.computeIfAbsent(s, k -> new ArrayList<>()).add(stack); }
    public static void add(Section s, ItemLike item) { add(s, () -> new ItemStack(item)); }
    public static List<ItemStack> build() {
        List<ItemStack> out = new ArrayList<>();
        for (Section s : Section.values()) for (ItemStack st : build(s)) if (out.stream().noneMatch(o -> ItemStack.isSameItemSameComponents(o, st))) out.add(st);
        return out;
    }
    public static List<ItemStack> build(Section s) { return ITEMS.getOrDefault(s, List.of()).stream().map(Supplier::get).filter(st -> !st.isEmpty()).toList(); }
}
