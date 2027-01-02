package dev.saga.core;

import com.magicwizard.house.HouseManager;
import dev.saga.core.api.Anchors;
import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaState;
import dev.saga.core.api.Subject;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.GlobalPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

import java.util.EnumSet;
import java.util.Set;

/** The personal part, an attachment on the player: saved with the player file and kept after death. The tag is edited in place. */
public final class PlayerData implements SagaState.Player {
    private static final AttachmentType<CompoundTag> TYPE = AttachmentRegistry.create(Saga.id("player"), b -> b.persistent(CompoundTag.CODEC).copyOnDeath().initializer(CompoundTag::new));
    static void init() {
        net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents.LEAVE.register(p -> ACTS.remove(p.getUUID()));
        var join = net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents.JOIN; var first = Saga.id("first");        // before anybody reads the data
        join.addPhaseOrdering(first, net.fabricmc.fabric.api.event.Event.DEFAULT_PHASE);
        join.register(first, p -> { StateImpl st = StateImpl.of(p.level().getServer()); of(p).follow(st.epoch()); st.seen(p); });
    }
    private static final java.util.Map<java.util.UUID, Integer> ACTS = new java.util.HashMap<>();
    /** Server tick of the player's last request; stops floods of travel requests. */
    static int lastAct(ServerPlayer p) { return ACTS.getOrDefault(p.getUUID(), -100); }
    static void lastAct(ServerPlayer p, int tick) { ACTS.put(p.getUUID(), tick); }

    private final ServerPlayer p;
    private final CompoundTag tag;
    PlayerData(ServerPlayer p) {
        this.p = p;
        CompoundTag t = p.getAttachedOrCreate(TYPE);
        if (!t.contains("v")) { t = t.copy(); t.putInt("v", StateImpl.VERSION); p.setAttached(TYPE, t); }     // a loaded tag may be read-only
        tag = t;
    }
    public static PlayerData of(ServerPlayer p) { return new PlayerData(p); }
    private CompoundTag c(String key) { return StateImpl.child(tag, key); }

    @Override public SagaState.House house() { var h = HouseManager.get(p); return h == null ? null : SagaState.House.byId(h.id()); }
    @Override public Set<Anchors> unlocked() {
        EnumSet<Anchors> s = EnumSet.noneOf(Anchors.class);
        for (String k : c("anchors").keySet()) { Anchors a = Anchors.byId(k); if (a != null) s.add(a); }
        return s;
    }
    @Override public void unlock(Anchors a) { c("anchors").putBoolean(a.id(), true); }

    /** Exact place to go back to. */
    public record Back(ResourceKey<net.minecraft.world.level.Level> dim, Vec3 pos, float yaw, float pitch) {}
    public Back back() {
        if (!(tag.get("back") instanceof CompoundTag b)) return null;
        Identifier dim = Identifier.tryParse(b.getStringOr("dim", ""));
        return dim == null ? null : new Back(ResourceKey.create(Registries.DIMENSION, dim), new Vec3(b.getDoubleOr("x", 0), b.getDoubleOr("y", 0), b.getDoubleOr("z", 0)), b.getFloatOr("yaw", 0), b.getFloatOr("pitch", 0));
    }
    void rememberHere() {
        CompoundTag b = new CompoundTag();
        b.putString("dim", p.level().dimension().identifier().toString());
        b.putDouble("x", p.getX()); b.putDouble("y", p.getY()); b.putDouble("z", p.getZ()); b.putFloat("yaw", p.getYRot()); b.putFloat("pitch", p.getXRot());
        tag.put("back", b);
    }
    @Override public GlobalPos returnPos() { Back b = back(); return b == null ? null : new GlobalPos(b.dim(), BlockPos.containing(b.pos())); }

    @Override public int stat(String n) { return c("stats").getIntOr(n, 0); }
    @Override public void addStat(String n, int amount) { c("stats").putInt(n, stat(n) + amount); }
    @Override public boolean flag(String n) { return c("flags").getBooleanOr(n, false); }
    @Override public void setFlag(String n, boolean v) { if (v) c("flags").putBoolean(n, true); else c("flags").remove(n); }
    Set<String> flags() { return Set.copyOf(c("flags").keySet()); }
    @Override public boolean rewarded(String id) { return c("rewarded").getBooleanOr(id, false); }
    @Override public void markRewarded(String id) { c("rewarded").putBoolean(id, true); }
    void unmarkRewarded(String id) { c("rewarded").remove(id); }
    @Override public Subject favourite() { return Subject.byId(tag.getStringOr("favourite", "")); }
    @Override public void setFavourite(Subject s) { if (s == null) tag.remove("favourite"); else tag.putString("favourite", s.id()); }
    @Override public CompoundTag data(String module) { return StateImpl.child(c("data"), module); }
    /** The tag is part of the player and is written whenever the player is saved, so there is nothing to mark. */
    @Override public void setDirty() {}

    /** Forgets everything if the story was started again since this player was last here. */
    void follow(int epoch) {
        int mine = tag.getIntOr("epoch", -1);
        if (mine >= 0 ? mine != epoch : epoch > 0 && tag.contains("rewarded")) clear();
        tag.putInt("epoch", epoch);
    }
    /** Admin: forget everything except the place to go back to and that the letter was given. */
    void clear() {
        boolean letter = flag("letter_given");
        for (String k : Set.copyOf(tag.keySet())) if (!k.equals("back") && !k.equals("v") && !k.equals("epoch")) tag.remove(k);
        if (letter) setFlag("letter_given", true);
    }
}
