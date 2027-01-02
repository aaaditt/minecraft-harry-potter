package dev.saga.creatures;

import dev.saga.core.api.Saga;
import net.minecraft.core.registries.BuiltInRegistries;
import dev.saga.core.api.Fx;
import dev.saga.core.api.Rewards;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Level;

import java.util.List;

/** Presses food on everybody who comes to the kitchens, one plate every five minutes. Whoever raises a hand is left standing: snap, gone. */
public final class HouseElf extends Creature {
    private static final Item[] FOOD = {Items.PUMPKIN_PIE, Items.BREAD, Items.COOKED_CHICKEN, Items.BAKED_POTATO, Items.COOKIE, Items.MUSHROOM_STEW};
    /** magic's dishes, if they are there. */
    private static final String[] DISHES = {"treacle_tart", "shepherds_pie", "sunday_roast", "sherry_trifle", "porridge", "pumpkin_pasty"};
    private Item plate() { return BuiltInRegistries.ITEM.getOptional(Saga.id(DISHES[random.nextInt(DISHES.length)])).orElse(FOOD[random.nextInt(FOOD.length)]); }
    private int leaving, serving; private ServerPlayer guest;
    public HouseElf(EntityType<? extends HouseElf> t, Level l) { super(t, l); }
    @Override protected void registerGoals() { goalSelector.addGoal(0, new FloatGoal(this)); goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.8, 0.002f)); goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 7)); goalSelector.addGoal(7, new RandomLookAroundGoal(this)); }
    @Override protected int looks() { return 3; }
    @Override protected String[] acts() { return new String[]{"serve", "snap", "bow"}; }
    /** After the snap it is gone: it stays shrunk until the server takes it away. */
    @Override protected com.geckolib.animation.RawAnimation once(String n) { return n.equals("snap") ? com.geckolib.animation.RawAnimation.begin().thenPlayAndHold(n) : super.once(n); }
    @Override protected boolean immortal() { return true; }
    /** Everything that only the other two wear; the tray comes last. */
    private static final List<List<String>> NOT = List.of(List.of("old", "bossy", "tray"), List.of("young", "bossy", "tray"), List.of("young", "old", "tray"));
    @Override public List<String> hidden() { List<String> l = NOT.get(Math.floorMod(look(), 3)); return base().equals("serve") ? l.subList(0, 2) : l; }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p) || leaving > 0 || serving > 0) return InteractionResult.SUCCESS;
        getNavigation().stop(); face(p.position());
        if (Bonds.ready(p, "food", 6000)) { serving = 42; guest = p; base("serve"); sound(CreatureSounds.ELF, 1, 1 + 0.08f * look()); Bonds.say(p, "house_elf", "elf.food." + (1 + random.nextInt(4)), "warm", 80); Bonds.friend(p, "house_elf", this); }
        else { act("bow"); sound(CreatureSounds.ELF, 0.8f, 1.1f); Bonds.say(p, "house_elf", "elf.wait." + (1 + random.nextInt(4)), "warm", 80); }
        return InteractionResult.SUCCESS;
    }
    @Override protected void think(ServerLevel l) {
        if (serving > 0 && --serving == 0) { base(""); if (guest != null && !guest.isRemoved() && guest.isAlive()) Rewards.deliver(guest, new ItemStack(plate(), 2)); guest = null; }
        if (leaving > 0 && --leaving == 0) { sound(CreatureSounds.SNAP, 1, 1); Fx.burst(l, "smoke_apparate", position().add(0, 0.6, 0), 0xFFB9A6D8, 0.7f); discard(); }
        if (home != null && every(40) && !blockPosition().closerThan(home, 8)) getNavigation().moveTo(home.getX() + 0.5, home.getY(), home.getZ() + 0.5, 1);
    }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { if (scene() || leaving > 0) return; leaving = 14; act("snap"); Bonds.say(p, "house_elf", "elf.hurt", "cold", 80); }
}
