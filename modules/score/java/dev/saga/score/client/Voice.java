package dev.saga.score.client;

import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.WeighedSoundEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;

/** A long sound that comes and goes softly: music, or the voice of a place. Without a spot it is everywhere. */
final class Voice extends AbstractTickableSoundInstance {
    final BlockPos spot; private float goal, speed; private int age;
    Voice(SoundEvent e, SoundSource source, BlockPos spot, boolean loop, float goal, int fade) {
        super(e, source, SoundInstance.createUnseededRandom()); this.spot = spot; looping = loop; delay = 0; volume = .001f; relative = spot == null; attenuation = spot == null ? Attenuation.NONE : Attenuation.LINEAR;
        if (spot != null) { x = spot.getX() + .5; y = spot.getY() + .5; z = spot.getZ() + .5; } to(goal, fade);
    }
    /** A new level, reached in so many ticks. */
    void to(float level, int ticks) { if (level == goal && speed > 0) return; goal = level; speed = Math.max(.0005f, Math.abs(goal - volume) / Math.max(1, ticks)); }
    void end(int ticks) { to(0, ticks); }
    boolean ending() { return goal <= 0; }
    boolean audible() { return volume > .02f; }
    @Override public boolean canStartSilent() { return true; }
    /** The engine tells the subtitles of every long sound again twice a second, as long as it has an event. A caption when it begins is enough; "Fire crackles" for a whole evening is not. */
    @Override public WeighedSoundEvents getSoundEvent() { return age > 15 ? null : super.getSoundEvent(); }
    @Override public void tick() { age++; volume = goal > volume ? Math.min(goal, volume + speed) : Math.max(goal, volume - speed); if (goal <= 0 && volume <= .001f) stop(); }
}
