package dev.saga.score.client;

import dev.saga.core.api.Anchors;
import dev.saga.core.api.Saga;
import dev.saga.score.SagaScore;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.phys.Vec3;

/**
 * The sound of things, where they stand. It looks at the blocks around the player, so old worlds and a player's own fireplace sound as well; nothing has to be written down for the map.
 * vfx plays the bed of a place (castle, forest, village ...); here are the fire in the corner, the window in the rain, the portrait that mutters. All of it on the slider for ambient sounds.
 */
final class Ears {
    private Ears() {}
    private enum Thing { FIRE, CAULDRON, CLOCK, WATER, WINDOW, PORTRAIT, OWL, SIGN, ENGINE, LEAVES }
    /** A loop that belongs to a thing: how many at once, from how near, how loud. */
    private record Loop(Thing thing, String sound, int most, double reach, float level) {}
    private static final List<Loop> LOOPS = List.of(new Loop(Thing.FIRE, "amb.fire", 2, 15, .6f), new Loop(Thing.CAULDRON, "amb.cauldron", 1, 8, .5f), new Loop(Thing.CLOCK, "amb.clock", 1, 11, .4f), new Loop(Thing.WATER, "amb.shore", 1, 20, .55f),
        new Loop(Thing.WINDOW, "amb.rain_glass", 2, 15, .65f), new Loop(Thing.ENGINE, "amb.steam", 1, 22, .6f), new Loop(Thing.LEAVES, "amb.greenhouse", 1, 11, .5f));
    /** A loop at a fixed place of the map. */
    private record Spot(String sound, BlockPos at, double reach, float level) {}
    private static final BlockPos TOWER_CLOCK = new BlockPos(0, 111, 28), INN = new BlockPos(0, 66, 282), HOGS_HEAD = new BlockPos(-58, 66, 313), TABLES = new BlockPos(40, 84, -10), OWLERY = new BlockPos(-95, 115, 20), STAIRS = new BlockPos(-25, 96, -14);
    private static final List<BlockPos> FOUNTAINS = List.of(new BlockPos(-14, 82, 60), new BlockPos(14, 82, 60));
    private static final int PER_SECTION = 10;

    private static Map<Block, Thing> things;
    private static final Map<Long, EnumMap<Thing, List<BlockPos>>> SEEN = new HashMap<>();
    private static final Map<String, List<Voice>> VOICES = new HashMap<>();
    private static ClientLevel level; private static int ticks, next, rest = 200;

    static void reset() { VOICES.values().forEach(l -> l.forEach(v -> v.end(20))); VOICES.clear(); SEEN.clear(); level = null; rest = 200; }
    private static Map<Block, Thing> learn() {
        Map<Block, Thing> m = new IdentityHashMap<>(); m.put(Blocks.CAMPFIRE, Thing.FIRE); m.put(Blocks.FIRE, Thing.FIRE); m.put(Blocks.WATER, Thing.WATER);
        for (Block b : BuiltInRegistries.BLOCK) {
            var id = BuiltInRegistries.BLOCK.getKey(b); String p = id.getPath(); if (id.getNamespace().equals("four_houses")) { if (p.equals("cauldron")) m.put(b, Thing.CAULDRON); continue; }
            if (id.getNamespace().equals("minecraft")) { if (p.endsWith("glass_pane")) m.put(b, Thing.WINDOW); continue; } if (!id.getNamespace().equals(Saga.MOD_ID)) continue;
            Thing t = switch (p) {
                case "round_stove", "brazier", "fire_bowl" -> Thing.FIRE; case "station_clock" -> Thing.CLOCK; case "portrait" -> Thing.PORTRAIT; case "perched_owl", "owl_perch", "golden_perch" -> Thing.OWL; case "shop_sign" -> Thing.SIGN; case "hogwarts_express" -> Thing.ENGINE; case "magic_plant" -> Thing.LEAVES;
                case "leaded_window", "leaded_glass", "lit_leaded_glass", "window_three", "window_five", "window_nine", "rose_window", "bow_window", "train_window" -> Thing.WINDOW; default -> null; };
            if (t != null) m.put(b, t);
        }
        return m;
    }
    private static Thing thing(BlockState s) { Thing t = things.get(s.getBlock()); return t == null || t == Thing.FIRE && s.hasProperty(BlockStateProperties.LIT) && !s.getValue(BlockStateProperties.LIT) ? null : t; }

