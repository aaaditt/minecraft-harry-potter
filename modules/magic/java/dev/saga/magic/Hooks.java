package dev.saga.magic;

import com.magicwizard.entity.SpellProjectileEntity;
import com.magicwizard.magic.ModAttachments;
import com.magicwizard.potion.ModEffects;
import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.input.Wands;
import dev.saga.magic.spell.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.*;

import java.util.*;

/** What the mixins call. All rules live here or behind it, so the mixins stay one line each. */
public final class Hooks {
    private Hooks() {}
    private static Boolean vfx;
    /** Is our effects module in the jar? Then FH's own particles and impact sounds stay off. */
    public static boolean vfx() { if (vfx == null) vfx = BuiltInRegistries.SOUND_EVENT.containsKey(Saga.id("vfx.cast.bolt")); return vfx; }

    /** The gate around FH's cast. Sneaking on foot is the ward, unless a quick slot was pressed. */
    public static void cast(ServerPlayer p, Runnable original) {
        boolean quick = Wands.quick(p);
        if (p.isShiftKeyDown() && !p.isPassenger() && !quick) { Wands.ward(p); return; }
        if (BeamStruggle.active(p) || Control.has(p, Control.Kind.SILENCE) || dev.saga.magic.animagus.Animagus.is(p)) { if (Control.has(p, Control.Kind.SILENCE)) Mag.say(p, "silenced"); return; }
        var data = p.getAttachedOrCreate(ModAttachments.MAGIC); Spell s = data.selectedSpell(); if (s == null && !data.knownSpells().isEmpty()) s = data.knownSpells().get(0);
        if (s == null) { Mag.say(p, "no_spell_yet"); return; }
        if (SagaEvents.ALLOW_CAST.invoker().on(p, SagaEvents.WandInput.SPELL, s.id(), p.isShiftKeyDown()) != SagaEvents.Answer.PASS) return;
        if (s.id().equals("avis") && SagaSpells.oppugno(p)) return;
        if (SagaSpells.DARK.contains(s.id()) && Saga.inHogwarts(p) && !SagaState.get(p).reached(Stage.values()[Stage.values().length - 1]) && !p.isCreative()) { Mag.say(p, "not_that_one"); return; }
        original.run();
    }
    /** Ranks, the mended diadem and Sharp Wit together never go below x0.45. */
    public static int cooldown(ServerPlayer p, String spell, int ticks) {
        int r = Mag.rank(p, SagaSpells.subject(spell));
        if (spell.equals("depulso") && r >= 2) ticks = 40; if (spell.equals("apparate") && r >= 3) ticks = 300;
        if (spell.equals("bombarda") && r >= 4 && Wands.firstCharge(p, ticks)) return 8;
        double f = Skills.cooldownFactor(p, spell) * dev.saga.magic.item.Relics.cooldown(p) * dev.saga.magic.item.Bench.cooldown(p), floor = p.hasEffect(ModEffects.SHARP_WIT) ? 0.45 / 0.6 : 0.45;
        return (int) Math.round(ticks * Math.max(f, floor));
    }
    /** Gives back a share of what is left of a cooldown. */
    public static void refund(ServerPlayer p, String spell, double share) {
        var d = p.getAttachedOrCreate(ModAttachments.MAGIC); long now = p.level().getGameTime(), left = d.cooldownLeft(spell, now); if (left > 0) p.setAttached(ModAttachments.MAGIC, d.withCooldown(spell, now + (long) (left * (1 - share))));
    }
    public static SpellStats scale(ServerPlayer p, String id, SpellStats s) { Map<String, Double> m = new LinkedHashMap<>(s.values()); m.replaceAll((k, v) -> v * Skills.statFactor(p, id, k)); return new SpellStats(s.cooldownSeconds(), m); }

    /** A flying spell has just been added to the world. */
    public static void fired(ServerLevel l, ProjectileSpell s, SpellProjectileEntity x) {
        Entity o = x.getOwner(); int color = SpellPalette.of(s.id()).main();
        if (o instanceof LivingEntity c && !(o instanceof ServerPlayer)) Fx.burst(l, "cast." + s.id(), Mag.tip(c), color, 1);   // players: see SPELL_CAST
        Fx.trail(l, s.id(), x, Mag.rank(o, SagaSpells.subject(s.id())), o instanceof ServerPlayer p && SagaSpells.subject(s.id()) != null && Mag.rank(p, SagaSpells.subject(s.id())) > 0 ? SagaSpells.subject(s.id()).color : 0);
    }
    /** May the caster of a flying spell cast at all? Silenced creatures only move their lips. */
    public static boolean mute(LivingEntity caster) { return Control.has(caster, Control.Kind.SILENCE) || Control.has(caster, Control.Kind.HANG) || Control.has(caster, Control.Kind.LAUGH) || Control.has(caster, Control.Kind.DANCE) || Control.has(caster, Control.Kind.STAGGER); }
    /** Asked before FH handles a hit. True: a ward took it, or it waits. */
    public static boolean stopped(SpellProjectileEntity x, ProjectileSpell s, HitResult r) {
        if (!(x.level() instanceof ServerLevel) || s == null) return false;
        if (r instanceof EntityHitResult e && e.getEntity() instanceof ServerPlayer p) { if (x.getOwner() instanceof ServerPlayer c && c != p && !SpellRules.canAffect(c, p, s)) return false; return Guards.meets(p, x, r.getLocation()); }
        if (s instanceof ExpelliarmusSpell && r instanceof EntityHitResult e && e.getEntity().entityTags().contains(Summons.DOUBLE)) { Summons.dismiss(e.getEntity()); return true; }          // it holds nothing one could take: it bursts
        return r.getType() == HitResult.Type.BLOCK && s instanceof ConfringoSpell c && FhBridge.waits(x, c, r.getLocation());
    }
    public static void hit(SpellProjectileEntity x, ProjectileSpell s, HitResult r) {
        if (!(x.level() instanceof ServerLevel l) || s == null || r.getType() == HitResult.Type.MISS) return;
        Fx.burst(l, "hit." + s.id(), r.getLocation(), SpellPalette.of(s.id()).main(), 1);
        if (r instanceof BlockHitResult b) SagaSpells.covered(l, b.getBlockPos(), x.getOwner());
        if (!(x.getOwner() instanceof ServerPlayer p)) return;
        if (s.id().equals("confringo")) FhBridge.blast(p, r.getLocation());
        LivingEntity t = r instanceof EntityHitResult e && e.getEntity() instanceof LivingEntity v && v != p ? v : null;
        if (t != null || r instanceof BlockHitResult) SagaEvents.SPELL_HIT.invoker().on(p, s.id(), t, r instanceof BlockHitResult b ? b.getBlockPos() : null);
        if (s.id().equals("bombarda") || s.id().equals("confringo")) for (LivingEntity e : Mag.near(l, r.getLocation(), 3.5, e -> e != t && e != p && Mag.hostileTo(e, p))) SagaEvents.SPELL_HIT.invoker().on(p, s.id(), e, null);
    }
    /** Protego or Protego Maxima turned something away. */
    public static void reflected(ServerLevel l, ServerPlayer p, Projectile x, boolean onlyStopped) {
        if (!onlyStopped) { SagaEvents.happened(p, "ward.return"); Skills.note(p, Subject.DEFENCE, "reflect"); }
    }
}
