package dev.saga.magic.animagus;

import com.magicwizard.item.ModItems;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.spell.Control;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.api.entity.event.v1.*;
import net.fabricmc.fabric.api.event.player.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/**
 * The reward of a Master of Transfiguration: one animal for good. The way there: carry a mandrake leaf for a night, look at the sky with the star chart,
 * say a word on the Astronomy Tower while it thunders. Then: empty hand, hold sneak and use.
 */
public final class Animagus {
    private Animagus() {}
    /** size of the body, speed, jump. */
    public enum Form { CAT(0.42, 0.25, 0.3), DOG(0.6, 0.4, 0.1), HARE(0.4, 0.45, 0.75), OWL(0.38, 0.05, 0.4), BEETLE(0.2, 0.0, 0.0);
        public final double size, speed, jump; Form(double size, double speed, double jump) { this.size = size; this.speed = speed; this.jump = jump; } public String id() { return name().toLowerCase(Locale.ROOT); }
        public static Form byId(String s) { for (Form f : values()) if (f.id().equals(s)) return f; return null; } }
    @SuppressWarnings("UnstableApiUsage") public static final AttachmentType<String> FORM = AttachmentRegistry.create(Saga.id("animagus"), b -> b.syncWith(ByteBufCodecs.stringUtf8(16), AttachmentSyncPredicate.all()));
    public static final int NIGHT = 12000, SKY = 200; private static final net.minecraft.resources.Identifier MOD = Saga.id("animagus");
    private static final Map<UUID, Integer> STARE = new HashMap<>(), WAIT = new HashMap<>(); private static final Set<UUID> ASKED = new HashSet<>();
    public static Form form(Player p) { String s = p.getAttached(FORM); return s == null ? null : Form.byId(s); }
    public static boolean is(ServerPlayer p) { return p.hasAttached(FORM); }
    private static CompoundTag data(ServerPlayer p) { return Mag.sub(Mag.data(p), "animagus"); }
    private static Form own(ServerPlayer p) { return Form.byId(data(p).getStringOr("form", "")); }
    private static boolean holds(ServerPlayer p, String item, boolean hands) { var i = BuiltInRegistries.ITEM.getOptional(Saga.id(item)).orElse(null); return i != null && (hands ? p.getMainHandItem().is(i) || p.getOffhandItem().is(i) : p.getInventory().contains(new ItemStack(i))); }

    // ---- changing
    private static void change(ServerPlayer p) {
        if (is(p)) { back(p); return; } Form f = own(p); if (f == null || Mag.now() < WAIT.getOrDefault(p.getUUID(), 0)) return; if (!p.getMainHandItem().isEmpty() || !p.isShiftKeyDown() || p.isPassenger() || p.isSpectator()) return;
        if (Bosses.fightOf(p) != null || Skills.busy(p) || BeamStruggle.active(p)) { Mag.say(p, "animagus_not_now"); return; } p.setAttached(FORM, f.id()); set(p, Attributes.SCALE, f.size - 1, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL); set(p, Attributes.MOVEMENT_SPEED, f.speed, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL); set(p, Attributes.JUMP_STRENGTH, f.jump, AttributeModifier.Operation.ADD_MULTIPLIED_TOTAL); set(p, Attributes.SAFE_FALL_DISTANCE, 12, AttributeModifier.Operation.ADD_VALUE);
        Fx.burst(p.level(), "cube_turn", Mag.mid(p), SpellPalette.of("vera_verto").main(), 1);
    }
    private static void set(ServerPlayer p, net.minecraft.core.Holder<Attribute> a, double v, AttributeModifier.Operation op) { AttributeInstance i = p.getAttribute(a); if (i == null) return; i.removeModifier(MOD); if (v != 0) i.addTransientModifier(new AttributeModifier(MOD, v, op)); }
    public static void back(ServerPlayer p) {
        if (!is(p)) return; for (var a : List.of(Attributes.SCALE, Attributes.MOVEMENT_SPEED, Attributes.JUMP_STRENGTH, Attributes.SAFE_FALL_DISTANCE)) set(p, a, 0, AttributeModifier.Operation.ADD_VALUE); p.removeAttached(FORM); WAIT.put(p.getUUID(), Mag.now() + 20); free(p);
        Fx.burst(p.level(), "cube_turn", Mag.mid(p), SpellPalette.of("vera_verto").main(), 1);
    }
    /** Grown again in a gap one block high: out to the nearest place with room to stand. */
    private static void free(ServerPlayer p) {
        ServerLevel l = p.level(); EntityDimensions d = p.getDefaultDimensions(Pose.STANDING); if (l.noCollision(p, d.makeBoundingBox(p.position()).deflate(0.05))) return; Vec3 best = null; double q = 1e9;
        for (net.minecraft.core.BlockPos b : net.minecraft.core.BlockPos.betweenClosed(p.blockPosition().offset(-4, -2, -4), p.blockPosition().offset(4, 3, 4))) { Vec3 v = Vec3.atBottomCenterOf(b); double x = v.distanceToSqr(p.position()); if (x < q && !l.getBlockState(b.below()).getCollisionShape(l, b.below()).isEmpty() && l.noCollision(p, d.makeBoundingBox(v))) { q = x; best = v; } } if (best != null) p.teleportTo(best.x, best.y, best.z);
    }