    /** One section of 16 blocks every other tick; the 27 around the player are known after three seconds. Sections without such a block cost one look at their palette. */
    private static void scan(ClientLevel l, BlockPos me) {
        int n = next++ % 27, dx = n % 3 - 1, dz = n / 3 % 3 - 1, dy = n / 9 - 1;
        int cx = SectionPos.blockToSectionCoord(me.getX()) + dx, cy = SectionPos.blockToSectionCoord(me.getY()) + dy, cz = SectionPos.blockToSectionCoord(me.getZ()) + dz; long key = SectionPos.asLong(cx, cy, cz);
        int i = l.getSectionIndexFromSectionY(cy); if (i < 0 || i >= l.getSectionsCount() || !l.hasChunk(cx, cz)) { SEEN.remove(key); return; } LevelChunk c = l.getChunk(cx, cz); LevelChunkSection s = c.getSection(i);
        if (s.hasOnlyAir() || !s.maybeHas(b -> thing(b) != null)) { SEEN.remove(key); return; }
        EnumMap<Thing, List<BlockPos>> found = new EnumMap<>(Thing.class); BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(); int ox = SectionPos.sectionToBlockCoord(cx), oy = SectionPos.sectionToBlockCoord(cy), oz = SectionPos.sectionToBlockCoord(cz);
        for (int y = 0; y < 16; y++) for (int z = 0; z < 16; z++) for (int x = 0; x < 16; x++) {
            Thing t = thing(s.getBlockState(x, y, z)); if (t == null) continue; List<BlockPos> list = found.computeIfAbsent(t, k -> new ArrayList<>()); if (list.size() >= 400) continue;
            p.set(ox + x, oy + y, oz + z); if (t == Thing.WATER && ((x + z & 1) != 0 || !shore(l, p))) continue; list.add(p.immutable());
        }
        found.values().forEach(Ears::thin); SEEN.put(key, found);
    }
    /** Open water that touches something it can slap against. */
    private static boolean shore(ClientLevel l, BlockPos p) {
        if (!l.getBlockState(p.above()).isAir()) return false;
        for (var d : net.minecraft.core.Direction.Plane.HORIZONTAL) { BlockState s = l.getBlockState(p.relative(d)); if (!s.isAir() && s.getFluidState().isEmpty()) return true; } return false;
    }
    /** Keeps an even handful of a crowd. */
    private static void thin(List<BlockPos> l) { int n = l.size(); if (n <= PER_SECTION) return; List<BlockPos> few = new ArrayList<>(); for (int i = 0; i < PER_SECTION; i++) few.add(l.get(i * n / PER_SECTION)); l.clear(); l.addAll(few); }
    /** Height counts double: what is on another floor is hardly heard. */
    private static double far(Vec3 me, BlockPos p) { double x = p.getX() + .5 - me.x, y = (p.getY() + .5 - me.y) * 2, z = p.getZ() + .5 - me.z; return Math.sqrt(x * x + y * y + z * z); }
    private static List<BlockPos> near(Vec3 me, Thing t, double reach) { List<BlockPos> l = new ArrayList<>(); for (var m : SEEN.values()) for (BlockPos p : m.getOrDefault(t, List.of())) if (far(me, p) < reach) l.add(p); l.sort((a, b) -> Double.compare(far(me, a), far(me, b))); return l; }

