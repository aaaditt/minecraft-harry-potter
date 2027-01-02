package dev.saga.grounds;

import dev.saga.core.api.*;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;

/** Keeps one free carriage at the station and one at the castle gate while somebody is near, from the first day on. Nothing is saved. */
public final class Carriages {
    private Carriages() {}
    private static final int NEAR = 72, GONE = 110, MOST = 6;
    public static final EntityType<Carriage> TYPE = type();
    private static EntityType<Carriage> type() {
        var k = ResourceKey.create(Registries.ENTITY_TYPE, Saga.id("carriage"));
        return Registry.register(BuiltInRegistries.ENTITY_TYPE, k, EntityType.Builder.<Carriage>of(Carriage::new, MobCategory.MISC).sized(2.4f, 2.9f).noSave().noSummon().fireImmune().noLootTable().clientTrackingRange(8).updateInterval(1)
                .passengerAttachments(new Vec3(.42, 1.12, -.9), new Vec3(-.42, 1.12, -.9), new Vec3(.42, 1.12, .9), new Vec3(-.42, 1.12, .9)).build(k));
    }
    private static final List<Carriage> ALL = new ArrayList<>(); private static List<BlockPos> made = List.of(); private static Route route;

    /** Where the coach stops: off the platform steps, and short of the gate so that it does not stand on the arrival point. */
    static double first(Route r) { return 4; }
    static double last(Route r) { return r.length - 14; }

    static void init() {
        SagaTick.every("grounds", "carriages", 20, Carriages::look);
        ServerLifecycleEvents.SERVER_STOPPED.register(s -> { ALL.clear(); made = List.of(); route = null; });
    }
    /** Always, except while somebody is playing the siege of the school. */
    static boolean open(MinecraftServer s) { return !StoryMode.playing(s, Stage.C7_BELL, Stage.C7_DAWN); }

    private static void look(MinecraftServer server) {
        ServerLevel l = Saga.hogwarts(server); if (l == null) return;
        ALL.removeIf(net.minecraft.world.entity.Entity::isRemoved);
        List<BlockPos> p = Markers.path("path.carriage"); if (p.size() < 2) return;
        if (!p.equals(made)) { made = List.copyOf(p); route = new Route(p.stream().map(b -> new double[]{b.getX() + .5, b.getY(), b.getZ() + .5}).toArray(double[][]::new)); }
        boolean open = open(server);
        for (Carriage c : ALL) if (!c.isVehicle() && c.waiting() && (!open || !near(l, c.position(), GONE))) c.discard();
        if (!open) return;
        for (int end = 0; end < 2; end++) {
            double at = end == 0 ? first(route) : last(route); double[] q = route.point(at); Vec3 v = new Vec3(q[0], q[1], q[2]); Carriage free = null;
            for (Carriage c : ALL) if (!c.isRemoved() && c.waiting() && !c.isVehicle() && c.position().distanceToSqr(v) < 36) { if (free == null) free = c; else if (!near(l, v, 14)) c.discard(); }
            boolean taken = free != null || ALL.stream().anyMatch(c -> !c.isRemoved() && c.position().distanceToSqr(v) < 64);
            if (taken || ALL.size() >= MOST || !near(l, v, NEAR) || !l.isPositionEntityTicking(BlockPos.containing(v))) continue;
            Carriage c = new Carriage(TYPE, l); c.place(route, at, end == 0 ? 1 : -1); if (l.addFreshEntity(c)) ALL.add(c);
        }
    }
    private static boolean near(ServerLevel l, Vec3 v, double d) { for (ServerPlayer p : l.players()) if (p.position().distanceToSqr(v) < d * d) return true; return false; }
}