    // ---- the ritual
    private static void ritual(ServerPlayer p) {
        if (own(p) != null || Skills.getRank(p, Subject.TRANSFIGURATION) < 4) return; CompoundTag d = data(p); int step = d.getIntOr("step", 0); long now = p.level().getServer().overworld().getGameTime();
        if (step == 0) { if (!holds(p, "mandrake", false)) { if (!d.getBooleanOr("told", false)) { d.putBoolean("told", true); Mag.dirty(p); tell(p, "leaf"); } return; } d.putInt("step", 1); d.putInt("carried", 0); Mag.dirty(p); tell(p, "leaf_on"); return; }
        if (step == 1) { if (!holds(p, "mandrake", false)) { d.putInt("step", 0); Mag.dirty(p); tell(p, "leaf_lost"); return; } int c = d.getIntOr("carried", 0) + 20; d.putInt("carried", c); if (c >= NIGHT) { d.putInt("step", 2); tell(p, "stars"); } Mag.dirty(p); return; }
        boolean sky = p.level().canSeeSky(p.blockPosition().above());
        if (step == 2) { boolean on = sky && holds(p, "star_chart", true) && p.getXRot() < -25 && (Saga.inHogwarts(p) || p.level().isDarkOutside()); int n = on ? STARE.merge(p.getUUID(), 20, Integer::sum) : 0; if (!on) STARE.remove(p.getUUID()); if (n == 20) Fx.burst(p.level(), "note_sparks", p.getEyePosition().add(p.getLookAngle().scale(2)), Subject.ASTRONOMY.color, 1); if (n >= SKY) { d.putInt("step", 3); Mag.dirty(p); Fx.burst(p.level(), "sun", p.position().add(0, 2.4, 0), Subject.ASTRONOMY.color, 2); tell(p, "storm"); } return; }
        if (step == 3 && Saga.inHogwarts(p) && sky && p.getY() > 128 && Anchors.ASTRONOMY.center().distanceTo(p.position()) < 24) {
            Vec3 a = p.position().add((p.getRandom().nextDouble() - 0.5) * 24, 22, (p.getRandom().nextDouble() - 0.5) * 24); if (now % 60 < 20) { Fx.beam(p.level(), "lightning", a, a.add((p.getRandom().nextDouble() - 0.5) * 8, -34, (p.getRandom().nextDouble() - 0.5) * 8), 0xFFBFD0FF, 8); Mag.sound(p.level(), "vfx.mood.thunder", a, 2, 1); }
            if (!ASKED.add(p.getUUID())) return; Mag.later(70, () -> { if (p.isRemoved() || own(p) != null) { ASKED.remove(p.getUUID()); return; } Dialogue.open(p, null, new Dialogue.Script(List.of(line("word")), List.of(name(Form.CAT), name(Form.DOG), name(Form.HARE), Component.translatable("magic.hogwarts_saga.animagus.wings"))), i -> { if (i < 0) { ASKED.remove(p.getUUID()); return; } if (i < 3) become(p, Form.values()[i]); else Dialogue.open(p, null, new Dialogue.Script(List.of(line("wings_word")), List.of(name(Form.OWL), name(Form.BEETLE), Component.translatable("magic.hogwarts_saga.animagus.back"))), k -> { if (k == 0) become(p, Form.OWL); else if (k == 1) become(p, Form.BEETLE); else ASKED.remove(p.getUUID()); }); }); });
        }
    }
    private static Component name(Form f) { return Component.translatable("magic.hogwarts_saga.form." + f.id()); }
    private static Dialogue.Line line(String k) { return new Dialogue.Line(Component.translatable("magic.hogwarts_saga.animagus.title"), Component.translatable("magic.hogwarts_saga.animagus." + k), "neutral"); }
    private static void tell(ServerPlayer p, String k) { Dialogue.subtitle(List.of(p), line(k), 140); }
    private static void become(ServerPlayer p, Form f) { ASKED.remove(p.getUUID()); if (own(p) != null) return; data(p).putString("form", f.id()); Mag.dirty(p); sync(p); for (int i = 0; i < 4; i++) { double a = i * Math.PI / 2; Fx.beam(p.level(), "lightning", p.position().add(Math.cos(a) * 5, 24, Math.sin(a) * 5), p.position().add(Math.cos(a) * 1.5, 0, Math.sin(a) * 1.5), 0xFFBFD0FF, 10); } Mag.sound(p.level(), "vfx.mood.thunder", p.position(), 2, 1.2f); Fx.burst(p.level(), "cube_turn", Mag.mid(p), 0xFFFFFFFF, 2); Dialogue.card(List.of(p), Component.translatable("magic.hogwarts_saga.animagus.title"), name(f)); Mag.later(60, () -> tell(p, "how")); }
    private static void sync(ServerPlayer p) { CompoundTag t = new CompoundTag(); Form f = own(p); t.putString("form", f == null ? "" : f.id()); Net.send(p, "animagus", t); }

