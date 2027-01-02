package dev.saga.core;

import com.magicwizard.item.ModItems;
import com.magicwizard.item.SpellScrollItem;
import com.magicwizard.potion.PotionRecipes;
import com.magicwizard.spell.SpellRegistry;
import dev.saga.core.api.Creative;
import dev.saga.core.api.Creative.Section;
import dev.saga.core.api.Saga;
import dev.saga.core.compat.HpwwItems;
import net.fabricmc.fabric.api.creativetab.v1.FabricCreativeModeTab;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SpawnEggItem;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/** One tab with every usable item of the three mods. Ours are announced by their modules, FH's and HPWW's are read from the mods themselves. */
public final class CreativeTab {
    private CreativeTab() {}
    static void init() {
        fourHouses();
        Registry.register(BuiltInRegistries.CREATIVE_MODE_TAB, Saga.id("main"), FabricCreativeModeTab.builder().title(Component.translatable("itemGroup.hogwarts_saga")).icon(() -> new ItemStack(CoreItems.LETTER))
                .displayItems((params, out) -> { for (ItemStack s : contents(params.holders())) out.accept(s); }).build());
    }
    private static void fourHouses() {
        Creative.add(Section.STORY, ModItems.WIZARD_BOOK); Creative.add(Section.STORY, ModItems.SORTING_HAT);
        for (Item w : List.of(ModItems.UNICORN_HAIR_WAND, ModItems.DRAGON_HEARTSTRING_WAND, ModItems.PHOENIX_FEATHER_WAND, ModItems.ELDER_WAND, ModItems.VOLDEMORT_WAND)) Creative.add(Section.WANDS, w);
        ModItems.BROOMS.values().forEach(b -> Creative.add(Section.BROOMS, b));
        for (Item r : List.of(ModItems.GODRIC_SWORD, ModItems.SLYTHERIN_LOCKET, ModItems.HUFFLEPUFF_CUP, ModItems.RAVENCLAW_DIADEM, ModItems.TROLL_CLUB)) Creative.add(Section.RELICS, r);
        Creative.add(Section.POTIONS, ModItems.CAULDRON);
        for (Item c : List.of(ModItems.GALLEON, ModItems.SICKLE, ModItems.KNUT)) Creative.add(Section.COINS, c);
        for (Item a : List.of(ModItems.HOGWARTS_BADGE, ModItems.CREATOR_CENTER, ModItems.ZONE_QUILL)) Creative.add(Section.ADMIN, a);
    }
    /** In section order, without doubles. Scrolls and potions are asked for now, because modules add spells and recipes later than this class starts. */
    public static List<ItemStack> contents(net.minecraft.core.HolderLookup.Provider registries) {
        List<ItemStack> late = new ArrayList<>();
        for (int i = 0; i < SpellRegistry.count(); i++) late.add(SpellScrollItem.create(SpellRegistry.byIndex(i)));
        int scrolls = late.size();
        PotionRecipes.all().forEach(r -> late.add(r.createStack()));
        List<ItemStack> hpww = HpwwItems.all(registries), eggs = new ArrayList<>(), rest = new ArrayList<>(), own = Creative.build();
        Set<Item> named = new LinkedHashSet<>(); own.forEach(s -> named.add(s.getItem())); late.forEach(s -> named.add(s.getItem()));
        // whatever is left of the two mods, so that nothing can be missing: spawn eggs, and items added by later versions
        for (Item i : BuiltInRegistries.ITEM) {
            String ns = BuiltInRegistries.ITEM.getKey(i).getNamespace();
            if ((ns.equals("four_houses") || ns.equals(Saga.MOD_ID)) && !named.contains(i)) (i instanceof SpawnEggItem ? eggs : rest).add(new ItemStack(i));
        }
        List<ItemStack> out = new ArrayList<>();
        for (Section s : Section.values()) {
            switch (s) {
                case SCROLLS -> out.addAll(late.subList(0, scrolls));
                case CREATURES -> out.addAll(eggs);
                case HPWW -> { out.addAll(rest); out.addAll(hpww); }
                default -> {}
            }
            out.addAll(Creative.build(s));
            if (s == Section.POTIONS) out.addAll(late.subList(scrolls, late.size()));
        }
        List<ItemStack> once = new ArrayList<>();
        for (ItemStack s : out) if (!s.isEmpty() && once.stream().noneMatch(o -> ItemStack.isSameItemSameComponents(o, s))) once.add(s.copyWithCount(1));
        return once;
    }
}
