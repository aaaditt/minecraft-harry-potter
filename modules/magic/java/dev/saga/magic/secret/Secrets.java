package dev.saga.magic.secret;

import com.magicwizard.item.SpellScrollItem;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.*;
import dev.saga.magic.spell.Control;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.minecraft.core.*;
import net.minecraft.core.component.DataComponents;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.server.network.Filterable;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.*;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.*;
import net.minecraft.world.item.component.WrittenBookContent;
import net.minecraft.world.level.block.*;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/** Finding, saving and rewarding all forty hidden places. The builders made the spots; the forest reports its ten by itself. */
public final class Secrets {
    private Secrets() {}
    /** How a place is found. level: lock (1 to 3), radius or ticks, whatever the kind needs. */
    public enum How { USE, LOCK, REVEAL, NEAR, STAND, SHINE, SPELL, SOUND, OWN, FOREST }
    public record Secret(String id, How how, double level, String spell, List<String> rewards) {}
    private static final Map<String, Secret> ALL = new LinkedHashMap<>();
    private static void add(String id, How how, double level, String spell, String... rewards) { ALL.put(id, new Secret(id, how, level, spell, List.of(rewards))); }
    static {
        String I = "item:hogwarts_saga:";
        add("kitchen_pear", How.USE, 2.5, "", "look:trim_kitchen"); add("trophy_room", How.LOCK, 2, "", "card"); add("prefects_bath", How.OWN, 0, "", I + "gillyweed*2"); add("vanishing_cabinet", How.OWN, 0, ""); add("one_eyed_witch", How.OWN, 0, "");
        add("fourth_mirror", How.STAND, 60, "", "look:trail_cloak"); add("gregory", How.USE, 3, ""); add("fluffy_corridor", How.SOUND, 12, "", "card"); add("snape_cupboard", How.LOCK, 2, ""); add("half_blood_page", How.REVEAL, 6, "");
        add("giant_chess", How.OWN, 0, "", "look:trophy_chess", "card"); add("mirror_room", How.STAND, 200, ""); add("moody_trunk", How.LOCK, 3, "", "spell:disillusionment"); add("headmaster_shelf", How.REVEAL, 6, ""); add("owl_nest", How.NEAR, 3, "");
        add("clock_face", How.OWN, 6, "", "look:twigs_gold"); add("statue_alive", How.SPELL, 3, "finite_incantatem", "card"); add("hourglass_room", How.OWN, 3, "", "look:trim_gems"); add("restricted_section", How.LOCK, 3, ""); add("star_dome", How.OWN, 0, "", "card");
        add("lake_grotto", How.NEAR, 3.5, "", I + "gillyweed*3", "look:trail_lake"); add("boathouse_boat", How.SPELL, 5, "reparo"); add("hagrid_garden", How.SPELL, 8, "engorgio", "card"); add("pitch_locker", How.LOCK, 1, "", "look:trim_jersey"); add("shack_wallpaper", How.REVEAL, 7, "", "card");
        add("hogs_head_portrait", How.OWN, 0, ""); add("honeydukes_cellar", How.NEAR, 3, "", I + "chocolate_frog*2"); add("graveyard_crypt", How.SHINE, 4, ""); add("station_platform", How.NEAR, 1.7, "", "look:trail_steam"); add("dragon_eggshell", How.OWN, 0, "", I + "dragon_scale");
        for (String s : List.of("flying_car", "thestral_clearing", "bowtruckle_tree", "hermit_camp")) add(s, How.FOREST, 0, ""); add("centaur_circle", How.FOREST, 0, "", "card"); add("unicorn_glade", How.FOREST, 0, "", I + "wand_core_unicorn_hair"); add("webbed_hollow", How.FOREST, 0, "", "look:trail_web", "card");
        add("still_pool", How.FOREST, 0, "", "card"); add("giant_nest", How.FOREST, 0, "", "card", "item:minecraft:amethyst_shard*6"); add("hollow_oak", How.FOREST, 0, "", I + "mandrake*2", "card");
    }
    public static Collection<Secret> all() { return ALL.values(); }
    private static CompoundTag found(ServerPlayer p) { return Mag.sub(Mag.data(p), "secrets"); }
    public static boolean has(ServerPlayer p, String id) { return found(p).getBooleanOr(id, false); }
    public static int count(ServerPlayer p) { return found(p).size(); }
    private static BlockPos at(String id) { var l = Markers.path("secret." + id); return l.isEmpty() ? null : l.get(0); }
    private static boolean near(String id, BlockPos b, double r) { BlockPos m = at(id); return m != null && m.closerThan(b, r); }

