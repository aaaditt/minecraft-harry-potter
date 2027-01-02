package dev.saga.core.world;

import dev.saga.core.api.Saga;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.Identifier;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

import java.io.ByteArrayInputStream;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/** One map piece in compact arrays: 4 bytes a block. Read on a worker thread. */
final class Piece {
    record Living(Vec3 pos, BlockPos block, CompoundTag tag) {}
    record Data(int block, CompoundTag tag) {}
    final BlockState[] palette;
    /** x | z << 4 | y << 8 | palette << 16 when the palette fits; positions are relative to the corner. */
    final short[] pos; final short[] state;
    final List<Data> data = new ArrayList<>(); final List<Living> living = new ArrayList<>();

    private Piece(int blocks, int states) { pos = new short[blocks]; state = new short[blocks]; palette = new BlockState[states]; }
    int x(int i) { return pos[i] & 15; } int z(int i) { return pos[i] >> 4 & 15; } int y(int i) { return pos[i] >> 8 & 255; }

    /** 0: this cell is left alone; else palette entry + 1. Two bytes per cell lie in two halves. */
    private static int state(byte[] raw, int cells, int c) { return raw.length == cells ? raw[c] & 0xFF : (raw[c] & 0xFF) << 8 | raw[cells + c] & 0xFF; }

    /** Reads what tools/java/Pack.java wrote. */
    static Piece read(Identifier id, byte[] file) throws java.io.IOException {
        CompoundTag t = NbtIo.readCompressed(new ByteArrayInputStream(file), NbtAccounter.unlimitedHeap());
        ListTag pal = t.getListOrEmpty("palette"), size = t.getListOrEmpty("size"); byte[] raw = t.getByteArray("cells").orElseThrow(() -> new java.io.IOException("not packed by tools/build.py"));
        int sx = size.getIntOr(0, 0), sy = size.getIntOr(1, 0), sz = size.getIntOr(2, 0), cells = sx * sy * sz, step = cells == 0 ? 1 : raw.length / cells, n = 0;
        if (sx > 16 || sz > 16 || sy > 256 || raw.length != cells * step || step < 1 || step > 2) throw new java.io.IOException("strange size " + sx + " " + sy + " " + sz);
        for (int c = 0; c < cells; c++) if (state(raw, cells, c) != 0) n++;
        Piece p = new Piece(n, pal.size()); Set<String> unknown = new HashSet<>();
        for (int i = 0; i < pal.size(); i++) {
            CompoundTag c = pal.getCompoundOrEmpty(i); String name = c.getStringOr("id", "");
            Identifier b = Identifier.tryParse(name);
            if (b == null || !BuiltInRegistries.BLOCK.containsKey(b)) unknown.add(name);
            p.palette[i] = NbtUtils.readBlockState(BuiltInRegistries.BLOCK, c);
        }
        if (!unknown.isEmpty()) Saga.LOG.error("Template {} has unknown blocks, placed as air: {}", id, unknown);
        int[] at = new int[raw.length / step];                   // cell -> block
        for (int c = 0, i = 0; c < cells; c++) {
            int st = state(raw, cells, c); if (st == 0) continue;
            int x = c % sx, z = c / sx % sz, y = c / sx / sz;
            if (st > pal.size()) throw new java.io.IOException("state outside the palette");
            p.pos[i] = (short) (x | z << 4 | y << 8); p.state[i] = (short) (st - 1); at[c] = i++;
        }
        for (Tag e : t.getListOrEmpty("data")) { CompoundTag d = (CompoundTag) e; p.data.add(new Data(at[d.getIntOr("cell", 0)], d.getCompoundOrEmpty("nbt"))); }
        for (Tag e : t.getListOrEmpty("entities")) {
            CompoundTag c = (CompoundTag) e; ListTag q = c.getListOrEmpty("pos"), b = c.getListOrEmpty("blockPos");
            p.living.add(new Living(new Vec3(q.getDoubleOr(0, 0), q.getDoubleOr(1, 0), q.getDoubleOr(2, 0)), new BlockPos(b.getIntOr(0, 0), b.getIntOr(1, 0), b.getIntOr(2, 0)), c.getCompoundOrEmpty("nbt")));
        }
        return p;
    }
}
