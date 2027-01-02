import com.google.gson.*;
import com.mojang.serialization.Codec;
import com.mojang.serialization.JsonOps;
import dev.saga.core.api.Dialogue;
import dev.saga.core.api.Objectives.Objective;
import dev.saga.guide.Net;
import io.netty.buffer.Unpooled;
import net.fabricmc.fabric.impl.networking.PayloadTypeRegistryImpl;
import net.minecraft.advancements.Advancement;
import net.minecraft.core.BlockPos;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.data.registries.VanillaRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.RegistryOps;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.phys.Vec3;

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.stream.Stream;

/** Reads every advancement, recipe and book chapter with the game's (and The Four Houses') own codecs and sends every packet through its codec.
 * Items of our own mod are not registered here, so they are read as paper; gen/data.py checks their names against design/items.json. */
public class DataCheck {
    static int bad, good;
    static <T> void read(Path dir, String what, Codec<T> codec, RegistryOps<JsonElement> ops) throws IOException {
        try (Stream<Path> s = Files.walk(dir)) {
            for (Path p : s.filter(f -> f.toString().endsWith(".json")).toList()) {
                String t = Files.readString(p).replaceAll("\"id\": \"(hogwarts_saga|four_houses):[a-z0-9_]+\"", "\"id\": \"minecraft:paper\"").replaceAll("(\"[A-Z]\"|\"items\"): \"(hogwarts_saga|four_houses):[a-z0-9_]+\"", "$1: \"minecraft:paper\"").replaceAll("\"recipes\": \"hogwarts_saga:[a-z0-9_]+\"", "\"recipes\": \"minecraft:chest\"");
                JsonObject raw = JsonParser.parseString(Files.readString(p)).getAsJsonObject();
                if (raw.has("fabric:load_conditions")) { var k = net.fabricmc.fabric.api.resource.conditions.v1.ResourceCondition.LIST_CODEC.parse(JsonOps.INSTANCE, raw.get("fabric:load_conditions")); if (k.isError()) { bad++; System.out.println("PROBLEM condition " + p + ": " + k.error().get().message()); } }
                else if (raw.toString().replaceAll("\"(parent|recipe|recipes|translate)\":(\"[^\"]*\"|\\[[^\\]]*\\])", "").matches(".*\"(hogwarts_saga|four_houses):.*") && !what.equals("book chapter")) { bad++; System.out.println("PROBLEM " + p + " needs a load condition"); }
                var r = codec.parse(ops, JsonParser.parseString(t)); if (r.isError()) { bad++; System.out.println("PROBLEM " + what + " " + dir.relativize(p) + ": " + r.error().get().message()); } else good++;
            }
        }
    }
    @SuppressWarnings("unchecked") static void trip(CustomPacketPayload p, PayloadTypeRegistryImpl<RegistryFriendlyByteBuf> reg) {
        var b = new RegistryFriendlyByteBuf(Unpooled.buffer(), RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY));
        StreamCodec<RegistryFriendlyByteBuf, CustomPacketPayload> c = (StreamCodec<RegistryFriendlyByteBuf, CustomPacketPayload>) (Object) reg.get(p.type().id()).codec();
        c.encode(b, p); var q = c.decode(b); if (!p.equals(q) || b.readableBytes() > 0) { bad++; System.out.println("PROBLEM packet " + p + " became " + q); } else good++;
    }
    public static void main(String[] a) throws Exception {
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), true); net.minecraft.SharedConstants.tryDetectVersion(); Bootstrap.bootStrap(); System.setOut(out);
        new net.fabricmc.fabric.impl.resource.conditions.ResourceConditionsImpl().onInitialize();      // the game does this when Fabric API starts
        Path data = Path.of(a[0]).getParent().getParent().resolve("data/hogwarts_saga"); var ops = VanillaRegistries.createReloadableLookup(VanillaRegistries.createWorldLookup()).createSerializationContext(JsonOps.INSTANCE);
        read(data.resolve("advancement"), "advancement", Advancement.CODEC, ops); read(data.resolve("recipe"), "recipe", Recipe.CODEC, ops); read(data.resolve("wizard_book"), "book chapter", com.magicwizard.book.BookChapter.CODEC, ops);
        System.out.println(good + " data files read");
        Net.register(); var down = (PayloadTypeRegistryImpl<RegistryFriendlyByteBuf>) PayloadTypeRegistryImpl.CLIENTBOUND_PLAY; var up = (PayloadTypeRegistryImpl<RegistryFriendlyByteBuf>) PayloadTypeRegistryImpl.SERVERBOUND_PLAY;
        Component x = Component.literal("x"), k = Component.translatable("guide.hogwarts_saga.menu", 3); var o = new Objective(k, x, new BlockPos(-260, 30, 330), 1, 3); var bare = new Objective(x, null, null, 0, 0); var l = new Dialogue.Line(x, k, "cold");
        trip(new Net.Goals(List.of(o, bare), -1, null), down); trip(new Net.Goals(List.of(), 2, bare), down); trip(new Net.Talk(7, -1, List.of(l, l), List.of(x, k)), down); trip(new Net.Subtitle(l, 60), down); trip(new Net.Card(3, x, k), down);
        trip(new Net.Toast(x, k, "minecraft:map"), down); trip(new Net.Ask(4, k, 200), down); trip(new Net.Ping(new Vec3(1.5, -20, 3), 88, x, 0xFFB3202C), down); CompoundTag t = new CompoundTag(); t.putInt("a", 1); trip(new Net.Journal(t), down);
        trip(new Net.Answer(7, 0), up); trip(new Net.AskAnswer(4, true), up); trip(new Net.Action("travel", "great_hall"), up);
        System.out.println(good + " checks passed, " + bad + " problems"); System.exit(bad == 0 ? 0 : 1);
    }
}
