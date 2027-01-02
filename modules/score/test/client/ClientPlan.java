package dev.sagatest.client;

import dev.saga.core.api.Saga;
import java.lang.reflect.Field;
import java.util.*;
import java.util.function.Consumer;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.Identifier;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityTypes;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;

import static dev.sagatest.client.SagaTestClient.*;

/** What plays where, in the real game. It reads which sounds the engine was given and which voices live; whether that is beautiful it cannot say. */
final class ClientPlan {
    private static final List<String> HEARD = new ArrayList<>(); private static boolean on; private static int told; private static Entity made;
    private static void listen() { if (on) return; on = true; mc.getSoundManager().addListener((s, e, r) -> { HEARD.add(s.getIdentifier().toString()); if (s.getSource() == SoundSource.MUSIC && ++told < 60) Saga.LOG.info("MUSIC starts: {}", s.getIdentifier()); }); }
    private static Object get(String cls, String field, Object of) { try { Field f = Class.forName("dev.saga.score." + cls).getDeclaredField(field); f.setAccessible(true); return f.get(of); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } }
    private static String music() { return String.valueOf(get("client.Orchestra", "playing", null)); }
    /** Ends a silence. */
    private static void hurry() { once("hurry", () -> { try { Object c = get("client.Orchestra", "CONDUCTOR", null); Field f = c.getClass().getDeclaredField("pause"); f.setAccessible(true); f.setInt(c, 1); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } }); }
    @SuppressWarnings("unchecked") private static Set<String> voices() { Set<String> s = new TreeSet<>(); ((Map<String, List<SoundInstance>>) get("client.Ears", "VOICES", null)).forEach((k, l) -> { for (SoundInstance v : l) if (mc.getSoundManager().isActive(v) && v.getVolume() > .02f) s.add(k); }); return s; }
    private static void server(String name, Consumer<ServerPlayer> run) { once(name, () -> { var s = mc.getSingleplayerServer(); s.executeBlocking(() -> run.accept(s.getPlayerList().getPlayers().getFirst())); }); }
    private static void cmd(String line) { server(line, p -> p.level().getServer().getCommands().performPrefixedCommand(p.level().getServer().createCommandSourceStack(), line)); }
    private static void stand(String what, double x, double y, double z) { server("go to " + what, p -> { ServerLevel l = p.level().getServer().getLevel(Saga.HOGWARTS); p.teleportTo(l, x + .5, y, z + .5, Set.of(), 0, 0, true); }); step(what, 1200, () -> { if (mc.level != null && mc.gui.screen() != null && mc.gui.screen().getClass().getName().startsWith("dev.saga.")) mc.gui.setScreen(null); return mc.level != null && mc.level.dimension() == Saga.HOGWARTS && mc.gui.screen() == null && mc.level.hasChunk((int) x >> 4, (int) z >> 4); }); pause(130); }
    private static void hour(int h) { cmd("execute in hogwarts_saga:hogwarts run time set " + Math.floorMod(h * 1000 - 6000, 24000)); }
    private static void hears(String where, String... want) { once("ears " + where, () -> { Set<String> v = voices(); Saga.LOG.info("HAS at {}: music {}, voices {}", where, music(), v); check(v.containsAll(List.of(want)), where + " sounds of " + List.of(want) + ": " + v); }); }
    private static void plays(String where, String... any) { hurry(); pause(70); once("music " + where, () -> check(List.of(any).contains(music()), where + " plays " + music() + " of " + List.of(any))); }
    static void net() {}
    static void title() { once("listen", ClientPlan::listen); pause(220); once("title music", () -> { Object v = get("client.Orchestra", "voice", null); check("title".equals(music()) && mc.getSoundManager().isActive((SoundInstance) v) && ((SoundInstance) v).getVolume() > .5f, "the menu plays " + music()); }); shot("menu"); }
    static void plan(String which) {
        once("overworld", () -> { HEARD.clear(); int n = 0; for (String s : (Set<String>) ((Map<String, ?>) get("ScoreSounds", "ALL", null)).keySet()) { var e = mc.getSoundManager().getSoundEvent(Saga.id(s)); boolean ok = e != null && !e.getSound(net.minecraft.util.RandomSource.create()).getLocation().getPath().contains("empty") && e.getSubtitle() != null && !e.getSubtitle().getString().startsWith("subtitles."); if (!ok) check(false, "event " + s); else n++; } check(n > 100, n + " events have files and subtitles"); });
        pause(100); once("other worlds", () -> check(music().equals("null") && voices().isEmpty(), "no saga music in the overworld: " + music() + " " + voices()));
        cmd("gamemode creative @a"); cmd("gamerule advance_time false"); cmd("gamerule advance_weather false"); cmd("gamerule spawn_mobs false"); hour(12);
        stand("courtyard", 0, 81, 60); pause(900); plays("arrival", "title"); stand("fountain", -10, 81, 60); hears("fountain", "amb.fountain"); shot("fountain");
        stand("great hall", 40, 81, -14); hears("great hall at noon", "amb.hall"); shot("hall"); stand("tower clock", 0, 111, 27); hears("clock", "amb.clock");
        stand("gryffindor", 70, 111, -60); hears("common room", "amb.fire"); once("forget", () -> HEARD.clear());
        stand("potions", -42, 71, -25); hears("potions", "amb.cauldron", "amb.hall_air"); stand("library", 45, 91, 40); hears("library", "amb.library"); stand("greenhouse", -85, 81, 60); hears("greenhouse", "amb.greenhouse"); stand("owlery", -95, 111, 20); hears("owlery", "amb.tower_wind");
        stand("lake", 108, 64, 232); hears("lake", "amb.shore"); stand("inn", 0, 64, 286); hears("inn", "amb.tavern"); stand("station", 75, 64, 331); hears("station", "amb.steam");
        hour(23); stand("grounds", -60, 66, 133); hears("night", "amb.crickets"); cmd("execute in hogwarts_saga:hogwarts run weather rain"); pause(160); stand("class", -45, 91, 24); hears("rain", "amb.rain_glass"); cmd("execute in hogwarts_saga:hogwarts run weather clear"); pause(150); hears("dry again"); once("no rain", () -> check(!voices().contains("amb.rain_glass"), "the windows are quiet when it is dry"));
        // single sounds: let the clock of chance run fast
        stand("portraits", -25, 91, -14); once("fast", HEARD::clear); step("singles", 6000, () -> { try { Field f = Class.forName("dev.saga.score.client.Ears").getDeclaredField("rest"); f.setAccessible(true); f.setInt(null, 0); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } return HEARD.stream().filter(s -> s.startsWith("hogwarts_saga:score.place.")).distinct().count() >= 3; }); once("list", () -> Saga.LOG.info("HAS singles {}", new TreeSet<>(HEARD)));
        // danger, a fight's own music, a broom
        hour(12); stand("danger", -150, 66, 0); server("foe", p -> { Mob m = EntityTypes.HUSK.create(p.level(), EntitySpawnReason.COMMAND); m.setNoAi(true); m.setSilent(true); m.setPersistenceRequired(); m.snapTo(p.getX() + 4, p.getY(), p.getZ()); p.level().addFreshEntity(m); m.setAggressive(true); made = m; }); pause(110); once("danger", () -> { check(music().equals("danger"), "danger plays " + music()); HEARD.clear(); }); pause(60); once("captions", () -> check(HEARD.stream().noneMatch(s -> s.contains(":score.music") || s.contains(":score.amb") || s.contains(":vfx.place.forest") || s.contains(":vfx.mood.wind")), "long sounds do not stay in the subtitles: " + new TreeSet<>(HEARD)));
        once("waltz", () -> mc.getSoundManager().play(new SimpleSoundInstance(Saga.id("story.waltz"), SoundSource.MUSIC, 1, 1, SoundInstance.createUnseededRandom(), false, 0, SoundInstance.Attenuation.NONE, 0, 0, 0, true))); pause(60); once("yields", () -> check(music().equals("null"), "steps back for other music: " + music())); once("stop waltz", () -> mc.getSoundManager().stop(Saga.id("story.waltz"), SoundSource.MUSIC)); server("foe away", p -> made.discard()); pause(200);
        server("broom", p -> { var t = BuiltInRegistries.ENTITY_TYPE.stream().filter(x -> BuiltInRegistries.ENTITY_TYPE.getKey(x).toString().startsWith("four_houses:") && BuiltInRegistries.ENTITY_TYPE.getKey(x).getPath().contains("broom")).findFirst().orElseThrow(); made = t.create(p.level(), EntitySpawnReason.COMMAND); made.snapTo(p.getX(), p.getY() + 12, p.getZ()); made.setNoGravity(true); p.level().addFreshEntity(made); p.startRiding(made, true, true); }); pause(10); hurry(); pause(70); once("flying", () -> { Saga.LOG.info("HAS ride {}", mc.player.getVehicle()); check(music().equals("flying"), "a broom plays " + music()); }); server("off", p -> { p.stopRiding(); made.discard(); });
        // what was silent
        for (String i : new String[]{"remembrall", "enchanted_letter", "frog_card", "star_chart", "chocolate_frog"}) { once("forget", HEARD::clear); server("use " + i, p -> { ItemStack s = new ItemStack(BuiltInRegistries.ITEM.getValue(Saga.id(i))); p.setItemInHand(InteractionHand.MAIN_HAND, s); p.gameMode.useItem(p, p.level(), s, InteractionHand.MAIN_HAND); }); pause(14); once("heard " + i, () -> check(HEARD.stream().anyMatch(s -> s.startsWith("hogwarts_saga:score.item.")), i + " is heard: " + HEARD)); once("close", () -> mc.gui.setScreen(null)); pause(10); }
        once("forget", HEARD::clear); server("cloak", p -> { p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(BuiltInRegistries.ITEM.getValue(Saga.id("invisibility_cloak")))); p.startUsingItem(InteractionHand.MAIN_HAND); }); pause(20); server("cloak off", ServerPlayer::releaseUsingItem); pause(20); once("cloak heard", () -> check(HEARD.contains("hogwarts_saga:score.item.cloak_on") && HEARD.contains("hogwarts_saga:score.item.cloak_off"), "the cloak: " + HEARD));
        for (String c : new String[]{"niffler", "hippogriff"}) { once("forget", HEARD::clear); server(c, p -> { Mob m = (Mob) BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath("four_houses", c)).create(p.level(), EntitySpawnReason.COMMAND); m.snapTo(p.getX() + 2, p.getY(), p.getZ()); p.level().addFreshEntity(m); m.playAmbientSound(); made = m; }); pause(10); once(c + " heard", () -> check(HEARD.stream().anyMatch(s -> s.startsWith("hogwarts_saga:score.creature." + c)), c + ": " + HEARD)); server("away", p -> made.discard()); }
        once("forget", HEARD::clear); server("dementor", p -> { made = BuiltInRegistries.ENTITY_TYPE.getValue(Identifier.fromNamespaceAndPath("four_houses", "dementor")).create(p.level(), EntitySpawnReason.COMMAND); ((Mob) made).setNoAi(true); made.snapTo(p.getX() + 5, p.getY(), p.getZ()); p.level().addFreshEntity(made); }); pause(260); once("dementor heard", () -> check(HEARD.contains("hogwarts_saga:score.creature.dementor"), "a Dementor breathes: " + new TreeSet<>(HEARD))); server("away", p -> made.discard());
        once("vanilla music", () -> check(HEARD.stream().noneMatch(s -> s.startsWith("minecraft:music.")), "the game's own music stays out"));
        stand("cost", 40, 81, -14); once("cost", () -> { try { var m = Class.forName("dev.saga.score.client.Ears").getDeclaredMethod("tick", net.minecraft.client.Minecraft.class); m.setAccessible(true); for (int i = 0; i < 400; i++) m.invoke(null, mc); long t = System.nanoTime(), w = 0; for (int i = 0; i < 400; i++) { long q = System.nanoTime(); m.invoke(null, mc); w = Math.max(w, System.nanoTime() - q); } double ms = (System.nanoTime() - t) / 4e8; Saga.LOG.info("HAS cost {} ms a tick, worst {} ms", ms, w / 1e6); check(ms < .5, "ears cost " + ms + " ms a tick"); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } });
        once("leave", HEARD::clear); server("home", p -> p.teleportTo(p.level().getServer().overworld(), 0, -50, 0, Set.of(), 0, 0, true)); pause(160); once("left", () -> check(music().equals("null") && voices().isEmpty(), "everything ends outside Hogwarts: " + music() + " " + voices()));
    }
}
