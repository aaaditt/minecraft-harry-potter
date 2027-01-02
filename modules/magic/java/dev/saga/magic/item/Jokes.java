package dev.saga.magic.item;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.spell.Control;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.sounds.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Zonko's things, sweets with opinions and the Remembrall. */
final class Jokes {
    private Jokes() {}
    /** Chocolate and butterbeer: the cold of a Dementor goes. */
    static void warm(ServerPlayer p) { p.removeEffect(MobEffects.DARKNESS); p.removeEffect(MobEffects.SLOWNESS); p.setTicksFrozen(0); Fx.detach(p, "breath"); p.addEffect(new MobEffectInstance(MagicEffects.WARMTH, 600)); }
    static boolean ears(ServerLevel l, ServerPlayer p, ItemStack s) {
        Vec3 at = p.getEyePosition().add(p.getLookAngle().scale(8)); List<LivingEntity> who = Mag.near(l, at, 12, e -> e != p); for (LivingEntity e : who) e.addEffect(new MobEffectInstance(MobEffects.GLOWING, 200, 0, false, false)); Mag.sound(l, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.ears")), p.position(), 0.9f, 1);
        LivingEntity talker = who.stream().filter(e -> Npcs.idOf(e) != null).findFirst().orElse(null);
        if (talker != null) Dialogue.subtitle(List.of(p), new Dialogue.Line(talker.getDisplayName(), Component.translatable("magic.hogwarts_saga.overheard." + l.getRandom().nextInt(10)), "neutral"), 90); else Mag.say(p, who.isEmpty() ? "ears_nobody" : "ears_steps", who.size()); return true;
    }
    static boolean decoy(ServerLevel l, ServerPlayer p, ItemStack s) { Decoy d = new Decoy(MagicEntities.DECOY, l); d.snapTo(p.position().add(Mag.flat(p.getLookAngle())), p.getYRot(), 0); return l.addFreshEntity(d); }
    static final int TASTES = 16;
    static void bean(ServerPlayer p) {
        int n = p.getRandom().nextInt(TASTES); ServerLevel l = p.level();
        switch (n) {
            case 0 -> p.addEffect(new MobEffectInstance(MobEffects.JUMP_BOOST, 200, 1)); case 1 -> p.addEffect(new MobEffectInstance(MobEffects.SPEED, 300)); case 2 -> p.addEffect(new MobEffectInstance(MobEffects.NAUSEA, 120)); case 3 -> { p.setRemainingFireTicks(0); p.addEffect(new MobEffectInstance(MobEffects.FIRE_RESISTANCE, 200)); Fx.burst(l, "web_burn", p.getEyePosition().add(p.getLookAngle()), 0xFFFF7A1F, 0.5f); }
            case 4 -> p.addEffect(new MobEffectInstance(MobEffects.GLOWING, 200)); case 5 -> p.heal(3); case 6 -> Control.give(p, Control.Kind.SMALL, 200); case 7 -> Control.give(p, Control.Kind.LARGE, 200); case 8 -> p.addEffect(new MobEffectInstance(MobEffects.LEVITATION, 20)); case 9 -> p.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 600));
            case 10 -> Control.give(p, Control.Kind.DANCE, 40); case 11 -> p.addEffect(new MobEffectInstance(MobEffects.LUCK, 1200)); case 12 -> Fx.burst(l, "bubbles", p.getEyePosition(), 0xFF6FA7E8, 1.5f); case 13 -> Mag.sound(l, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.item.bad_bean")), p.position(), 0.9f, 1); case 14 -> p.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 400)); default -> p.addEffect(new MobEffectInstance(MobEffects.HASTE, 300));
        }
        Mag.say(p, "bean." + n);
    }
    /** What this player has forgotten; null if nothing. */
    static Component forgotten(ServerPlayer p) {
        var post = PostBox.list(p.level().getServer(), p.getUUID()); if (!post.isEmpty()) return Component.translatable("magic.hogwarts_saga.forgot_post", post.size());
        for (int i = 0; i < p.getInventory().getContainerSize(); i++) if (Relics.broken(p.getInventory().getItem(i))) return Component.translatable("magic.hogwarts_saga.forgot_relic");
        for (Objectives.Objective o : Objectives.get(p)) if (o.goal() > 0 && o.done() == o.goal() - 1 && o.goal() > 1) return Component.translatable("magic.hogwarts_saga.forgot_goal", o.text());
        for (Subject s : Subject.values()) if (Skills.getRank(p, s) == 0 && Skills.getXp(p, s) > 0) return Component.translatable("magic.hogwarts_saga.forgot_lesson", s.title()); return null;
    }
}
