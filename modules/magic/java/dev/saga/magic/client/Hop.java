package dev.saga.magic.client;

import com.mojang.serialization.MapCodec;
import dev.saga.core.api.Saga;
import dev.saga.magic.mixin.client.ItemPropertiesMixin;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperty;
import net.minecraft.world.entity.ItemOwner;
import net.minecraft.world.item.ItemStack;

/** hogwarts_saga:hop for item definitions: counts the ticks 0 to 29 again and again, each thing from its own start. Chocolate frogs jump by it. */
record Hop() implements RangeSelectItemModelProperty {
    static final int TICKS = 30; private static final MapCodec<Hop> CODEC = MapCodec.unit(new Hop());
    static void register() { ItemPropertiesMixin.saga$ids().put(Saga.id("hop"), CODEC); }
    static int at(long time, int seed) { return (int) Math.floorMod(time + seed * 7L, (long) TICKS); }
    @Override public float get(ItemStack s, ClientLevel level, ItemOwner owner, int seed) { return level == null ? 0 : at(level.getGameTime(), seed); }
    @Override public MapCodec<Hop> type() { return CODEC; }
}
