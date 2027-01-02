package dev.saga.bosses;

import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import dev.saga.bosses.entity.BossEntities;
import dev.saga.core.api.BossId;
import dev.saga.core.api.Saga;
import io.netty.buffer.Unpooled;
import java.io.InputStreamReader;
import java.io.Reader;
import java.util.List;
import net.minecraft.SharedConstants;
import net.minecraft.client.renderer.item.ClientItem;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.DefaultAttributes;

/** Checks that need the game's classes and Fabric, but not a running game. */
public final class BossProbe {
    static int bad;
    static void check(String what, boolean ok) { System.out.println((ok ? "PASS " : "FAIL ") + what); if (!ok) bad++; }
    @SuppressWarnings("unchecked") public static void run() throws Exception {
        SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
        try { SagaBosses.init(); check("server part starts", true); } catch (Throwable t) { t.printStackTrace(System.out); check("server part starts", false); }
        for (BossId id : BossId.values()) check("fight registered: " + id.id(), registered(id));
        boolean e = true; for (var l : List.of(BossEntities.MOBS, BossEntities.SNAKES)) for (Object o : l) { var t = (EntityType<? extends net.minecraft.world.entity.LivingEntity>) o; boolean k = DefaultAttributes.hasSupplier(t) && !t.canSerialize() && !t.canSummon(); if (!k) System.out.println("     " + EntityType.getKey(t)); e &= k; } check("bodies have attributes, are never saved and cannot be summoned", e);
        check("sounds registered", BuiltInRegistries.SOUND_EVENT.keySet().stream().filter(i -> i.getPath().startsWith("bosses.")).count() == 37);
        var b = new RegistryFriendlyByteBuf(Unpooled.buffer(), RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY)); Note n = new Note(Component.translatable("bosses.hogwarts_saga.hint.taps", 2, 6), 110, true); Note.CODEC.encode(b, n); check("note packet", Note.CODEC.decode(b).equals(n) && b.readableBytes() == 0);
        Music m = new Music("troll", 30); Music.CODEC.encode(b, m); check("music packet", Music.CODEC.decode(b).equals(m) && b.readableBytes() == 0);
        net.minecraft.client.renderer.item.ItemModels.bootstrap(); net.minecraft.client.renderer.item.properties.select.SelectItemModelProperties.bootstrap();
        for (String i : new String[]{"basilisk_fang", "nagini_scale", "dragon_scale"}) {
            check("item " + i, BuiltInRegistries.ITEM.containsKey(Saga.id(i))); var r = ClientItem.CODEC.parse(JsonOps.INSTANCE, JsonParser.parseReader(open("items/" + i))); check("item definition " + i + r.error().map(x -> ": " + x.message()).orElse(""), r.isSuccess());
            for (String k : new String[]{""}) try (Reader in = open("models/item/" + i + k)) { net.minecraft.client.resources.model.cuboid.CuboidModel.fromStream(in); check("model " + i + k, true); } catch (Exception x) { check("model " + i + k + ": " + x, false); }
        }
        try { Class.forName("dev.saga.bosses.client.MarkRenderer"); dev.saga.bosses.client.SagaBossesClient.initClient(); check("client part starts", true); } catch (Throwable t) { t.printStackTrace(System.out); check("client part starts", false); }
        System.out.println(bad == 0 ? "ALL PASS" : bad + " FAILED");
    }
    private static Reader open(String p) { return new InputStreamReader(BossProbe.class.getResourceAsStream("/assets/hogwarts_saga/" + p + ".json"), java.nio.charset.StandardCharsets.UTF_8); }
    private static boolean registered(BossId id) throws Exception { for (var f : dev.saga.core.api.Bosses.class.getDeclaredFields()) if (java.util.Map.class.isAssignableFrom(f.getType())) { f.setAccessible(true); if (((java.util.Map<?, ?>) f.get(null)).containsKey(id)) return true; } return false; }
}
