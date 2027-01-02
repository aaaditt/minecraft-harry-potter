import java.nio.file.*;
import java.util.*;
import net.minecraft.SharedConstants;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.*;
import net.minecraft.resources.Identifier;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;

/** Loads every structure .nbt below the given folders with the game's own code and compares each palette entry with what the game made of it. */
public class TemplateCheck {
    public static void main(String[] a) throws Exception {
        SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
        List<Path> fs = new ArrayList<>(); StringBuilder out = new StringBuilder(); int bad = 0; long bytes = 0;
        for (String r : a) try (var s = Files.walk(Path.of(r))) { s.filter(p -> p.toString().replace('\\', '/').contains("/structure/") && p.toString().endsWith(".nbt")).sorted().forEach(fs::add); }
        for (Path p : fs) {
            Set<String> err = new TreeSet<>(), foreign = new TreeSet<>(); bytes += Files.size(p);
            try {
                CompoundTag t = NbtIo.readCompressed(p, NbtAccounter.unlimitedHeap());
                if (t.getIntOr("DataVersion", 0) != 5023) err.add("DataVersion is not 5023");
                for (Tag e : t.getListOrEmpty("palette")) {
                    CompoundTag c = (CompoundTag) e; String id = c.getStringOr("id", "");
                    if (id.isEmpty()) { err.add("palette entry without \"id\": " + c); continue; }
                    if (!id.startsWith("minecraft:")) { foreign.add(id); continue; }
                    if (!BuiltInRegistries.BLOCK.containsKey(Identifier.parse(id))) { err.add("unknown block " + id); continue; }
                    CompoundTag back = NbtUtils.writeBlockState(NbtUtils.readBlockState(BuiltInRegistries.BLOCK, c)), got = back.getCompoundOrEmpty("properties"), want = c.getCompoundOrEmpty("properties");
                    if (!back.getStringOr("id", "").equals(id)) err.add(id + " became " + back);
                    for (String k : want.keySet()) if (!want.getStringOr(k, "?").equals(got.getStringOr(k, ""))) err.add(id + ": property " + k + "=" + want.getStringOr(k, "?") + " is not valid");
                }
                StructureTemplate st = new StructureTemplate(); st.load(BuiltInRegistries.BLOCK, t); var z = st.getSize();
                if (z.getX() > 48 || z.getY() > 48 || z.getZ() > 48) err.add("larger than 48: " + z);
            } catch (Throwable x) { err.add(x.toString()); }
            if (!err.isEmpty()) { bad++; out.append("FAIL ").append(p).append('\n'); err.forEach(x -> out.append("   ").append(x).append('\n')); }
            else if (!foreign.isEmpty()) out.append("ok   ").append(p.getFileName()).append(" (mod blocks not checked: ").append(foreign).append(")\n");
        }
        Files.writeString(Path.of(System.getProperty("report")), out + "templates " + fs.size() + ", failed " + bad + ", " + bytes / 1024 + " KB\n");
        System.exit(bad > 0 ? 1 : 0);
    }
}
