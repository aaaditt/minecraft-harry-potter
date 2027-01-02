package dev.saga.magic.shop;

import com.magicwizard.entity.*;
import com.magicwizard.item.*;
import com.magicwizard.quest.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.*;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.*;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.*;
import net.minecraft.world.*;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.*;
import net.minecraft.world.phys.*;

import java.util.*;
import java.util.function.Supplier;

/** Our own shops: goods for everybody from the first day, some of them only for a rank, a daily stock for sweets, and money back when the story teaches what you had bought. */
public final class Shops {
    private Shops() {}
    /** One line in the ledger. rank is what it takes; stock 0 = as many as you like, else per player and day. */
    public record Good(String key, Supplier<ItemStack> item, long price, Subject subject, int rank, int stock) {}
    public record Shop(String id, String marker, List<Good> goods) {}
    private static final Map<String, Shop> ALL = new LinkedHashMap<>(); private static final Map<UUID, Map.Entry<String, Vec3>> OPEN = new HashMap<>();
    /** Saga people who sell something; the other three are keepers of The Four Houses. */
    private static final Map<String, String> SELLERS = Map.of("ollivander", "ollivander", "rosmerta", "rosmerta", "flume", "flume", "gladrags", "gladrags", "fred", "zonko", "george", "zonko", "wendeline", "wendeline");
    private static Supplier<ItemStack> saga(String id) { return () -> BuiltInRegistries.ITEM.getOptional(Saga.id(id)).map(ItemStack::new).orElse(ItemStack.EMPTY); }
    private static Good good(String id, long price) { return new Good(id, saga(id), price, null, 0, 0); }
    private static Good good(String id, long price, int stock) { return new Good(id, saga(id), price, null, 0, stock); }
    private static Good scroll(String spell, int galleons, Subject s, int rank) { return new Good("spell:" + spell, () -> { var x = Mag.spell(spell); return x == null ? ItemStack.EMPTY : SpellScrollItem.create(x); }, galleons * Purse.GALLEON, s, rank, 0); }
    private static Good broom(BroomType t, int galleons) { return new Good("broom:" + t.id(), () -> new ItemStack(ModItems.BROOMS.get(t)), galleons * Purse.GALLEON, null, 0, 0); }
    static {
        long G = Purse.GALLEON, S = Purse.SICKLE;
        add("barnaby", "hogsmeade.scrolls", scroll("flipendo", 3, null, 0), scroll("flagrate", 5, null, 0), scroll("expelliarmus", 5, null, 0), scroll("protego", 6, null, 0), scroll("diffindo", 6, null, 0), scroll("aguamenti", 6, null, 0), scroll("incendio", 7, null, 0), scroll("desmaius", 8, Subject.DEFENCE, 1), scroll("evanesco", 8, Subject.TRANSFIGURATION, 1), scroll("impedimenta", 9, Subject.DEFENCE, 1), scroll("petrificus_totalus", 10, Subject.DUELLING, 1), scroll("engorgio", 12, Subject.CHARMS, 2), scroll("reducio", 12, Subject.CHARMS, 2), scroll("patronus", 15, Subject.DEFENCE, 2), scroll("confringo", 20, Subject.DUELLING, 2),
            // what the story teaches can be learned without it too
            scroll("revelio", 5, null, 0), scroll("rennervate", 6, null, 0), scroll("sonorus", 5, null, 0), scroll("episkey", 8, Subject.POTIONS, 1), scroll("point_me", 7, Subject.ASTRONOMY, 1), scroll("ascendio", 8, Subject.CHARMS, 1), scroll("accio", 12, Subject.CHARMS, 2), scroll("incarcerous", 12, Subject.DUELLING, 2), scroll("apparate", 40, Subject.CHARMS, 3), scroll("protego_maxima", 30, Subject.DEFENCE, 3), scroll("piertotum_locomotor", 30, Subject.TRANSFIGURATION, 3));
        add("mirabel", "hogsmeade.brooms", broom(BroomType.SHOOTING_STAR, 4), broom(BroomType.NIMBUS_2000, 15), broom(BroomType.NIMBUS_2001, 30), broom(BroomType.FIREBOLT, 80), good("broom_kit", G), good("broom_twigs", 3 * S));
        add("ollivander", "hogsmeade.ollivander", good("wand_core_unicorn_hair", 4 * G), good("wand_core_dragon_heartstring", 4 * G), good("wand_core_phoenix_feather", 4 * G), good("wandmakers_bench", 2 * G));
        add("rosmerta", "hogsmeade.broomsticks", good("butterbeer", 3 * S), good("pumpkin_juice", 2 * S), good("shepherds_pie", 4 * S), good("treacle_tart", 3 * S));
        add("flume", "hogsmeade.honeydukes", good("chocolate_frog", 5 * S, 12), good("every_flavour_beans", 2 * S), good("pumpkin_pasty", 2 * S));
        add("zonko", "hogsmeade.zonko", good("howler", S), good("dungbomb", 2 * S), good("decoy_detonator", 5 * S), good("extendable_ears", 5 * S), good("portrait", 10 * S));
        add("gladrags", "hogsmeade.gladrags", good("school_robe", G), good("dress_robe", G), good("house_scarf", 8 * S));
        add("wendeline", "hogsmeade.post", good("enchanted_letter", S), good("owl_post_box", G), good("remembrall", 2 * G));
        add("griphook", "hogsmeade.gringotts");
    }
    private static void add(String id, String marker, Good... g) { ALL.put(id, new Shop(id, marker, List.of(g))); }
    public static Collection<Shop> all() { return ALL.values(); }

