package dev.saga.magic.client;

import com.magicwizard.entity.BroomEntity;
import dev.saga.core.api.Saga;
import dev.saga.magic.broom.Brooms;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.sounds.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;

/** What flying looks and sounds like for the rider: the camera leans into turns, the view widens with speed, and the wind is our own. */
public final class BroomView {
    private BroomView() {}
    private static float fov, roll, rollO; private static Wind wind;
    static BroomEntity broom() { LocalPlayer p = Minecraft.getInstance().player; return p != null && p.getVehicle() instanceof BroomEntity b ? b : null; }
    private static float opt(String k) { return Integer.getInteger("saga.opt." + k, 100) / 100f; }
    private static int spin; private static float side;
    /** Barrel roll: everybody sees the broom turn once around itself; the rider's own camera leans only a little. */
    static void roll(int id, float to) { var l = Minecraft.getInstance().level; if (l != null && l.getEntity(id) instanceof BroomEntity b) { ROLLS.put(b, 12); if (b == broom()) { spin = 12; side = Math.signum(to); } SIDE.put(b, Math.signum(to)); } }
    private static final java.util.Map<BroomEntity, Integer> ROLLS = new java.util.WeakHashMap<>(); private static final java.util.Map<BroomEntity, Float> SIDE = new java.util.WeakHashMap<>();
    /** Degrees added to the drawn bank of a broom. */
    public static float spin(BroomEntity b, float pt) { Integer n = ROLLS.get(b); if (n == null) return 0; float t = Math.clamp((12 - n + pt) / 12, 0, 1); return 360 * t * t * (3 - 2 * t) * SIDE.getOrDefault(b, 1f); }
    /** Degrees the camera leans. */
    public static float roll(float pt) { return Mth.lerp(pt, rollO, roll); }
    /** Degrees added to the field of view. */
    public static float fov() { return fov; }
    static void init() {
        ClientTickEvents.END_CLIENT_TICK.register(mc -> {
            if (!ROLLS.isEmpty()) for (BroomEntity x : java.util.List.copyOf(ROLLS.keySet())) { int n = ROLLS.get(x) - 1; if (n <= 0) ROLLS.remove(x); else ROLLS.put(x, n); } if (spin > 0) spin--;
            BroomEntity b = broom(); rollO = roll; if (b == null) { roll *= 0.6f; fov *= 0.7f; if (fov < 0.05f) fov = 0; if (Math.abs(roll) < 0.05f) roll = 0; return; }
            float v = (float) Math.min(1.4, b.getDeltaMovement().length() / 1.6); roll += ((((Brooms.Flying) b).saga$state().bank * 0.35f + (spin > 0 ? side * 14 : 0)) * opt("camera_roll") - roll) * 0.35f; fov += (12 * v * opt("fov_change") - fov) * 0.2f;
            if (wind == null || wind.isStopped() || wind.broom != b) { wind = new Wind(b); mc.getSoundManager().play(wind); }
        });
    }
    private static final class Wind extends AbstractTickableSoundInstance {
        final BroomEntity broom;
        Wind(BroomEntity b) { super(BuiltInRegistries.SOUND_EVENT.getValue(Saga.id("magic.wind")), SoundSource.PLAYERS, SoundInstance.createUnseededRandom()); broom = b; looping = true; delay = 0; volume = 0.01f; }
        @Override public boolean canStartSilent() { return true; }
        @Override public void tick() { if (broom() != broom || broom.isRemoved()) { stop(); return; } x = broom.getX(); y = broom.getY(); z = broom.getZ(); float v = Mth.clamp((float) broom.getDeltaMovement().length() / 1.6f, 0, 1); volume = Mth.lerp(0.15f, volume, 0.04f + 0.8f * v * v); pitch = 0.75f + 0.55f * v; }
    }
}
