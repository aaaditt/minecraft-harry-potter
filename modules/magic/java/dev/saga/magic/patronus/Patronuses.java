package dev.saga.magic.patronus;

import com.magicwizard.item.ModItems;
import dev.saga.core.api.*;
import dev.saga.magic.Mag;
import dev.saga.magic.item.MagicEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Which animal is yours, and what it does. */
public final class Patronuses {
    private Patronuses() {}
    /** By memory: a person, a place, the day you were brave, something that made you laugh. The doe belongs to somebody else and is never given. */
    static final List<List<String>> BY_MEMORY = List.of(List.of("lion", "horse", "swan", "wolf"), List.of("badger", "otter", "hare", "bear"), List.of("stag", "eagle", "phoenix", "lynx"), List.of("serpent", "fox", "cat", "dolphin"));
    public static final List<String> ALL = BY_MEMORY.stream().flatMap(List::stream).toList();
    /** memory 1 to 4 (0 = never asked: the day you were brave); taken = what the friend has. */
    public static String pick(int memory, int house, int core, Collection<String> taken) { List<String> l = BY_MEMORY.get(Math.clamp(memory == 0 ? 3 : memory, 1, 4) - 1); int n = Math.floorMod(house + core, 4); for (int i = 0; i < 4; i++) { String a = l.get((n + i) % 4); if (!taken.contains(a)) return a; } return l.get(n); }
    private static int core(ServerPlayer p) { ItemStack w = p.getMainHandItem(); return w.is(ModItems.DRAGON_HEARTSTRING_WAND) ? 1 : w.is(ModItems.PHOENIX_FEATHER_WAND) ? 2 : 0; }
    /** Null before the first cast. */
    public static String of(ServerPlayer p) { String s = Mag.data(p).getStringOr("patronus", ""); return ALL.contains(s) ? s : null; }
    /** Everybody's animal in this world, so that no two friends share one. */
    private static Set<String> taken(ServerPlayer p) { CompoundTag all = Mag.sub(Mag.world(p.level().getServer()), "patronus"); Set<String> r = new HashSet<>(); for (String k : all.keySet()) if (!k.equals(p.getStringUUID())) r.add(all.getStringOr(k, "")); return r; }

    public static boolean cast(ServerLevel l, ServerPlayer p) {
        String kind = of(p); boolean first = kind == null; if (first) { var h = SagaState.get(p).player(p).house(); kind = pick(SagaState.get(p).player(p).stat("patronus_memory"), h == null ? 0 : h.ordinal(), core(p), taken(p)); Mag.data(p).putString("patronus", kind); Mag.dirty(p); Mag.sub(Mag.world(l.getServer()), "patronus").putString(p.getStringUUID(), kind); SagaState.get(p).setDirty(); }
        SagaPatronus x = new SagaPatronus(MagicEntities.PATRONUS, l); int rank = Skills.getRank(p, Subject.DEFENCE); x.launch(p, kind, rank); if (dev.saga.magic.spell.Combos.afterCast(p, "patronus")) x.wide(); l.addFreshEntity(x); Fx.attach(x, "patronus_glow", 220); Mag.sound(l, "magic.patronus", p.position(), 1.3f, 1);
        if (first) { Vec3 a = p.getEyePosition(), f = Mag.flat(p.getLookAngle()), side = new Vec3(-f.z, 0, f.x); List<Fx.CamKey> k = new ArrayList<>(); for (int i = 0; i < 3; i++) { Vec3 c = a.add(f.scale(5 - i)).add(side.scale(3.5 - i * 1.5)).add(0, 0.6 + 0.3 * i, 0), d = a.add(f.scale(i * 1.2)).subtract(c); k.add(new Fx.CamKey(c, (float) Math.toDegrees(Math.atan2(-d.x, d.z)), (float) -Math.toDegrees(Math.atan2(d.y, d.horizontalDistance())), i == 0 ? 1 : 30)); } String name = kind; Fx.cinematic(List.of(p), k, () -> { if (!p.isRemoved()) Dialogue.card(List.of(p), Component.translatable("magic.hogwarts_saga.your_patronus"), Component.translatable("patronus.hogwarts_saga." + name)); }); return true; }
        if (Mag.nearest(l, p.position(), 26, e -> e instanceof com.magicwizard.entity.DementorEntity || Mag.hostileTo(e, p)) == null) message(l, p, x); return true;
    }
    /** Nobody to drive away: it runs to the friend and tells them where you are, or what you pointed at last. */
    private static void message(ServerLevel l, ServerPlayer p, SagaPatronus x) {
        ServerPlayer f = l.players().stream().filter(o -> o != p && o.isAlive() && !o.isSpectator()).min(Comparator.comparingDouble(o -> o.distanceToSqr(p))).orElse(null); if (f == null) return; CompoundTag g = SagaState.get(p).player(p).data("guide"); boolean ping = g.contains("ping_time") && Math.abs(l.getServer().overworld().getGameTime() - g.getLongOr("ping_time", 0)) < 6000;
        BlockPos at = ping ? BlockPos.containing(g.getDoubleOr("ping_x", p.getX()), g.getDoubleOr("ping_y", p.getY()), g.getDoubleOr("ping_z", p.getZ())) : p.blockPosition(); Runnable word = () -> Dialogue.subtitle(List.of(f), new Dialogue.Line(Component.translatable("magic.hogwarts_saga.patronus_of", p.getDisplayName()), Component.translatable("magic.hogwarts_saga.patronus_" + (ping ? "ping" : "here"), where(f, at), (int) Math.sqrt(at.distSqr(f.blockPosition()))), "warm"), 120);
        if (x.distanceTo(f) > 28) Mag.later(30, () -> { if (x.isRemoved() || f.isRemoved()) return; Fx.burst(l, "sparkle", x.position().add(0, 0.6, 0), 0xFFDDE8F5, 1.5f); Vec3 v = f.position().add(Mag.flat(f.getLookAngle()).scale(8)); x.snapTo(v.x, f.getY() + 0.3, v.z, f.getYRot() + 180, 0); x.visit(f, word); }); else x.visit(f, word);
        Mag.say(p, "patronus_sent", f.getDisplayName());
    }
    private static Component where(ServerPlayer f, BlockPos at) { for (Anchors a : Anchors.values()) if (a.contains(Vec3.atCenterOf(at))) return a.title(); int d = Math.floorMod((int) Math.round(Math.toDegrees(Math.atan2(at.getX() - f.getX(), -(at.getZ() - f.getZ()))) / 45), 8); return Component.translatable("magic.hogwarts_saga.wind." + d); }
}
