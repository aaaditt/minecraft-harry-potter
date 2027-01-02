package dev.saga.mastery;

import dev.saga.core.api.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Mandrake or snare seed: throw it. */
public class PlantItem extends Item {
    private final boolean snare;
    public PlantItem(Properties p, boolean snare) { super(p); this.snare = snare; }
    @Override public InteractionResult use(Level l, Player p, InteractionHand hand) {
        ItemStack s = p.getItemInHand(hand);
        if (!(l instanceof ServerLevel sl) || !(p instanceof ServerPlayer sp)) return InteractionResult.SUCCESS;
        if (!SagaEvents.ALLOW_DRINK.invoker().on(sp, s)) return InteractionResult.FAIL;
        Projectile.spawnProjectileFromRotation(ThrownPlant::new, sl, s.copyWithCount(1), p, 0, 1.1f, 0.6f);
        Sessions.play(sl, "mastery.whoosh", p.position(), 0.8f, 1);
        p.getCooldowns().addCooldown(s, snare ? 600 : 40); s.consume(1, p);
        return InteractionResult.SUCCESS;
    }
}
