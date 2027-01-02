package dev.saga.magic.broom;

import com.magicwizard.entity.*;
import com.magicwizard.item.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.spell.Guards;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundMoveVehiclePacket;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Input;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.*;

import java.util.*;

/** Calling, riding and landing. The broom item stays in the inventory all the time; only the entity comes and goes. */
public final class Brooms {
    private Brooms() {}
    public interface Flying { Flight.State saga$state(); void saga$handling(Flight.Handling h); Flight.Handling saga$handling(); }
    private static final class Ride { BroomEntity broom; Vec3 last; int dive; double flow, fall; }
    private static final Map<ServerPlayer, Ride> RIDES = new HashMap<>();
    /** Riders whose match, lesson or scene owns the broom; B does nothing for them. */
    private static final Set<UUID> LOCKED = new HashSet<>();
    public static void lock(ServerPlayer p, boolean on) { if (on) LOCKED.add(p.getUUID()); else LOCKED.remove(p.getUUID()); }

    /** One tick of flight, on whichever side owns the movement. Returns the speed and, after hitting a wall, the crash speed. */
    public static double[] fly(BroomEntity b, Flight.State s, Flight.Handling h, LivingEntity rider, Input in) {
        if (s.age == 0) { s.yaw = b.getYRot(); s.pitch = 0; }
        double below = 0; if (s.speed < b.broomType().maxSpeed() * 0.6) { Vec3 a = b.position(); BlockHitResult g = b.level().clip(new ClipContext(a, a.add(0, -8, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, b)); below = g.getType() == HitResult.Type.MISS ? 8 : a.y - g.getLocation().y; } else below = 8;
        if (dazed.test(rider)) { in = Input.EMPTY; s.yaw += 24; }
        Flight.step(s, new Flight.In(in.forward(), in.backward(), in.jump(), in.sprint(), rider.getYRot(), rider.getXRot(), below), h, b.broomType().maxSpeed(), b.broomType().acceleration());
        Vec3 v = new Vec3(s.vx, s.vy, s.vz); if (b.getY() > Flight.CEILING && v.y > 0) v = new Vec3(v.x, 0, v.z);
        b.setYRot(s.yaw); b.setXRot(s.pitch); b.setDeltaMovement(v); double before = v.length(), flat = v.horizontalDistance(); b.move(MoverType.SELF, v); double crash = 0;
        if (b.horizontalCollision) { if (flat > 0.3) crash = before; Flight.stop(s); }
        else if (b.verticalCollision && s.pitch > 25 && before > 0.6) { crash = before * 0.7; s.speed *= 0.5; s.vy = 0; }
        return new double[]{s.speed, crash};
    }
    /** Three violations in a second: back to the last good place, still in the saddle. */
    public static void putBack(BroomEntity b, Vec3 good) {
        b.snapTo(good.x, good.y, good.z, b.getYRot(), b.getXRot()); if (b.getControllingPassenger() instanceof ServerPlayer p) p.connection.send(ClientboundMoveVehiclePacket.fromEntity(b));
        Saga.LOG.info("Broom put back after a lag burst");
    }
    public static float crashDamage(BroomEntity b, float damage) {
        if (!(b.getControllingPassenger() instanceof ServerPlayer p)) return damage; if (inMatch(p)) return 0; return (float) (damage * Skills.statFactor(p, "broom", "crash"));
    }
    /** Hit by a Bludger: no control for a moment. Set by the client for its own player, whose movement counts. */
    public static java.util.function.Predicate<LivingEntity> dazed = e -> false;
    /** What this player would ride: the kind ridden last, else the fastest carried, else the school's Shooting Star. */
    public static BroomType best(ServerPlayer p) { ItemStack s = pick(p); return s.getItem() instanceof BroomItem b ? type(b) : BroomType.SHOOTING_STAR; }
    private static java.util.function.Predicate<ServerPlayer> match = p -> false;
    /** Quidditch says who plays: no crash damage there. */
    public static void match(java.util.function.Predicate<ServerPlayer> m) { match = m; }
    public static boolean inMatch(ServerPlayer p) { return match.test(p); }
    public static Flight.Handling handling(ServerPlayer p) {
        double boost = Skills.statFactor(p, "broom", "boost"); if (p.level().getServer().overworld().getGameTime() < Mag.data(p).getLongOr("kit_until", 0)) boost *= 1.1;
        return new Flight.Handling(Skills.statFactor(p, "broom", "speed"), Skills.statFactor(p, "broom", "turn"), boost, Skills.statFactor(p, "broom", "refill"), Skills.statFactor(p, "broom", "crash"));
    }

    /** The broom that B takes: the kind ridden last, else the fastest in the inventory. */
    private static ItemStack pick(ServerPlayer p) {
        String last = Mag.data(p).getStringOr("broom", ""); ItemStack best = ItemStack.EMPTY; double v = -1;
        for (int i = 0; i < p.getInventory().getContainerSize(); i++) { ItemStack s = p.getInventory().getItem(i); if (!(s.getItem() instanceof BroomItem b)) continue; BroomType t = type(b); if (t.id().equals(last)) return s; if (t.maxSpeed() > v) { v = t.maxSpeed(); best = s; } }
        return best;
    }
    public static BroomType type(BroomItem i) { for (var e : ModItems.BROOMS.entrySet()) if (e.getValue() == i) return e.getKey(); return BroomType.SHOOTING_STAR; }
    /** B, or Accio with nothing else in sight. */
    public static boolean call(ServerPlayer p, boolean accio) {
        if (p.getVehicle() instanceof BroomEntity) { if (accio || LOCKED.contains(p.getUUID())) return false; p.stopRiding(); return true; }
        ItemStack s = pick(p); if (s.isEmpty()) { if (!accio) Mag.say(p, "no_broom"); return false; }
        String why = refusal(p); if (why != null) { Mag.say(p, why); return false; }
        if (!p.onGround() && !p.isInWater() && Skills.getRank(p, Subject.FLYING) < 4 && p.getDeltaMovement().y < -0.4) { Mag.say(p, "broom_too_far"); return false; }
        return mount(p, (BroomItem) s.getItem());
    }
    private static String refusal(ServerPlayer p) {
        if (p.isPassenger()) return "already_riding"; if (Skills.busy(p) || LOCKED.contains(p.getUUID())) return "broom_not_now"; if (Bosses.fightOf(p) != null && Bosses.fightOf(p).id() != BossId.DRAGON) return "broom_not_now";
        if (dev.saga.magic.animagus.Animagus.is(p)) return "broom_not_now"; if (indoors(p)) return "broom_indoors"; return null;
    }
    /** A roof within 12 blocks over the head and walls on most sides. */
    static boolean indoors(ServerPlayer p) {
        if (p.level().canSeeSky(p.blockPosition())) return false; int walls = 0; Vec3 a = p.getEyePosition(); if (p.level().clip(new ClipContext(a, a.add(0, 14, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p)).getType() == HitResult.Type.MISS) return false;
        for (int i = 0; i < 8; i++) { double t = i * Math.PI / 4; if (p.level().clip(new ClipContext(a, a.add(Math.cos(t) * 14, 0, Math.sin(t) * 14), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p)).getType() != HitResult.Type.MISS) walls++; } return walls >= 6;
    }
    public static boolean mount(ServerPlayer p, BroomItem item) { p.resetFallDistance(); InteractionHand h = InteractionHand.MAIN_HAND; boolean ok = item.use(p.level(), p, h).consumesAction() && p.getVehicle() instanceof BroomEntity; if (ok) Fx.burst(p.level(), "feather_light", p.position(), 0xFF6EC1E4, 0.8f); return ok; }
    public static boolean mount(ServerPlayer p, BroomType t) { return mount(p, (BroomItem) ModItems.BROOMS.get(t)); }

    public static void init() {
        Net.on("broom", (p, t) -> call(p, false));
        SagaTick.every("magic", "brooms", 1, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) follow(p); });
        ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { if (h.player.getVehicle() instanceof BroomEntity b) { h.player.stopRiding(); b.discard(); } RIDES.remove(h.player); LOCKED.remove(h.player.getUUID()); });
    }
    private static void follow(ServerPlayer p) {
        Ride r = RIDES.get(p); BroomEntity b = p.getVehicle() instanceof BroomEntity x ? x : null;
        if (r != null && r.broom != b) { RIDES.remove(p); dismounted(p, r); r = null; }
        if (b == null) return;
        if (r == null) {
            r = new Ride(); r.broom = b; r.last = b.position(); RIDES.put(p, r); BroomType t = b.broomType(); Flight.Handling h = handling(p); ((Flying) b).saga$handling(h);
            CompoundTag c = new CompoundTag(); c.putInt("id", b.getId()); c.putDouble("speed", h.speed()); c.putDouble("turn", h.turn()); c.putDouble("boost", h.boost()); c.putDouble("refill", h.refill()); c.putDouble("crash", h.crash()); Net.send(p, "handling", c);
            if (!inMatch(p)) { Mag.data(p).putString("broom", t.id()); Mag.dirty(p); } SagaEvents.happened(p, "broom.fly." + t.id()); Saga.advance(p, "brooms/root"); if (t != BroomType.SHOOTING_STAR) Saga.advance(p, "brooms/nimbus"); if (t == BroomType.FIREBOLT) Saga.advance(p, "brooms/firebolt");
        }
        Vec3 now = b.position(); double v = now.distanceTo(r.last); r.flow += (v - r.flow) * 0.1; r.fall += (r.last.y - now.y - r.fall) * 0.1; r.last = now;   // evened out: some ticks bring no movement packet, others two
        r.dive = r.fall > r.flow * 0.35 && r.flow >= b.broomType().maxSpeed() * 1.5 && v < Flight.limit(b.broomType().maxSpeed()) ? r.dive + 1 : Math.max(0, r.dive - 2); if (r.dive == 20) { r.dive = -100; SagaEvents.happened(p, "broom.dive"); Saga.advance(p, "brooms/dive"); }
        if (p.tickCount % 20 == 0) { p.resetFallDistance(); Mag.data(p).putInt("fly_time", Mag.data(p).getIntOr("fly_time", 0) + 1); }
    }
    /** Near the ground, or for anybody whose broom was taken away in the air: down gently. */
    private static void dismounted(ServerPlayer p, Ride r) {
        if (p.isRemoved() || !p.isAlive()) return; int ground = p.level().getHeight(Heightmap.Types.MOTION_BLOCKING, p.blockPosition().getX(), p.blockPosition().getZ()); BlockHitResult h = p.level().clip(new ClipContext(p.position(), p.position().add(0, -10, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.ANY, p)); p.resetFallDistance();
        if (h.getType() == HitResult.Type.MISS && p.getY() - ground > 10) return; Guards.softLanding(p); if (!p.onGround()) p.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.SLOW_FALLING, 60, 0, false, false));
    }
    /** Barrel roll: a short sideways jump, hard to hit. */
    public static boolean roll(ServerPlayer p, float side) {
        if (!(p.getVehicle() instanceof BroomEntity b) || Mag.rank(p, Subject.FLYING) < 3) return false; Guards.immune(p, 12);
        CompoundTag t = new CompoundTag(); t.putInt("id", b.getId()); t.putFloat("side", side); for (ServerPlayer o : p.level().players()) if (o.distanceTo(p) < 96) Net.send(o, "roll", t); return true;
    }
    public static void clear() { RIDES.clear(); LOCKED.clear(); }
}