    static void tick(Minecraft mc) {
        if (!Around.here(mc)) { if (level != null) reset(); return; } if (level != mc.level) { reset(); level = mc.level; } if (mc.isPaused()) return; if (things == null) things = learn();
        ticks++; if (ticks % 2 == 0) scan(level, mc.player.blockPosition()); if (ticks % 10 != 0) return;
        Around a = Around.look(mc); loops(mc, a); if (ticks % 20 == 0) { creatures(mc, a); single(mc, a); }
        if (ticks % 200 == 0) { int x = SectionPos.blockToSectionCoord(a.at().x), z = SectionPos.blockToSectionCoord(a.at().z); SEEN.keySet().removeIf(k -> Math.abs(SectionPos.x(k) - x) > 3 || Math.abs(SectionPos.z(k) - z) > 3 || Math.abs(SectionPos.y(k) - SectionPos.blockToSectionCoord(a.at().y)) > 3); }
    }
    // ---- loops
    private static void loops(Minecraft mc, Around a) {
        Vec3 me = a.at(); boolean white = a.place().equals("white"), rain = level.getRainLevel(1) > .3f; float hush = white ? 0 : a.mood().equals("truce") ? .4f : 1;
        for (Loop k : LOOPS) {
            boolean on = hush > 0 && switch (k.thing) { case WINDOW -> rain && a.roof(); case WATER -> !a.roof() && !rain; default -> true; };
            List<BlockPos> want = new ArrayList<>(); if (on) for (BlockPos p : near(me, k.thing, k.reach)) { if (want.size() >= k.most) break; if (want.stream().allMatch(q -> q.distSqr(p) > 36)) want.add(p); }
            if (k.thing == Thing.WATER) want.removeIf(p -> FOUNTAINS.stream().anyMatch(f -> f.distSqr(p) < 100));          // a basin has the fountain's voice
            if (k.thing == Thing.CLOCK && far(me, TOWER_CLOCK) < 18) want = List.of(TOWER_CLOCK);
            keep(mc, k.sound, want, k.reach + 7, k.level * hush);
        }
        List<Spot> spots = new ArrayList<>(); boolean awake = !a.grave() && !white;
        for (BlockPos f : FOUNTAINS) spots.add(new Spot("amb.fountain", f, 16, .5f));
        if (awake) { int h = a.hour(); if ((h == 7 || h == 8 || h == 12 || h == 13 || h == 18 || h == 19) && a.place().equals("hall")) spots.add(new Spot("amb.hall", TABLES, 60, .55f)); if (h >= 10 && h < 23) { spots.add(new Spot("amb.tavern", INN, 16, .6f)); spots.add(new Spot("amb.tavern", HOGS_HEAD, 14, .4f)); } }
        for (String s : new String[]{"amb.fountain", "amb.hall", "amb.tavern"}) { float[] v = {0}; List<BlockPos> at = new ArrayList<>(); for (Spot q : spots) if (q.sound.equals(s) && far(me, q.at) < q.reach) { at.add(q.at); v[0] = Math.max(v[0], q.level); } keep(mc, s, at, 99, v[0] * hush); }
        boolean castle = switch (a.place()) { case "castle", "stairs", "class", "library", "common", "hall" -> true; default -> false; }, high = castle && me.y > dev.saga.score.Place.TOWER;
        bed(mc, "amb.tower_wind", high ? (a.roof() ? .22f : .5f) * hush : 0); bed(mc, "amb.hall_air", a.roof() && (castle && !a.place().equals("common") || a.place().equals("dungeon")) ? .45f * hush : 0); bed(mc, "amb.library", a.place().equals("library") && awake && !a.night() ? .5f : 0);
        bed(mc, "amb.crickets", a.night() && !a.roof() && !rain && !a.grave() && !a.mood().equals("cold") && switch (a.place()) { case "grounds", "lake", "village", "forest", "pitch", "station" -> true; default -> false; } ? .4f : 0);
    }
    private static void bed(Minecraft mc, String sound, float goal) {
        List<Voice> l = VOICES.computeIfAbsent(sound, k -> new ArrayList<>()); l.removeIf(v -> gone(mc, v)); Voice v = l.isEmpty() ? null : l.getFirst();
        if (v == null) { if (goal > 0) start(mc, l, sound, null, goal, 60); } else v.to(goal, 60);
    }
    /** A voice stays where it is as long as its thing is still about as near as the nearest, so turning round changes nothing. */
    private static void keep(Minecraft mc, String sound, List<BlockPos> want, double reach, float goal) {
        List<Voice> l = VOICES.computeIfAbsent(sound, k -> new ArrayList<>()); l.removeIf(v -> gone(mc, v)); Vec3 me = mc.player.getEyePosition(); List<BlockPos> open = new ArrayList<>(want);
        for (Voice v : l) { if (v.ending()) continue; BlockPos pair = null; for (BlockPos p : open) if (p.distSqr(v.spot) <= 36) { pair = p; break; } if (pair != null && goal > 0 && far(me, v.spot) < Math.min(reach + 2, far(me, pair) + 5)) { open.remove(pair); v.to(goal, 30); } else v.end(25); }
        if (goal > 0) for (BlockPos p : open) if (l.size() < 5) start(mc, l, sound, p, goal, 25);
    }
    private static boolean gone(Minecraft mc, Voice v) { return v.isStopped() || v.audible() && !mc.getSoundManager().isActive(v); }
    private static void start(Minecraft mc, List<Voice> l, String sound, BlockPos at, float goal, int fade) { Voice v = new Voice(SagaScore.sound(sound), SoundSource.AMBIENT, at, true, goal, fade); l.add(v); mc.getSoundManager().play(v); }