    public static void find(ServerPlayer p, String id) {
        Secret s = ALL.get(id); if (s == null || has(p, id)) return; found(p).putBoolean(id, true); Mag.dirty(p); int n = count(p);
        Vec3 v = at(id) == null ? Mag.mid(p) : Vec3.atCenterOf(at(id)); Fx.burst(p.level(), "revelio_wave", v, 0xFFE0B04A, 1); Fx.sound(p.level(), "magic.secret", p.position(), 0.9f, 1);
        Dialogue.toast(p, Component.translatable("magic.hogwarts_saga.secret_found", n, ALL.size()), Component.translatable("secret.hogwarts_saga." + id), "minecraft:spyglass");
        for (String r : s.rewards) if (r.equals("card")) Cards.draw(p); else Rewards.give(p, r); extra(p, id); var h = SagaState.get(p).player(p).house(); if (h != null) SagaState.get(p).addPoints(h, 3, "points.hogwarts_saga.secret"); else Rewards.give(p, "points*3");
        SagaEvents.happened(p, "secret." + id); Saga.advance(p, "secrets/root"); if (n >= 20) Saga.advance(p, "secrets/twenty"); if (n >= ALL.size()) Saga.advance(p, "secrets/forty"); if (id.equals("kitchen_pear")) Saga.advance(p, "explore/kitchens");
        String c = switch (id) { case "flying_car" -> "car"; case "centaur_circle" -> "circle"; case "unicorn_glade" -> "glade"; case "thestral_clearing" -> "thestrals"; case "webbed_hollow" -> "hollow"; case "still_pool" -> "pool"; default -> null; }; if (c != null) Saga.advance(p, "explore/forest", c);
    }
    private static void extra(ServerPlayer p, String id) {
        switch (id) {
            case "kitchen_pear" -> { for (Item i : List.of(MagicItems.TART, MagicItems.PIE, MagicItems.TRIFLE)) Rewards.deliver(p, new ItemStack(i, 2)); }
            case "snape_cupboard" -> { for (Item i : List.of(Items.GHAST_TEAR, Items.RABBIT_FOOT, Items.GLOW_INK_SAC)) Rewards.deliver(p, new ItemStack(i, i == Items.RABBIT_FOOT ? 1 : 2)); Rewards.deliver(p, new ItemStack(Items.GLOWSTONE_DUST, 6)); }
            case "headmaster_shelf" -> Rewards.deliver(p, book("treasures", 6)); case "star_dome" -> Rewards.deliver(p, new ItemStack(Items.GLOW_INK_SAC, 3));
            case "boathouse_boat" -> { ItemStack b = new ItemStack(Items.DARK_OAK_BOAT); b.set(DataComponents.ITEM_NAME, Component.translatable("magic.hogwarts_saga.lantern_boat")); Rewards.deliver(p, b); Rewards.deliver(p, new ItemStack(Items.LANTERN, 2)); }
            case "station_platform" -> { Rewards.deliver(p, new ItemStack(MagicItems.PASTY, 3)); Rewards.deliver(p, new ItemStack(MagicItems.SCARF)); }
            case "owl_nest" -> { ItemStack l = new ItemStack(MagicItems.LETTER); CompoundTag t = new CompoundTag(); t.putString("key", "lost"); t.putBoolean("sealed", true); l.set(MagicItems.INFO, t); Rewards.deliver(p, l); }
            case "pitch_locker" -> Rewards.deliver(p, new ItemStack(MagicItems.QUAFFLE)); case "mirror_room" -> cloak(p); default -> {}
        }
    }
    static ItemStack book(String key, int pages) { ItemStack b = new ItemStack(Items.WRITTEN_BOOK); List<Filterable<Component>> l = new ArrayList<>(); for (int i = 0; i < pages; i++) l.add(Filterable.passThrough(Component.translatable("book.hogwarts_saga." + key + "." + i))); b.set(DataComponents.WRITTEN_BOOK_CONTENT, new WrittenBookContent(Filterable.passThrough("Four Treasures"), "Hogwarts Library", 1, l, true)); return b; }
    private static void cloak(ServerPlayer p) {
        CompoundTag d = Mag.data(p); if (d.getBooleanOr("cloak", false)) return; d.putBoolean("cloak", true); Mag.dirty(p); Rewards.deliver(p, new ItemStack(MagicItems.CLOAK)); Dialogue.card(List.of(p), Component.translatable("magic.hogwarts_saga.behind_mirror"), new ItemStack(MagicItems.CLOAK).getHoverName());
    }

