package dev.saga.forest;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Fx;
import dev.saga.core.api.Markers;
import dev.saga.core.api.Protection;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaEvents;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Skills;
import dev.saga.core.api.Subject;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/** Keeps the one willow standing, and knows its knot and the roots that bar the passage. */
final class Willow {
    private Willow() {}
    static final int FREEZE = 400;
    private static WhompingWillow tree;
    private static final int RUN = 18;
    private static int run = RUN;

    static void init() {
        SagaTick.every("forest", "willow keeper", 20, Willow::keep); SagaTick.every("forest", "willow light", 2, Willow::glide);
        SagaEvents.SPELL_HIT.register((p, spell, target, block) -> { if (block != null && Saga.inHogwarts(p)) spell(p, block); });
        SagaEvents.SPELL_CAST.register((p, spell) -> { if (spell.endsWith("relashio") && tree != null && !tree.isRemoved() && Saga.inHogwarts(p) && p.distanceToSqr(tree) < 15 * 15) tree.flinch(p.level()); });
    }
    private static BlockPos trunk() { return Markers.pos("story.willow_trunk", Anchors.WILLOW); }
    private static BlockPos knot() { return Markers.pos("story.willow_knot", Anchors.WILLOW); }

    private static void keep(MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s); if (l == null || l.players().isEmpty() || !Markers.has("story.willow_trunk")) return;
        if (tree != null && !tree.isRemoved() && tree.level() == l) return;
        BlockPos at = trunk(); if (l.players().stream().noneMatch(p -> p.blockPosition().closerThan(at, 170)) || !l.isLoaded(at) || !l.getBlockState(at).is(Blocks.DARK_OAK_WOOD)) return;       // the wood of the root mound: the map is there
        WhompingWillow w = new WhompingWillow(ForestEntities.WILLOW, l); w.snapTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0, 0);
        if (l.addFreshEntity(w)) { tree = w; if (!inDoorway(l)) close(l); }
    }

    /** Pressed by hand. */
    static void press(ServerPlayer p, BlockPos at) {
        if (!Saga.inHogwarts(p) || !at.equals(knot()) || tree == null || tree.isRemoved()) return;
        freeze(p.level(), FREEZE, true);
    }
    /** From up to 10 blocks a spell will do, once Herbology or Charms is at Adept. */
    private static void spell(ServerPlayer p, BlockPos at) {
        if (tree == null || tree.isRemoved() || !at.closerThan(knot(), 5)) return;
        boolean skilled = Skills.getRank(p, Subject.HERBOLOGY) >= Skills.ADEPT || Skills.getRank(p, Subject.CHARMS) >= Skills.ADEPT;
        if (at.closerThan(knot(), 1.5) && skilled && p.getEyePosition().distanceTo(Vec3.atCenterOf(knot())) <= 10.8) freeze(p.level(), FREEZE, true);
        else if (l(p).getRandom().nextInt(3) == 0) tree.flinch(l(p));
    }
    private static ServerLevel l(ServerPlayer p) { return p.level(); }

    private static void freeze(ServerLevel l, int ticks, boolean told) {
        Vec3 k = Vec3.atCenterOf(knot()); tree.freeze(l, ticks); open(l);
        ForestSounds.play(l, k, ForestSounds.KNOT, SoundSource.BLOCKS, 1, 1); Fx.burst(l, "pulse", k, 0xFFFFD98A, 1.5f); run = 0;
        if (!told) return;
        
        BlockState b = l.getBlockState(knot()); if (b.is(ForestBlocks.WILLOW_KNOT) && !b.getValue(ForestBlocks.LIT)) set(l, knot(), b.setValue(ForestBlocks.LIT, true));      // from now on you can see where to press
        for (ServerPlayer p : l.players()) if (p.distanceToSqr(tree) < 18 * 18 && !p.isSpectator()) { if (!SagaState.get(p).flag("willow_known")) SagaState.get(p).setFlag("willow_known", true); SagaEvents.happened(p, "willow.frozen"); }                                     // whoever drew the blows helped
    }
    /** The pressed knot sends a light along the roots, round the foot of the tree and over the arch, to the way down. */
    private static void glide(MinecraftServer s) {
        if (run >= RUN) return;
        ServerLevel l = Saga.hogwarts(s); var gate = Markers.path("forest.willow_gate"); if (l == null || gate.isEmpty()) { run = RUN; return; }
        Vec3 c = Vec3.atCenterOf(trunk()), from = Vec3.atCenterOf(knot()).subtract(c), to = new Vec3(0, 0, 0); for (BlockPos g : gate) to = to.add(Vec3.atCenterOf(g).subtract(c).scale(1.0 / gate.size()));
        double a = Math.atan2(from.z, from.x), turn = Math.atan2(to.z, to.x) - a; if (turn > Math.PI) turn -= Math.TAU; if (turn < -Math.PI) turn += Math.TAU;
        for (int k = 0; k < 3; k++) {
            double t = Math.min(1, (run + k / 3.0) / (RUN - 1)), r = from.horizontalDistance() + (to.horizontalDistance() + 0.8 - from.horizontalDistance()) * t + 0.5 * Math.sin(t * Math.PI), y = from.y + (0.6 - from.y) * t + 1.6 * Math.sin(t * Math.PI);
            double x = c.x + Math.cos(a + turn * t) * r, z = c.z + Math.sin(a + turn * t) * r; l.sendParticles(AMBER, x, c.y + y, z, 2, 0.08, 0.08, 0.08, 0); if (k == 0) l.sendParticles(ParticleTypes.END_ROD, x, c.y + y, z, 1, 0.05, 0.05, 0.05, 0.005);
        }
        if (++run == RUN) l.sendParticles(AMBER, c.x + to.x, c.y + 0.2, c.z + to.z, 24, 0.9, 0.5, 0.5, 0);
    }
    private static final DustParticleOptions AMBER = new DustParticleOptions(0xFFC766, 1.3f);

    /** Somebody comes up from below: it does not strike at its own roots. */
    static void letOut(ServerLevel l) { if (tree != null && !tree.isRemoved() && !tree.frozen()) freeze(l, 200, false); }

    private static void set(ServerLevel l, BlockPos p, BlockState s) { Protection.bypass(() -> l.setBlock(p, s, Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE)); }
    private static void open(ServerLevel l) { for (BlockPos p : Markers.path("forest.willow_gate")) if (l.getBlockState(p).is(Blocks.MANGROVE_ROOTS)) set(l, p, Blocks.AIR.defaultBlockState()); }
    static void close(ServerLevel l) { for (BlockPos p : Markers.path("forest.willow_gate")) if (l.getBlockState(p).isAir()) set(l, p, Blocks.MANGROVE_ROOTS.defaultBlockState()); }
    /** Roots never grow through a person. */
    static boolean inDoorway(ServerLevel l) {
        for (BlockPos g : Markers.path("forest.willow_gate")) for (ServerPlayer p : l.players()) if (p.getBoundingBox().inflate(0.3).intersects(new net.minecraft.world.phys.AABB(g))) return true;
        return false;
    }
}
