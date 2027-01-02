package dev.saga.story.server;

import net.minecraft.core.*;
import net.minecraft.util.Mth;
import net.minecraft.world.level.*;
import net.minecraft.world.phys.*;
import net.minecraft.world.phys.shapes.CollisionContext;

import java.util.*;

/** How the things of a scene stand, for both sides. A thing keeps its direction in the world; only lights turn to whoever looks. The names are those of gen/props3d.py. */
public final class Props {
    private Props() {}
    public enum Kind {
        /** Drawn from quads, faces the camera. */ LIGHT,
        /** Stands or lies on what is under it. */ REST,
        /** Hangs on the nearest wall. */ WALL,
        /** Floats where the scene put it. */ FREE,
        /** Worth taking: floats and turns, 20 degrees a second. */ TURN,
        /** Has a body of its own, looks where it goes or at the nearest player. */ ALIVE }
    private static final Map<String, Kind> KINDS = new HashMap<>();
    private static void all(Kind k, String names) { for (String n : names.split(" ")) KINDS.put(n, k); }
    static {
        all(Kind.LIGHT, "glow spark mark smoke mark_piece way eyes star thread ring none lamp");
        all(Kind.REST, "diary brazier drawer rope cauldron ice chest sack dish wardrobe dirt dummy flower door vine ingot rail goblet cup claw footprint handmirror puddle shoe earring ring_cloth magazine parcel list candle scarf bucket cat memorial gravestone trunk shadow stove basin gate coins inkwell orchid camp_lantern rocket barricade barricade_hurt barricade_down snare snare_shut");
        all(Kind.WALL, "brick tap decree portrait face writing clock window doorlamp");
        all(Kind.FREE, "box bell web bottle potion quaffle boat bludger feather flying_book");
        all(Kind.TURN, "locket diadem relic_cup letter page badge bouquet");
        all(Kind.ALIVE, "toad niffler pixie grindylow dementor shade spider cat_walks");
    }
    /** Real items turn like finds. */
    public static Kind kind(String model) { return model.endsWith("relic_cup") ? Kind.TURN : KINDS.getOrDefault(model, model.indexOf(':') > 0 ? Kind.TURN : Kind.FREE); }
    public static boolean known(String model) { return model.indexOf(':') > 0 || KINDS.containsKey(model); }
    /** Creatures that walk or sit, in contrast to those that fly and swim. */
    public static boolean onFoot(String model) { return Set.of("toad", "niffler", "shade", "spider", "cat_walks").contains(model); }
    /** Its place is the bottom of the thing, not the middle. */
    public static boolean fromBelow(String model) { Kind k = kind(model); return k == Kind.REST || k == Kind.ALIVE && onFoot(model); }
    /** Taller than wide, for the box that a click finds. */
    public static float tall(String model) { return switch (model) { case "door", "wardrobe", "stove" -> 1.9f; case "gate" -> 2.4f; case "dummy", "shade" -> 1.7f; case "memorial", "ice", "goblet", "cup" -> 1.4f; case "barricade", "barricade_hurt" -> 1.2f; case "snare", "barricade_down" -> .5f; case "claw", "footprint", "puddle", "dirt", "shadow", "magazine", "list", "handmirror", "diary" -> .6f; default -> 1; }; }
    /** The direction in which it is drawn. own: the yaw it was given in the world; turned: the yaw of a living thing. camera is used for lights alone. */
    public static float yaw(Kind k, float own, float turned, double time, float camera) { return switch (k) { case LIGHT -> camera; case TURN -> (float) Mth.positiveModulo(own + time, 360); case ALIVE -> turned; default -> own; }; }

    public record Stand(Vec3 at, float yaw) {}
    private static double free(BlockGetter l, Vec3 v, Direction d, double most) { var h = l.clip(new ClipContext(v, v.add(d.getStepX() * most, 0, d.getStepZ() * most), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty())); return h.getType() == HitResult.Type.MISS ? most : h.getLocation().distanceTo(v); }
    /** Where a thing comes to stand near v, and where its front looks: away from the wall behind it, else to where the view is longest. The same every time, as it follows from the blocks alone. */
    public static Stand stand(BlockGetter l, String model, Vec3 v) {
        Kind k = kind(model); if (k == Kind.LIGHT) return new Stand(v, 0);
        Direction wall = Direction.NORTH, view = Direction.NORTH; double near = 99, far = -1;
        for (Direction d : Direction.Plane.HORIZONTAL) { double f = free(l, v, d, 12); if (f < near - .05) { near = f; wall = d; } if (f > far + .05) { far = f; view = d; } }
        float yaw = (near < 2.6 && !model.equals("gate") ? wall.getOpposite() : view).toYRot(); Vec3 at = v;              // a gate stands across the way
        if (model.equals("gate")) { Direction side = view.getClockWise(); double a = free(l, v, side, 4), b = free(l, v, side.getOpposite(), 4); if (a < 4 && b < 4) at = v.add(side.getStepX() * (a - b) / 2, 0, side.getStepZ() * (a - b) / 2); }
        if (model.equals("door") && near < 2.6) at = v.add(wall.getStepX() * (near - .14), 0, wall.getStepZ() * (near - .14));         // a door is part of a wall
        if (k == Kind.WALL && near < 2.6) at = v.add(wall.getStepX() * (near - .02), 0, wall.getStepZ() * (near - .02));
        if (fromBelow(model)) {
            var h = l.clip(new ClipContext(v.add(0, .05, 0), v.add(0, -3.5, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty()));
            if (h.getType() != HitResult.Type.MISS) { BlockPos b = h.getBlockPos(); double top = b.getY() + Math.min(1, l.getBlockState(b).getCollisionShape(l, b).max(Direction.Axis.Y)); at = new Vec3(at.x, (top > v.y + .05 ? h.getLocation().y : top) + .005, at.z); }
        }
        return new Stand(at, yaw);
    }
}