    // ---- asked by the spells
    /** Alohomora at a block. Counts old locks for the Field Note. */
    public static boolean unlock(ServerPlayer p, BlockPos pos, int level) {
        for (Secret s : ALL.values()) {
            if (s.how != How.LOCK || !near(s.id, pos, 4) || has(p, s.id)) continue; if (level < s.level) { Mag.say(p, "lock_harder", rank((int) s.level)); return false; }
            if (s.id.equals("snape_cupboard") && watched(p)) { Mag.say(p, "snape_looks"); return false; } CompoundTag locks = Mag.sub(Mag.data(p), "locks"); locks.putBoolean(s.id, true); if (locks.size() >= 3) Skills.note(p, Subject.CHARMS, "old_locks"); Fx.burst(p.level(), "key_click", Vec3.atCenterOf(pos), SpellPalette.of("alohomora").main(), 1); find(p, s.id); return true;
        } return false;
    }
    private static Component rank(int n) { return Component.translatable("magic.hogwarts_saga.rank." + n); }
    private static boolean watched(ServerPlayer p) { LivingEntity e = Mag.nearest(p.level(), p.position(), 9, x -> "snape".equals(Npcs.idOf(x)) || "filch".equals(Npcs.idOf(x))); return e != null && !CloakItem.hidden(p) && e.hasLineOfSight(p); }
    /** Revelio: what it shows on the map near you, and what it finds. */
    public static void reveal(ServerPlayer p, double range, int ticks, boolean caches) {
        if (!Saga.inHogwarts(p)) return; List<Long> show = new ArrayList<>(); int marks = 0;
        for (Secret s : ALL.values()) { BlockPos b = at(s.id); if (b == null || !b.closerThan(p.blockPosition(), range)) continue; if (s.how == How.REVEAL && b.closerThan(p.blockPosition(), s.level)) find(p, s.id); if (s.how != How.FOREST && !has(p, s.id) || caches) show.add(b.asLong()); marks++; }
        for (String m : Markers.names()) if (m.startsWith("scroll.") && Markers.path(m).get(0).closerThan(p.blockPosition(), range)) show.add(Markers.path(m).get(0).asLong()); stars(p, marks);
        CompoundTag t = new CompoundTag(); t.putLongArray("at", show.stream().mapToLong(Long::longValue).toArray()); t.putInt("ticks", ticks); t.putDouble("range", range); Net.send(p, "reveal", t);
    }
    private static void stars(ServerPlayer p, int n) { if (n == 0) return; CompoundTag d = Mag.sub(Mag.data(p), "marks"); for (Secret s : ALL.values()) if (near(s.id, p.blockPosition(), 8)) d.putBoolean(s.id, true); if (d.size() >= 3) Skills.note(p, Subject.ASTRONOMY, "star_marks"); }
    /** Lumos, every second. */
    public static void shine(ServerPlayer p, double r) {
        if (!Saga.inHogwarts(p)) return; for (Secret s : ALL.values()) { BlockPos b = at(s.id); if (b == null || !b.closerThan(p.blockPosition(), r)) continue; if (!has(p, s.id)) { Fx.burst(p.level(), "sparkle", Vec3.atCenterOf(b).add(0, 0.8, 0), 0xFFFFE9B0, 0.7f); if (s.how != How.FOREST) Skills.note(p, Subject.CHARMS, "hidden_sign"); } stars(p, 1); if (s.how == How.SHINE && b.closerThan(p.blockPosition(), s.level)) find(p, s.id); }
    }
    public static boolean wants(ServerPlayer p, BlockPos b, String spell) { for (Secret s : ALL.values()) if (s.how == How.SPELL && s.spell.equals(spell) && near(s.id, b, s.level)) { boolean first = !has(p, s.id); find(p, s.id); return first; } return false; }
    public static List<BlockPos> nearest(ServerPlayer p, int n) { if (!Saga.inHogwarts(p)) return List.of(); return ALL.values().stream().filter(s -> !has(p, s.id) && at(s.id) != null).map(s -> at(s.id)).sorted(Comparator.comparingDouble(b -> b.distSqr(p.blockPosition()))).limit(n).toList(); }

