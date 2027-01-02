package dev.saga.bosses.fight;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ClientboundBlockUpdatePacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** The light of a place goes out while a fight darkens. Only the pictures of the clients change: the world keeps its blocks, so nothing can stay dark after a crash. */
final class Gloom {
    private final ServerLevel level; private final List<BlockPos> lights = new ArrayList<>(); private int dark;

    Gloom(ServerLevel l, Vec3 mid, int radius) {
        level = l; BlockPos c = BlockPos.containing(mid);
        for (BlockPos p : BlockPos.betweenClosed(c.offset(-radius, -3, -radius), c.offset(radius, 20, radius))) if (l.isLoaded(p)) { BlockState s = l.getBlockState(p); if (s.getLightEmission() > 0 && out(s) != null) lights.add(p.immutable()); }
        lights.sort(java.util.Comparator.comparingInt(p -> (p.getX() * 31 + p.getY() * 17 + p.getZ() * 7) * 0x9E3779B9 >>> 8));
    }
    /** What a light looks like when it is out; null for lamps that one sees burning, they stay as points in the dark. */
    private static BlockState out(BlockState s) {
        if (s.is(Blocks.LIGHT)) return Blocks.AIR.defaultBlockState();
        var id = BuiltInRegistries.BLOCK.getKey(s.getBlock()); if (!id.getPath().startsWith("lit_")) return null;
        var b = BuiltInRegistries.BLOCK.getOptional(id.withPath(id.getPath().equals("lit_window") ? "leaded_window" : id.getPath().substring(4))).orElse(null); if (b == null) return null;
        BlockState o = b.defaultBlockState(); for (Property<?> p : s.getProperties()) o = copy(s, o, p); return o;
    }
    private static <T extends Comparable<T>> BlockState copy(BlockState from, BlockState to, Property<T> p) { return to.hasProperty(p) && p.getPossibleValues().equals(to.getBlock().getStateDefinition().getProperty(p.getName()).getPossibleValues()) ? to.setValue(p, from.getValue(p)) : to; }

    /** share: 0 as always, 1 all of them out. */
    void share(List<ServerPlayer> who, double share) {
        int n = (int) Math.round(lights.size() * Math.clamp(share, 0, 1));
        for (int i = Math.min(n, dark); i < Math.max(n, dark); i++) { BlockPos p = lights.get(i); BlockState s = level.getBlockState(p), o = i < n ? out(s) : null; var packet = new ClientboundBlockUpdatePacket(p, o != null ? o : s); for (ServerPlayer q : who) if (q.level() == level) q.connection.send(packet); }
        dark = n;
    }
    int size() { return lights.size(); }
}
