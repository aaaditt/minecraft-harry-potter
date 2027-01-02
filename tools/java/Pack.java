import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import net.minecraft.nbt.*;

/**
 * Packs map templates for the jar: the list of blocks becomes one number per cell (0: leave the world alone, else palette entry + 1), which is several times
 * smaller and much quicker to read than a compound per block. Arguments: a file with lines "source TAB target". core/world/Piece reads the result.
 */
public class Pack {
    public static void main(String[] a) throws Exception {
        List<String> jobs = Files.readAllLines(Path.of(a[0])); List<String> bad = Collections.synchronizedList(new ArrayList<>());
        jobs.parallelStream().forEach(j -> { String[] p = j.split("\t"); try { pack(Path.of(p[0]), Path.of(p[1])); } catch (Exception e) { bad.add(p[0] + ": " + e); } });
        bad.forEach(System.out::println); System.exit(bad.isEmpty() ? 0 : 1);
    }
    static void pack(Path from, Path to) throws IOException {
        CompoundTag t = NbtIo.readCompressed(from, NbtAccounter.unlimitedHeap()), out = new CompoundTag();
        ListTag size = t.getListOrEmpty("size"), pal = t.getListOrEmpty("palette"); int sx = size.getIntOr(0, 0), sy = size.getIntOr(1, 0), sz = size.getIntOr(2, 0);
        int[] cells = new int[sx * sy * sz]; ListTag data = new ListTag();
        for (Tag e : t.getListOrEmpty("blocks")) {
            CompoundTag b = (CompoundTag) e; ListTag q = b.getListOrEmpty("pos"); int x = q.getIntOr(0, -1), y = q.getIntOr(1, -1), z = q.getIntOr(2, -1), s = b.getIntOr("state", -1);
            if (x < 0 || y < 0 || z < 0 || x >= sx || y >= sy || z >= sz) throw new IOException("block outside the size: " + x + " " + y + " " + z);
            if (s < 0 || s >= pal.size()) throw new IOException("state " + s + " is not in the palette");
            int i = x + sx * (z + sz * y);
            if (cells[i] != 0) throw new IOException("two blocks at " + x + " " + y + " " + z);
            cells[i] = s + 1;
            if (b.get("nbt") instanceof CompoundTag n) { CompoundTag d = new CompoundTag(); d.putInt("cell", i); d.put("nbt", n); data.add(d); }
        }
        boolean wide = pal.size() > 254; byte[] raw = new byte[cells.length * (wide ? 2 : 1)];
        for (int i = 0; i < cells.length; i++) if (wide) { raw[i] = (byte) (cells[i] >> 8); raw[cells.length + i] = (byte) cells[i]; } else raw[i] = (byte) cells[i];
        out.put("size", size); out.put("palette", pal); out.putByteArray("cells", raw);
        if (!data.isEmpty()) out.put("data", data);
        ListTag living = t.getListOrEmpty("entities"); if (!living.isEmpty()) out.put("entities", living);
        ByteArrayOutputStream mem = new ByteArrayOutputStream();
        try (var z = new DataOutputStream(new GZIPOutputStream(mem) {{ def.setLevel(Deflater.BEST_COMPRESSION); }})) { NbtIo.write(out, z); }
        Path tmp = to.resolveSibling(to.getFileName() + "." + ProcessHandle.current().pid() + ".tmp"); Files.write(tmp, mem.toByteArray()); Files.move(tmp, to, StandardCopyOption.REPLACE_EXISTING);
    }
}
