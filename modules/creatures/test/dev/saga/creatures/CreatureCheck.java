package dev.saga.creatures;

import com.geckolib.loading.loader.GeckoLibGsonLoader;
import com.google.gson.*;
import com.magicwizard.book.BookChapter;
import com.mojang.serialization.JsonOps;
import dev.saga.core.api.*;
import net.minecraft.SharedConstants;
import net.minecraft.core.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.server.Bootstrap;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerChunkCache;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.DefaultAttributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.lang.reflect.Field;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.util.stream.Stream;

/** Registers the module for real, builds one of every creature on an empty shell of a level and compares what the code asks for with models, animations, texts and sounds. Arguments: the module's folder, the bosses module's folder. */
public class CreatureCheck {
    static int bad, done; static final Set<String> SEEN = new HashSet<>();
    static void ok(boolean b, String what) { done++; if (!b && SEEN.add(what)) { bad++; System.out.println("FAIL " + what); } }
    static JsonObject json(Path p) throws Exception { return JsonParser.parseString(Files.readString(p)).getAsJsonObject(); }
    static void thaw(Registry<?> r) throws Exception { Field f = MappedRegistry.class.getDeclaredField("frozen"); f.setAccessible(true); f.set(r, false); Field h = MappedRegistry.class.getDeclaredField("unregisteredIntrusiveHolders"); h.setAccessible(true); if (r != BuiltInRegistries.SOUND_EVENT) h.set(r, new IdentityHashMap<>()); }
    /** A level without a world: enough for the constructors of mobs. */
    static ServerLevel shell() throws Exception {
        Field u = sun.misc.Unsafe.class.getDeclaredField("theUnsafe"); u.setAccessible(true); var unsafe = (sun.misc.Unsafe) u.get(null); ServerLevel l = (ServerLevel) unsafe.allocateInstance(ServerLevel.class);
        for (Field f : Level.class.getDeclaredFields()) { if (java.lang.reflect.Modifier.isStatic(f.getModifiers())) continue; if (f.getType() == RandomSource.class) { f.setAccessible(true); unsafe.putObject(l, unsafe.objectFieldOffset(f), RandomSource.create(5)); } }
        var chunks = unsafe.allocateInstance(ServerChunkCache.class); var map = unsafe.allocateInstance(ChunkMap.class); put(unsafe, map, ChunkMap.class, "entityMap", new it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap<>()); put(unsafe, chunks, ServerChunkCache.class, "chunkMap", map); put(unsafe, l, ServerLevel.class, "chunkSource", chunks);
        var server = unsafe.allocateInstance(net.minecraft.server.dedicated.DedicatedServer.class); put(unsafe, server, net.minecraft.server.MinecraftServer.class, "debugSubscribers", new net.minecraft.util.debug.ServerDebugSubscribers((net.minecraft.server.MinecraftServer) server)); put(unsafe, l, ServerLevel.class, "server", server);
        return l;
    }
    static void put(sun.misc.Unsafe u, Object o, Class<?> c, String field, Object v) throws Exception { u.putObject(o, u.objectFieldOffset(c.getDeclaredField(field)), v); }
    static boolean mixed(Class<?> c, String part) { for (var m : c.getDeclaredMethods()) if (m.getName().contains(part)) return true; return false; }
    static Path root, bosses, as;
    static Path file(String folder, String name, String end) { Path p = as.resolve(folder + name + end); return Files.exists(p) ? p : bosses.resolve("assets/hogwarts_saga/" + folder + name + end); }
    static final Map<String, Set<String>> ANIMS = new HashMap<>(), BONES = new HashMap<>();
    static Set<String> anims(String m) throws Exception { if (!ANIMS.containsKey(m)) ANIMS.put(m, new GeckoLibGsonLoader().bakeGeckoLibAnimationsFile(Saga.id(m), json(file("geckolib/animations/entity/", m, ".animation.json")), new com.geckolib.loading.math.MathParser() {}).animations().keySet()); return ANIMS.get(m); }
    static Set<String> bones(String m) throws Exception {
        if (!BONES.containsKey(m)) { JsonObject o = json(file("geckolib/models/entity/", m, ".geo.json")); var baked = new GeckoLibGsonLoader().bakeGeckoLibModelFile(Saga.id(m), o); Set<String> s = new HashSet<>(); for (var b : o.getAsJsonArray("minecraft:geometry").get(0).getAsJsonObject().getAsJsonArray("bones")) { String n = b.getAsJsonObject().get("name").getAsString(); ok(baked.getBone(n).isPresent(), m + " lost bone " + n); s.add(n); } BONES.put(m, s); } return BONES.get(m);
    }

