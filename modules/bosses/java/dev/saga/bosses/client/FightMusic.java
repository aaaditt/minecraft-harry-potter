package dev.saga.bosses.client;

import dev.saga.bosses.BossSounds;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;

/** One piece at a time; the old one fades while the new one comes. The game's own music waits. Obeys the music slider. */
final class FightMusic {
    private FightMusic() {}
    private static Track now;
    private static final class Track extends AbstractTickableSoundInstance {
        private float target = 1, speed; private int age;
        @Override public net.minecraft.client.sounds.WeighedSoundEvents getSoundEvent() { return age > 15 ? null : super.getSoundEvent(); }
        Track(SoundEvent e, int fade) { super(e, SoundSource.MUSIC, SoundInstance.createUnseededRandom()); looping = true; delay = 0; relative = true; attenuation = SoundInstance.Attenuation.NONE; speed = 1f / Math.max(1, fade); volume = 0.01f; }
        void fade(int ticks) { target = 0; speed = 1f / Math.max(1, ticks); }
        @Override public void tick() { age++; volume = target > volume ? Math.min(target, volume + speed) : Math.max(target, volume - speed); if (target == 0 && volume <= 0.001f) stop(); }
        @Override public boolean canStartSilent() { return true; }
    }
    static void play(String track, int fade) { if (now != null) { now.fade(fade); now = null; } SoundEvent e = BossSounds.MUSIC.get(track); if (e == null) return; now = new Track(e, fade); Minecraft.getInstance().getSoundManager().play(now); }
    static void tick(Minecraft mc) { if (now == null) return; if (mc.level == null || now.isStopped()) { now = null; return; } mc.getMusicManager().stopPlaying(); }
    static void clear() { if (now != null) { now.fade(1); now = null; } }
}
