package dev.saga.bosses.client;

import com.geckolib.renderer.base.BoneSnapshots;
import net.minecraft.util.Mth;

/** Moves everything that hangs on Voldemort: chains of cloth bones, as slow as weed under water. The same sum as cloth() in gen/voldemort.py, which draws the pictures. */
final class Cloth {
    private Cloth() {}
    /** Bone prefix, chains, bones in a chain, how far they swing, how much `flare` lifts them. */
    private record Set(String[][] bones, double amp, double lift, int kind) {}
    private static final String[] TAIL = {"", "b", "c", "d"};
    private static Set set(String p, int n, int segs, double amp, double lift, int kind) { String[][] b = new String[n][segs]; for (int i = 0; i < n; i++) for (int j = 0; j < segs; j++) b[i][j] = p + i + TAIL[j]; return new Set(b, amp, lift, kind); }
    private static final Set[] SETS = {set("robe", 12, 3, 4.5, .62, 0), set("under", 8, 3, 3.5, .35, 0), set("mantle", 11, 2, 3, .7, 0), set("cape", 5, 4, 5.5, .75, 1), set("slv_r", 5, 2, 7, .5, 2), set("slv_l", 5, 2, 7, .5, 2), set("wing_r", 8, 4, 6, .12, 2), set("wing_l", 8, 4, 6, .12, 2)};

    /** t in ticks; amount 0 hangs still; flare in degrees; speed in blocks a tick, ahead. */
    static void move(BoneSnapshots b, float t, float amount, float flare, float speed) {
        for (int g = 0; g < SETS.length; g++) {
            Set s = SETS[g]; int n = s.bones.length;
            for (int i = 0; i < n; i++) {
                double back = s.kind == 0 ? -Math.cos(2 * Math.PI * i / n) : s.kind == 1 ? 1 : .4;
                for (int j = 0; j < s.bones[i].length; j++) {
                    double a = s.amp * amount * (.45 + .55 * j), w = Math.sin(t * .055 + i * 1.7 + g - j * .9) + .5 * Math.sin(t * .13 + i * 2.9 - j * 1.3), c = Math.sin(t * .043 + i * 2.3 + g - j * .8);
                    float x = (float) (a * w - s.lift * flare * (j == 0 ? 1 : .45) - speed * (j == 0 ? 110 : 60) * back * (back > 0 ? 1 : .35)) * Mth.DEG_TO_RAD, z = (float) (a * .7 * c) * Mth.DEG_TO_RAD;
                    b.ifPresent(s.bones[i][j], k -> k.setRotX(k.getRotX() - x).setRotZ(k.getRotZ() + z));
                }
            }
        }
    }
}
