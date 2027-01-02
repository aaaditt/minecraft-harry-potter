package dev.saga.mastery.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.resources.Identifier;

/** Where lesson props and figures are drawn: the game ({@link GameStage}) or a picture for looking at them without it (test/java, SceneDump). */
interface Stage {
    PoseStack ps();
    CameraRenderState cam();
    /** An item model of ours by its path, its middle at the origin. color: tint, -1 = none. bright: not darkened by the room. */
    void piece(String model, int color, boolean bright);
    void light(Glow.Shape s);
    void body(Folk.Body b, PropState s, Identifier skin, boolean clear, int tint);
    default double far(PropState s) { double x = s.x - cam().pos.x, y = s.y - cam().pos.y, z = s.z - cam().pos.z; return Math.sqrt(x * x + y * y + z * z); }
}
