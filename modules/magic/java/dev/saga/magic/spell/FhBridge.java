package dev.saga.magic.spell;

import com.magicwizard.entity.SpellProjectileEntity;
import com.magicwizard.spell.ConfringoSpell;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;

/** The two calls the hooks need from {@link FhRanks}. */
public final class FhBridge {
    private FhBridge() {}
    public static boolean waits(SpellProjectileEntity x, ConfringoSpell s, Vec3 at) { return FhRanks.waits(x, s, at); }
    public static void blast(ServerPlayer p, Vec3 at) { FhRanks.blast(p, at); }
}
