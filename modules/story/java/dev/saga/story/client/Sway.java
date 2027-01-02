package dev.saga.story.client;

import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;

/** How cloth and hair lag behind somebody who moves: a light spring for skirts and sleeves, a slow one for cloaks and long hair. Moved once per tick, drawn in between. */
final class Sway {
    private static final float[] PULL = {.2f, .08f}, KEEP = {.62f, .8f};
    /** [spring][0 backwards, 1 to the left, 2 twist], now, before and speed. */
    private final float[][] now = new float[2][3], old = new float[2][3], speed = new float[2][3]; private int tick = Integer.MIN_VALUE; private double x, y, z; private float yaw;

    void follow(LivingEntity e) {
        int n = e.tickCount - tick; if (n == 0) return;
        double dx = e.getX() - x, dy = e.getY() - y, dz = e.getZ() - z; float turn = Mth.wrapDegrees(e.yBodyRot - yaw); x = e.getX(); y = e.getY(); z = e.getZ(); yaw = e.yBodyRot; boolean first = tick == Integer.MIN_VALUE || n < 0 || n > 20 || dx * dx + dy * dy + dz * dz > 16; tick = e.tickCount;
        if (first) { for (int s = 0; s < 2; s++) for (int k = 0; k < 3; k++) now[s][k] = old[s][k] = speed[s][k] = 0; return; }
        float a = yaw * Mth.DEG_TO_RAD, sin = Mth.sin(a), cos = Mth.cos(a), ahead = (float) (-dx * sin + dz * cos) / n, left = (float) (dx * cos + dz * sin) / n; turn /= n;
        float[] aim = {Mth.clamp(ahead * 3.4f, -.35f, .85f), Mth.clamp(-left * 3, -.5f, .5f), Mth.clamp(-turn * .022f, -.45f, .45f)};
        for (int t = 0; t < Math.min(n, 5); t++) for (int s = 0; s < 2; s++) for (int k = 0; k < 3; k++) { old[s][k] = now[s][k]; speed[s][k] = (speed[s][k] + (aim[k] - now[s][k]) * PULL[s]) * KEEP[s]; now[s][k] += speed[s][k]; }
    }
    void read(float[] to, float pt) { for (int s = 0; s < 2; s++) for (int k = 0; k < 3; k++) to[s * 3 + k] = Mth.lerp(pt, old[s][k], now[s][k]); }
}