    public static void main(String[] a) throws Exception {
        SharedConstants.tryDetectVersion(); Bootstrap.bootStrap(); root = Path.of(a[0]); bosses = Path.of(a[1]); as = root.resolve("assets/hogwarts_saga");
        for (Registry<?> r : List.of(BuiltInRegistries.ITEM, BuiltInRegistries.SOUND_EVENT, BuiltInRegistries.ENTITY_TYPE)) thaw(r);
        CreatureSounds.init(); Kinds.init(); JsonObject lang = json(as.resolve("lang/en_us.json")); Map<String, String> src = new TreeMap<>();
        try (Stream<Path> s = Files.walk(root.resolve("java"))) { for (Path p : s.filter(x -> x.toString().endsWith(".java")).toList()) src.put(p.getFileName().toString().replace(".java", ""), Files.readString(p)); } String all = String.join("\n", src.values());

        // one of each, with every look it can have
        ServerLevel level = shell(); int built = 0, looks = 0; Map<String, Integer> many = Map.of("centaur", 3, "house_elf", 3, "owl", 3, "student", 12, "ghost", 5); Set<String> heads = new HashSet<>(); Matcher hm = Pattern.compile("LOOKS = Set\\.of\\((.*?)\\)").matcher(src.get("CreatureRenderer")); hm.find(); for (String s : hm.group(1).split(",")) heads.add(s.trim().replace("\"", ""));
        for (var e : Kinds.ALL.entrySet()) {
            String id = e.getKey(); EntityType<? extends Creature> t = e.getValue(); ok(lang.has(t.getDescriptionId()), "no name for " + id); ok(lang.has("item.hogwarts_saga." + id + "_spawn_egg"), "no name for the egg of " + id);
            Creature c; try { c = make(t, level); } catch (Throwable x) { x.printStackTrace(System.out); ok(false, id + " cannot be built: " + x); continue; } built++;
            String code = src.get(c.getClass().getSimpleName()); if (c instanceof Blaster) code += src.get("Blaster"); Set<String> wants = new TreeSet<>(List.of(c.idle(), c.walk(0.05), c.walk(0.5)));
            Matcher m = Pattern.compile("(?<![a-z.])base\\((?!\\))([^;{]*?)\\);").matcher(code); while (m.find()) { Matcher q = Pattern.compile("\"(\\w+)\"").matcher(m.group(1)); while (q.find()) wants.add(q.group(1)); }
            Set<String> acts = new TreeSet<>(); m = Pattern.compile("(?<![a-z])(?:act|show)\\((.*?)\\);").matcher(code); while (m.find()) { Matcher q = Pattern.compile("\"(\\w+)\"").matcher(m.group(1)); while (q.find()) acts.add(q.group(1)); }
            acts.removeAll(Set.of("nick", "myrtle"));
            Set<String> can = new HashSet<>();
            for (int k = 0; k < many.getOrDefault(id, 1); k++) {
                c.look(k); looks++; String model = id.equals("centaur") ? c.skin() : c.model(); Set<String> has = anims(model), bones = bones(model);
                for (String w : wants) ok(has.contains(w), model + " has no animation " + w + " " + has); for (String w : c.acts()) { ok(has.contains(w), model + " has no act " + w); can.add(w); var stages = c.once(w).getAnimationStages(); var end = stages.get(stages.size() - 1).loopType(); ok(end == com.geckolib.animation.object.LoopType.PLAY_ONCE || end == com.geckolib.animation.object.LoopType.HOLD_ON_LAST_FRAME, model + ": act " + w + " never ends"); }
                for (String w : wants) if (!w.equals("serve")) { var one = json(file("geckolib/animations/entity/", model, ".animation.json")).getAsJsonObject("animations").getAsJsonObject(w); ok(one != null && one.has("loop"), model + ": " + w + " does not go on"); }
                ok(Files.exists(as.resolve("textures/entity/" + c.skin() + ".png")), "no skin " + c.skin()); for (String b : c.hidden()) ok(bones.contains(b), model + " has no bone " + b + " to hide"); if (heads.contains(id)) ok(bones.contains("head"), model + " has no head to turn");
                ok(c.blinks() == has.contains("blink"), model + ": blink in the code " + c.blinks() + ", in the file " + !c.blinks());
                if (c instanceof Student) { ok(c.model().equals(k == 0 ? "student" : "student_" + (k + 1)) && c.skin().equals(c.model()), "student " + k + " has the body " + c.model()); }
            }
            for (String w : acts) ok(can.contains(w), id + " never registered the act " + w);
        }
        System.out.println(built + " kinds built, " + looks + " looks, " + ANIMS.size() + " animation files, " + BONES.size() + " models baked");

        // the boggart's shapes, the boss names behind them
        Matcher m = Pattern.compile("-> \"(\\w+)\";").matcher(src.get("Boggart")); int shapes = 0; while (m.find()) { shapes++; ok(anims(m.group(1)).contains("idle"), "shape " + m.group(1) + " has no idle"); bones(m.group(1)); ok(Files.exists(file("textures/entity/", m.group(1), ".png")), "shape without skin " + m.group(1)); }
        for (BossId b : BossId.values()) { ok(src.get("Boggart").contains('"' + b.id() + '"'), "no shape for " + b.id()); ok(lang.has("line.hogwarts_saga.peeves." + b.id()), "no couplet for " + b.id()); } for (String s : new String[]{"boggart", "aragog", "fluffy", "blast_ended_skrewt", "ghost_baron"}) ok(anims(s).containsAll(Set.of("idle", "walk")), s + " cannot walk"); ok(anims("boggart").contains("silly"), "no silly");

        // both things Peeves throws, and the hat a pixie takes, have a bone of their own; each item has a model, the sketchbook four
        ok(bones("peeves").containsAll(Set.of("balloon", "chalk")), "Peeves' hands are empty"); ok(bones("cornish_pixie").contains("hat"), "no place for a hat"); ok(BuiltInRegistries.ENTITY_TYPE.getKey(Kinds.MISSILE).getPath().equals("peeves_missile") && lang.has(Kinds.MISSILE.getDescriptionId()), "missile");
        try (Stream<Path> s = Files.list(as.resolve("items"))) { for (Path p : s.toList()) { Matcher q = Pattern.compile("\"hogwarts_saga:(item/\\w+)\"").matcher(Files.readString(p)); int k = 0; while (q.find()) { k++; ok(Files.exists(as.resolve("models/" + q.group(1) + ".json")), p.getFileName() + " wants " + q.group(1)); } ok(k >= (p.endsWith("sketchbook.json") ? 4 : 1), p.getFileName() + " shows " + k + " models"); } }
        for (String id : List.of("niffler_treat", "creature_whistle", "sketchbook", "peeves_balloon", "peeves_chalk")) ok(Files.exists(as.resolve("items/" + id + ".json")), "no item model " + id);

        // texts: fixed keys in the code, then the families made of parts
        Set<String> used = new TreeSet<>(); m = Pattern.compile("say\\(\\w+, \"(\\w+)\", \"([\\w.]*[a-z0-9])\"").matcher(all); while (m.find()) { ok(lang.has("entity.hogwarts_saga." + m.group(1)), "no speaker " + m.group(1)); used.add("line.hogwarts_saga." + m.group(2)); }
        for (String who : Ghost.WHO) { ok(lang.has("entity.hogwarts_saga.ghost_" + who), "no name for " + who); for (int c = 1; c <= 8; c++) for (int i = 1; i <= 2; i++) used.add("line.hogwarts_saga.ghost." + who + "." + c + "." + i); }
        for (int i = 1; i <= Centaur.RIDDLES; i++) used.add("line.hogwarts_saga.centaur.riddle." + i); for (int i = 1; i <= 12; i++) used.add("line.hogwarts_saga.student.odd." + i); for (int c = 1; c <= 8; c++) for (int i = 1; i <= 3; i++) used.add("line.hogwarts_saga.student.chapter." + c + "." + i);
        for (int i = 1; i <= 4; i++) for (String s : new String[]{"elf.food.", "elf.wait.", "merperson.", "peeves.none.", "aragog.ask.", "aragog.answer."}) used.add("line.hogwarts_saga." + s + i); for (BossId b : BossId.values()) used.add("line.hogwarts_saga.peeves." + b.id());
        for (String s : new String[]{"aragog.hello", "aragog.end", "merperson.task"}) used.add("line.hogwarts_saga." + s);
        m = Pattern.compile("(?:note\\(\\w+, \"\\w+\", |say\\(p, )\"(\\w+)\"(?:, \\d|\\))").matcher(all); while (m.find()) ok(lang.has("message.hogwarts_saga." + m.group(1)), "no message " + m.group(1));
        for (String k : used) ok(lang.has(k), "no text " + k); for (String k : lang.keySet()) if (k.startsWith("line.")) ok(used.contains(k), "text never used: " + k);

        // sounds
        JsonObject sounds = json(as.resolve("sounds.json")); int n = 0;
        for (var id : BuiltInRegistries.SOUND_EVENT.keySet()) if (id.getNamespace().equals("hogwarts_saga")) { n++; JsonElement s = sounds.get(id.getPath()); ok(s != null, "no sound " + id); if (s == null) continue; ok(lang.has(s.getAsJsonObject().get("subtitle").getAsString()), "no subtitle for " + id); for (var x : s.getAsJsonObject().getAsJsonArray("sounds")) { String f = x.isJsonObject() ? x.getAsJsonObject().get("name").getAsString() : x.getAsString(); ok(Files.exists(as.resolve("sounds/" + f.substring(f.indexOf(':') + 1) + ".ogg")), "no file " + f); } } ok(n == sounds.size(), n + " sounds in the code, " + sounds.size() + " in the file");

        // FH: the bestiary chapter through its own codec, and the methods the mixins hold on to
        BookChapter book = BookChapter.CODEC.parse(JsonOps.INSTANCE, json(root.resolve("data/hogwarts_saga/wizard_book/saga_creatures.json"))).getOrThrow(); for (var p : book.pages()) if (p.creature()) ok(Kinds.ALL.containsKey(Identifier.parse(p.entity()).getPath()) && p.danger() >= 0 && p.danger() <= 5, "book page " + p.entity());
        com.magicwizard.entity.HippogriffEntity.class.getDeclaredMethod("trust", net.minecraft.world.entity.player.Player.class); com.magicwizard.entity.NifflerEntity.class.getDeclaredMethod("shake", ServerLevel.class, Vec3.class); com.magicwizard.entity.NifflerEntity.class.getDeclaredMethod("isShiny", net.minecraft.world.item.ItemStack.class);

        ok(mixed(com.magicwizard.entity.HippogriffEntity.class, "saga$trusted"), "hippogriff mixin applied"); ok(mixed(com.magicwizard.entity.NifflerEntity.class, "saga$shaken") && mixed(com.magicwizard.entity.NifflerEntity.class, "saga$button"), "niffler mixin applied");
        for (String c : new String[]{"SagaCreaturesClient", "CreatureRenderer", "CreatureRenderer$Glow", "CreatureRenderer$Solid", "CreatureRenderer$Model", "GhostDepth", "HatLayer", "MissileRenderer"}) try { Class.forName("dev.saga.creatures.client." + c); ok(true, c); } catch (Throwable x) { x.printStackTrace(System.out); ok(false, "client class " + c + " does not load"); }

        // a ghost never jumps and does turn back at the end of its road
        List<Vec3> r = List.of(new Vec3(0, 0, 0), new Vec3(10, 0, 0), new Vec3(10, 5, 0)); Vec3 last = Ghost.along(r, 0); for (double w = 0; w < 90; w += 0.07) { Vec3 v = Ghost.along(r, w); ok(v.distanceTo(last) < 0.08, "ghost jumps at " + w); last = v; } ok(Ghost.along(r, 15).distanceTo(r.get(2)) < 0.01 && Ghost.along(r, 30).distanceTo(r.get(0)) < 0.01 && Ghost.along(List.of(r.get(1)), 5).equals(r.get(1)), "ends of the road");
        // looks: from an egg any of them, and kept in the save; doors for students
        for (String id : many.keySet()) {
            Creature c = make(Kinds.ALL.get(id), level); ok(c.looks() == many.get(id), id + " has " + c.looks() + " looks"); c.look(c.looks() - 1); var out = net.minecraft.world.level.storage.TagValueOutput.createWithoutContext(net.minecraft.util.ProblemReporter.DISCARDING);
            Creature d = make(Kinds.ALL.get(id), level); ok(d.look() == 0, id + " starts with look " + d.look()); try { c.addAdditionalSaveData(out); d.readAdditionalSaveData(net.minecraft.world.level.storage.TagValueInput.create(net.minecraft.util.ProblemReporter.DISCARDING, RegistryAccess.EMPTY, out.buildResult())); ok(d.look() == c.look(), id + " forgets its look"); } catch (Throwable x) { x.printStackTrace(System.out); ok(false, id + " cannot be saved here: " + x); }
        }
        ok(make(Kinds.STUDENT, level).getNavigation().getNodeEvaluator().canOpenDoors(), "students find no way through doors");
        Residents.init(); MapCheck.run(root.getParent());
        System.out.println(shapes + " boggart shapes, " + used.size() + " spoken lines, " + n + " sounds, " + book.pages().size() + " book pages; " + done + " checks, " + bad + " failed"); System.exit(bad > 0 ? 1 : 0);
    }
    static <T extends Creature> T make(EntityType<T> t, ServerLevel l) throws Exception { Field f = EntityType.class.getDeclaredField("factory"); f.setAccessible(true); @SuppressWarnings("unchecked") var x = (EntityType.EntityFactory<T>) f.get(t); return x.create(t, l); }
}
