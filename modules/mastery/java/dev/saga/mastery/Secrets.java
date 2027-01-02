package dev.saga.mastery;

import dev.saga.core.api.*;
import dev.saga.mastery.lesson.V;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;

/** The star compass. Places are the "secret.&lt;id&gt;" markers; found ones are remembered from HAPPENED secret.&lt;id&gt;. */
final class Secrets {
    private Secrets() {}
    private static final Map<UUID, Integer> ACTIVE = new HashMap<>();

    static void found(ServerPlayer p, String id) { if (Data.of(p).secrets.add(id)) Data.save(p); if (ACTIVE.getOrDefault(p.getUUID(), 0) > p.level().getServer().getTickCount()) Skills.note(p, Subject.ASTRONOMY, "cache"); }
    static boolean point(ServerPlayer p) {
        var d = Data.of(p); List<BlockPos> l = new ArrayList<>();
        for (String m : Markers.names()) if (m.startsWith("secret.") && !d.secrets.contains(m.substring(7))) l.add(Markers.path(m).get(0));
        if (l.isEmpty()) return false;
        l.sort(Comparator.comparingDouble(b -> b.distSqr(p.blockPosition())));
        int n = Skills.getPath(p, Subject.ASTRONOMY) != Skills.PATH_A ? 1 : Skills.getRank(p, Subject.ASTRONOMY) >= 4 ? 3 : 2;
        for (int i = 0; i < Math.min(n, l.size()); i++) {
            BlockPos b = l.get(i); V from = Sessions.v(p.getEyePosition()), dir = new V(b.getX() + .5, b.getY() + 1, b.getZ() + .5).sub(from); double far = dir.len(); V at = from.add(dir.norm().mul(Math.min(far, 7)));
            LessonProp s = new LessonProp(Things.PROP, p.level()); s.kind("star"); s.color(i == 0 ? 0xFFBFD8FF : 0xFFFFD890); s.size(0.5f); s.viewer(p.getUUID()); s.setPos(at.x(), at.y(), at.z()); p.level().addFreshEntity(s); Sessions.expire(s, 160);
            int dy = b.getY() - p.blockPosition().getY(); String level = dy > 5 ? "above" : dy < -5 ? "below" : "level";
            Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.translatable("subject.hogwarts_saga.astronomy"), Component.translatable("mastery.hogwarts_saga.chart." + level, Math.round(far / 10) * 10), "neutral"), 100);
        }
        ACTIVE.put(p.getUUID(), p.level().getServer().getTickCount() + 2400); return true;
    }
}
