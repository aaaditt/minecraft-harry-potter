package dev.saga.magic;

import com.magicwizard.item.ModItems;
import com.magicwizard.magic.*;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.*;
import net.minecraft.sounds.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.*;
import net.minecraft.world.phys.*;

import java.util.*;

/** Small shared helpers of this module. */
public final class Mag {
    private Mag() {}
    public static CompoundTag data(ServerPlayer p) { return SagaState.get(p).player(p).data("magic"); }
    public static void dirty(ServerPlayer p) { SagaState.get(p).player(p).setDirty(); }
    public static CompoundTag world(MinecraftServer s) { return SagaState.get(s).data("magic"); }
    /** A sub tag that is stored in its parent, so that changes are kept. */
    public static CompoundTag sub(CompoundTag t, String key) { var c = t.getCompound(key); if (c.isPresent()) return c.get(); CompoundTag n = new CompoundTag(); t.put(key, n); return n; }
    public static MagicData magic(Player p) { return p.getAttachedOrElse(ModAttachments.MAGIC, MagicData.DEFAULT); }
    public static boolean knows(Player p, String spell) { return magic(p).knows(spell); }
    public static boolean wand(LivingEntity p) { return ModItems.isWand(p.getMainHandItem()); }
    public static int rank(Entity e, Subject s) { return e instanceof ServerPlayer p && s != null ? Skills.getRank(p, s) : 0; }

    /** A short line above the spell box of this player; never the action bar. */
    public static void say(ServerPlayer p, String key, Object... args) { say(p, Component.translatable("magic.hogwarts_saga." + key, args)); }
    public static void say(ServerPlayer p, Component c) {
        CompoundTag t = new CompoundTag(); net.minecraft.network.chat.ComponentSerialization.CODEC.encodeStart(p.registryAccess().createSerializationContext(net.minecraft.nbt.NbtOps.INSTANCE), c).result().ifPresent(x -> t.put("text", x)); Net.send(p, "say", t);
    }
    public static void sound(Level l, String id, Vec3 at, float volume, float pitch) {
        SoundEvent s = BuiltInRegistries.SOUND_EVENT.getValue(Saga.id(id)); if (s != null) l.playSound(null, at.x, at.y, at.z, s, SoundSource.PLAYERS, volume, pitch);
    }
    public static void sound(Level l, SoundEvent s, Vec3 at, float volume, float pitch) { l.playSound(null, at.x, at.y, at.z, s, SoundSource.PLAYERS, volume, pitch); }

    public static boolean boss(Entity e) { return e.entityTags().contains("saga_boss") || SpellTargeting.isBoss(e); }
    /** Saga people and immortal wizards: hostile magic slides off them. */
    public static boolean person(Entity e) { return Npcs.idOf(e) != null && !(e instanceof Enemy && e instanceof Mob m && m.getTarget() != null) || SpellTargeting.isProtectedNpc(e); }
    public static boolean dark(Entity e) { return e instanceof com.magicwizard.entity.DementorEntity || e.is(net.minecraft.tags.EntityTypeTags.UNDEAD) || e.entityTags().contains("saga_dark"); }
    public static boolean hostileTo(Entity e, ServerPlayer p) { return e instanceof Enemy || e instanceof Mob m && m.getTarget() == p; }
    /** Friend of the caster: another player who is not an enemy, or a saga person. */
    public static boolean friend(Entity e, Entity caster) { return e != caster && (e instanceof Player || Npcs.idOf(e) != null && !(e instanceof Mob m && m.getTarget() != null)); }

    /** Damage that ignores the short immunity after another hit, so that combos count. */
    public static void hurt(ServerLevel l, LivingEntity t, Entity owner, float amount) {
        if (amount <= 0 || !t.isAlive()) return;
        DamageSource src = owner == null ? l.damageSources().magic() : l.damageSources().indirectMagic(owner, owner);
        t.setInvulnerableTime(0); t.hurtServer(l, src, amount);
    }
    public static void push(Entity e, Vec3 v) {
        if (boss(e)) v = v.scale(0.2);
        e.push(v.x, v.y, v.z); e.needsSync = true;
        if (e instanceof ServerPlayer p) p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(p));
    }
    public static void setMotion(Entity e, Vec3 v) { e.setDeltaMovement(v); e.needsSync = true; if (e instanceof ServerPlayer p) p.connection.send(new net.minecraft.network.protocol.game.ClientboundSetEntityMotionPacket(p)); }
    public static Vec3 mid(Entity e) { return e.getBoundingBox().getCenter(); }
    public static Vec3 flat(Vec3 v) { Vec3 f = new Vec3(v.x, 0, v.z); return f.lengthSqr() < 1e-6 ? new Vec3(0, 0, 1) : f.normalize(); }
    /** The tip of the wand in the right hand. */
    public static Vec3 tip(LivingEntity e) { Vec3 look = e.getLookAngle(), side = look.cross(new Vec3(0, 1, 0)); side = side.lengthSqr() < 1e-6 ? Vec3.ZERO : side.normalize(); return e.getEyePosition().add(look.scale(0.7)).add(side.scale(0.32)).add(0, -0.25, 0); }
    public static BlockHitResult aim(Entity e, double range, boolean fluids) { Vec3 a = e.getEyePosition(); return e.level().clip(new ClipContext(a, a.add(e.getLookAngle().scale(range)), ClipContext.Block.OUTLINE, fluids ? ClipContext.Fluid.ANY : ClipContext.Fluid.NONE, e)); }
    public static List<LivingEntity> near(ServerLevel l, Vec3 at, double r, java.util.function.Predicate<LivingEntity> f) { return l.getEntitiesOfClass(LivingEntity.class, AABB.ofSize(at, r * 2, r * 2, r * 2), e -> e.isAlive() && !e.isSpectator() && e.distanceToSqr(at) <= r * r && f.test(e)); }
    public static LivingEntity nearest(ServerLevel l, Vec3 at, double r, java.util.function.Predicate<LivingEntity> f) { return near(l, at, r, f).stream().min(Comparator.comparingDouble(e -> e.distanceToSqr(at))).orElse(null); }
    /** May this player's magic change the block? Always at school, where TempBlocks puts it back; elsewhere by the usual rules. */
    public static boolean mayChange(ServerPlayer p, BlockPos pos) { return Saga.inHogwarts(p) || p.mayInteract(p.level(), pos) && p.mayBuild() && com.magicwizard.zone.Zones.canBuild(p, pos); }
    public static boolean spend(ServerPlayer p, ItemStack s) { if (p.hasInfiniteMaterials()) return true; if (s.isEmpty()) return false; s.shrink(1); return true; }
    public static Spell spell(String id) { return SpellRegistry.byId(id); }
    public static boolean teach(ServerPlayer p, String id) { Spell s = spell(id); return s != null && MagicManager.learn(p, s); }

    // ---- things that happen a little later
    private record Later(int at, Runnable run) {}
    private static final List<Later> LATER = new ArrayList<>(); private static int now;
    public static int now() { return now; }
    public static void later(int ticks, Runnable r) { LATER.add(new Later(now + Math.max(1, ticks), r)); }
    static void tick() {
        now++; if (LATER.isEmpty()) return;
        List<Later> due = new ArrayList<>(); LATER.removeIf(x -> { if (x.at > now) return false; due.add(x); return true; });
        for (Later x : due) try { x.run.run(); } catch (RuntimeException e) { Saga.LOG.error("magic: delayed work failed", e); }
    }
    static void clear() { LATER.clear(); }
}
