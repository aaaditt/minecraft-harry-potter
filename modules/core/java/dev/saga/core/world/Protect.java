package dev.saga.core.world;

import dev.saga.core.api.Protection;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.entity.FakePlayer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.event.Event;
import net.fabricmc.fabric.api.event.player.AttackBlockCallback;
import net.fabricmc.fabric.api.event.player.AttackEntityCallback;
import net.fabricmc.fabric.api.event.player.BlockEvents;
import net.fabricmc.fabric.api.event.player.ItemEvents;
import net.fabricmc.fabric.api.event.player.PlayerBlockBreakEvents;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.permissions.Permissions;
import net.minecraft.tags.TagKey;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Display;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.decoration.BlockAttachedEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.BoatItem;
import net.minecraft.world.item.BucketItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.List;
import java.util.function.BooleanSupplier;

/**
 * Hogwarts stays as it was built. Only an operator in creative mode, and our own code inside Protection.bypass, can change it. The mixins in core.mixin ask
 * {@link #guarded(Level)} for explosions, fire, trampling, random ticks and mobs.
 */
public final class Protect {
    private Protect() {}
    /** Blocks whose own use is allowed: doors, levers, chests... Map modules add theirs to the tag. Blocks of mods look after themselves. */
    public static final TagKey<Block> USABLE = TagKey.create(Registries.BLOCK, Saga.id("usable"));
    /** Blocks that keep vanilla random ticks (plants in the greenhouse). Everything else stands still: no melting, rusting, spreading. */
    public static final TagKey<Block> GROWS = TagKey.create(Registries.BLOCK, Saga.id("grows"));
    /** Items of mods that must not be used on blocks here. */
    public static final TagKey<Item> NOT_HERE = TagKey.create(Registries.ITEM, Saga.id("not_at_hogwarts"));

    public static boolean guarded(Level l) { return l.dimension() == Saga.HOGWARTS && !Protection.bypassed(); }
    /** Things that would reach beyond the free plot: explosives, pistons, dispensers. */
    public static final TagKey<Item> NOT_ON_PLOT = TagKey.create(Registries.ITEM, Saga.id("not_on_plot"));
    // the corners as grounds builds them; clients of a server do not know the markers
    private static final BlockPos PLOT_A = new BlockPos(-146, 64, 91), PLOT_B = new BlockPos(-128, 64, 109);
    private static final int PLOT_HEIGHT = 32;
    /** The free plot at Hagrid's, where players may build: everything above the ground between the two corners of the marker grounds.plot. */
    public static boolean plot(Level l, BlockPos p) {
        if (l.dimension() != Saga.HOGWARTS) return false;
        List<BlockPos> c = dev.saga.core.api.Markers.names().contains("grounds.plot") ? dev.saga.core.api.Markers.path("grounds.plot") : List.of(PLOT_A, PLOT_B);
        if (c.size() < 2) return false;
        BlockPos a = c.get(0), b = c.get(1); int y = Math.min(a.getY(), b.getY());
        return p.getX() >= Math.min(a.getX(), b.getX()) && p.getX() <= Math.max(a.getX(), b.getX()) && p.getZ() >= Math.min(a.getZ(), b.getZ()) && p.getZ() <= Math.max(a.getZ(), b.getZ()) && p.getY() >= y && p.getY() < y + PLOT_HEIGHT;
    }
    private static boolean guarded(Level l, Player p) { return guarded(l) && !(p.isCreative() && p.permissions().hasPermission(Permissions.COMMANDS_GAMEMASTER)); }
    private static boolean vanilla(Identifier id) { return id.getNamespace().equals("minecraft"); }
    private static boolean decoration(Entity e) { return e instanceof BlockAttachedEntity || e instanceof ArmorStand || e instanceof Display; }

