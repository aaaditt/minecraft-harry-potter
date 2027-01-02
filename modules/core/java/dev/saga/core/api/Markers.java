package dev.saga.core.api;

import net.minecraft.core.BlockPos;
import java.util.List;
import java.util.Set;

/**
 * Exact spots chosen by the map modules, listed under "markers" in data/hogwarts_saga/saga_map/&lt;module&gt;.json:
 * {"markers": {"lesson.charms.board": [x, y, z], "route.late_corridor": [[x,y,z], ...]}}. DESIGN.md lists the required names.
 */
public final class Markers {
    private Markers() {}
    public interface Provider { List<BlockPos> path(String name); Set<String> names(); }
    private static Provider impl = new Provider() {
        public List<BlockPos> path(String n) { return List.of(); }
        public Set<String> names() { return Set.of(); }
    };
    public static void provide(Provider p) { impl = p; }

    public static boolean has(String name) { return !impl.path(name).isEmpty(); }
    /** All points of a marker in order; empty if the marker does not exist. */
    public static List<BlockPos> path(String name) { return impl.path(name); }
    /** First point, or the fallback anchor (logged once by core) so a missing marker never crashes play. */
    public static BlockPos pos(String name, Anchors fallback) { var l = impl.path(name); return l.isEmpty() ? fallback.pos() : l.get(0); }
    public static Set<String> names() { return impl.names(); }
}
