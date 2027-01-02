package dev.saga.magic.spell;

import net.minecraft.core.component.DataComponents;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomData;
import dev.saga.core.api.*;
import dev.saga.magic.Mag;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerEntityEvents;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;

import java.util.*;

/** Conjured creatures: they belong to somebody, end by themselves and never survive a restart. */
public final class Summons {
    private Summons() {}
    public static final String TAG = "saga_conjured", DOUBLE = "saga_double"; private static final String COPY = "saga_copy";
    /** What a double wears and holds is a picture of it: such a stack can never lie on the ground, whatever made it fall. */
    static ItemStack only(ItemStack s) { if (!s.isEmpty()) CustomData.update(DataComponents.CUSTOM_DATA, s, t -> t.putBoolean(COPY, true)); return s; }
    public static boolean isCopy(ItemStack s) { CustomData d = s.get(DataComponents.CUSTOM_DATA); return d != null && d.copyTag().getBooleanOr(COPY, false); }
    private record One(Entity e, UUID owner, int until, Runnable end) {}
    private static final List<One> ALL = new ArrayList<>();
    static void init() { ServerEntityEvents.ALLOW_LOAD.register((e, l, reason, disk) -> !(e instanceof ItemEntity i && isCopy(i.getItem()))); ServerEntityEvents.ENTITY_LOAD.register((e, l) -> { if (e.entityTags().contains(TAG) && ALL.stream().noneMatch(o -> o.e == e)) Mag.later(1, e::discard); }); }
    public static void add(ServerLevel l, Entity e, ServerPlayer owner, int ticks, Runnable end) { e.addTag(TAG); ALL.add(new One(e, owner.getUUID(), Mag.now() + ticks, end)); l.addFreshEntity(e); }
    public static UUID owner(Entity e) { for (One o : ALL) if (o.e == e) return o.owner; return null; }
    /** Conjured things and their owner's friends do not hurt each other. */
    static boolean sameSide(Entity a, Entity b) { UUID ob = owner(b); if (ob == null) return false; return ob.equals(a.getUUID()) || ob.equals(owner(a)) || a instanceof net.minecraft.world.entity.player.Player; }
    public static List<Entity> of(ServerPlayer p) { return ALL.stream().filter(o -> o.owner.equals(p.getUUID())).map(One::e).toList(); }
    public static boolean dismiss(Entity e) { for (One o : List.copyOf(ALL)) if (o.e == e) { ALL.remove(o); finish(o); return true; } return false; }
    private static void finish(One o) { if (!o.e.isRemoved()) { if (o.e.level() instanceof ServerLevel l) Fx.burst(l, "dust", Mag.mid(o.e), 0xFFCFD6E2, 1); if (o.end != null) o.end.run(); o.e.discard(); } }
    static void tick() { for (One o : List.copyOf(ALL)) if (o.e.isRemoved() || Mag.now() >= o.until) { ALL.remove(o); finish(o); } }
    static void leave(ServerPlayer p) { for (Entity e : of(p)) dismiss(e); }
    static void clear() { for (One o : List.copyOf(ALL)) o.e.discard(); ALL.clear(); }
}
