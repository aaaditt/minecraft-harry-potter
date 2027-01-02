package dev.saga.story.server;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.phys.Vec3;

/** Things keep their direction whoever looks, stand on the floor and hang on walls. */
public final class PropCheck {
    static int good, bad;
    static void ok(boolean b, String s) { if (b) good++; else { bad++; System.out.println("PROBLEM " + s); } }
    /** Floor up to y 63, a wall at z 5 and beyond, a table of slabs at x 8. */
    private static final BlockGetter ROOM = new BlockGetter() {
        @Override public BlockEntity getBlockEntity(BlockPos p) { return null; }
        @Override public BlockState getBlockState(BlockPos p) { return p.getY() < 64 || p.getZ() >= 5 ? Blocks.STONE.defaultBlockState() : p.getX() == 8 && p.getY() == 64 ? Blocks.OAK_SLAB.defaultBlockState() : Blocks.AIR.defaultBlockState(); }
        @Override public FluidState getFluidState(BlockPos p) { return getBlockState(p).getFluidState(); }
        @Override public int getHeight() { return 384; } @Override public int getMinY() { return -64; }
    };
    public static void main(String[] a) {
        var out = new java.io.PrintStream(new java.io.FileOutputStream(java.io.FileDescriptor.out), true); net.minecraft.SharedConstants.tryDetectVersion(); net.minecraft.server.Bootstrap.bootStrap(); System.setOut(out);
        for (Props.Kind k : Props.Kind.values()) for (float own : new float[]{0, 90, 217}) for (double t : new double[]{0, 33.5, 900}) { boolean same = Props.yaw(k, own, 40, t, 10) == Props.yaw(k, own, 40, t, 250); ok(same == (k != Props.Kind.LIGHT), k + " turns with the camera: " + !same); }
        ok(Math.abs(Props.yaw(Props.Kind.TURN, 0, 0, 20, 0) - 20) < .01, "a find turns 20 degrees a second");
        Props.Stand s = Props.stand(ROOM, "portrait", new Vec3(.5, 66, 3.5)); ok(Math.abs(s.at().z - 4.98) < .01 && s.yaw() == 180, "a portrait hangs on the wall: " + s);
        s = Props.stand(ROOM, "shoe", new Vec3(.5, 64.8, .5)); ok(Math.abs(s.at().y - 64.005) < .001, "a shoe lies on the floor: " + s); s = Props.stand(ROOM, "dish", new Vec3(8.5, 65, .5)); ok(Math.abs(s.at().y - 64.505) < .001, "a dish stands on the table: " + s);
        s = Props.stand(ROOM, "locket", new Vec3(.5, 65, .5)); ok(s.at().equals(new Vec3(.5, 65, .5)), "a relic floats where the scene wants it"); s = Props.stand(ROOM, "door", new Vec3(.5, 65, 4.2)); ok(s.yaw() == 180, "a door has its back to the wall: " + s); ok(Math.abs(s.at().z - 4.86) < .02 && Math.abs(s.at().y - 64.005) < .001, "a door is in the wall and on the floor: " + s);
        for (int i = 0; i < 3; i++) ok(Props.stand(ROOM, "chest", new Vec3(2.5, 65, 1.5)).equals(Props.stand(ROOM, "chest", new Vec3(2.5, 65, 1.5))), "the same place gives the same direction");
        System.out.println(good + " checks of how things stand, " + bad + " problems"); System.exit(bad == 0 ? 0 : 1);
    }
}