    // ---- world
    private static final Map<UUID, int[]> STAND = new HashMap<>(), CLICKS = new HashMap<>(); private static final Map<UUID, Integer> BUSY = new HashMap<>();
    public static void init() {
        SagaEvents.HAPPENED.register(SagaEvents.STATE, (p, what, n) -> { if (what.equals("fluffy.lulled") && near("fluffy_corridor", p.blockPosition(), 24)) find(p, "fluffy_corridor"); if (what.startsWith("forest.")) { String id = what.substring(7); if (id.equals("tunnel")) passage(p, "willow"); else if (ALL.containsKey(id)) find(p, id); } });
        SagaTick.every("magic", "secrets", 10, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) if (Saga.inHogwarts(p) && !p.isSpectator()) watch(p); });
        UseBlockCallback.EVENT.register((pl, l, h, hit) -> { if (h != InteractionHand.MAIN_HAND || !(pl instanceof ServerPlayer p) || !Saga.inHogwarts(p) || p.isShiftKeyDown()) return InteractionResult.PASS; return use(p, hit.getBlockPos()) ? InteractionResult.SUCCESS_SERVER : InteractionResult.PASS; });
        SagaEvents.SPELL_CAST.register((p, id) -> { if (id.equals("arresto_momentum") && Saga.inHogwarts(p) && near("clock_face", p.blockPosition(), 9)) find(p, "clock_face"); });
        Net.on("chess", Chess::move);
        net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents.DISCONNECT.register((h, s) -> { UUID u = h.player.getUUID(); STAND.remove(u); CLICKS.remove(u); BUSY.remove(u); });
    }
    private static void watch(ServerPlayer p) {
        BlockPos me = p.blockPosition(); String standing = null;
        for (Secret s : ALL.values()) { BlockPos b = at(s.id); if (b == null || !b.closerThan(me, 14)) continue; double d = Math.sqrt(b.distSqr(me));
            if (s.how == How.NEAR && d <= s.level) find(p, s.id); if (s.how == How.STAND && d <= 3 && p.getDeltaMovement().horizontalDistance() < 0.02) standing = s.id;
            if (s.id.equals("hourglass_room") && d <= 4 && Control.has(p, Control.Kind.SMALL)) find(p, s.id); if (s.id.equals("restricted_section") && d <= 4 && CloakItem.hidden(p) && night(p)) find(p, s.id); }
        int[] st = STAND.computeIfAbsent(p.getUUID(), u -> new int[1]); if (standing == null) { st[0] = 0; return; } st[0] += 10; Secret s = ALL.get(standing); if (st[0] == 60 && standing.equals("mirror_room")) Mag.say(p, "mirror_shows", house(p)); if (st[0] >= s.level && st[0] - 10 < s.level) { if (has(p, standing)) { if (standing.equals("mirror_room")) cloak(p); } else find(p, standing); }
    }
    private static Component house(ServerPlayer p) { var h = SagaState.get(p).player(p).house(); return Component.translatable("magic.hogwarts_saga.cup_of." + (h == null ? "nobody" : h.id())); }
    private static boolean night(ServerPlayer p) { int t = SchoolTime.get(p); return t > 13000 && t < 23000; }
    private static boolean free(ServerPlayer p) { if (Mag.now() < BUSY.getOrDefault(p.getUUID(), 0)) return false; BUSY.put(p.getUUID(), Mag.now() + 10); return true; }
    private static void passage(ServerPlayer p, String id) { SagaEvents.happened(p, "passage." + id); Saga.advance(p, "explore/passages", id); Mag.sub(Mag.data(p), "passages").putBoolean(id, true); Mag.dirty(p); }
    private static boolean hop(ServerPlayer p, String id, BlockPos b) {
        for (String[] e : new String[][]{{"a", "b"}, {"b", "a"}}) { var l = Markers.path("passage." + id + "." + e[0]); if (l.isEmpty() || !Markers.has("passage." + id + "." + e[1]) || !l.get(0).closerThan(b, 3.2) && !(id.equals("witch") && e[0].equals("b") && near("honeydukes_cellar", b, 2))) continue; if (Travel.refusal(p) != null || Bosses.fightOf(p) != null) return false; if (free(p)) { Travel.hop(p, "passage." + id + "." + e[1]); passage(p, id); } return true; } return false;
    }
    private static void ask(ServerPlayer p, String key, int right, Runnable ok) { List<Component> c = new ArrayList<>(); for (int i = 0; i < 4; i++) c.add(Component.translatable("magic.hogwarts_saga.ask." + key + "." + i)); Dialogue.open(p, null, new Dialogue.Script(List.of(new Dialogue.Line(Component.translatable("magic.hogwarts_saga.ask." + key + ".who"), Component.translatable("magic.hogwarts_saga.ask." + key), "neutral")), c), i -> { if (i == right) ok.run(); else if (i >= 0) Mag.say(p, "ask_wrong"); }); }
    private static int password(ServerPlayer p) { return Math.floorMod(p.getUUID().hashCode(), 4); }

    private static boolean use(ServerPlayer p, BlockPos b) {
        ItemStack held = p.getMainHandItem(); Block block = p.level().getBlockState(b).getBlock(); String name = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(block).getPath();
        if (name.equals("portrait") && free(p)) { boolean tell = !has(p, "prefects_bath") && p.getRandom().nextInt(3) == 0; Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.translatable("magic.hogwarts_saga.portrait"), tell ? Component.translatable("magic.hogwarts_saga.portrait.password", Component.translatable("magic.hogwarts_saga.ask.bath." + password(p))) : Component.translatable("magic.hogwarts_saga.portrait." + p.getRandom().nextInt(12)), "neutral"), 80); return true; }
        if ((block instanceof NoteBlock || block instanceof JukeboxBlock) && near("fluffy_corridor", b, 12)) { if (block instanceof NoteBlock || held.has(DataComponents.JUKEBOX_PLAYABLE)) find(p, "fluffy_corridor"); return false; }
        if (scrolls(p, b)) return true;
        if (near("kitchen_pear", b, 2.6)) { if (!free(p)) return true; if (!has(p, "kitchen_pear")) { Mag.sound(p.level(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.pear")), p.position(), 1, 1); find(p, "kitchen_pear"); } else table(p); return true; }
        if (near("prefects_bath", b, 3) && !has(p, "prefects_bath")) { if (free(p)) ask(p, "bath", password(p), () -> find(p, "prefects_bath")); return true; }
        if (near("vanishing_cabinet", b, 3)) { cabinet(p, held); return true; } var twin = Markers.path("diagon.cabinet"); if (!twin.isEmpty() && twin.get(0).closerThan(b, 3) && mended(p)) { if (free(p)) Travel.hop(p, "secret.vanishing_cabinet"); return true; }
        if (near("one_eyed_witch", b, 3)) { if (!has(p, "one_eyed_witch")) { if (free(p)) ask(p, "witch", 1, () -> { find(p, "one_eyed_witch"); hop2(p, "witch"); }); return true; } return hop(p, "witch", b); }
        if (near("gregory", b, 3)) { find(p, "gregory"); return hop(p, "gregory", b); } if (near("fourth_mirror", b, 3) && !has(p, "fourth_mirror")) { Mag.say(p, "mirror_late"); return true; }
        for (String id : List.of("gregory", "mirror", "witch")) if (Mag.sub(Mag.data(p), "passages").contains(id) || has(p, id.equals("mirror") ? "fourth_mirror" : id.equals("witch") ? "one_eyed_witch" : "gregory") || Markers.has("passage." + id + ".b") && Markers.path("passage." + id + ".b").get(0).closerThan(b, 2.5)) if (hop(p, id, b)) return true;
        if (near("giant_chess", b, 4) && !has(p, "giant_chess")) { if (free(p)) Chess.open(p); return true; }
        if (near("moody_trunk", b, 2.5) && !has(p, "moody_trunk")) { rhythm(p); return true; }
        if (near("star_dome", b, 2.5) && !has(p, "star_dome")) { if (free(p)) dial(p); return true; }
        if (near("dragon_eggshell", b, 2.6) && !has(p, "dragon_eggshell")) { Stage now = SagaState.get(p).stage(); if ((now == Stage.C4_FLYING || now == Stage.C4_DRAGON) && StoryMode.sceneAt(p.level().getServer(), b, 60) || Bosses.near(b, 60)) Mag.say(p, "rock_guarded"); else find(p, "dragon_eggshell"); return true; }
        if (near("hogs_head_portrait", b, 5) && held.is(MagicItems.BUTTERBEER) && !has(p, "hogs_head_portrait")) { Mag.spend(p, held); find(p, "hogs_head_portrait"); return true; }
        { if (near("graveyard_crypt", b, 3.5) && has(p, "graveyard_crypt")) return cursed(p, "avada_kedavra"); if (near("restricted_section", b, 4) && has(p, "restricted_section")) return cursed(p, "imperio"); var camp = Markers.path("boss.voldemort_return"); if (!camp.isEmpty() && camp.get(0).closerThan(b, 4)) return cursed(p, "crucio"); }
        return plates(p, b, name);
    }
    private static void hop2(ServerPlayer p, String id) { if (Markers.has("passage." + id + ".b") && Bosses.fightOf(p) == null) { Travel.hop(p, "passage." + id + ".b"); passage(p, id); } }
    static boolean over(ServerPlayer p) { return SagaState.get(p).reached(Stage.C8_AFTER); }
    /** The cabinet leads to its twin as soon as the story has told what it is. */
    private static boolean mended(ServerPlayer p) { return SagaState.get(p).reached(Stage.C5_TOWER); }
    /** You may take it, and you may put it back: the same click returns it. It lets itself be taken by a Defence Expert, or by anybody once the story is over. */
    private static boolean cursed(ServerPlayer p, String spell) {
        ItemStack h = p.getMainHandItem(); CompoundTag d = Mag.sub(Mag.data(p), "cursed"); if (!free(p)) return true; if (!over(p) && Skills.getRank(p, Subject.DEFENCE) < Skills.EXPERT) { Mag.say(p, "cursed_shut"); return true; } if (h.is(com.magicwizard.item.ModItems.SPELL_SCROLL) && spell.equals(com.magicwizard.quest.QuestItem.spellOf(h))) { h.shrink(1); d.putBoolean(spell, false); Mag.dirty(p); Mag.say(p, "cursed_back"); return true; }
        if (d.getBooleanOr(spell, false)) return false; d.putBoolean(spell, true); Mag.dirty(p); Rewards.deliver(p, SpellScrollItem.create(Mag.spell(spell))); Fx.screen(p, "low_light", 60); Mag.say(p, "cursed_found"); return true;
    }
    /** Scrolls that lie in the castle: marker scroll.<spell>, once for each player. */
    private static boolean scrolls(ServerPlayer p, BlockPos b) {
        for (String m : Markers.names()) { if (!m.startsWith("scroll.") || !Markers.path(m).get(0).closerThan(b, 2.6)) continue; String id = m.substring(7); CompoundTag d = Mag.sub(Mag.data(p), "scrolls"); if (Mag.spell(id) == null || d.contains(id) || Mag.knows(p, id)) continue; d.putBoolean(id, true); Mag.dirty(p); Rewards.deliver(p, SpellScrollItem.create(Mag.spell(id))); Mag.say(p, "scroll_found"); return true; } return false;
    }
    /** The kitchens and the plates of the Great Hall: hot food, three helpings a school day. */
    private static final List<Item> FOOD = List.of(MagicItems.PORRIDGE, MagicItems.PIE, MagicItems.ROAST, MagicItems.TART, MagicItems.TRIFLE, MagicItems.PUMPKIN_JUICE);
    private static void table(ServerPlayer p) {
        CompoundTag d = Mag.data(p); long day = p.level().getServer().overworld().getGameTime() / 24000; if (d.getLongOr("meal_day", -1) != day) { d.putLong("meal_day", day); d.putInt("meals", 0); } int n = d.getIntOr("meals", 0); if (n >= 6) { Mag.say(p, "plates_empty"); return; } d.putInt("meals", n + 1); Mag.dirty(p);
        int t = SchoolTime.get(p.level().getServer()); Item i = n % 2 == 1 ? MagicItems.PUMPKIN_JUICE : t > 22500 || t < 4000 ? MagicItems.PORRIDGE : FOOD.get(1 + p.getRandom().nextInt(4)); Rewards.deliver(p, new ItemStack(i)); Fx.burst(p.level(), "sparkle", p.getEyePosition().add(p.getLookAngle()), 0xFFE0B04A, 0.6f);
    }
    /** Empty hand on a plate, a cake or a table lamp's candle in the Great Hall. */
    private static boolean plates(ServerPlayer p, BlockPos b, String block) {
        if (!p.getMainHandItem().isEmpty() || !Anchors.GREAT_HALL.pos().closerThan(b, 42) || Math.abs(b.getY() - Anchors.GREAT_HALL.pos().getY()) > 4) return false; Block x = p.level().getBlockState(b).getBlock();
        if (!(x instanceof CakeBlock || x instanceof CandleBlock || x instanceof FlowerPotBlock || x instanceof DecoratedPotBlock || x instanceof SlabBlock || x instanceof StairBlock || x instanceof CarpetBlock || block.contains("plate") || block.contains("table") || block.contains("trapdoor"))) return false; if (b.getY() < Anchors.GREAT_HALL.pos().getY() || b.getY() > Anchors.GREAT_HALL.pos().getY() + 1) return false; if (free(p)) table(p); return true;
    }
    private static void cabinet(ServerPlayer p, ItemStack held) {
        if (!free(p)) return; CompoundTag d = Mag.data(p); if (mended(p) && p.isShiftKeyDown() == false && held.isEmpty() && Markers.has("diagon.cabinet")) { find(p, "vanishing_cabinet"); Travel.hop(p, "diagon.cabinet"); return; } if (held.isEmpty()) { Mag.say(p, "cabinet_empty"); return; }
        int c = Math.clamp(SagaState.get(p).chapter(), 1, 7); Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.translatable("magic.hogwarts_saga.cabinet_note"), Component.translatable("magic.hogwarts_saga.cabinet." + c, held.getHoverName()), c >= 6 ? "cold" : "neutral"), 100); Mag.sound(p.level(), SoundEvents.ENDER_CHEST_CLOSE, p.position(), 0.8f, 0.7f); d.putInt("cabinet", d.getIntOr("cabinet", 0) + 1); find(p, "vanishing_cabinet");
    }
    /** Seven clicks in one even beat. */
    private static void rhythm(ServerPlayer p) {
        int now = Mag.now(); int[] c = CLICKS.computeIfAbsent(p.getUUID(), u -> new int[]{0, 0, 0}); int gap = now - c[0]; if (gap < 3) return; if (c[1] == 0 || gap > 40) { c[1] = 1; c[2] = 0; } else if (c[2] == 0) { c[2] = gap; c[1] = 2; } else if (Math.abs(gap - c[2]) <= 4) c[1]++; else { c[1] = 1; c[2] = 0; Mag.say(p, "rhythm_lost"); }
        c[0] = now; Mag.sound(p.level(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.lock_click")), p.position(), 0.8f, 0.9f + c[1] * 0.05f); if (c[1] >= 7) { CLICKS.remove(p.getUUID()); find(p, "moody_trunk"); }
    }
    private static void dial(ServerPlayer p) {
        ask(p, "season", -2, () -> {}, i -> { List<Component> c = new ArrayList<>(); for (int k = 0; k < 3; k++) c.add(Component.translatable("magic.hogwarts_saga.month." + (i * 3 + k))); Dialogue.open(p, null, new Dialogue.Script(List.of(new Dialogue.Line(Component.translatable("magic.hogwarts_saga.ask.season.who"), Component.translatable("magic.hogwarts_saga.ask.month"), "neutral")), c), k -> { if (k < 0) return; Mag.data(p).putInt("birth_month", i * 3 + k); Mag.dirty(p); Fx.burst(p.level(), "dial", Mag.mid(p), 0xFFB08D57, 1.5f); find(p, "star_dome"); }); });
    }
    private static void ask(ServerPlayer p, String key, int right, Runnable ok, java.util.function.IntConsumer any) { List<Component> c = new ArrayList<>(); for (int i = 0; i < 4; i++) c.add(Component.translatable("magic.hogwarts_saga.ask." + key + "." + i)); Dialogue.open(p, null, new Dialogue.Script(List.of(new Dialogue.Line(Component.translatable("magic.hogwarts_saga.ask." + key + ".who"), Component.translatable("magic.hogwarts_saga.ask." + key), "neutral")), c), i -> { if (i >= 0) any.accept(i); }); }
}
