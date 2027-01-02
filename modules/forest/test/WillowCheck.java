import com.geckolib.animation.state.BoneSnapshot;
import com.geckolib.cache.model.BakedGeoModel;
import com.geckolib.cache.model.GeoBone;
import com.geckolib.loading.loader.GeckoLibGsonLoader;
import com.geckolib.util.RenderUtil;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.forest.Ends;
import dev.saga.forest.Reach;
import net.minecraft.SharedConstants;
import net.minecraft.resources.Identifier;
import org.joml.Vector3f;

import java.nio.file.*;
import java.util.*;

/** The numbers of the willow, and that the model GeckoLib bakes points its branches where the server strikes. Argument: the forest module's folder. */
public class WillowCheck {
    static int bad, done, sweeps;
    static void ok(boolean b, String what) { done++; if (!b) { bad++; System.out.println("FAIL " + what); } }
    static BakedGeoModel model(String root, String name) throws Exception { return new GeckoLibGsonLoader().bakeGeckoLibModelFile(Identifier.fromNamespaceAndPath("hogwarts_saga", name), JsonParser.parseString(Files.readString(Path.of(root, "assets/hogwarts_saga/geckolib/models/entity/" + name + ".geo.json"))).getAsJsonObject()); }
    /** World offset of a bone's pivot, through the same matrices as GeoEntityRenderer. `turn`: bone to turn, radians in its snapshot. */
    static Vector3f at(BakedGeoModel m, String bone, float yaw, String turned, float rad) {
        List<GeoBone> chain = new ArrayList<>(); for (GeoBone b = m.getBone(bone).orElseThrow(); b != null; b = b.parent()) chain.addFirst(b);
        PoseStack s = new PoseStack(); s.rotateDegrees(Axis.YP, 180 - yaw);
        for (GeoBone b : chain) { b.frameSnapshot = BoneSnapshot.create(b); if (b.name().equals(turned)) b.frameSnapshot.setRotY(rad); RenderUtil.prepMatrixForBone(s, b); }
        GeoBone b = chain.getLast(); return s.last().pose().transformPosition(new Vector3f(b.pivotX() / 16, b.pivotY() / 16, b.pivotZ() / 16));
    }
    public static void main(String[] a) throws Exception {
        SharedConstants.tryDetectVersion();
        BakedGeoModel m = model(a[0], "whomping_willow"); double worst = 0;
        for (int i = 0; i < Reach.BRANCHES; i++) for (int turn : new int[]{-20, 0, 20}) {
            Vector3f f = at(m, "fist" + i, 0, "aim" + i, (float) -Math.toRadians(turn)); double off = Reach.wrap(Reach.angle(f.x, f.z) - Reach.rest(i) - turn); worst = Math.max(worst, Math.abs(off));
            ok(Math.abs(off) < 8, "branch " + i + " turned " + turn + " points " + off + " degrees off"); ok(Math.hypot(f.x, f.z) > 7 && f.y > 3, "fist " + i + " hangs at " + f);
        }
        System.out.printf(Locale.ROOT, "branches point where the server strikes, worst %.1f degrees%n", worst);
        // the baked animations: a sweep has to run from -80 to +80 degrees within ticks 18 to 26, and slams have to be down at tick 20
        var anims = new GeckoLibGsonLoader().bakeGeckoLibAnimationsFile(Identifier.fromNamespaceAndPath("hogwarts_saga", "whomping_willow"), JsonParser.parseString(Files.readString(Path.of(a[0], "assets/hogwarts_saga/geckolib/animations/entity/whomping_willow.animation.json"))).getAsJsonObject(), new com.geckolib.loading.math.MathParser() {}).animations();
        for (int i = 0; i < Reach.BRANCHES; i++) {
            for (String n : new String[]{"sway", "droop", "slam", "sweep", "swat"}) ok(anims.containsKey(n + i), "no animation " + n + i);
            for (var b : anims.get("sweep" + i).boneAnimations()) if (b.boneName().equals("yaw" + i)) for (var k : b.rotationKeyFrames().yKeyframes()) {
                double from = (k.startTime() - k.length()) * 20, to = k.startTime() * 20;      // despite its name, startTime is when a key is reached, in seconds
                if (Math.abs(from - Reach.SWEEP) > 0.6 || to < 24) continue;
                Vector3f f = at(m, "fist" + i, 0, "yaw" + i, (float) k.startValue().get(null)), g = at(m, "fist" + i, 0, "yaw" + i, (float) k.endValue().get(null));
                double p = Reach.wrap(Reach.angle(f.x, f.z) - Reach.rest(i)), q = Reach.wrap(Reach.angle(g.x, g.z) - Reach.rest(i)); sweeps++; ok(Math.abs(p + 80) < 8 && Math.abs(q - 80) < 8 && to <= 27, "sweep " + i + " runs from " + p + " to " + q + " until tick " + to);
            }
        }
        for (String n : new String[]{"idle", "frozen", "tremble", "shiver"}) ok(anims.containsKey(n), "no animation " + n);
        ok(sweeps == Reach.BRANCHES, "found the strike of " + sweeps + " sweeps"); System.out.println("animated sweeps turn the same way as the server's: " + sweeps);
        BakedGeoModel car = model(a[0], "flying_car");       // the front (-z in the model) has to look along the entity's yaw: yaw 0 = south
        Vector3f lamps = at(car, "lamps", 0, "", 0), door = at(car, "bonnet", 0, "root", (float) -Math.toRadians(30)), still = at(car, "bonnet", 0, "", 0);
        System.out.println("lamps pivot at yaw 0: " + lamps + ", bonnet " + still + ", bonnet with the head turned 30: " + door);
        double turned = Reach.wrap(Reach.angle(door.x, door.z) - Reach.angle(still.x, still.z)); ok(Math.abs(turned - 30) < 1, "the car turns " + turned + " instead of 30");

        ok(Reach.wrap(190) == -170 && Reach.wrap(-190) == 170 && Reach.wrap(720) == 0, "wrap");
        ok(Reach.nearest(12, i -> true) == 0 && Reach.nearest(95, i -> true) == 2 && Reach.nearest(355, i -> true) == 0 && Reach.nearest(12, i -> false) == -1 && Reach.nearest(12, i -> i != 0) != 0, "nearest");
        for (double q = -180; q < 180; q += 1) { int b = Reach.nearest(q, i -> true); ok(Math.abs(Reach.wrap(Reach.rest(b) + Reach.turn(b, q) - q)) <= 0.51, "aim at " + q); }
        int[] t = {-31, 31, 0, 5, -5, 20, -20, 1, -1}; long v = Reach.pack(t); for (int i = 0; i < 9; i++) ok(Reach.unpack(v, i) == t[i], "pack " + i);
        ok(Reach.slam(0, 8, 0, 0) && Reach.slam(0, 8, 1.4, 0) && !Reach.slam(0, 8, 2, 0) && !Reach.slam(0, 2, 0, 0) && !Reach.slam(0, 14, 0, 0) && !Reach.slam(0, -8, 0, 0) && !Reach.slam(0, 8, 0, 3), "slam");
        for (double q = -75; q < 75; q += 5) { double x = 8 * Math.cos(Math.toRadians(q)), z = 8 * Math.sin(Math.toRadians(q)); int n = 0; for (int k = 0; k < Reach.SWEEP_TIME; k++) if (Reach.sweep(0, k, x, z, 0, 1.8)) n++; ok(n >= 1 && n <= 2, "sweep passes " + q + " " + n + " times"); }
        for (int k = 0; k < Reach.SWEEP_TIME; k++) ok(!Reach.sweep(0, k, 8, 0, -1, 0.5) && !Reach.sweep(0, k, 8, 0, 1.2, 3) && !Reach.sweep(0, k, -8, 0, 0, 1.8), "sweep misses who crouches in a furrow, is above it or behind");
        ok(Reach.tremble(3, 3, true) && !Reach.tremble(3, 3, false) && !Reach.tremble(6, 6, true), "tremble"); ok(Reach.sheltered(0, 4, -1) && !Reach.sheltered(5, 4, 0), "sheltered");
        // somebody who runs sideways as soon as the warning starts gets away from a slam: 20 ticks x 0.215 blocks
        ok(Reach.SLAM * 0.215 > 1.5 * 2, "a slam leaves time to walk away");
        // the tunnel: walking into an end takes you, being put there does not, and nobody is thrown back
        var e = new Ends(); var id = new java.util.UUID(0, 1); double[] A = {0, 57, 0}, B = {300, 58, 300};
        for (double z = 20; z > 1.4; z -= 1) ok(e.step(id, new double[]{0, 57, z}, A, B) == Ends.Do.NOTHING, "walking towards the end, " + z);
        ok(e.step(id, new double[]{0, 57, 1}, A, B) == Ends.Do.HOP_TO_B, "walked in"); ok(e.step(id, new double[]{0, 57, 0.5}, A, B) == Ends.Do.NOTHING, "waits for the hop");
        ok(e.step(id, B, A, B) == Ends.Do.ARRIVED, "came out"); for (int k = 0; k < 20; k++) ok(e.step(id, B, A, B) == Ends.Do.NOTHING, "stands at the far end");
        for (double z = 301; z < 306; z++) e.step(id, new double[]{300, 58, z}, A, B); for (double z = 305; z > 301.4; z--) e.step(id, new double[]{300, 58, z}, A, B); ok(e.step(id, B, A, B) == Ends.Do.HOP_TO_A, "walks back in");
        id = new java.util.UUID(0, 2); e.step(id, new double[]{0, 57, 4}, A, B); e.step(id, new double[]{0, 57, 2.9}, A, B);      // the story hops everybody from 3 blocks away
        ok(e.step(id, B, A, B) == Ends.Do.ARRIVED && e.step(id, B, A, B) == Ends.Do.NOTHING, "hopped by the story"); id = new java.util.UUID(0, 3);
        ok(e.step(id, A, A, B) == Ends.Do.NOTHING && e.step(id, A, A, B) == Ends.Do.NOTHING, "logged in at an end"); e.step(id, new double[]{-150, 64, 100}, A, B); ok(e.step(id, B, A, B) == Ends.Do.NOTHING, "brought from far away: not a passage");
        System.out.println(done - bad + " of " + done + " checks passed"); System.exit(bad == 0 ? 0 : 1);
    }
}
