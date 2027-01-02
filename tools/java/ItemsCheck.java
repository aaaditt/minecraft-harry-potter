import com.google.gson.*;
import com.mojang.serialization.*;
import java.nio.file.*;
import java.util.*;

/** Reads every item definition and item model of the modules with the game's own parsers. Started by tools/items_check.py: ItemsCheck <file with one path a line>. */
public final class ItemsCheck {
    public static void main(String[] a) throws Exception {
        net.minecraft.SharedConstants.tryDetectVersion(); net.minecraft.server.Bootstrap.bootStrap();
        net.minecraft.client.renderer.item.ItemModels.bootstrap(); net.minecraft.client.renderer.item.properties.select.SelectItemModelProperties.bootstrap(); net.minecraft.client.renderer.item.properties.conditional.ConditionalItemModelProperties.bootstrap();
        net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperties.bootstrap(); net.minecraft.client.color.item.ItemTintSources.bootstrap(); net.minecraft.client.renderer.special.SpecialModelRenderers.bootstrap(); hop();
        int bad = 0, defs = 0, models = 0;
        for (String l : Files.readAllLines(Path.of(a[0]))) {
            Path p = Path.of(l); String s = p.toString().replace('\\', '/');
            try (var in = Files.newBufferedReader(p)) {
                if (s.contains("/hogwarts_saga/items/")) { defs++; var r = net.minecraft.client.renderer.item.ClientItem.CODEC.parse(JsonOps.INSTANCE, JsonParser.parseReader(in)); if (r.error().isPresent()) { bad++; System.out.println("BAD " + s + ": " + r.error().get().message()); } }
                else { models++; net.minecraft.client.resources.model.cuboid.CuboidModel.fromStream(in); }
            } catch (Exception e) { bad++; System.out.println("BAD " + s + ": " + e); }
        }
        System.out.println("game parsers: " + defs + " definitions, " + models + " models, " + bad + " bad"); System.exit(bad == 0 ? 0 : 1);
    }
    /** Without mixins: a stand-in for hogwarts_saga:hop, put in the list the way the mod does it. */
    @SuppressWarnings({"unchecked", "rawtypes"}) private static void hop() throws Exception {
        var f = net.minecraft.client.renderer.item.properties.numeric.RangeSelectItemModelProperties.class.getDeclaredField("ID_MAPPER"); f.setAccessible(true);
        ((net.minecraft.util.ExtraCodecs.LateBoundIdMapper) f.get(null)).put(net.minecraft.resources.Identifier.fromNamespaceAndPath("hogwarts_saga", "hop"), MapCodec.unit(new net.minecraft.client.renderer.item.properties.numeric.CustomModelDataProperty(0)));
    }
}
