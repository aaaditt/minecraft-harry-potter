package dev.saga.creatures;

import com.magicwizard.book.WizardBook;
import com.magicwizard.entity.HippogriffEntity;
import com.magicwizard.entity.ModEntities;
import com.magicwizard.entity.NifflerEntity;
import dev.saga.core.api.*;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.Registry;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.item.component.TooltipDisplay;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

import java.util.List;
import java.util.function.Consumer;
import java.util.function.Function;

/** Shiny Button, Silver Whistle, Creature Sketchbook. */
public final class CreatureItems {
    private CreatureItems() {}
    public static final Item BUTTON = item("niffler_treat", Button::new, 64), WHISTLE = item("creature_whistle", Whistle::new, 1), SKETCHBOOK = item("sketchbook", Sketchbook::new, 1);
    private static Item item(String id, Function<Item.Properties, Item> f, int stack) { var k = ResourceKey.create(Registries.ITEM, Saga.id(id)); Item i = Registry.register(BuiltInRegistries.ITEM, k, f.apply(new Item.Properties().setId(k).stacksTo(stack))); Creative.add(Creative.Section.CREATURES, i); return i; }
    static void init() {}

    private abstract static class Told extends Item {
        private final String text; Told(Properties p, String text) { super(p); this.text = text; }
        @Override public void appendHoverText(ItemStack s, TooltipContext c, TooltipDisplay d, Consumer<Component> out, TooltipFlag f) { out.accept(Component.translatable("item.hogwarts_saga." + text + ".tooltip").withStyle(ChatFormatting.GRAY)); }
        @Override public final InteractionResult use(Level l, Player p, InteractionHand hand) { if (p instanceof ServerPlayer sp && l instanceof ServerLevel sl) use(sl, sp, p.getItemInHand(hand)); return InteractionResult.SUCCESS; }
        abstract void use(ServerLevel l, ServerPlayer p, ItemStack s);
    }
    static final class Button extends Told {
        Button(Properties p) { super(p, "niffler_treat"); }
        @Override void use(ServerLevel l, ServerPlayer p, ItemStack s) {
            Vec3 d = p.getLookAngle(); ItemEntity e = new ItemEntity(l, p.getX(), p.getEyeY() - 0.3, p.getZ(), s.copyWithCount(1), d.x * 0.35, d.y * 0.35 + 0.15, d.z * 0.35); e.setPickUpDelay(60); l.addFreshEntity(e); s.consume(1, p); p.getCooldowns().addCooldown(s, 20); l.playSound(null, p.blockPosition(), CreatureSounds.BUTTON, SoundSource.PLAYERS, 0.8f, 1);
        }
    }
    static final class Sketchbook extends Told {
        Sketchbook(Properties p) { super(p, "sketchbook"); }
        /** While you draw it lies open in your hand and the drawing grows: 0 is the closed book, 1 to 3 how far it has come. */
        @Override public void inventoryTick(ItemStack s, ServerLevel l, Entity who, EquipmentSlot slot) {
            int want = (slot == EquipmentSlot.MAINHAND || slot == EquipmentSlot.OFFHAND) && who instanceof ServerPlayer p ? Sightings.drawn(p) : 0; var is = s.get(DataComponents.CUSTOM_MODEL_DATA); int now = is == null || is.getFloat(0) == null ? 0 : Math.round(is.getFloat(0));
            if (want != now) { if (want == 0) s.remove(DataComponents.CUSTOM_MODEL_DATA); else s.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of((float) want), List.of(), List.of(), List.of())); }
        }
        /** The same book: the hand does not dip when a page fills. */
        @Override public boolean allowComponentsUpdateAnimation(Player p, InteractionHand hand, ItemStack old, ItemStack now) { return false; }
        @Override void use(ServerLevel l, ServerPlayer p, ItemStack s) { if (Skills.getRank(p, Subject.CREATURES) < 1) Bonds.note(p, "sketchbook", "sketch_rank", 80); else Bonds.note(p, "sketchbook", "sketches", 60, Bonds.sketches(p), 20); WizardBook.open(p); }
    }
    static final class Whistle extends Told {
        Whistle(Properties p) { super(p, "creature_whistle"); }
        @Override void use(ServerLevel l, ServerPlayer p, ItemStack s) {
            l.playSound(null, p.blockPosition(), CreatureSounds.WHISTLE, SoundSource.PLAYERS, 1.6f, 1); p.getCooldowns().addCooldown(s, 400); Fluffy.lull(p, null);
            if (Skills.getRank(p, Subject.CREATURES) < 2) { say(p, "whistle_rank"); return; } if (!Saga.inHogwarts(p) || !l.canSeeSky(p.blockPosition().above()) || p.isPassenger()) { say(p, "whistle_sky"); return; } if (Bosses.fightOf(p) != null) { say(p, "whistle_fight"); return; }
            Mob best = null; double far = 96 * 96;
            for (Mob m : l.getEntitiesOfClass(Mob.class, p.getBoundingBox().inflate(96), e -> !e.isVehicle() && (e instanceof HippogriffEntity h && h.trusts(p) || e instanceof Thestral t && t.harness == null && !t.scene() && Thestral.sees(p) && t.trusts(p)))) { double d = m.distanceToSqr(p); if (d < far) { far = d; best = m; } }
            Vec3 at = landing(l, p); if (at == null) { say(p, "whistle_sky"); return; }
            if (best != null) { if (far > 12 * 12) best.snapTo(at.x, at.y, at.z, p.getYRot() + 180, 0); best.getNavigation().moveTo(p, 1.4); }
            else if (Bonds.friends(p, "hippogriff")) { HippogriffEntity h = ModEntities.HIPPOGRIFF.create(l, EntitySpawnReason.EVENT); if (h == null) return; h.snapTo(at.x, at.y, at.z, p.getYRot() + 180, 0); h.markNatural(); h.trust(p); l.addFreshEntity(h); h.getNavigation().moveTo(p, 1.4); }
            else if (Bonds.friends(p, "thestral") && Thestral.sees(p)) { Thestral t = Residents.spawn(l, Kinds.THESTRAL, at, 0); if (t == null) return; l.addFreshEntity(t); Residents.GUESTS.add(t); t.getNavigation().moveTo(p, 1.4); }
            else { say(p, "whistle_nobody"); return; } say(p, "whistle_comes");
        }
        private static void say(ServerPlayer p, String k) { Bonds.note(p, "creature_whistle", k, 60); }
        /** A free spot under the sky, 5 to 9 blocks away. */
        private static Vec3 landing(ServerLevel l, ServerPlayer p) {
            for (int i = 0; i < 16; i++) { double a = Math.toRadians(p.getYRot() + 90 + (i % 2 == 0 ? i : -i) * 22.5), r = 5 + i % 5; int x = (int) Math.floor(p.getX() + Math.cos(a) * r), z = (int) Math.floor(p.getZ() + Math.sin(a) * r), y = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z); BlockPos b = new BlockPos(x, y, z); if (Math.abs(y - p.getY()) < 8 && l.getFluidState(b.below()).isEmpty() && l.noCollision(ModEntities.HIPPOGRIFF.getDimensions().makeBoundingBox(x + 0.5, y, z + 0.5))) return Vec3.atBottomCenterOf(b); } return null;
        }
    }
}
