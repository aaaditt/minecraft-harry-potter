package dev.saga.bosses.client;

import dev.saga.bosses.Music;
import dev.saga.bosses.Note;
import dev.saga.bosses.entity.BossEntities;
import dev.saga.bosses.entity.BossMob;
import dev.saga.bosses.entity.Prop;
import dev.saga.bosses.entity.Snake;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.world.entity.EntityType;

public final class SagaBossesClient {
    private SagaBossesClient() {}
    private static void body(EntityType<BossMob> t, String id, boolean glow, double room) { EntityRendererRegistry.register(t, c -> new BodyRenderer(c, id, glow, room)); }
    private static void snake(EntityType<Snake> t, String id) { EntityRendererRegistry.register(t, c -> new SnakeRenderer(c, id)); }
    private static void prop(EntityType<Prop> t, String id, boolean glow) { EntityRendererRegistry.register(t, c -> new PropRenderer(c, id, glow)); }
    public static void initClient() {
        body(BossEntities.TROLL, "troll", true, 4); body(BossEntities.DEMENTOR, "dementor", false, 1.5); body(BossEntities.DRAGON, "dragon", true, 22); EntityRendererRegistry.register(BossEntities.VOLDEMORT, VoldemortRenderer::new); body(BossEntities.STONE_KNIGHT, "stone_knight", true, 2); body(BossEntities.SILVER_STAG, "silver_stag", false, 2);
        body(BossEntities.DEATH_EATER, "death_eater", true, 1.2); body(BossEntities.DEATH_EATER_1, "death_eater_1", true, 1.2); body(BossEntities.DEATH_EATER_2, "death_eater_2", true, 1.2);
        snake(BossEntities.BASILISK, "basilisk"); snake(BossEntities.NAGINI, "nagini"); snake(BossEntities.FIRE_SNAKE, "fire_snake");
        prop(BossEntities.CLUB, "prop_club", false); prop(BossEntities.CHANDELIER, "prop_chandelier", true); prop(BossEntities.BARREL, "prop_barrel", false); prop(BossEntities.EGG, "prop_egg", false); prop(BossEntities.ROAST, "prop_roast", false); prop(BossEntities.CUP, "prop_cup", true); prop(BossEntities.DIARY, "prop_diary", false); prop(BossEntities.PHOENIX, "prop_phoenix", true); EntityRendererRegistry.register(BossEntities.CHAIN, ChainRenderer::new);
        EntityRendererRegistry.register(BossEntities.PART, NoopRenderer::new); EntityRendererRegistry.register(BossEntities.MARK, MarkRenderer::new); EntityRendererRegistry.register(BossEntities.CURSE, CurseRenderer::new);
        ClientPlayNetworking.registerGlobalReceiver(Music.TYPE, (m, c) -> FightMusic.play(m.track(), m.fade())); ClientTickEvents.END_CLIENT_TICK.register(FightMusic::tick); ClientPlayConnectionEvents.DISCONNECT.register((h, mc) -> { FightMusic.clear(); FightNotes.clear(); });
        FightNotes.init(); ClientPlayNetworking.registerGlobalReceiver(Note.TYPE, (n, c) -> FightNotes.take(n));
    }
}
