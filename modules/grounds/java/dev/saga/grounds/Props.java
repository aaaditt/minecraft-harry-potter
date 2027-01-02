package dev.saga.grounds;

import dev.saga.core.api.Creative;
import dev.saga.core.api.Saga;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;

/** Registers every row of {@link PropTable}. */
public final class Props {
    private Props() {}
    private static final Map<String, Block> ALL = new HashMap<>();
    /** Parts that only the renderer uses. */
    private static final Set<String> HIDDEN = Set.of("shop_sign_body", "house_flag_cloth", "clock_hand");
    public static Block get(String id) { return ALL.get(id); }

    private static final class Railing extends IronBarsBlock { Railing(Properties p) { super(p); } }
    private static SoundType sound(String s) { return switch (s) { case "metal" -> SoundType.METAL; case "stone" -> SoundType.STONE; case "wool" -> SoundType.WOOL; case "grass" -> SoundType.GRASS; default -> SoundType.WOOD; }; }

    static void init() {
        List<Block> moving = new ArrayList<>();
        for (var r : PropTable.ROWS) {
            var k = ResourceKey.create(Registries.BLOCK, Saga.id(r.id()));
            var p = BlockBehaviour.Properties.of().strength(1).sound(sound(r.sound())).setId(k); if (!r.kind().equals("full")) p.noOcclusion();
            if (r.light() > 0) p.lightLevel(s -> s.getBlock() instanceof GroundsProp g ? g.glow(s) : 0);
            Block b = r.kind().equals("full") ? new Block(p) : r.kind().equals("railing") ? new Railing(p) : MovingProp.KINDS.contains(r.kind()) ? new MovingProp(p, r) : r.kind().equals("wet") ? new WetProp(p, r) : new GroundsProp(p, r);
            Registry.register(BuiltInRegistries.BLOCK, k, b); ALL.put(r.id(), b); if (b instanceof MovingProp) moving.add(b);
            if (HIDDEN.contains(r.id())) continue;
            var ik = ResourceKey.create(Registries.ITEM, Saga.id(r.id()));
            Creative.add(Creative.Section.FURNITURE, Registry.register(BuiltInRegistries.ITEM, ik, new BlockItem(b, new Item.Properties().setId(ik).useBlockDescriptionPrefix())));
        }
        MovingProp.init(moving);
    }
}
