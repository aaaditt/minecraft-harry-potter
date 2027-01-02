package dev.saga.core.world;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import dev.saga.core.api.Saga;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.datafix.DataFixTypes;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.saveddata.SavedDataType;

import java.util.HashMap;
import java.util.Map;

/** How far the map is: checksum of every placed piece, and the block at which the current one stopped. */
final class MapData extends SavedData {
    private static final Codec<MapData> CODEC = RecordCodecBuilder.create(i -> i.group(Codec.BOOL.fieldOf("started").forGetter(d -> d.started), Codec.unboundedMap(Codec.STRING, Codec.LONG).fieldOf("placed").forGetter(d -> d.placed),
            Codec.STRING.optionalFieldOf("piece", "").forGetter(d -> d.piece), Codec.INT.optionalFieldOf("block", 0).forGetter(d -> d.block),
            Codec.LONG.listOf().optionalFieldOf("redo", java.util.List.of()).forGetter(d -> java.util.List.copyOf(d.redo))).apply(i, MapData::new));
    private static final SavedDataType<MapData> TYPE = new SavedDataType<>(Saga.id("map"), () -> new MapData(false, Map.of(), "", 0, java.util.List.of()), CODEC, DataFixTypes.SAVED_DATA_COMMAND_STORAGE);
    boolean started;
    final Map<String, Long> placed;
    String piece; int block;
    /** Columns that were built once and are built again, because a later version changed them. */
    final java.util.Set<Long> redo;
    private MapData(boolean started, Map<String, Long> placed, String piece, int block, java.util.List<Long> redo) { this.redo = new java.util.HashSet<>(redo); this.started = started; this.placed = new HashMap<>(placed); this.piece = piece; this.block = block; }
    static MapData of(MinecraftServer s) { return s.getDataStorage().computeIfAbsent(TYPE); }
}