    static void init() {
        Identifier late = Saga.id("late");                  // other modules listen first
        for (Event<?> e : List.of(PlayerBlockBreakEvents.BEFORE, AttackBlockCallback.EVENT, BlockEvents.USE_ITEM_ON, BlockEvents.USE_WITHOUT_ITEM, ItemEvents.USE_ON, ItemEvents.USE, AttackEntityCallback.EVENT, UseEntityCallback.EVENT)) e.addPhaseOrdering(Event.DEFAULT_PHASE, late);
        PlayerBlockBreakEvents.BEFORE.register(late, (l, p, pos, st, be) -> !guarded(l, p) || plot(l, pos));
        AttackBlockCallback.EVENT.register(late, (p, l, hand, pos, side) -> guarded(l, p) && !p.isSpectator() && !plot(l, pos) ? InteractionResult.FAIL : InteractionResult.PASS);
        BlockEvents.USE_ITEM_ON.register(late, (stack, st, l, pos, p, hand, hit) -> guarded(l, p) && !usable(st) && !plot(l, pos) ? InteractionResult.TRY_WITH_EMPTY_HAND : null);
        BlockEvents.USE_WITHOUT_ITEM.register(late, (st, l, pos, p, hit) -> guarded(l, p) && !usable(st) && !plot(l, pos) ? InteractionResult.PASS : null);
        ItemEvents.USE_ON.register(late, c -> {
            if (c.getPlayer() == null ? !guarded(c.getLevel()) : !guarded(c.getLevel(), c.getPlayer())) return null;
            ItemStack s = c.getItemInHand();
            if (s.getItem() instanceof BlockItem && !s.is(NOT_HERE) && !s.is(NOT_ON_PLOT) && plot(c.getLevel(), new net.minecraft.world.item.context.BlockPlaceContext(c).getClickedPos())) return null;
            if (s.getItem() instanceof BlockItem || s.is(NOT_HERE)) return InteractionResult.FAIL;
            return vanilla(BuiltInRegistries.ITEM.getKey(s.getItem())) ? InteractionResult.PASS : null;             // PASS: eating and throwing still work while looking at a wall
        });
        ItemEvents.USE.register(late, (l, p, hand) -> {
            if (!guarded(l, p)) return null;
            Item i = p.getItemInHand(hand).getItem();
            return i instanceof BucketItem || i instanceof BoatItem || i instanceof BlockItem b && vanilla(BuiltInRegistries.ITEM.getKey(b)) && !p.getItemInHand(hand).has(net.minecraft.core.component.DataComponents.CONSUMABLE) ? InteractionResult.FAIL : null;
        });
        AttackEntityCallback.EVENT.register(late, (p, l, hand, e, hit) -> guarded(l, p) && decoration(e) ? InteractionResult.FAIL : InteractionResult.PASS);
        UseEntityCallback.EVENT.register(late, (p, l, hand, e, hit) -> guarded(l, p) && decoration(e) ? InteractionResult.FAIL : InteractionResult.PASS);
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e, source, amount) -> !(e instanceof ArmorStand && spared(e, source.getEntity())));
    }
    private static boolean usable(BlockState st) { return st.is(USABLE) || !vanilla(BuiltInRegistries.BLOCK.getKey(st.getBlock())); }
    /** For decorations hit by something other than a plain click: arrows, spells, explosions. */
    public static boolean spared(Entity decoration, Entity attacker) {
        return attacker instanceof Player p ? guarded(decoration.level(), p) : guarded(decoration.level());
    }

    // ---- /saga admin selftest
    /** Tries to do harm with a survival player far above the castle. Returns one line per attempt, starting with "ok" or "BROKEN". */
    public static List<String> selftest(ServerLevel l) {
        List<String> out = new ArrayList<>();
        FakePlayer p = FakePlayer.get(l); BlockPos at = new BlockPos(8, 300, 8); BlockState stone = Blocks.STONE.defaultBlockState();
        l.getChunk(at);
        Runnable reset = () -> Protection.bypass(() -> { for (BlockPos q : BlockPos.betweenClosed(at.offset(-3, -1, -3), at.offset(3, 3, 3))) l.setBlock(q, q.getY() == at.getY() ? stone : Blocks.AIR.defaultBlockState(), 18); });
        BooleanSupplier whole = () -> { for (BlockPos q : BlockPos.betweenClosed(at.offset(-3, -1, -3), at.offset(3, 3, 3))) if (l.getBlockState(q) != (q.getY() == at.getY() ? stone : Blocks.AIR.defaultBlockState())) return false; return true; };
        var hit = new BlockHitResult(Vec3.atCenterOf(at).add(0, 0.5, 0), Direction.UP, at, false);
        record Try(String name, Runnable run) {}
        List<Try> tries = new ArrayList<>();
        tries.add(new Try("break a block", () -> p.gameMode.destroyBlock(at)));
        for (Item i : List.of(Items.DIRT, Items.FLINT_AND_STEEL, Items.FIRE_CHARGE, Items.LAVA_BUCKET, Items.WATER_BUCKET, Items.OAK_SIGN, Items.ITEM_FRAME, Items.ARMOR_STAND, Items.END_CRYSTAL, Items.ZOMBIE_SPAWN_EGG, com.magicwizard.item.ModItems.CAULDRON, com.magicwizard.item.ModItems.SORTING_HAT))
            tries.add(new Try("use " + BuiltInRegistries.ITEM.getKey(i).getPath(), () -> { ItemStack s = new ItemStack(i); p.setItemInHand(InteractionHand.MAIN_HAND, s); if (!p.gameMode.useItemOn(p, l, s, InteractionHand.MAIN_HAND, hit).consumesAction()) p.gameMode.useItem(p, l, s, InteractionHand.MAIN_HAND); }));
        tries.add(new Try("explode", () -> l.explode(null, at.getX() + 0.5, at.getY() + 1.5, at.getZ() + 0.5, 4, true, Level.ExplosionInteraction.TNT)));
        tries.add(new Try("mob breaks a block", () -> { var z = net.minecraft.world.entity.EntityTypes.RAVAGER.create(l, net.minecraft.world.entity.EntitySpawnReason.COMMAND); if (z != null) { l.destroyBlock(at, false, z); z.discard(); } }));
        p.snapTo(at.getX() + 0.5, at.getY() + 1, at.getZ() + 0.5, 0, 90);
        var near = new net.minecraft.world.phys.AABB(at).inflate(6);
        for (Try t : tries) {
            reset.run(); for (Entity e : l.getEntities(p, near)) if (!(e instanceof Player)) e.discard();
            String error = null;
            try { t.run.run(); } catch (RuntimeException e) { error = e.toString(); Saga.LOG.error("selftest {}", t.name, e); }
            boolean ok = error == null && whole.getAsBoolean() && l.getEntities(p, near).stream().noneMatch(e -> !(e instanceof Player));
            out.add((ok ? "ok: " : "BROKEN: ") + t.name + (error == null ? "" : " " + error));
        }
        for (Entity e : l.getEntities(p, near)) if (!(e instanceof Player)) e.discard();
        // the other way round: things that must keep working
        reset.run(); Protection.bypass(() -> l.setBlock(at.above(), Blocks.LEVER.defaultBlockState().setValue(net.minecraft.world.level.block.state.properties.BlockStateProperties.ATTACH_FACE, net.minecraft.world.level.block.state.properties.AttachFace.FLOOR), 18));
        p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.DIRT));
        p.gameMode.useItemOn(p, l, p.getMainHandItem(), InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(at.above()), Direction.UP, at.above(), false));
        out.add((l.getBlockState(at.above()).getValueOrElse(net.minecraft.world.level.block.state.properties.BlockStateProperties.POWERED, false) ? "ok: " : "BROKEN: ") + "a lever still works");
        p.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
        Protection.bypass(() -> { for (BlockPos q : BlockPos.betweenClosed(at.offset(-3, -1, -3), at.offset(3, 3, 3))) l.setBlock(q, Blocks.AIR.defaultBlockState(), 18); });
        return out;
    }
}
