package dev.saga.magic.item;

import dev.saga.core.api.Saga;
import net.minecraft.core.*;
import net.minecraft.core.registries.*;
import net.minecraft.world.effect.*;

/** Timers a player can see. What they do is asked where it matters. */
public final class MagicEffects {
    private MagicEffects() {}
    private static final class Plain extends MobEffect { Plain(int color) { super(MobEffectCategory.BENEFICIAL, color); } }
    public static final Holder<MobEffect> WARMTH = add("warmth", 0xE0A040), PEACE = add("draught_of_peace", 0xB8D8F0), FELIX = add("felix_felicis", 0xF0C040), POLYJUICE = add("polyjuice", 0x7A8A3C), AMORTENTIA = add("amortentia", 0xF08BB4), TRUTH = add("veritaserum", 0xD8E8F0);
    private static Holder<MobEffect> add(String id, int color) { return Registry.registerForHolder(BuiltInRegistries.MOB_EFFECT, Saga.id(id), new Plain(color)); }
    static void init() {}
}
