package dev.saga.creatures;

import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.phys.Vec3;

import java.util.*;
import java.util.function.Predicate;

/**
 * Who lives where. Nothing of this is saved in the world: a resident appears when somebody comes within NEAR of its home and is taken away when nobody is within FAR.
 * There is one entity per place at most, 40 in all, none within 64 blocks of a boss fight.
 */
public final class Residents {
    private Residents() {}
    static final int NEAR = 60, FAR = 84, MAX = 40;
    /** The moment a place is asked about. */
    record Now(MinecraftServer server, SagaState state, int time) {
        boolean from(Stage s) { return state.reached(s); }
        boolean day() { return time >= SchoolTime.DAWN || time < SchoolTime.DUSK; }
    }
    static final class Place {
        final String key, marker; final int point; final Anchors anchor; final EntityType<? extends Creature> type; final Predicate<Now> when; final int back, look; final BlockPos off; final boolean wet;
        Creature is; long free;
        Place(String key, EntityType<? extends Creature> type, String marker, int point, Anchors anchor, int dx, int dy, int dz, int look, int back, boolean wet, Predicate<Now> when) { this.key = key; this.type = type; this.marker = marker; this.point = point; this.anchor = anchor; off = new BlockPos(dx, dy, dz); this.look = look; this.back = back; this.wet = wet; this.when = when; }
        /** Birds sit, pixies hover, the rest stands. */
        Spot.Wants wants() { return type == Kinds.PHOENIX || type == Kinds.OWL ? Spot.Wants.PERCH : type == Kinds.CORNISH_PIXIE ? Spot.Wants.AIR : Spot.Wants.GROUND; }
        BlockPos at() { if (marker != null) { var l = Markers.path(marker); if (!l.isEmpty()) return l.get(point % l.size()).offset(off); } return anchor.pos().offset(off); }
    }
    static final List<Place> PLACES = new ArrayList<>();
    private static final Creature[] GHOSTS = new Creature[Ghost.WHO.length];
    private static final Map<UUID, Creature> PETS = new HashMap<>();
    /** Animals that came for a whistle, and Peeves. */
    static final List<Creature> GUESTS = new ArrayList<>();
    private static long peevesNext = 6000;

    private static void place(String key, EntityType<? extends Creature> t, String marker, int point, Anchors a, int dx, int dy, int dz, int look, int back, Predicate<Now> when) { PLACES.add(new Place(key, t, marker, point, a, dx, dy, dz, look, back, false, when)); }
    /** In the lake: from the village at its bottom, or from a point of the way the boats take over the deep water. */
    private static void water(String key, EntityType<? extends Creature> t, String marker, int point, int dx, int dy, int dz, int back) { PLACES.add(new Place(key, t, marker, point, Anchors.LAKE, dx, dy, dz, 0, back, true, n -> true)); }