    private static void tick(ServerPlayer p) {
        Form f = form(p); if (f == null) return; if (Bosses.fightOf(p) != null || p.isPassenger() || Control.has(p, Control.Kind.SILENCE)) { back(p); return; }
        if (f == Form.OWL && !p.onGround() && p.getDeltaMovement().y < -0.1 && !p.isInWater()) { p.resetFallDistance(); if (!p.hasEffect(MobEffects.SLOW_FALLING) || p.tickCount % 20 == 0) p.addEffect(new MobEffectInstance(MobEffects.SLOW_FALLING, 30, 0, false, false)); }
        if (p.tickCount % 10 == 0) for (LivingEntity e : Mag.near(p.level(), p.position(), 24, e -> e instanceof Mob m && m.getTarget() == p && !Mag.boss(e))) ((Mob) e).setTarget(null);
    }
    public static void init() {
        Net.on("animagus", (p, t) -> change(p));
        SagaTick.every("magic", "animagus", 1, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) tick(p); }); SagaTick.every("magic", "animagus ritual", 20, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) ritual(p); });
        ServerLivingEntityEvents.AFTER_DAMAGE.register((e, src, base, taken, blocked) -> { if (taken > 0 && e instanceof ServerPlayer p) back(p); });
        AttackEntityCallback.EVENT.register((pl, l, h, e, hit) -> pl instanceof ServerPlayer p && is(p) ? InteractionResult.FAIL : InteractionResult.PASS); UseItemCallback.EVENT.register((pl, l, h) -> pl instanceof ServerPlayer p && is(p) && ModItems.isWand(pl.getItemInHand(h)) ? InteractionResult.FAIL : InteractionResult.PASS);
        var con = net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.JOIN; con.register((h, sender, s) -> Mag.later(20, () -> { if (!h.player.isRemoved()) sync(h.player); }));
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { UUID u = h.player.getUUID(); STARE.remove(u); WAIT.remove(u); ASKED.remove(u); });
        ServerPlayerEvents.AFTER_RESPAWN.register((a, b, alive) -> { b.removeAttached(FORM); sync(b); });
    }
}
