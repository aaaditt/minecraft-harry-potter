package dev.saga.score;

import dev.saga.core.api.Saga;
import dev.saga.core.api.SagaTick;
import dev.saga.core.api.Skills;
import dev.saga.core.api.Subject;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.fabric.api.event.player.UseItemCallback;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.phys.Vec3;

/** Things of other modules that answer a click but made no sound. We only listen: every handler passes the click on. */
final class Touch {
    private Touch() {}
    private static final Identifier FIRST = Saga.id("score_listens");
    /** Item of our namespace -> sound when it is used. */
    private static final Map<String, String> ITEMS = Map.of("remembrall", "item.remembrall", "chocolate_frog", "item.frog_box", "frog_card", "item.card", "enchanted_letter", "item.letter", "howler", "item.letter", "butterbeer", "item.mug", "star_chart", "item.star_chart");
    /** Furniture without a voice of its own -> sound when its screen opens. */
    private static final Map<String, String> BLOCKS = Map.of("wandmakers_bench", "castle.prop", "quidditch_crate", "castle.trunk", "owl_post_box", "item.parchment");
    private static final Set<UUID> CLOAKED = new HashSet<>();
    private static final Map<UUID, Long> LAST = new HashMap<>();

    static void init() {
        UseItemCallback.EVENT.addPhaseOrdering(FIRST, net.fabricmc.fabric.api.event.Event.DEFAULT_PHASE); UseBlockCallback.EVENT.addPhaseOrdering(FIRST, net.fabricmc.fabric.api.event.Event.DEFAULT_PHASE); UseEntityCallback.EVENT.addPhaseOrdering(FIRST, net.fabricmc.fabric.api.event.Event.DEFAULT_PHASE);
        UseItemCallback.EVENT.register(FIRST, (p, l, hand) -> {
            if (!(p instanceof ServerPlayer sp) || p.isSpectator()) return InteractionResult.PASS; ItemStack s = p.getItemInHand(hand); String id = ours(BuiltInRegistries.ITEM.getKey(s.getItem())), say = ITEMS.get(id);
            if (id.equals("chocolate_frog") && caught(s)) say = null;
            if (say != null && calm(p) && !p.getCooldowns().isOnCooldown(s) && !(id.equals("butterbeer") && !p.canEat(true))) play(sp, id.equals("star_chart") && (Skills.getRank(sp, Subject.ASTRONOMY) < 1 || !Saga.inHogwarts(sp)) ? "item.parchment" : say, p.position().add(0, 1, 0), .8f); return InteractionResult.PASS;
        });
        UseBlockCallback.EVENT.register(FIRST, (p, l, hand, hit) -> {
            if (!(p instanceof ServerPlayer sp) || p.isSpectator() || hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS; String id = ours(BuiltInRegistries.BLOCK.getKey(l.getBlockState(hit.getBlockPos()).getBlock())); if (id.isEmpty()) return InteractionResult.PASS;
            boolean change = p.isSecondaryUseActive() && p.mayBuild() && p.getMainHandItem().isEmpty() && p.mayInteract(sp.level(), hit.getBlockPos());
            String say = p.isSecondaryUseActive() ? change && id.equals("portrait") ? "castle.picture" : change && cycles(l.getBlockState(hit.getBlockPos())) ? "castle.prop" : null : BLOCKS.get(id);
            if (say != null && calm(p)) play(sp, say, Vec3.atCenterOf(hit.getBlockPos()), .8f); return InteractionResult.PASS;
        });
        UseEntityCallback.EVENT.register(FIRST, (p, l, hand, e, hit) -> {
            if (!(p instanceof ServerPlayer sp) || p.isSpectator() || hand != InteractionHand.MAIN_HAND) return InteractionResult.PASS; String id = ours(BuiltInRegistries.ENTITY_TYPE.getKey(e.getType())); ItemStack s = p.getMainHandItem();
            if (id.equals("fire_crab") && (s.is(Items.KELP) || s.is(Items.SEAGRASS) || s.is(ItemTags.FISHES))) play(sp, "creature.content", e.position(), .9f); else if (id.equals("carriage") && !p.isPassenger()) play(sp, "grounds.wheel", e.position(), 1); return InteractionResult.PASS;
        });
        SagaTick.every("score", "cloak", 2, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) cloak(p); });
        ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { CLOAKED.remove(h.player.getUUID()); LAST.remove(h.player.getUUID()); });
    }
    /** A held button clicks five times a second; one sound is enough. */
    private static boolean calm(Player p) { long now = p.level().getGameTime(); Long last = LAST.put(p.getUUID(), now); return last == null || now - last > 8 || now < last; }
    /** The frog that was caught again has no box any more: its second look. */
    private static boolean caught(ItemStack s) { var d = s.get(DataComponents.CUSTOM_MODEL_DATA); return d != null && d.getFloat(0) != null && d.getFloat(0) == 1; }
    private static String ours(Identifier id) { return id.getNamespace().equals(Saga.MOD_ID) ? id.getPath() : ""; }
    /** The same test the props make: they have a second look to change to. */
    private static boolean cycles(net.minecraft.world.level.block.state.BlockState s) { return s.getProperties().stream().anyMatch(q -> q.getName().equals("variant") || q.getName().equals("look")); }
    private static void cloak(ServerPlayer p) {
        boolean on = p.isUsingItem() && p.isInvisible() && ours(BuiltInRegistries.ITEM.getKey(p.getUseItem().getItem())).equals("invisibility_cloak");
        if (on ? CLOAKED.add(p.getUUID()) : CLOAKED.remove(p.getUUID())) play(p, on ? "item.cloak_on" : "item.cloak_off", p.position().add(0, 1, 0), .7f);
    }
    private static void play(Player p, String name, Vec3 at, float volume) { p.level().playSound(null, at.x, at.y, at.z, SagaScore.sound(name), SoundSource.PLAYERS, volume, .96f + p.getRandom().nextFloat() * .08f); }
}