    // ---- the ledger
    private static CompoundTag bought(ServerPlayer p) { return Mag.sub(Mag.data(p), "bought"); }
    private static int left(ServerPlayer p, Good g) { if (g.stock == 0) return 99; CompoundTag d = Mag.sub(Mag.data(p), "stock"); long day = p.level().getServer().overworld().getGameTime() / 24000; if (d.getLongOr("day", -1) != day) { for (String k : List.copyOf(d.keySet())) d.remove(k); d.putLong("day", day); } return Math.max(0, g.stock - d.getIntOr(g.key, 0)); }
    /** Null if it can be bought. */
    private static Component refusal(ServerPlayer p, Good g) {
        if (g.key.startsWith("spell:") && Mag.knows(p, g.key.substring(6))) return Component.translatable("shop.hogwarts_saga.known"); if (p.hasInfiniteMaterials()) return null;
        if (g.subject != null && Skills.getRank(p, g.subject) < g.rank) return Component.translatable("shop.hogwarts_saga.rank", g.subject.title(), Component.translatable("magic.hogwarts_saga.rank." + g.rank));
        if (left(p, g) <= 0) return Component.translatable("shop.hogwarts_saga.sold_out"); return Purse.can(p, g.price) ? null : Component.translatable("shop.hogwarts_saga.poor");
    }
    private static void put(CompoundTag t, String key, ServerPlayer p, Component c) { ComponentSerialization.CODEC.encodeStart(p.registryAccess().createSerializationContext(NbtOps.INSTANCE), c).result().ifPresent(x -> t.put(key, x)); }
    public static void open(ServerPlayer p, String id, Vec3 at) { OPEN.put(p.getUUID(), Map.entry(id, at)); send(p, id); }
    private static void send(ServerPlayer p, String id) {
        Shop s = ALL.get(id); if (s == null) return; CompoundTag t = new CompoundTag(); t.putString("id", id); t.putLong("purse", Purse.total(p)); for (String c : List.of("galleon", "sickle", "knut")) t.putInt(c, QuestService.count(p, new QuestItem("four_houses:" + c, 1, ""))); ListTag l = new ListTag(); var ops = p.registryAccess().createSerializationContext(NbtOps.INSTANCE);
        for (Good g : s.goods) { ItemStack i = g.item.get(); if (i.isEmpty()) continue; CompoundTag e = new CompoundTag(); e.putString("key", g.key); e.putLong("price", g.price); ItemStack.CODEC.encodeStart(ops, i).result().ifPresent(x -> e.put("item", x)); Component no = refusal(p, g); if (no != null) put(e, "no", p, no); if (g.stock > 0) e.putInt("left", left(p, g)); l.add(e); } t.put("goods", l); Net.send(p, "shop", t);
    }
    private static boolean near(ServerPlayer p, String id) { var o = OPEN.get(p.getUUID()); return o != null && o.getKey().equals(id) && o.getValue().distanceTo(p.position()) < 10; }
    private static void buy(ServerPlayer p, String id, String key, int n) {
        if (!near(p, id)) return; Good g = ALL.get(id).goods.stream().filter(x -> x.key.equals(key)).findFirst().orElse(null); if (g == null) return; n = Math.clamp(n, 1, 16); if (g.item.get().getMaxStackSize() == 1 && g.stock == 0) n = 1; int done = 0;
        for (; done < n && refusal(p, g) == null && Purse.pay(p, g.price); done++) { ItemStack i = g.item.get(); if (g.stock > 0) { CompoundTag d = Mag.sub(Mag.data(p), "stock"); d.putInt(g.key, d.getIntOr(g.key, 0) + 1); } if (g.key.startsWith("spell:") || g.key.startsWith("broom:")) if (!p.hasInfiniteMaterials()) bought(p).putLong(g.key, g.price); Rewards.deliver(p, i); }
        if (done > 0) { Mag.dirty(p); Mag.sound(p.level(), "mastery.coin", p.position(), 1, 1); } send(p, id);
    }
    /** The story gives something that was bought before: the price comes back. Returns true if so. */
    public static boolean refund(ServerPlayer p, String key) { long k = bought(p).getLongOr(key, 0); if (k <= 0) return false; bought(p).remove(key); Mag.dirty(p); Purse.give(p, k); Mag.say(p, "refund", Purse.text(k)); return true; }
    /** Gringotts: all coins into the largest, or one coin into smaller ones. */
    private static void change(ServerPlayer p, String what) {
        if (!near(p, "griphook")) return; String[] c = {"four_houses:galleon", "four_houses:sickle", "four_houses:knut"}; if (what.equals("sum")) { long all = Purse.total(p); for (String x : c) { QuestItem q = new QuestItem(x, 1, ""); int n = QuestService.count(p, q); if (n > 0) QuestService.take(p, q, n); } Purse.give(p, all); }
        else { int i = what.equals("galleon") ? 0 : what.equals("sickle") ? 1 : -1; if (i < 0) return; QuestItem q = new QuestItem(c[i], 1, ""); if (QuestService.count(p, q) < 1) return; QuestService.take(p, q, 1); QuestItem r = new QuestItem(c[i + 1], i == 0 ? 17 : 29, ""); Rewards.deliver(p, r.stack()); }
        Mag.sound(p.level(), "mastery.coin", p.position(), 1, 1.1f); send(p, "griphook");
    }