    static void init() {
        place("thestral.1", Kinds.THESTRAL, "npc.thestral.1", 0, Anchors.FOREST, 0, 0, 0, 0, 2400, n -> true); place("thestral.2", Kinds.THESTRAL, "npc.thestral.2", 0, Anchors.FOREST, 0, 0, 0, 0, 2400, n -> true);
        place("centaur.1", Kinds.CENTAUR, "npc.centaur.1", 0, Anchors.FOREST, 0, 0, 0, 0, 6000, n -> true); place("centaur.2", Kinds.CENTAUR, "npc.centaur.2", 0, Anchors.FOREST, 0, 0, 0, 1, 6000, n -> true); place("centaur.3", Kinds.CENTAUR, "npc.centaur.1", 0, Anchors.FOREST, -8, 0, 6, 2, 6000, n -> !n.day());
        place("unicorn.1", Kinds.UNICORN, "npc.unicorn.1", 0, Anchors.FOREST, 0, 0, 0, 0, 12000, n -> true);
        place("bowtruckle.1", Kinds.BOWTRUCKLE, "npc.bowtruckle.1", 0, Anchors.FOREST, 0, 0, 0, 0, 2400, n -> true); place("bowtruckle.2", Kinds.BOWTRUCKLE, "npc.bowtruckle.1", 0, Anchors.FOREST, 2, 0, 1, 0, 2400, n -> true);
        for (int i = 0; i < 5; i++) place("pixie." + i, Kinds.CORNISH_PIXIE, null, 0, Anchors.ASTRONOMY, i * 2 - 4, 3, i % 2 * 3 - 1, 0, 2400, n -> true);
        place("boggart.1", Kinds.BOGGART, "lesson.defence.wardrobe", 0, Anchors.DADA, 0, 0, 0, 0, 12000, n -> true);
        place("phoenix", Kinds.PHOENIX, "npc.dumbledore.1", 0, Anchors.HEADMASTER, 2, 1, 0, 0, 1200, n -> !war(n.server()));
        for (int i = 0; i < 3; i++) place("elf." + i, Kinds.HOUSE_ELF, i < 2 ? "npc.house_elf." + (i + 1) : null, 0, Anchors.KITCHENS, i == 2 ? 2 : 0, 0, i == 2 ? 2 : 0, i, 600, n -> true);
        for (int i = 0; i < 4; i++) place("owl." + i, Kinds.OWL, i == 3 ? "secret.owl_nest" : null, 0, Anchors.OWLERY, i == 3 ? 0 : i * 2 - 2, 0, i % 2 == 0 && i != 3 ? 2 : 0, i % 3, 2400, n -> true);
        place("fire_crab.1", Kinds.FIRE_CRAB, "lesson.creatures.pen", 0, Anchors.HAGRID, 3, 0, 3, 0, 6000, n -> true); place("fire_crab.2", Kinds.FIRE_CRAB, "lesson.creatures.pen", 0, Anchors.HAGRID, -3, 0, 3, 0, 6000, n -> true);
        place("skrewt.1", Kinds.BLAST_ENDED_SKREWT, "lesson.creatures.pen", 0, Anchors.HAGRID, 0, 0, -4, 0, 12000, n -> true);
        place("fluffy", Kinds.FLUFFY, "secret.fluffy_corridor", 0, Anchors.CHARMS, 0, 0, 0, 0, 1200, n -> Markers.has("secret.fluffy_corridor"));
        place("fang", Kinds.FANG, "npc.hagrid.hut", 0, Anchors.HAGRID, -2, 0, 3, 0, 600, n -> true); place("aragog", Kinds.ARAGOG, "npc.aragog.1", 0, Anchors.FOREST, 0, 0, 0, 0, 1200, n -> Markers.has("npc.aragog.1"));
        for (int i = 0; i < 3; i++) water("merperson." + i, Kinds.MERPERSON, "story.hostages", 0, i * 7 - 7, 2, i % 2 * 8 - 4, 6000); for (int i = 0; i < 3; i++) water("grindylow." + i, Kinds.GRINDYLOW, "story.hostages", 0, 12 - i * 6, i == 1 ? 2 : 14, i * 6 - 2, 3000); water("squid", Kinds.GIANT_SQUID, "path.crossing", 4, 10, -10, -4, 1200);
        SagaTick.every("creatures", "residents", 20, Residents::keep); SagaTick.every("creatures", "students", 20, Students::keep);
        SagaEvents.BOSS_DEFEATED.register((l, b, p) -> peevesNext = Math.max(peevesNext, l.getGameTime() + 1200)); SagaEvents.BOSS_FAILED.register((l, b, p, n) -> peevesNext = Math.min(peevesNext, l.getGameTime() + 1200));
    }

    static List<Vec3> points(String marker, BlockPos other) { var l = Markers.path(marker); return (l.isEmpty() ? List.of(other) : l).stream().map(Vec3::atBottomCenterOf).toList(); }
    static Vec3 hostages() { return points("story.hostages", Anchors.LAKE.pos()).get(0); }
    static boolean live(Entity e) { return e != null && !e.isRemoved(); }
    static boolean near(List<ServerPlayer> all, Vec3 at, double d) { for (ServerPlayer p : all) if (!p.isSpectator() && p.position().distanceToSqr(at) < d * d) return true; return false; }
    static int count() { int n = Students.count(); for (Place p : PLACES) if (live(p.is)) n++; for (Creature c : GHOSTS) if (live(c)) n++; for (Creature c : PETS.values()) if (live(c)) n++; return n + GUESTS.size(); }