    // ---- single sounds: one about every half minute, from a place where it could come from
    private static void single(Minecraft mc, Around a) {
        if (rest > 0) { rest -= 20; return; } RandomSource r = level.getRandom(); if (r.nextInt(7) != 0 || a.grave() || dev.saga.core.api.client.ClientSaga.inCinematic()) return;
        Vec3 me = a.at(); String s = null; Vec3 at = null; float v = .6f; double k = r.nextDouble(); boolean night = a.night(), in = a.roof();
        switch (a.place()) {
            case "castle", "stairs", "class", "hall", "library", "common" -> {
                if (!in) { if (!night && k < .6) { s = "place.jackdaw"; at = about(me, r, 16, 24, 10, 20); } else if (night && k < .6) { s = "place.owl"; at = me.distanceToSqr(Vec3.atCenterOf(OWLERY)) < 3600 ? Vec3.atCenterOf(OWLERY) : about(me, r, 14, 22, 8, 14); } break; }
                if (far(me, OWLERY) < 16) { s = k < .5 ? "place.owl_rustle" : "place.owl"; at = about(Vec3.atCenterOf(OWLERY), r, 2, 5, 0, 3); break; }
                if (a.place().equals("stairs") && k < .4) { s = "place.stair_swing"; at = new Vec3(STAIRS.getX(), me.y + r.nextInt(11) - 3, STAIRS.getZ()); break; }
                BlockPos p = pick(me, Thing.PORTRAIT, 12, r); if (p != null && k < .7) { s = night && r.nextInt(3) > 0 ? "place.snore" : "place.mutter"; at = Vec3.atCenterOf(p); v = .55f; break; }
                if (a.place().equals("library")) break;
                if (night) { if (k > .85) { s = "place.far_door"; v = .4f; } } else s = k < .82 ? "place.pupils" : k < .93 ? "place.running" : "place.far_door"; if (s != null) at = about(me, r, 12, 18, -1, 2);
            }
            case "dungeon" -> { s = k < .5 ? "place.pipes" : k < .7 ? "place.far_door" : null; at = about(me, r, 9, 14, 0, 4); v = .5f; } case "chamber" -> { s = "place.pipes"; at = about(me, r, 12, 18, 3, 8); v = .5f; }
            case "village", "diagon", "station" -> { BlockPos p = pick(me, Thing.SIGN, 16, r), o = pick(me, Thing.OWL, 14, r); if (p != null && k < .45) { s = "place.shutter_sign"; at = Vec3.atCenterOf(p); } else if (o != null) { s = k < .8 ? "place.owl_rustle" : "place.owl"; at = Vec3.atCenterOf(o); } else if (k > .7 && a.place().equals("village") && (a.mood().equals("festival") || a.mood().equals("cold"))) { s = "place.sleigh"; at = about(me, r, 14, 20, 0, 1); v = .5f; } }
            case "lake", "grounds", "forest" -> { BlockPos p = pick(me, Thing.WATER, 22, r); if (p != null && k < .6) { s = "place.fish"; at = Vec3.atCenterOf(p); } else if (night && k > .5) { s = "place.owl"; at = about(me, r, 14, 22, 6, 12); } }
            default -> { }
        }
        if (s == null || at == null) return; level.playLocalSound(at.x, at.y, at.z, SagaScore.sound(s), SoundSource.AMBIENT, v, .95f + r.nextFloat() * .1f, false); rest = 260 + r.nextInt(420);
    }
    private static BlockPos pick(Vec3 me, Thing t, double reach, RandomSource r) { List<BlockPos> l = near(me, t, reach); return l.isEmpty() ? null : l.get(r.nextInt(Math.min(l.size(), 6))); }
    private static Vec3 about(Vec3 c, RandomSource r, double from, double to, double low, double high) { double w = r.nextDouble() * Math.PI * 2, d = from + r.nextDouble() * (to - from); return c.add(Math.cos(w) * d, low + r.nextDouble() * (high - low), Math.sin(w) * d); }

    // ---- The Four Houses gives its Dementors no voice
    private static final Map<Integer, Integer> BREATH = new HashMap<>();
    private static void creatures(Minecraft mc, Around a) {
        BREATH.values().removeIf(t -> ticks - t > 400 || t > ticks); int n = 0;
        for (Entity e : level.getEntities(mc.player, mc.player.getBoundingBox().inflate(18), e -> e.isAlive() && !e.isSilent() && BuiltInRegistries.ENTITY_TYPE.getKey(e.getType()).toString().equals("four_houses:dementor"))) {
            if (BREATH.containsKey(e.getId()) && ticks - BREATH.get(e.getId()) < 90 || level.getRandom().nextInt(4) != 0 || ++n > 1) continue;
            BREATH.put(e.getId(), ticks); level.playLocalSound(e.getX(), e.getEyeY(), e.getZ(), SagaScore.sound("creature.dementor"), SoundSource.HOSTILE, .8f, .92f + level.getRandom().nextFloat() * .12f, false);
        }
    }
}
