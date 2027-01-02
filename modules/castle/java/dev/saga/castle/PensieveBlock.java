package dev.saga.castle;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Fx;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaState;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.ArrayList;
import java.util.List;

/** A shallow stone basin full of silver light. It gives back the chapters the school has already lived through, a few lines each. */
final class PensieveBlock extends Block {
    private static final VoxelShape SHAPE = box(1, 0, 1, 15, 13, 15);
    private static final int LINES = 3;
    PensieveBlock(Properties p) { super(p); }
    @Override protected VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) { return SHAPE; }
    @Override public void animateTick(BlockState s, Level l, BlockPos p, RandomSource r) {
        if (r.nextInt(4) == 0) l.addParticle(ParticleTypes.END_ROD, p.getX() + 0.3 + r.nextDouble() * 0.4, p.getY() + 0.7, p.getZ() + 0.3 + r.nextDouble() * 0.4, 0, 0.012, 0);
    }
    @Override protected InteractionResult useWithoutItem(BlockState s, Level l, BlockPos pos, Player p, BlockHitResult hit) {
        if (p instanceof ServerPlayer sp) {
            l.playSound(null, pos, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.pensieve")), SoundSource.BLOCKS, 0.9f, 1);
            choose(sp, Math.min(7, SagaState.get(sp).chapter() - 1));
        }
        return InteractionResult.SUCCESS;
    }
    private static Component t(String k, Object... a) { return Component.translatable("castle.hogwarts_saga.pensieve." + k, a); }
    private static Dialogue.Line line(Component c) { return new Dialogue.Line(Component.translatable("block.hogwarts_saga.pensieve"), c, "neutral"); }
    /** Offers the chapters from `newest` downwards, three at a time, then "further back" or "step away". */
    private static void choose(ServerPlayer p, int newest) {
        if (newest < 1) { Dialogue.open(p, null, Dialogue.Script.of(List.of(line(t("empty")))), i -> {}); return; }
        List<Component> c = new ArrayList<>(); int last = Math.max(1, newest - 2);
        for (int n = newest; n >= last; n--) c.add(t("title." + n));
        c.add(t(last > 1 ? "older" : "leave"));
        Dialogue.open(p, null, new Dialogue.Script(List.of(line(t("ask"))), c), i -> {
            if (i < 0 || p.isRemoved() || !p.isAlive()) return;
            if (i <= newest - last) show(p, newest - i); else if (last > 1) choose(p, last - 1);
        });
    }
    private static void show(ServerPlayer p, int chapter) {
        Fx.screen(p, "memory", 120);
        if (Saga.inHogwarts(p)) Fx.sound(p.level(), "vfx.burst.mirror_crack", p.position(), 0.3f, 0.6f);
        List<Dialogue.Line> l = new ArrayList<>(); for (int i = 0; i < LINES; i++) l.add(line(t(chapter + "." + i)));
        Dialogue.open(p, null, Dialogue.Script.of(l), i -> {});
    }
}