    // ---- the three shopkeepers of The Four Houses, who are nobody of the story
    private record Keeper(String id, CreatureLook look, String marker) {}
    private static final List<Keeper> KEEPERS = List.of(new Keeper("barnaby", CreatureLook.BARNABY, "hogsmeade.scrolls"), new Keeper("mirabel", CreatureLook.MIRABEL, "hogsmeade.brooms"), new Keeper("griphook", CreatureLook.GOBLIN, "hogsmeade.gringotts"));
    private static String tag(Keeper k) { return "saga_keeper_" + k.id; }
    private static void keep(net.minecraft.server.MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s); if (l == null || l.players().isEmpty()) return;
        for (Keeper k : KEEPERS) {
            List<BlockPos> m = Markers.path(k.marker); if (m.isEmpty()) continue; BlockPos at = m.getFirst(); Vec3 v = Vec3.atBottomCenterOf(at); if (l.players().stream().noneMatch(p -> p.distanceToSqr(v) < 40 * 40) || !l.isPositionEntityTicking(at)) continue;
            List<WizardEntity> here = l.getEntitiesOfClass(WizardEntity.class, AABB.ofSize(v, 40, 20, 40), e -> e.entityTags().contains(tag(k))); for (int i = 1; i < here.size(); i++) here.get(i).discard(); if (!here.isEmpty()) { WizardEntity e = here.getFirst(); if (e.distanceToSqr(v) > 9) e.snapTo(v.x, v.y, v.z, e.homeYaw(), 0); continue; }
            WizardEntity e = WizardEntity.create(l, k.look); CreatureTraits d = CreatureTraits.DEFAULT; CreatureTraits t = new CreatureTraits(d.aggroRange(), 0, 0, true, true, true, false, d.bossColor(), d.bossStyle(), false, d.size(), d.lootChances(), true, false, true, List.of(), true, false);
            e.applyConfig(new CreatureConfig(Component.translatable("shop.hogwarts_saga.keeper." + k.id).getString(), k.look, false, 40, false, 0, 0, List.of(), true, 0, "", t, new CreatureMovement(0, 1, false, 100, true, false, 0), CreatureRole.DEFAULT));
            float yaw = nearestOpen(l, at); e.setHome(v, yaw); e.snapTo(v.x, v.y, v.z, yaw, 0); e.setYHeadRot(yaw); e.setYBodyRot(yaw); e.setCustomName(Component.translatable("shop.hogwarts_saga.keeper." + k.id)); e.addTag(tag(k)); l.addFreshEntity(e);
        }
    }
    /** Looks where the room is widest, so that nobody sells to a wall. */
    private static float nearestOpen(ServerLevel l, BlockPos at) { float best = 0; double d = -1; for (int i = 0; i < 4; i++) { float yaw = i * 90; Vec3 a = Vec3.atBottomCenterOf(at).add(0, 1.6, 0), dir = Vec3.directionFromRotation(0, yaw); var h = l.clip(new net.minecraft.world.level.ClipContext(a, a.add(dir.scale(10)), net.minecraft.world.level.ClipContext.Block.COLLIDER, net.minecraft.world.level.ClipContext.Fluid.NONE, net.minecraft.world.phys.shapes.CollisionContext.empty())); double x = h.getLocation().distanceTo(a); if (x > d) { d = x; best = yaw; } } return best; }

    public static void init() {
        SagaEvents.NPC_TALK.register(SagaEvents.SHOW, (p, who, npc) -> { String s = SELLERS.get(who); if (s == null || !Saga.inHogwarts(p)) return false; List<BlockPos> m = Markers.path(ALL.get(s).marker); if (!m.isEmpty() && npc.distanceToSqr(Vec3.atCenterOf(m.getFirst())) > 30 * 30) return false; open(p, s, npc.position()); return true; });
        UseEntityCallback.EVENT.register((pl, l, h, e, hit) -> { for (Keeper k : KEEPERS) if (e.entityTags().contains(tag(k))) { if (pl instanceof ServerPlayer p && h == InteractionHand.MAIN_HAND) { ((WizardEntity) e).talkTo(p, 100); open(p, k.id, e.position()); } return InteractionResult.SUCCESS_SERVER; } return InteractionResult.PASS; });
        Net.on("buy", (p, t) -> buy(p, t.getStringOr("shop", ""), t.getStringOr("key", ""), t.getIntOr("n", 1))); Net.on("change", (p, t) -> change(p, t.getStringOr("what", "")));
        SagaTick.every("magic", "shopkeepers", 100, Shops::keep);
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> OPEN.remove(h.player.getUUID()));
    }
    /** Names in the ledger that no item belongs to; for the check at start. */
    public static List<String> missing() { return ALL.values().stream().flatMap(s -> s.goods.stream()).filter(g -> g.item.get().isEmpty()).map(Good::key).toList(); }
}
