package dev.saga.forest;

import dev.saga.core.api.Fx;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Protection;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaState;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** The centaur circle. Three stones turn; behind each of them a tall stone shows the sign it should have. */
final class Stars {
    private Stars() {}
    private static List<BlockPos> stones() { return Markers.has("forest.star_stones") ? Markers.path("forest.star_stones") : List.of(); }
    private static List<BlockPos> clues() { return Markers.has("forest.star_clues") ? Markers.path("forest.star_clues") : List.of(); }
    private static int empty;

    static void turn(ServerLevel l, BlockPos at, BlockState s, ServerPlayer by) {
        s = s.setValue(ForestBlocks.STAR, (s.getValue(ForestBlocks.STAR) + 1) % 4).setValue(ForestBlocks.TURNING, true); set(l, at, s); l.scheduleTick(at, s.getBlock(), 3);
        ForestSounds.play(l, Vec3.atCenterOf(at), ForestSounds.STAR_TURN, SoundSource.BLOCKS, 1, 1);
        List<BlockPos> st = stones(), cl = clues();
        if (l.dimension() != Saga.HOGWARTS || !st.contains(at) || st.size() != cl.size()) return;
        for (int i = 0; i < st.size(); i++) if (sign(l, st.get(i)) != sign(l, cl.get(i))) return;
        for (BlockPos p : st) { set(l, p, l.getBlockState(p).setValue(ForestBlocks.LIT, true)); Vec3 c = Vec3.atCenterOf(p); l.sendParticles(ParticleTypes.END_ROD, c.x, c.y + 2, c.z, 24, 0.1, 1.6, 0.1, 0.02); Fx.beam(l, "thread", c, c.add(0, 60, 0), 0xFF7FB8FF, 100); }
        lines(l, true);
        BlockPos m = Markers.path("secret.centaur_circle").getFirst(); Vec3 mid = Vec3.atBottomCenterOf(m);
        ForestSounds.play(l, mid.add(0, 2, 0), ForestSounds.STAR_SOLVE, SoundSource.BLOCKS, 1, 1); Fx.burst(l, "runes", mid.add(0, 0.2, 0), 0xFF7FB8FF, 4);
        for (ServerPlayer p : l.players()) if (p == by || p.blockPosition().closerThan(m, 16)) Places.found(p, "centaur_circle");
    }
    static void settle(ServerLevel l, BlockPos p, BlockState s) { set(l, p, s.setValue(ForestBlocks.TURNING, false)); }
    private static int sign(ServerLevel l, BlockPos p) { BlockState s = l.getBlockState(p); return s.is(ForestBlocks.STAR_STONE) ? s.getValue(ForestBlocks.STAR) : -1; }
    /** Every 40 ticks. A minute after everybody has gone the stones turn away again, for whoever comes next. */
    static void rest(ServerLevel l) {
        List<BlockPos> st = stones(); if (st.isEmpty() || !l.isLoaded(st.getFirst())) return;
        BlockState f = l.getBlockState(st.getFirst()); if (!f.is(ForestBlocks.STAR_STONE) || !f.getValue(ForestBlocks.LIT)) { empty = 0; return; }
        if (l.players().stream().anyMatch(p -> p.blockPosition().closerThan(st.getFirst(), 40))) { empty = 0; return; }
        if (++empty >= 30) { empty = 0; shuffle(l); }
    }
    /** Somebody who came after the others touches a stone that is already lit: the circle gives them their own turn. */
    static void again(ServerLevel l, BlockPos at, ServerPlayer by) {
        if (l.dimension() != Saga.HOGWARTS || !stones().contains(at) || SagaState.get(by).player(by).flag("forest_centaur_circle")) return;
        shuffle(l); ForestSounds.play(l, Vec3.atCenterOf(at), ForestSounds.STAR_TURN, SoundSource.BLOCKS, 1, 0.7f);
    }
    /** The inlays of the floor shine only while the circle is solved. */
    private static void lines(ServerLevel l, boolean lit) {
        if (Markers.has("forest.star_lines")) for (BlockPos p : Markers.path("forest.star_lines")) { BlockState s = l.getBlockState(p); if (s.is(ForestBlocks.STAR_LINE) && s.getValue(ForestBlocks.LIT) != lit) set(l, p, s.setValue(ForestBlocks.LIT, lit)); }
    }
    private static void shuffle(ServerLevel l) {
        lines(l, false);
        List<BlockPos> st = stones(); if (clues().size() != st.size()) return;
        for (int i = 0; i < st.size(); i++) { int want = sign(l, clues().get(i)); BlockState s = l.getBlockState(st.get(i)); if (want >= 0 && s.is(ForestBlocks.STAR_STONE)) set(l, st.get(i), s.setValue(ForestBlocks.LIT, false).setValue(ForestBlocks.STAR, (want + 1 + l.getRandom().nextInt(3)) % 4)); }
    }
    private static void set(ServerLevel l, BlockPos p, BlockState s) { Protection.bypass(() -> l.setBlock(p, s, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE)); }
}