    /** Puts one of ours into the world, not saved with it. Null if the place is not loaded. */
    static <T extends Creature> T spawn(ServerLevel l, EntityType<T> t, Vec3 at, int look) {
        BlockPos b = BlockPos.containing(at); if (!l.isPositionEntityTicking(b)) return null; T c = t.create(l, EntitySpawnReason.EVENT); if (c == null) return null;
        c.resident = true; c.home = b; c.look(look); float y = l.getRandom().nextFloat() * 360; c.snapTo(at.x, at.y, at.z, y, 0); c.setYHeadRot(y); c.yBodyRot = y; return c;
    }
    static void replace(Creature old, Creature now) { for (Place p : PLACES) if (p.is == old) p.is = now; }

    private static void keep(MinecraftServer s) {
        ServerLevel l = Saga.hogwarts(s); if (l == null) return; List<ServerPlayer> all = l.players(); GUESTS.removeIf(e -> !live(e)); long time = l.getGameTime();
        Now now = new Now(s, SagaState.get(s), SchoolTime.get(s)); int n = count();
        for (Place p : PLACES) {
            if (p.is != null && p.is.isRemoved()) { var r = p.is.getRemovalReason(); if (r != null && r.shouldDestroy()) p.free = time + p.back; p.is = null; }
            BlockPos at = p.at(); Vec3 v = Vec3.atBottomCenterOf(at);
            if (p.is != null) { if (!p.is.isVehicle() && p.is.carrier() == null && (!p.when.test(now) || !near(all, v, FAR) && !near(all, p.is.position(), FAR) || Bosses.near(p.is.blockPosition(), 64))) { p.is.discard(); p.is = null; } continue; }
            if (n >= MAX || time < p.free && p.free - time <= p.back || !near(all, v, NEAR) || !p.when.test(now) || Bosses.near(at, 64)) continue;
            if (p.wet) { BlockPos w = null; for (int i = 0; i < 24 && w == null; i++) { BlockPos t = at.offset(l.getRandom().nextInt(9) - 4, l.getRandom().nextInt(6) - 1, l.getRandom().nextInt(9) - 4); if (l.isLoaded(t) && Merperson.water(l, t)) w = t; } if (w == null) continue; v = Vec3.atBottomCenterOf(w); }
            else if (l.isPositionEntityTicking(at)) { Vec3 room = Spot.near(l, p.type.getDimensions(), at, p.wants()); if (room != null) v = room; }
            p.is = spawn(l, p.type, v, p.look); if (p.is != null) { l.addFreshEntity(p.is); n++; }
        }
        ghosts(l, all, now, n); pets(l, all); peeves(l, all, now, n); harness(l, all);
        for (Creature g : List.copyOf(GUESTS)) if (!g.isVehicle() && !near(all, g.position(), FAR)) g.discard();
    }

    // ---- ghosts: a road each, through walls
    private static List<Vec3> road(int who) {
        Vec3 up = new Vec3(0, 0.3, 0);
        return switch (who) {
            case 0 -> via(up, Anchors.GREAT_HALL, Anchors.COURTYARD, Anchors.HOSPITAL, Anchors.GRYFFINDOR); case 1 -> via(up, Anchors.SLYTHERIN, Anchors.POTIONS, Anchors.GREAT_HALL, Anchors.ASTRONOMY);
            case 2 -> via(up, Anchors.HUFFLEPUFF, Anchors.KITCHENS, Anchors.GREAT_HALL, Anchors.CHARMS); case 3 -> via(up, Anchors.RAVENCLAW, Anchors.DADA, Anchors.LIBRARY);
            default -> { Vec3 m = points("story.clue_ghost", new BlockPos(20, 81, -44)).get(0).add(up); yield List.of(m.add(-2, 0, 0), m.add(1, 0.6, 1.5), m.add(2, 0, -1)); }
        };
    }
    private static List<Vec3> via(Vec3 up, Anchors... a) { return Arrays.stream(a).map(x -> x.center().add(up)).toList(); }
    private static void ghosts(ServerLevel l, List<ServerPlayer> all, Now now, int n) {
        for (int i = 0; i < GHOSTS.length; i++) {
            Creature g = GHOSTS[i]; boolean away = i == 4 && StoryMode.playing(l.getServer(), Stage.C2_CLUES, Stage.C2_CLUES.next());       // there the story shows Myrtle itself
            if (live(g)) { if (away || !near(all, g.position(), 56) || Bosses.near(g.blockPosition(), 64)) { g.discard(); GHOSTS[i] = null; } continue; }
            GHOSTS[i] = null; if (away || n >= MAX) continue; List<Vec3> r = road(i); Vec3 at = Ghost.along(r, l.getGameTime() * Ghost.SPEED); if (!near(all, at, 44) || Bosses.near(BlockPos.containing(at), 64)) continue;
            Ghost e = spawn(l, Kinds.GHOST, at, i); if (e == null) continue; e.road = r; l.addFreshEntity(e); GHOSTS[i] = e; n++;
        }
    }

