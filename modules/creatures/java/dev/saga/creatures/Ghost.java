package dev.saga.creatures;

import dev.saga.core.api.SagaState;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Five of them, each on its own road through walls and floors. Where a ghost is depends only on the clock, so nothing is loaded while nobody is near. Two lines per chapter each. */
public final class Ghost extends Creature {
    public static final String[] WHO = {"nick", "baron", "friar", "grey_lady", "myrtle"};
    static final double SPEED = 0.07;
    List<Vec3> road; private int halt;
    public Ghost(EntityType<? extends Ghost> t, Level l) { super(t, l); noPhysics = true; pace = 0.17; }
    public String who() { return WHO[Math.floorMod(look(), WHO.length)]; }
    @Override public String model() { return "ghost_" + who(); }
    @Override public String skin() { return model(); }
    @Override protected int looks() { return WHO.length; }
    @Override protected boolean floats() { return true; }
    @Override protected boolean immortal() { return true; }
    @Override protected void doPush(net.minecraft.world.entity.Entity e) {}
    @Override public boolean isPushable() { return false; }
    @Override protected String[] acts() { return switch (who()) { case "nick" -> new String[]{"speak", "bow"}; case "myrtle" -> new String[]{"speak", "sob"}; default -> new String[]{"speak"}; }; }
    @Override protected net.minecraft.network.chat.Component getTypeName() { return net.minecraft.network.chat.Component.translatable("entity.hogwarts_saga.ghost_" + who()); }
    @Override protected com.geckolib.animation.RawAnimation once(String n) { return times(n, n.equals("sob") ? 2 : 1); }
    /** There and back again along the road. */
    static Vec3 along(List<Vec3> road, double way) {
        double all = 0; for (int i = 1; i < road.size(); i++) all += road.get(i).distanceTo(road.get(i - 1)); if (all < 0.01) return road.get(0);
        double w = way % (2 * all); if (w < 0) w += 2 * all; if (w > all) w = 2 * all - w;
        for (int i = 1; i < road.size(); i++) { double n = road.get(i).distanceTo(road.get(i - 1)); if (w <= n) return n < 0.01 ? road.get(i) : road.get(i - 1).lerp(road.get(i), w / n); w -= n; } return road.get(road.size() - 1);
    }
    @Override protected void think(ServerLevel l) {
        noPhysics = true; if (halt > 0) { halt--; to = null; setDeltaMovement(Vec3.ZERO); return; }
        if (road != null) { Vec3 p = along(road, l.getGameTime() * SPEED); to = p.distanceTo(position()) > 0.3 ? p : null; }
        if (who().equals("myrtle") && chance(500) && near(14) != null) { act("sob"); sound(CreatureSounds.SOB, 0.8f, 1); }
    }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p)) return InteractionResult.SUCCESS;
        String w = who(); int c = Math.max(1, Math.min(8, SagaState.get(p).chapter())); if (!Bonds.ready(p, "ghost." + w, 60)) return InteractionResult.SUCCESS;
        String key = "ghost." + w + "." + c; boolean first = Bonds.once(p, key); if (!first) Bonds.clear(p, key);       // the two lines take turns
        halt = 110; face(p.position()); act(w.equals("nick") && first ? "bow" : w.equals("myrtle") && !first ? "sob" : "speak"); sound(w.equals("myrtle") && !first ? CreatureSounds.SOB : CreatureSounds.GHOST, 0.9f, w.equals("baron") ? 0.7f : 1); Bonds.say(p, "ghost_" + w, key + (first ? ".1" : ".2"), w.equals("baron") ? "stern" : w.equals("friar") ? "warm" : "neutral", 120); return InteractionResult.SUCCESS;
    }
}
