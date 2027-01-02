package dev.saga.mastery;

import dev.saga.core.api.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;

/** Shows the direction of the nearest secret nobody has told you about. Astronomy Student and up. */
public class StarChartItem extends Item {
    public StarChartItem(Properties p) { super(p); }
    @Override public InteractionResult use(Level l, Player p, InteractionHand hand) {
        if (!(p instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
        if (Skills.getRank(sp, Subject.ASTRONOMY) < 1) { sp.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.chart.rank")); return InteractionResult.FAIL; }
        if (!Saga.inHogwarts(sp) || !Secrets.point(sp)) { sp.sendSystemMessage(Component.translatable("mastery.hogwarts_saga.chart.none")); return InteractionResult.FAIL; }
        p.getCooldowns().addCooldown(p.getItemInHand(hand), 1200);
        return InteractionResult.SUCCESS;
    }
}
