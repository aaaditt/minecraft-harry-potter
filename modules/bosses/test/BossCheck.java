import com.geckolib.animation.state.BoneSnapshot;
import com.geckolib.cache.model.BakedGeoModel;
import com.geckolib.cache.model.GeoBone;
import com.geckolib.loading.loader.GeckoLibGsonLoader;
import com.geckolib.util.RenderUtil;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.saga.bosses.entity.Chain;
import dev.saga.bosses.fight.Rules;
import net.minecraft.SharedConstants;
import net.minecraft.resources.Identifier;
import org.joml.Vector3f;

import java.nio.file.*;
import java.util.*;
import java.util.regex.*;

/** What can be known without starting the game: models and animations load in GeckoLib, the code only asks for ones that exist and are long enough, snakes lie on their path, numbers of the rules. */
public class BossCheck {
    static int bad, done;
    static void ok(boolean b, String what) { done++; if (!b) { bad++; System.out.println("FAIL " + what); } }
    static String root;
    static Identifier id(String n) { return Identifier.fromNamespaceAndPath("hogwarts_saga", n); }
    static com.google.gson.JsonObject json(String p) throws Exception { return JsonParser.parseString(Files.readString(Path.of(root, "assets/hogwarts_saga/" + p))).getAsJsonObject(); }
    static BakedGeoModel model(String n) throws Exception { return new GeckoLibGsonLoader().bakeGeckoLibModelFile(id(n), json("geckolib/models/entity/" + n + ".geo.json")); }
    /** Where two points of a bone end up in the world: its pivot, and 16 pixels further along the model's +z. */
    static Vector3f[] ends(BakedGeoModel m, String bone, float[] pose, float yaw) {
        List<GeoBone> chain = new ArrayList<>(); for (GeoBone b = m.getBone(bone).orElseThrow(); b != null; b = b.parent()) chain.addFirst(b);
        PoseStack s = new PoseStack(); s.rotateDegrees(Axis.YP, 180 - yaw);
        for (GeoBone b : chain) { b.frameSnapshot = BoneSnapshot.create(b); if (b.name().equals(bone) && pose != null) { b.frameSnapshot.setRotX(pose[0]).setRotY(pose[1]); b.frameSnapshot.setTranslation(pose[2], pose[3], pose[4]); } RenderUtil.prepMatrixForBone(s, b); }
        GeoBone b = chain.getLast(); float x = b.pivotX() / 16, y = b.pivotY() / 16, z = b.pivotZ() / 16; return new Vector3f[]{s.last().pose().transformPosition(new Vector3f(x, y, z)), s.last().pose().transformPosition(new Vector3f(x, y, z + 1))};
    }
    static void snake(String n, int links, double first, double step) throws Exception {
        BakedGeoModel m = model(n); Random r = new Random(5); double worst = 0, turn = 0;
        for (int k = 0; k < 300; k++) {
            int i = r.nextInt(links); double[] p = {r.nextDouble() * 20 - 10, r.nextDouble() * 8 - 4, r.nextDouble() * 20 - 10}, d = {r.nextGaussian(), r.nextGaussian() * 0.5, r.nextGaussian()}; double l = Math.sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]);
            float[] out = new float[5]; Chain.pose(p[0], p[1], p[2], d[0], d[1], d[2], (first + i * step) * 16, out); Vector3f[] e = ends(m, "seg" + i, out, 0);
            worst = Math.max(worst, Math.sqrt(Math.pow(e[0].x - p[0], 2) + Math.pow(e[0].y - p[1], 2) + Math.pow(e[0].z - p[2], 2))); turn = Math.max(turn, Math.sqrt(Math.pow(e[1].x - e[0].x - d[0] / l, 2) + Math.pow(e[1].y - e[0].y - d[1] / l, 2) + Math.pow(e[1].z - e[0].z - d[2] / l, 2)));
        }
        ok(worst < 0.02, n + ": links lie " + worst + " blocks beside the path"); ok(turn < 0.02, n + ": links look " + turn + " beside the path"); ok(m.getBone("seg" + (links - 1)).isPresent() && m.getBone("seg" + links).isEmpty(), n + " has other links than the code thinks");
        System.out.printf(Locale.ROOT, "%s: links at most %.4f blocks and %.4f direction off%n", n, worst, turn);
    }
    static Map<String, Double> lengths(String n) throws Exception {
        Map<String, Double> l = new HashMap<>(); var f = new GeckoLibGsonLoader().bakeGeckoLibAnimationsFile(id(n), json("geckolib/animations/entity/" + n + ".animation.json"), new com.geckolib.loading.math.MathParser() {}).animations(); f.forEach((k, a) -> l.put(k, (double) a.length())); return l;
    }
    static String code(String f) throws Exception { return Files.readString(Path.of(root, "java/dev/saga/bosses/" + f)); }
    /** All names a fight passes to a method of one of its variables. */
    static Set<String> used(String src, String var, String method) { Set<String> s = new TreeSet<>(); Matcher m = Pattern.compile("\\b" + var + "\\." + method + "\\(([^;]*?)\\);").matcher(src); while (m.find()) { Matcher q = Pattern.compile("\"([a-z0-9_]+)\"").matcher(m.group(1)); while (q.find()) s.add(q.group(1)); } return s; }
    static void uses(String fight, String var, String model) throws Exception {
        Map<String, Double> have = lengths(model); String src = code("fight/" + fight + ".java"); Set<String> all = used(src, var, "loop"); all.addAll(used(src, var, "act")); all.add("idle"); all.removeIf(x -> x.equals("walk") && !src.contains(var + ".loop(\"walk\")"));
        for (String a : all) ok(have.containsKey(a), fight + ": " + model + " has no animation " + a); ok(!all.isEmpty(), fight + " uses nothing of " + model); Set<String> acts = used(src, var, "act"), known = new HashSet<>(); Matcher m = Pattern.compile("ACTS = \\{([^}]*)\\}").matcher(code(fight.isEmpty() ? "" : (List.of("basilisk", "nagini", "fire_snake").contains(model) ? "entity/Snake.java" : "entity/BossMob.java")));
        if (m.find()) for (String x : m.group(1).split(",")) known.add(x.replaceAll("[\" ]", "")); for (String a : acts) ok(known.contains(a), fight + ": movement " + a + " is not registered in ACTS");
    }
    static void lasts(String model, String anim, double ticks) throws Exception { Double l = lengths(model).get(anim); ok(l != null && l >= ticks / 20 - 1e-6, model + "." + anim + " lasts " + l + " s, the blow falls at tick " + ticks); }
    public static void main(String[] a) throws Exception {
        SharedConstants.tryDetectVersion(); root = a[0]; int n = 0;
        try (var s = Files.list(Path.of(root, "assets/hogwarts_saga/geckolib/models/entity"))) { for (Path p : s.toList()) { String m = p.getFileName().toString().replace(".geo.json", ""); model(m); ok(lengths(m).containsKey("idle"), m + " cannot stand still"); ok(Files.exists(Path.of(root, "assets/hogwarts_saga/textures/entity/" + m + ".png")), m + " has no texture"); n++; } } System.out.println(n + " models and their animations load in GeckoLib");
        for (int yaw : new int[]{0, 90}) { Vector3f[] h = ends(model("voldemort"), "head", null, yaw); double fx = h[0].x - h[1].x, fz = h[0].z - h[1].z, wx = -Math.sin(Math.toRadians(yaw)), wz = Math.cos(Math.toRadians(yaw)); ok(Math.hypot(fx - wx, fz - wz) < 1e-3, "the face does not look along the entity's yaw " + yaw + ": " + fx + " " + fz); }
        Vector3f w = ends(model("voldemort"), "hand_r", null, 0)[0]; ok(w.x < 0, "the wand hand is on the wrong side: " + w);     // looking south, the right hand is in the west
        // Voldemort: both bodies have every bone that the renderer moves, and the torn one can do all that the calm one can
        for (String v : new String[]{"voldemort", "voldemort_torn", "voldemort_man"}) {
            var m = model(v); for (String b : new String[]{"neck", "head", "jaw", "lid_r", "lid_l", "gaze", "wand", "flare"}) ok(m.getBone(b).isPresent(), v + " has no bone " + b);
            // every cloth bone that a body has is moved (the torn robe has fewer strips), and a chain has no gap
            var f = Class.forName("dev.saga.bosses.client.Cloth").getDeclaredField("SETS"); f.setAccessible(true); Set<String> known = new HashSet<>(); int moved = 0;
            for (Object s : (Object[]) f.get(null)) { var g = s.getClass().getDeclaredMethod("bones"); g.setAccessible(true); for (String[] c : (String[][]) g.invoke(s)) { boolean gone = false; for (String b : c) { known.add(b); boolean here = m.getBone(b).isPresent(); ok(!here || !gone, v + ": " + b + " hangs on nothing"); gone |= !here; if (here) moved++; } } }
            Matcher q = Pattern.compile("\"name\":\"((?:robe|under|mantle|cape|slv_[rl]|wing_[rl])\\d+[bcd]?)\"").matcher(Files.readString(Path.of(root, "assets/hogwarts_saga/geckolib/models/entity/" + v + ".geo.json"))); int has = 0; while (q.find()) { has++; ok(known.contains(q.group(1)), v + ": nobody moves " + q.group(1)); }
            ok(has > (v.endsWith("man") ? 40 : 80) && has == moved, v + ": " + has + " cloth bones, " + moved + " moved"); System.out.println(v + ": " + moved + " cloth bones, all moved");
        }
        for (String v : new String[]{"voldemort_torn", "voldemort_man"}) ok(lengths(v).equals(lengths("voldemort")), v + " has other animations"); lasts("voldemort", "arrive", 60); lasts("voldemort", "change", 26);
        for (String t : new String[]{"voldemort", "voldemort_torn", "voldemort_cracked", "voldemort_man"}) for (String g : new String[]{"", "_glowmask"}) ok(Files.exists(Path.of(root, "assets/hogwarts_saga/textures/entity/" + t + g + ".png")), "no picture " + t + g);
        snake("basilisk", 26, 1.25, 1); snake("nagini", 30, 0.5, 0.3); snake("fire_snake", 16, 0.875, 0.78125);
        uses("TrollFight", "troll", "troll"); uses("BasiliskFight", "snake", "basilisk"); uses("NaginiFight", "snake", "nagini"); uses("FinalFight", "he", "voldemort"); uses("ReturnFight", "he", "voldemort"); uses("DragonFight", "dragon", "dragon"); uses("DementorFight", "body", "dementor"); uses("DementorFight", "stag", "silver_stag");
        for (String d : new String[]{"death_eater", "death_eater_1", "death_eater_2"}) { uses("FinalFight", "body", d); uses("ReturnFight", "d", d); } uses("FinalFight", "k", "stone_knight"); uses("FinalFight", "n", "stone_knight"); uses("FinalFight", "fire", "fire_snake");
        lasts("troll", "slam", 36); lasts("troll", "sweep", 27); lasts("troll", "throw", 22); lasts("dragon", "fire", 62); lasts("dragon", "tail", 20); lasts("dragon", "gust", 41); lasts("dragon", "stamp", 18); lasts("voldemort", "cast", 17); lasts("voldemort", "cast2", 17); lasts("voldemort", "heavy", 26); lasts("voldemort", "avada", 27); lasts("voldemort", "conjure", 38); lasts("voldemort", "flick", 13); lasts("death_eater", "cast", 17); lasts("stone_knight", "strike", 16);
        // the body of a snake: stays in one piece, lies on the floor, does not jump
        Chain c = new Chain(28, 1); c.lay(0, 32, 0, 0, 0, 1); double x = 0, z = 0, yaw = 0, gap = 0, jump = 0, low = 99, high = 0; for (int t = 0; t < 2000; t++) { yaw += Math.sin(t * 0.05) * 0.1; double dx = -Math.sin(yaw), dz = Math.cos(yaw); x += dx * 0.34; z += dz * 0.34; c.follow(x, 32, z, dx, 0, dz, 30.56); for (int i = 1; i < c.n; i++) { gap = Math.max(gap, Math.abs(Math.sqrt(Math.pow(c.x[i] - c.x[i - 1], 2) + Math.pow(c.y[i] - c.y[i - 1], 2) + Math.pow(c.z[i] - c.z[i - 1], 2)) - 1)); jump = Math.max(jump, Math.sqrt(Math.pow(c.x[i] - c.ox[i], 2) + Math.pow(c.y[i] - c.oy[i], 2) + Math.pow(c.z[i] - c.oz[i], 2))); } if (t > 200) { low = Math.min(low, c.y[27]); high = Math.max(high, c.y[27]); } }
        ok(gap < 1e-6, "links come apart by " + gap); ok(jump < 1.2, "a link jumps " + jump + " in one tick"); ok(low > 30 && high < 31, "the tail does not lie on the floor: " + low + " to " + high); System.out.printf(Locale.ROOT, "snake: fastest link %.2f blocks a tick, tail height %.2f to %.2f over a floor at 30%n", jump, low, high);
        // rules
        ok(Rules.health(100, 1) == 100 && Rules.health(100, 2) == 160, "health for two"); ok(Rules.cap(100, 120, false) == 18 && Rules.cap(40, 120, true) == 40, "cap"); ok(Rules.shield("ward") == 8 && Rules.shield("bolt") == 1 && Rules.shield("reducto") == 8 && Rules.shield("diffindo") == 4, "shield");
        for (int ch = 1; ch <= 7; ch++) for (int tell : new int[]{16, 17, 18, 21, 24, 26}) { double p = Rules.pace(true, 1, tell, ch); ok(p <= 1.25 + 1e-9 && tell / p >= Rules.shortest(ch) - 1e-6, "with faster tells chapter " + ch + " warns only " + tell / p); } ok(Rules.pace(false, 1.3, 21, 1) < 0.8, "a seer sees it earlier");
        ok(Rules.inCone(0, 5, 0, 6, 30) && !Rules.inCone(0, -5, 0, 6, 30) && Rules.inCone(-5, 0, 90, 6, 30) && !Rules.inCone(0, 7, 0, 6, 30), "cone"); ok(Rules.onLine(0.4, 5, 0, 10, 1) && !Rules.onLine(0.6, 5, 0, 10, 1) && Rules.onLine(-5, 0, 90, 10, 1), "line");
        // the sign on the ground covers the same place as the blow
        double[] o = new double[2]; for (int i = 0; i < 400; i++) { double u = Math.random(), v = 0.2 + Math.random() * 0.79, y = Math.random() * 360 - 180; dev.saga.bosses.entity.Patch.at(dev.saga.bosses.entity.Mark.Shape.CONE, 9, 40, y, u, v, o); ok(Rules.inCone(o[0], o[1], y, 9, 40.01), "cone sign at " + y); dev.saga.bosses.entity.Patch.at(dev.saga.bosses.entity.Mark.Shape.LINE, 9, 2, y, u, v, o); ok(Rules.onLine(o[0], o[1], y, 9, 2.0001), "line sign at " + y); }
        System.out.println(done - bad + " of " + done + " checks passed"); System.exit(bad == 0 ? 0 : 1);
    }
}
