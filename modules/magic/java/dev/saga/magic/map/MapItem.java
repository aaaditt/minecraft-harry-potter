package dev.saga.magic.map;

import dev.saga.magic.Mag;
import dev.saga.magic.item.MagicItems;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** A blank parchment that shows itself only to somebody who points a wand at it. */
public final class MapItem extends MagicItems.Noted {
    public MapItem(Properties p) { super(p); }
    @Override public InteractionResult use(Level l, Player p, InteractionHand h) {
        if (!(p instanceof ServerPlayer sp)) return InteractionResult.SUCCESS; ItemStack s = p.getItemInHand(h); if (p.isShiftKeyDown()) { MagicItems.look(s, 0); Mag.say(sp, "map_wiped"); Mag.sound(sp.level(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.ui.map")), p.position(), 0.9f, 1); return InteractionResult.SUCCESS_SERVER; }
        boolean wand = com.magicwizard.item.ModItems.isWand(p.getItemInHand(h == InteractionHand.MAIN_HAND ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND)); if (!wand && s.getOrDefault(net.minecraft.core.component.DataComponents.CUSTOM_MODEL_DATA, net.minecraft.world.item.component.CustomModelData.EMPTY).getFloat(0) == null) { Mag.say(sp, "map_blank"); return InteractionResult.SUCCESS_SERVER; }
        if (Footprints.open(sp, wand)) MagicItems.look(s, 1); return InteractionResult.SUCCESS_SERVER;
    }
}
