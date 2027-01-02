package dev.saga.core;

import dev.saga.core.api.Company;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

import java.util.List;

/** Company for the other modules; the work is done in {@link StateImpl}, which saves it. */
final class CompanyBook implements Company.Provider {
    @Override public List<Company.Info> all(MinecraftServer s) { return StateImpl.all(s); }
    @Override public boolean join(ServerPlayer p, int id) { return StateImpl.join(p, id); }
    @Override public int begin(ServerPlayer p, boolean fromHere) { return StateImpl.begin(p, fromHere); }
}
