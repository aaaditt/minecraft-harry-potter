package dev.saga.creatures;

import dev.saga.core.api.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.minecraft.core.component.DataComponents;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.block.JukeboxBlock;
import net.minecraft.world.level.block.NoteBlock;

/** Everything that reaches the creatures from outside: spells, music, locks, points. */
final class Reactions {
    private Reactions() {}
    static void init() {
        SagaEvents.SPELL_HIT.register((by, spell, target, block) -> { if (target instanceof Creature c && !c.isRemoved()) c.spell(by, spell); });
        SagaEvents.SPELL_CAST.register(Students::cast);
        SagaEvents.POINTS_CHANGED.register((s, house, before, after, why) -> Students.points(house, after - before));
        UseBlockCallback.EVENT.register((p, l, hand, hit) -> {
            if (!(p instanceof ServerPlayer sp) || hand != InteractionHand.MAIN_HAND || p.isSpectator()) return InteractionResult.PASS; var s = l.getBlockState(hit.getBlockPos());
            if (harp(s) || harp(l.getBlockState(hit.getBlockPos().below()))) { if (Harp.play(sp, harp(s) ? hit.getBlockPos() : hit.getBlockPos().below())) Fluffy.lull(sp, null); return InteractionResult.SUCCESS_SERVER; }
            if (s.getBlock() instanceof NoteBlock) Fluffy.lull(sp, null); else if (s.getBlock() instanceof JukeboxBlock && p.getItemInHand(hand).has(DataComponents.JUKEBOX_PLAYABLE)) Fluffy.lull(sp, hit.getBlockPos());
            else if (p.isShiftKeyDown() && p.getItemInHand(hand).isEmpty() && lockable(s) && Bowtruckle.pick(sp, hit.getBlockPos())) return InteractionResult.SUCCESS;
            return InteractionResult.PASS;
        });
        UseItemCallback.EVENT.register((p, l, hand) -> { if (p instanceof ServerPlayer sp && p.getItemInHand(hand).has(DataComponents.INSTRUMENT)) Fluffy.lull(sp, null); return InteractionResult.PASS; });
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> { Residents.clear(); Harp.PLAYING.clear(); });
        SagaTick.every("creatures", "harp", 3, s -> Harp.tick());
    }
    /** The harp that stands in the third-floor corridor (castle's model; above it an unseen block). */
    private static boolean harp(net.minecraft.world.level.block.state.BlockState s) { return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).equals(Saga.id("harp")); }
    /** Whoever touches it plays a slow run of ten notes, one harp once at a time. */
    private static final class Harp {
        static final java.util.Map<net.minecraft.core.BlockPos, Object[]> PLAYING = new java.util.HashMap<>(); private static final int[] RUN = {0, 4, 7, 12, 16, 12, 19, 16, 12, 7};
        static boolean play(ServerPlayer p, net.minecraft.core.BlockPos at) { return PLAYING.putIfAbsent(at.immutable(), new Object[]{p.level(), new int[1]}) == null; }
        static void tick() {
            PLAYING.entrySet().removeIf(e -> { var l = (net.minecraft.server.level.ServerLevel) e.getValue()[0]; int[] n = (int[]) e.getValue()[1]; var b = e.getKey(); l.playSound(null, b, net.minecraft.sounds.SoundEvents.NOTE_BLOCK_HARP.value(), net.minecraft.sounds.SoundSource.RECORDS, 1.4f, (float) Math.pow(2, (RUN[n[0]] - 10) / 12.0));
                l.sendParticles(net.minecraft.core.particles.ParticleTypes.NOTE, b.getX() + .5, b.getY() + 1.7, b.getZ() + .5, 0, RUN[n[0]] / 24.0, 0, 0, 1); return ++n[0] >= RUN.length; });
        }
    }
    private static boolean lockable(net.minecraft.world.level.block.state.BlockState s) { var b = s.getBlock(); return b instanceof net.minecraft.world.level.block.DoorBlock || b instanceof net.minecraft.world.level.block.TrapDoorBlock || b instanceof net.minecraft.world.level.block.ChestBlock || b instanceof net.minecraft.world.level.block.BarrelBlock || b instanceof net.minecraft.world.level.block.FenceGateBlock; }
}
