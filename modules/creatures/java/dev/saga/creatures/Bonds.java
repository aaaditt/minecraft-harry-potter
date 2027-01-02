package dev.saga.creatures;

import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.nbt.NbtOps;
import java.util.UUID;
import java.util.Set;
import java.util.HashSet;
import dev.saga.core.api.*;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

import java.util.List;

/** What a player and the creatures know of each other: saved per player under "creatures". Fires the happenings and gives the creature advancements. */
public final class Bonds {
    private Bonds() {}
    static CompoundTag of(ServerPlayer p) { return SagaState.get(p).player(p).data("creatures"); }
    static boolean has(ServerPlayer p, String key) { return of(p).getBooleanOr(key, false); }
    /** True if it was not set before. */
    static boolean once(ServerPlayer p, String key) { if (has(p, key)) return false; of(p).putBoolean(key, true); SagaState.get(p).player(p).setDirty(); return true; }
    static void clear(ServerPlayer p, String key) { of(p).remove(key); SagaState.get(p).player(p).setDirty(); }
    static String text(ServerPlayer p, String key) { return of(p).getStringOr(key, ""); }
    static void text(ServerPlayer p, String key, String v) { of(p).putString(key, v); SagaState.get(p).player(p).setDirty(); }
    /** True at most once per `ticks` of game time for this player. */
    static boolean ready(ServerPlayer p, String key, long ticks) {
        long now = p.level().getGameTime(), last = of(p).getLongOr("at:" + key, Long.MIN_VALUE / 2); if (now >= last && now - last < ticks) return false;
        of(p).putLong("at:" + key, now); SagaState.get(p).player(p).setDirty(); return true;
    }

    static void seen(ServerPlayer p, String kind) { if (once(p, "seen:" + kind)) { SagaEvents.happened(p, "creature.seen." + kind); Saga.advance(p, "creatures/root"); if (kind.equals("thestral")) Saga.advance(p, "creatures/thestral"); } }
    static void fed(ServerPlayer p, String kind) { SagaEvents.happened(p, "creature." + kind + ".fed"); }
    /** The first time counts; the return value tells whether this was it. */
    static boolean friend(ServerPlayer p, String kind, Entity at) {
        if (!once(p, "friend:" + kind)) return false;
        SagaEvents.happened(p, "creature." + kind + ".friend"); if (kind.equals("unicorn")) Saga.advance(p, "creatures/unicorn");
        if (at != null && at.level() instanceof ServerLevel l) { l.playSound(null, at.blockPosition(), CreatureSounds.FRIEND, net.minecraft.sounds.SoundSource.NEUTRAL, 0.8f, 1); Fx.burst(l, "sparkle", at.position().add(0, at.getBbHeight() * 0.7, 0), 0xFFF6E3A1, 1); }
        return true;
    }
    static boolean friends(ServerPlayer p, String kind) { return has(p, "friend:" + kind); }
    static void sketched(ServerPlayer p, String kind) {
        if (!once(p, "sketch:" + kind)) return;
        SagaEvents.happened(p, "sketch." + kind); int n = sketches(p); Dialogue.toast(p, Component.translatable("toast.hogwarts_saga.sketch"), Component.translatable("toast.hogwarts_saga.sketch.text", n, 20), "hogwarts_saga:sketchbook"); if (n >= 20) Saga.advance(p, "creatures/bestiary");
    }
    static int sketches(ServerPlayer p) { return (int) of(p).keySet().stream().filter(k -> k.startsWith("sketch:")).count(); }

    /** Hook in FH's HippogriffEntity.trust. */
    public static void hippogriff(ServerPlayer p, Entity h) { friend(p, "hippogriff", h); }
    static void riding(ServerPlayer p) { if (p.getVehicle() instanceof com.magicwizard.entity.HippogriffEntity h && h.trusts(p) && friends(p, "hippogriff")) Saga.advance(p, "creatures/hippogriff"); }
    /** Hook in FH's NifflerEntity.shake: everybody it had robbed and who stands near. */
    public static void niffler(ServerPlayer p) { SagaEvents.happened(p, "niffler.returned"); Saga.advance(p, "creatures/niffler"); }

    /** A line under the picture, only for this player. */
    static void say(ServerPlayer p, String speaker, String key, String mood, int ticks, Object... args) { Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.translatable("entity.hogwarts_saga." + speaker), Component.translatable("line.hogwarts_saga." + key, args), mood), ticks); }

    /** The same for the things in your hand. */
    static void note(ServerPlayer p, String item, String key, int ticks, Object... args) { Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.translatable("item.hogwarts_saga." + item), Component.translatable("message.hogwarts_saga." + key, args), "neutral"), ticks); }

    // ---- hats that pixies hold
    static final Set<UUID> HELD = new HashSet<>();
    private static com.mojang.serialization.DynamicOps<net.minecraft.nbt.Tag> ops(ServerPlayer p) { return p.registryAccess().createSerializationContext(NbtOps.INSTANCE); }
    static boolean keepHat(ServerPlayer p, ItemStack s) { var t = ItemStack.CODEC.encodeStart(ops(p), s).result(); if (t.isEmpty()) return false; of(p).put("hat", t.get()); SagaState.get(p).player(p).setDirty(); return true; }
    /** Gives back what is noted down, once. Not to the dead: they get it after waking up. */
    static void giveHat(ServerPlayer p) {
        var t = of(p).get("hat"); if (t == null || !p.isAlive() || p.isRemoved()) return; var s = ItemStack.CODEC.parse(ops(p), t).result(); if (s.isEmpty()) return; clear(p, "hat");
        if (p.getItemBySlot(EquipmentSlot.HEAD).isEmpty()) p.setItemSlot(EquipmentSlot.HEAD, s.get()); else Rewards.deliver(p, s.get());
    }

    static void init() {
        SagaEvents.HAPPENED.register(SagaEvents.REWARD, (p, what, n) -> { if (what.equals("secret.centaur_circle")) Saga.advance(p, "creatures/centaur"); else if (what.equals("secret.fluffy_corridor")) Saga.advance(p, "creatures/fluffy"); });
        SagaEvents.BOSS_FAILED.register((l, boss, players, attempt) -> players.forEach(p -> text(p, "fear", boss.id())));
        SagaTick.every("creatures", "riders", 20, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) { if (p.isPassenger()) riding(p); if (!HELD.contains(p.getUUID())) giveHat(p); } });
    }
}
