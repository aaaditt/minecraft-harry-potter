package dev.saga.core.api;

import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.entity.Entity;

/** Named people. story owns them all, teachers included; others look them up by id ("hagrid", "flitwick", see DESIGN.md). */
public final class Npcs {
    private Npcs() {}
    public interface Provider {
        Entity get(MinecraftServer server, String npcId);
        void place(MinecraftServer server, String npcId, BlockPos pos, float yaw);
        void hide(MinecraftServer server, String npcId);
        String idOf(Entity e);
    }
    private static Provider impl = new Provider() {
        public Entity get(MinecraftServer s, String n) { return null; }
        public void place(MinecraftServer s, String n, BlockPos p, float y) {}
        public void hide(MinecraftServer s, String n) {}
        public String idOf(Entity e) { return null; }
    };
    public static void provide(Provider p) { impl = p; }
    /** Null if the person is not in a loaded chunk or not present in this chapter. */
    public static Entity get(MinecraftServer s, String npcId) { return impl.get(s, npcId); }
    /** The one this player sees: people of a story are there once for each company. */
    public static Entity get(net.minecraft.server.level.ServerPlayer p, String npcId) { Entity[] e = new Entity[1]; SagaState.with(SagaState.get(p), () -> e[0] = impl.get(p.level().getServer(), npcId)); return e[0]; }
    /** Moves the person, creating the entity if needed. There is never more than one of each in a story. Inside SagaState.with the one of that company. */
    public static void place(MinecraftServer s, String npcId, BlockPos pos, float yaw) { impl.place(s, npcId, pos, yaw); }
    public static void hide(MinecraftServer s, String npcId) { impl.hide(s, npcId); }
    /** Null for anything that is not a saga person. */
    public static String idOf(Entity e) { return impl.idOf(e); }
}
