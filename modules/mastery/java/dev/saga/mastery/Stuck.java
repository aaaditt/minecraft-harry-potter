package dev.saga.mastery;

import dev.saga.core.api.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;

import java.util.function.Predicate;

/** Herbology Expert: webs, bushes and vines hold you only half as much. Players move on the client, so both sides must agree. */
public final class Stuck {
    private Stuck() {}
    /** Set by the client for its own player. */
    public static Predicate<Entity> mine = e -> false;
    public static Vec3 ease(Entity e, Vec3 hold) {
        boolean skilled = e instanceof ServerPlayer p ? Skills.getRank(p, Subject.HERBOLOGY) >= Skills.EXPERT : e.level().isClientSide() && mine.test(e);
        return skilled ? new Vec3((1 + hold.x) / 2, (1 + hold.y) / 2, (1 + hold.z) / 2) : hold;
    }
}
