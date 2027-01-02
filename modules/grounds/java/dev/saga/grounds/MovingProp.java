package dev.saga.grounds;

import dev.saga.core.api.Saga;
import java.util.List;
import java.util.stream.Collectors;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Registry;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityTicker;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockState;

/** A prop with a part that moves: swinging shop sign, waving flag, clock; or smoke. Nothing is stored and nothing runs on the server. */
final class MovingProp extends GroundsProp implements EntityBlock {
    static final List<String> KINDS = List.of("sign", "flag", "clock", "smoke");
    private static BlockEntityType<Part> type;

    MovingProp(Properties p, PropTable.Row row) { super(p, row); }
    static BlockEntityType<Part> type() { return type; }
    static void init(List<Block> blocks) { type = Registry.register(BuiltInRegistries.BLOCK_ENTITY_TYPE, Saga.id("moving_prop"), new BlockEntityType<>(Part::new, blocks.stream().collect(Collectors.toSet()))); }

    /** Marks the place; the client's renderer does the rest. */
    static final class Part extends BlockEntity { Part(BlockPos p, BlockState s) { super(type, p, s); } }

    @Override public BlockEntity newBlockEntity(BlockPos p, BlockState s) { return new Part(p, s); }
    @Override public <T extends BlockEntity> BlockEntityTicker<T> getTicker(Level l, BlockState s, BlockEntityType<T> t) { return l.isClientSide() && is("smoke") ? MovingProp::smoke : null; }
    private static void smoke(Level l, BlockPos p, BlockState s, BlockEntity e) {
        var r = l.getRandom(); if (r.nextInt(9) != 0) return;
        l.addAlwaysVisibleParticle(ParticleTypes.CAMPFIRE_COSY_SMOKE, true, p.getX() + 0.5 + (r.nextDouble() - 0.5) * 0.3, p.getY() + 1.2, p.getZ() + 0.5 + (r.nextDouble() - 0.5) * 0.3, 0.004, 0.06, 0.002);
    }
}
