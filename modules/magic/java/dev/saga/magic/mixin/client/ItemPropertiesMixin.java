package dev.saga.magic.mixin.client;

import com.mojang.serialization.MapCodec;
import net.minecraft.client.renderer.item.properties.numeric.*;
import net.minecraft.resources.Identifier;
import net.minecraft.util.ExtraCodecs;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** The list of numbers an item definition can ask for. The game has no other way to add one. */
@Mixin(RangeSelectItemModelProperties.class)
public interface ItemPropertiesMixin {
    @Accessor("ID_MAPPER") static ExtraCodecs.LateBoundIdMapper<Identifier, MapCodec<? extends RangeSelectItemModelProperty>> saga$ids() { throw new AssertionError(); }
}
