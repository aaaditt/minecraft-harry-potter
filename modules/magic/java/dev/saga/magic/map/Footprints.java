package dev.saga.magic.map;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.CloakItem;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.*;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.*;

import java.util.*;

/** What the Marauder's Map knows. Names leave the server only for the storey that is open, twice a second. */
public final class Footprints {
    private Footprints() {}
    /** Lowest and highest feet height of each flap. The last one is everything outside. */
    public enum Storey { DUNGEONS(56, 79), GROUND(80, 89), FIRST(90, 95), THIRD(96, 99), SEVENTH(100, 109), TOWERS(110, 200), OUTSIDE(56, 200);
        public final int low, high; Storey(int low, int high) { this.low = low; this.high = high; } public String id() { return name().toLowerCase(Locale.ROOT); } }
    /** The castle, as on the drawing: x and z of its corners, and of the wider sheet for the grounds. */
    public static final int CX0 = -112, CZ0 = -112, CX1 = 112, CZ1 = 112, OX0 = -400, OZ0 = -224, OX1 = 368, OZ1 = 368;
    private static final Map<UUID, Storey> OPEN = new HashMap<>();
    static Storey of(Vec3 p) { if (Math.abs(p.x) > 112 || p.z < CZ0 || p.z > CZ1 || outside(p)) return Storey.OUTSIDE; for (Storey s : Storey.values()) if (p.y >= s.low - 0.5 && p.y < s.high + 0.5) return s; return Storey.OUTSIDE; }
    /** Below the terrace and beyond the walls there is no castle. */
    private static boolean outside(Vec3 p) { return p.y < 80 && !(p.y < 79.5 && Math.abs(p.x) < 90 && p.z > -60 && p.z < 40); }
    private static boolean knowsNames(ServerPlayer p) { return Mag.sub(Mag.data(p), "secrets").getBooleanOr("shack_wallpaper", false); }
    /** Those around see who stands there with a map before his nose. */
    private static void reads(ServerPlayer p, boolean on) { CompoundTag t = new CompoundTag(); t.putInt("id", p.getId()); t.putBoolean("on", on); for (ServerPlayer o : net.fabricmc.fabric.api.networking.v1.PlayerLookup.tracking(p)) if (o != p) Net.send(o, "reader", t); Net.send(p, "reader", t); }
    /** False if the map only insults its reader. */
    static boolean open(ServerPlayer p, boolean fresh) {
        if (!Saga.inHogwarts(p)) { Mag.say(p, "map_far"); return false; }
        Entity filch = Npcs.get(p, "filch"); boolean wrong = "filch".equals(p.getAttached(dev.saga.magic.potion.Disguise.FACE)) || "snape".equals(p.getAttached(dev.saga.magic.potion.Disguise.FACE)) || filch != null && filch.level() == p.level() && filch.distanceTo(p) < 10;
        CompoundTag t = new CompoundTag(); t.putBoolean("fresh", fresh); t.putBoolean("names", knowsNames(p)); t.putInt("insult", wrong ? 1 + p.getRandom().nextInt(3) : 0); Storey s = of(p.position()); t.putInt("storey", s.ordinal());
        CompoundTag done = Mag.sub(Mag.data(p), "passages"); ListTag l = new ListTag(); for (String m : Markers.names()) if (m.startsWith("passage.") && done.getBooleanOr(m.split("\\.")[1], false)) for (var b : Markers.path(m)) { CompoundTag x = new CompoundTag(); x.putInt("x", b.getX()); x.putInt("z", b.getZ()); x.putInt("s", of(Vec3.atBottomCenterOf(b)).ordinal()); l.add(x); } t.put("passages", l);
        Net.send(p, "map", t); if (!wrong) OPEN.put(p.getUUID(), s); reads(p, true); Mag.sound(p.level(), "magic.ink", p.position(), 0.8f, 1); return !wrong;
    }
    private static Component name(ServerPlayer reader, Entity e) {
        String id = Npcs.idOf(e); SagaState st = SagaState.get(reader); if ("crane".equals(id) && st.stage().ordinal() >= Stage.C3_MAP.ordinal() && st.stage().ordinal() <= Stage.C3_TRUTH.ordinal()) return Component.translatable("magic.hogwarts_saga.corvin_thale");   // the map never lies
        return e.getDisplayName();
    }
    private static void send(ServerPlayer p, Storey s) {
        ServerLevel l = p.level(); boolean out = s == Storey.OUTSIDE; AABB box = out ? new AABB(p.getX() - 96, 50, p.getZ() - 96, p.getX() + 96, 200, p.getZ() + 96) : new AABB(CX0, s.low - 1, CZ0, CX1, s.high + 1, CZ1); ListTag list = new ListTag(); var ops = p.registryAccess().createSerializationContext(NbtOps.INSTANCE);
        List<LivingEntity> who = new ArrayList<>(l.getEntitiesOfClass(LivingEntity.class, box, e -> e.isAlive() && !e.isSpectator() && of(e.position()) == s && (e instanceof ServerPlayer || Npcs.idOf(e) != null || e.hasCustomName() && e.entityTags().contains("saga_named")))); if (out) for (ServerPlayer o : l.players()) if (!who.contains(o) && !o.isSpectator() && of(o.position()) == s) who.add(o);
        for (LivingEntity e : who) { if (list.size() >= 40) break; CompoundTag t = new CompoundTag(); t.putInt("id", e.getId()); t.putFloat("x", (float) e.getX()); t.putFloat("z", (float) e.getZ()); t.putFloat("yaw", e.getYRot()); ComponentSerialization.CODEC.encodeStart(ops, name(p, e)).result().ifPresent(n -> t.put("name", n)); t.putInt("kind", e == p ? 0 : e instanceof ServerPlayer ? 1 : 2); if (e instanceof ServerPlayer o && SagaState.get(o).player(o).house() != null) t.putInt("house", SagaState.get(o).player(o).house().ordinal()); list.add(t); }
        CompoundTag t = new CompoundTag(); t.putInt("storey", s.ordinal()); t.put("who", list); Net.send(p, "prints", t);
    }
    public static void init() {
        Net.on("map_storey", (p, t) -> { if (!OPEN.containsKey(p.getUUID())) return; Storey s = Storey.values()[Math.clamp(t.getIntOr("storey", 0), 0, Storey.values().length - 1)]; OPEN.put(p.getUUID(), s); send(p, s); });
        Net.on("map_close", (p, t) -> { OPEN.remove(p.getUUID()); reads(p, false); }); Net.on("map_open", (p, t) -> { if (p.getInventory().contains(new net.minecraft.world.item.ItemStack(dev.saga.magic.item.MagicItems.MAP))) open(p, false); else Mag.say(p, "map_none"); });
        SagaTick.every("magic", "marauder's map", 10, s -> { if (OPEN.isEmpty()) return; for (UUID u : List.copyOf(OPEN.keySet())) { ServerPlayer p = s.getPlayerList().getPlayer(u); if (p == null || !Saga.inHogwarts(p)) OPEN.remove(u); else send(p, OPEN.get(u)); } });
        SagaEvents.HAPPENED.register(SagaEvents.STATE, (p, what, n) -> { String id = what.startsWith("passage.") ? what.substring(8) : null; if (id == null) return; CompoundTag d = Mag.sub(Mag.data(p), "passages"); if (!d.getBooleanOr(id, false)) { d.putBoolean(id, true); Mag.dirty(p); } });
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> OPEN.remove(h.player.getUUID()));
    }
}
