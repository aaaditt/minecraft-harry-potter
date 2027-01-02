package dev.sagatest;

import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.*;

import java.lang.reflect.*;
import java.util.*;

import static dev.sagatest.SagaTest.*;

/** Plan "doors": the door of the sleepwalker with and without a wand, the wall of the Room of Requirement in free play and in the story, and things that must not be had twice. Needs the jar with all modules. */
public final class Doors {
    public static ServerPlayer p, q;
    public static Object get(Object o, String name) { try { for (Class<?> c = o instanceof Class<?> k ? k : o.getClass(); c != null; c = c.getSuperclass()) for (Field f : c.getDeclaredFields()) if (f.getName().equals(name)) { f.setAccessible(true); return f.get(o instanceof Class<?> ? null : o); } } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } throw new IllegalStateException("no field " + name + " in " + o); }
    public static Object call(Object o, String name, Object... a) {
        Class<?> c = o instanceof Class<?> k ? k : o.getClass();
        for (; c != null; c = c.getSuperclass()) for (Method m : c.getDeclaredMethods()) if (m.getName().equals(name) && m.getParameterCount() == a.length) {
            boolean fits = true; for (int i = 0; i < a.length; i++) if (a[i] != null && !m.getParameterTypes()[i].isPrimitive() && !m.getParameterTypes()[i].isInstance(a[i])) fits = false; if (!fits) continue;
            try { m.setAccessible(true); return m.invoke(o instanceof Class<?> ? null : o, a); } catch (ReflectiveOperationException e) { throw new IllegalStateException(name, e.getCause() == null ? e : e.getCause()); }
        }
        throw new IllegalStateException("no method " + name + " in " + o);
    }
    public static Class<?> type(String n) { try { return Class.forName(n); } catch (ClassNotFoundException e) { throw new IllegalStateException(e); } }
    private static Object cast(ServerPlayer x) { return call(type("dev.saga.story.server.Director"), "of", x); }
    public static Object hand(ServerPlayer x) { return get(cast(x), "hand"); }
    private static Object story(ServerPlayer x) { return get(cast(x), "story"); }
    private static Object hero(ServerPlayer x) { return call(hand(x), "hero", x); }
    public static void begin(ServerPlayer x, String quest) { Object all = get(type("dev.saga.story.script.Story"), "QUESTS"); SagaState.with(SagaState.get(x), () -> call(story(x), "begin", ((Map<?, ?>) all).get(quest), hero(x))); }
    private static String beat(ServerPlayer x, String quest) { Object t = ((Map<?, ?>) get(story(x), "running")).get(quest); if (t == null) return "over"; Object b = call(t, "now"); return b == null ? "over" : (String) get(b, "name"); }
    private static List<Entity> props(ServerPlayer x, double r) { return x.level().getEntities(x, x.getBoundingBox().inflate(r), e -> e.getClass().getSimpleName().equals("StoryProp") && e.broadcastToPlayer(x)); }
    public static Entity prop(ServerPlayer x, String model) { return props(x, 40).stream().filter(e -> call(e, "model").equals(model)).findFirst().orElse(null); }
    private static void stand(ServerPlayer x, double a, double b, double c) { x.teleportTo(x.level(), a, b, c, Set.of(), 0, 0, true); x.setDeltaMovement(Vec3.ZERO); x.level().getChunkSource().move(x); }          // as after the client's answer: else nothing keeps the chunks there loaded
    private static void look(ServerPlayer x, Vec3 at) { x.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, at); }
    private static void click(ServerPlayer x, Entity e) { look(x, e.getBoundingBox().getCenter()); x.interactOn(e, InteractionHand.MAIN_HAND, e.getBoundingBox().getCenter()); }
    private static boolean free(ServerLevel l, BlockPos b) { return l.getBlockState(b).getCollisionShape(l, b).isEmpty(); }
    public static ItemStack wand() { for (Item i : net.minecraft.core.registries.BuiltInRegistries.ITEM) { ItemStack s = new ItemStack(i); if (com.magicwizard.item.ModItems.isWand(s)) return s; } throw new IllegalStateException("no wand"); }

    static void doors() {
        once("two", () -> { p = Plan.p; q = join("Second"); q.setGameMode(net.minecraft.world.level.GameType.SURVIVAL); }); pause(140);
        once("go", () -> { Travel.force(p, Anchors.GREAT_HALL); Travel.force(q, Anchors.GREAT_HALL); }); step("at school", 60000, () -> Saga.inHogwarts(p) && Saga.inHogwarts(q));
        once("whole map", () -> dev.saga.core.world.MapPlacer.start(server)); step("whole map", 120000, () -> dev.saga.core.world.MapPlacer.complete()); once("", () -> check(dev.saga.core.world.MapPlacer.complete(), "the map is built"));
        once("explore", () -> { StoryMode.choose(p, false); Company.begin(q, false); StoryMode.choose(q, false); });
        for (boolean wand : new boolean[]{false, true}) door(wand);
        wall(); room(); riddle(); twice();
    }
    private static ServerPlayer who(boolean wand) { return wand ? q : p; }
    private static void door(boolean wand) {
        String how = wand ? " (with a wand)" : " (without a wand)"; Entity[] g = {null}; int[] mark = new int[3];
        once("begin", () -> { ServerPlayer x = who(wand); for (int i = 0; i < x.getInventory().getContainerSize(); i++) if (com.magicwizard.item.ModItems.isWand(x.getInventory().getItem(i))) x.getInventory().setItem(i, ItemStack.EMPTY); if (wand) x.setItemInHand(InteractionHand.MAIN_HAND, wand());
            BlockPos d = Markers.pos("door.ravenclaw", Anchors.COURTYARD); mark[0] = d.getX(); mark[1] = d.getY(); mark[2] = d.getZ(); stand(x, d.getX() + 18.5, d.getY(), d.getZ() - .5); }); pause(60);
        once("quest", () -> begin(who(wand), "sleepwalker")); step("the door is there", 400, () -> prop(who(wand), "gate") != null);
        once("how it stands", () -> {
            ServerPlayer x = who(wand); Entity e = g[0] = prop(x, "gate"); check(e != null, "the quest door stands on his way" + how); if (e == null) return; AABB b = e.getBoundingBox(); BlockPos f = BlockPos.containing(e.position().add(0, .1, 0));
            Saga.LOG.info("HAS door at {} box {} yaw {}", e.position(), b, e.getYRot());
            check(b.getYsize() >= 2.3 && Math.max(b.getXsize(), b.getZsize()) >= 3.5, "as large as a door: " + b.getYsize() + " high, " + Math.max(b.getXsize(), b.getZsize()) + " wide"); check(Math.abs(e.getY() - mark[1]) < .2 && (!free(x.level(), f.below()) || !free(x.level(), f)) && free(x.level(), f.above()), "on the floor: " + e.getY());
            boolean along = b.getXsize() < b.getZsize(); check(along, "across the gallery, not along it"); int a = 0; while (a < 6 && free(x.level(), f.offset(0, 1, a))) a++; int c = 0; while (c < 6 && free(x.level(), f.offset(0, 1, -c))) c++; check(a + c - 1 >= 3 && a + c - 1 <= 5, "in an arch " + (a + c - 1) + " wide, so that nobody walks past it");
            Entity bu = prop(x, "bucket"), ca = prop(x, "cat"); check(bu != null && ca != null && bu.getBoundingBox().getYsize() < 1.1 && !free(x.level(), BlockPos.containing(bu.position()).below()) && !free(x.level(), BlockPos.containing(ca.position()).below()), "bucket and cat stand on the floor: " + (bu == null ? null : bu.position()) + " " + (ca == null ? null : ca.position()));
            check(beat(x, "sleepwalker").equals("doors"), "the task is to clear the way: " + beat(x, "sleepwalker"));
            if (wand) check(!e.broadcastToPlayer(p), "a friend with another story does not see this door");
        });
        once("open it", () -> { ServerPlayer x = who(wand); if (wand) { look(x, g[0].position().add(0, 1.2, 0)); SagaEvents.SPELL_CAST.invoker().on(x, "lumos"); } else click(x, g[0]); }); pause(10);
        once("open", () -> { ServerPlayer x = who(wand); Entity e = g[0]; check(!e.isRemoved() && (boolean) call(e, "has", 2) && !(boolean) call(e, "has", 1), "it opens and stays there, open" + how); });
        once("the rest", () -> { ServerPlayer x = who(wand); for (String m : List.of("bucket", "cat")) { Entity e = prop(x, m); if (wand) { stand(x, e.getX() + 4, mark[1], e.getZ()); look(x, e.position().add(0, .3, 0)); SagaEvents.SPELL_CAST.invoker().on(x, "bolt"); SagaEvents.SPELL_CAST.invoker().on(x, "lumos"); } else { stand(x, e.getX() + 1.5, mark[1], e.getZ()); click(x, e); } } });
        step("the way is clear", 400, () -> !beat(who(wand), "sleepwalker").equals("doors")); once("", () -> { ServerPlayer x = who(wand); check(beat(x, "sleepwalker").equals("walk"), "bucket and cat too, and he walks on" + how + ": " + beat(x, "sleepwalker")); Entity bu = prop(x, "bucket"); check(bu != null && Math.abs(bu.getZ() - mark[2]) > .9, "the bucket is beside the way: " + (bu == null ? null : bu.position())); });
        step("he gets to the door", 6000, () -> { ServerPlayer x = who(wand); Entity s = Npcs.get(x, "sleeper"); if (s != null) stand(x, s.getX() + 2.5, mark[1], mark[2] - .5); return !beat(x, "sleepwalker").equals("walk"); });
        once("", () -> { ServerPlayer x = who(wand); check(List.of("keys", "over").contains(beat(x, "sleepwalker")), "he is led through the open door to the end" + how + ": " + beat(x, "sleepwalker")); stand(x, 0, 81, 60); });
    }

    private static List<BlockPos> wallBlocks() { BlockPos c = Markers.path("story.blank_wall").get(1); List<BlockPos> l = new ArrayList<>(); for (int x = -3; x <= 3; x++) for (int y = -1; y <= 6; y++) for (int z = -6; z <= 0; z++) l.add(c.offset(x, y, z)); return l; }
    private static List<BlockState> wallNow() { return wallBlocks().stream().map(b -> p.level().getBlockState(b)).toList(); }
    public static BlockPos mid() { return Markers.path("story.blank_wall").get(1); }
    public static void side(ServerPlayer x, int s) { stand(x, mid().getX() + .5 + 6 * s, mid().getY(), mid().getZ() + .5); }
    /** How deep one can walk in from the corridor, in blocks, two high. */
    public static int way() { int n = 0; for (int z = 0; z > -7; z--) if (free(p.level(), mid().offset(0, 0, z)) && free(p.level(), mid().offset(0, 1, z))) n++; else break; return n; }
    private static void wall() {
        List<BlockState>[] was = new List[1];
        once("before the wall", () -> side(p, 1)); pause(80); once("", () -> { was[0] = wallNow(); check(way() < 5, "a bare wall: " + way()); });
        for (int i = 1; i <= 2; i++) { int k = i; once("pass", () -> side(p, k % 2 == 1 ? -1 : 1)); pause(14); }
        once("", () -> check(wallNow().equals(was[0]), "two passes are not enough")); once("a friend", () -> side(q, 1)); pause(14); once("", () -> side(q, -1)); pause(14); once("", () -> check(wallNow().equals(was[0]), "a friend's pass does not count for somebody else"));
        once("third", () -> side(p, -1)); pause(14);
        once("open", () -> { check(way() >= 7, "three passes open it, and one can walk in: " + way()); int wide = 0; for (int x = -1; x <= 1; x++) if (free(p.level(), mid().offset(x, 1, -2)) || p.level().getBlockState(mid().offset(x, 1, -2)).getBlock() instanceof net.minecraft.world.level.block.DoorBlock) wide++; check(wide == 3, "a doorway three wide"); });
        once("inside", () -> stand(q, mid().getX() + .5, mid().getY(), mid().getZ() - 3.5)); pause(500); once("", () -> { check(way() >= 7, "it does not shut while somebody stands in it"); stand(q, 0, 81, 60); stand(p, 4, 81, 60); });
        pause(60); once("", () -> check(wallNow().equals(was[0]), "it shuts behind them, every block as before"));
        once("both walk", () -> { side(p, 1); side(q, 1); }); for (int i = 0; i < 3; i++) { int k = i; pause(14); once("", () -> { side(p, k % 2 == 0 ? -1 : 1); side(q, k % 2 == 0 ? -1 : 1); }); } pause(14); once("", () -> { check(way() >= 7, "two who walk together open it too"); stand(p, 0, 81, 60); stand(q, 2, 81, 60); }); pause(440); once("", () -> check(wallNow().equals(was[0]), "and it shuts again"));
    }
    private static void room() {
        once("the story comes here", () -> { StoryMode.choose(p, true); SagaState.get(p).setStage(Stage.C5_ROOM); side(p, 1); }); int[] n = {0};
        step("three passes in the story", 6000, () -> { if (n[0]++ % 60 == 0) { List<BlockPos> l = Markers.path("story.blank_wall"); BlockPos b = l.get(n[0] / 60 % 2 == 0 ? 0 : l.size() - 1); stand(p, b.getX() + .5, b.getY(), b.getZ() + .5); } return way() >= 7; });
        once("", () -> check(way() >= 7, "the story opens the same doorway: " + way())); step("the scene ends", 3000, () -> SagaState.get(p).stage() != Stage.C5_ROOM); pause(100);
        once("", () -> { check(SagaState.get(p).stage() == Stage.C5_RECRUIT, "and goes on: " + SagaState.get(p).stage()); check(way() >= 7, "its door stays"); side(q, 1); });
        for (int i = 0; i < 4; i++) { int k = i; pause(14); once("", () -> side(q, k % 2 == 0 ? -1 : 1)); } pause(20); once("", () -> check(way() >= 7, "a friend who walks up and down leaves it as it is"));
    }
    /** A player who explores gets into the sealed places without the story. */
    private static void riddle() {
        once("explorer's doors", () -> { BlockPos b = Markers.pos("story.pipe_top", Anchors.COURTYARD); stand(q, b.getX() + .5, b.getY(), b.getZ() + 3.5); }); pause(60);
        once("", () -> { boolean lamp = props(q, 10).stream().anyMatch(e -> call(e, "model").equals("doorlamp")); check(lamp, "somebody who explores finds the way down the pipe, though the story has not been there" + (lamp ? "" : ": q " + q.position() + " follows " + StoryMode.follows(q) + " here " + ((List<?>) call(hand(q), "here")).size() + "/" + ((List<?>) call(hand(q), "party")).size() + " stage " + SagaState.get(q).stage() + " all " + q.level().getEntities(q, q.getBoundingBox().inflate(30), e -> e.getClass().getSimpleName().equals("StoryProp")).stream().map(e -> get(e, "id") + "@" + e.position() + e.broadcastToPlayer(q)).toList())); });
        once("the story first", () -> { SagaState.get(p).setStage(Stage.C1_CHARMS); BlockPos b = Markers.pos("story.pipe_top", Anchors.COURTYARD); stand(q, 0, 81, 60); stand(p, b.getX() + .5, b.getY(), b.getZ() + 3.5); }); pause(60);
        once("", () -> check(props(p, 10).stream().noneMatch(e -> call(e, "model").equals("doorlamp")), "who follows the story does not see it before its time: " + SagaState.get(p).stage() + " " + StoryMode.follows(p) + " " + ((List<?>) call(hand(p), "here")).size() + "/" + ((List<?>) call(hand(p), "party")).size() + " " + props(p, 10).stream().map(e -> get(e, "id") + "@" + e.position()).toList()));
    }
    private static void twice() {
        once("a double", () -> {
            ServerLevel l = p.level(); p.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Items.NETHERITE_SWORD)); stand(p, .5, 81, 60.5);
            LivingEntity d = EntityTypes.MANNEQUIN.create(l, EntitySpawnReason.TRIGGERED); d.snapTo(p.position()); d.addTag("saga_double"); d.setItemSlot(EquipmentSlot.MAINHAND, (ItemStack) call(type("dev.saga.magic.spell.Summons"), "only", p.getMainHandItem().copy())); l.addFreshEntity(d);
            new com.magicwizard.spell.ExpelliarmusSpell().onHitEntity(l, null, q, d);
            check(l.getEntitiesOfClass(ItemEntity.class, p.getBoundingBox().inflate(8), i -> i.getItem().is(Items.NETHERITE_SWORD)).isEmpty(), "what a double holds can never lie on the ground"); check(p.getMainHandItem().is(Items.NETHERITE_SWORD) && p.getMainHandItem().get(net.minecraft.core.component.DataComponents.CUSTOM_DATA) == null, "the real one is untouched"); d.discard();
        });
        once("a borrowed blade", () -> { ItemStack s = (ItemStack) call(type("dev.saga.bosses.Lent"), "of", new ItemStack(Items.IRON_SWORD)); p.getInventory().setItem(7, s.copy()); ItemEntity e = new ItemEntity(p.level(), p.getX(), p.getY(), p.getZ(), s); check(!p.level().addFreshEntity(e) || e.isRemoved() || p.level().getEntity(e.getUUID()) == null, "a borrowed weapon cannot be dropped"); });
        pause(60); once("", () -> check(p.getInventory().getItem(7).isEmpty(), "and is gone when there is no fight"));
    }
}
