package dev.saga.core.world;

import com.mojang.serialization.Codec;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerChunkEvents;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.chunk.LevelChunk;

import java.util.ArrayList;
import java.util.List;

/**
 * Paints the biome boxes of the map lists into each chunk of Hogwarts when it loads, before a player sees it. The chunk remembers which list it was painted with,
 * so a later version repaints. Works on the chunk directly: no command, no game rule, no size limit.
 */
final class Biomes {
    private Biomes() {}
    private static final AttachmentType<Integer> PAINTED = AttachmentRegistry.createPersistent(Saga.id("biomes"), Codec.INT);
    static void init() { ServerChunkEvents.CHUNK_LOAD.register((level, chunk, fresh) -> { if (level.dimension() == Saga.HOGWARTS) paint(level, chunk); }); }

    private record Painted(MapIndex.Box box, Holder<Biome> biome) {}
    private static void paint(ServerLevel level, LevelChunk chunk) {
        List<MapIndex.Box> boxes = MapIndex.boxes(); int version = boxes.hashCode() | 1;
        if (chunk.getAttachedOrElse(PAINTED, 0) == version) return;
        var registry = level.registryAccess().lookupOrThrow(Registries.BIOME); List<Painted> here = new ArrayList<>();
        for (MapIndex.Box b : boxes) if (b.touches(chunk.getPos())) {
            var h = registry.get(ResourceKey.create(Registries.BIOME, b.biome()));
            if (h.isPresent()) here.add(new Painted(b, h.get())); else Saga.LOG.error("Unknown biome {} in a map list", b.biome());
        }
        if (!here.isEmpty()) {
            Holder<Biome> base = registry.getOrThrow(ResourceKey.create(Registries.BIOME, Saga.id("grounds")));
            chunk.fillBiomesFromNoise((qx, qy, qz) -> {
                int x = QuartPos.toBlock(qx) + 2, y = QuartPos.toBlock(qy) + 2, z = QuartPos.toBlock(qz) + 2;
                for (int i = here.size() - 1; i >= 0; i--) if (here.get(i).box().contains(x, y, z)) return here.get(i).biome();
                return base;
            });
        }
        chunk.setAttached(PAINTED, version); chunk.markUnsaved();
    }
}