    // ---- the carriages were never empty
    private static final net.minecraft.resources.Identifier CARRIAGE = Saga.id("carriage");
    private static void harness(ServerLevel l, List<ServerPlayer> all) {
        for (ServerPlayer p : all) if (Thestral.sees(p)) for (Entity c : l.getEntities(p, p.getBoundingBox().inflate(48), e -> EntityType.getKey(e.getType()).equals(CARRIAGE))) {
            if (GUESTS.size() >= 4 || GUESTS.stream().anyMatch(g -> g instanceof Thestral t && t.harness == c)) continue;
            Thestral t = spawn(l, Kinds.THESTRAL, c.position(), 0); if (t == null) continue; t.harness = c; t.noPhysics = true; l.addFreshEntity(t); GUESTS.add(t);
        }
    }

    // ---- shoulder and arm
    static Creature pet(ServerPlayer p) { Creature c = PETS.get(p.getUUID()); if (live(c)) return c; for (Place x : PLACES) if (live(x.is) && x.is.carrier() == p) return x.is; return null; }
    private static void pets(ServerLevel l, List<ServerPlayer> all) {
        PETS.values().removeIf(c -> !live(c)); for (ServerPlayer p : all) if (p.isAlive() && !p.isSpectator() && !PETS.containsKey(p.getUUID()) && Bonds.has(p, "bowtruckle_on") && pet(p) == null) { Bowtruckle b = spawn(l, Kinds.BOWTRUCKLE, p.position(), 0); if (b == null) continue; l.addFreshEntity(b); b.sit(p); PETS.put(p.getUUID(), b); }
    }

    // ---- Peeves: once in ten minutes at most, in the castle, never in a scene with a boss or a lesson
    private static void peeves(ServerLevel l, List<ServerPlayer> all, Now now, int n) {
        if (n >= MAX || l.getGameTime() < peevesNext && peevesNext - l.getGameTime() <= 24000 || war(now.server())) return;
        for (ServerPlayer p : all) {
            BlockPos b = p.blockPosition(); if (!target(p) || Math.abs(b.getX()) > 85 || Math.abs(b.getZ()) > 85 || b.getY() < 64 || l.canSeeSky(b.above()) || Bosses.near(b, 64) || Skills.busy(p)) continue;
            Vec3 at = p.position().add(p.getLookAngle().multiply(1, 0, 1).normalize().scale(4)).add(0, 1.6, 0); if (!l.getBlockState(BlockPos.containing(at)).isAir() || !l.getBlockState(BlockPos.containing(at).above()).isAir()) continue;
            Peeves e = spawn(l, Kinds.PEEVES, at, 0); if (e == null) continue; l.addFreshEntity(e); GUESTS.add(e); Fx.burst(l, "smoke_apparate", at, 0xFFE05A3C, 0.8f); e.sound(CreatureSounds.PEEVES, 1.2f, 1); peevesNext = l.getGameTime() + 12000 + l.getRandom().nextInt(6000); return;
        }
    }
    /** While the school fights nobody walks about, and nobody plays tricks. Only while it is being played: a siege that waits for its players empties no corridor. */
    static boolean war(MinecraftServer s) { return StoryMode.playing(s, Stage.C7_BELL, Stage.C7_DAWN); }
    private static boolean target(ServerPlayer p) { return p.isAlive() && !p.isSpectator() && !p.isPassenger(); }

    /** Before the world is saved for the last time: everybody gives back what he borrowed. */
    static void clear() { for (Place p : PLACES) { if (live(p.is)) p.is.discard(); p.is = null; p.free = 0; } for (int i = 0; i < GHOSTS.length; i++) { if (live(GHOSTS[i])) GHOSTS[i].discard(); GHOSTS[i] = null; } PETS.values().forEach(Entity::discard); PETS.clear(); List.copyOf(GUESTS).forEach(Entity::discard); GUESTS.clear(); Students.clear(); Bonds.HELD.clear(); peevesNext = 6000; }
}
