package dev.saga.magic.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.core.api.*;
import net.fabricmc.fabric.api.client.rendering.v1.level.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.world.phys.Vec3;

/** The chalk on the big board at the pitch: house points under the four banners and, while a match runs, its score and time across the middle. Everybody near the pitch sees it, not only the players. */
final class Board {
    private Board() {}
    private static final int X = 230, Z = -61, BRIGHT = 15728880, GOLD = 0xFFF0C860, CHALK = 0xFFF2EAD8, SLATE = 0xFF171210; private static final String[] ORDER = {"gryffindor", "hufflepuff", "ravenclaw", "slytherin"};
    private static CompoundTag now; private static long till; private static BlockPos at; private static long looked;
    static void hear(CompoundTag t) { now = t; till = Minecraft.getInstance().level.getGameTime() + 260; }
    static void clear() { now = null; at = null; }
    static void init() { LevelRenderEvents.COLLECT_SUBMITS.register(Board::draw); }
    /** Where the board stands in this world: an old map may have it a block higher or not at all. */
    private static BlockPos find(Minecraft mc, long t) {
        if (t - looked < 40 && t >= looked) return at; looked = t; at = null; for (int y = 62; y < 84; y++) { BlockPos p = new BlockPos(X + 3, y, Z); if (BuiltInRegistries.BLOCK.getKey(mc.level.getBlockState(p).getBlock()).equals(Saga.id("stadium_board"))) return at = p.west(3); } return null;
    }
    private static void draw(LevelRenderContext c) {
        Minecraft mc = Minecraft.getInstance(); if (now == null || mc.level == null || mc.level.dimension() != Saga.HOGWARTS) return; long t = mc.level.getGameTime(); Vec3 cam = c.levelState().cameraRenderState.pos; if (t > till || cam.distanceToSqr(X, 70, Z) > 120 * 120 || cam.z < Z) return;
        BlockPos b = find(mc, t); if (b == null) return; PoseStack ps = c.poseStack(); ps.pushPose(); ps.translate(b.getX() - cam.x, b.getY() - cam.y, b.getZ() + 10.28 / 16 - cam.z);
        for (int i = 0; i < 4; i++) text(ps, c, mc.font, Component.literal(" " + now.getIntOr(ORDER[i], 0) + " "), (40.8 - 21.4 * i) / 16, 27.5 / 16, .052f, CHALK);
        if (now.contains("home")) {
            SagaState.House h = SagaState.House.values()[now.getIntOr("home", 0)], r = SagaState.House.values()[now.getIntOr("rival", 1)]; int s = now.getIntOr("left", 0) / 20; Component score = Component.literal("  ").append(name(h)).append(Component.literal("  " + now.getIntOr("a", 0) + " : " + now.getIntOr("b", 0) + "  ").withColor(GOLD)).append(name(r)).append("  ");
            ps.translate(0, 0, .012); text(ps, c, mc.font, score, .5, 42.5 / 16, Math.min(.05f, 5.1f / mc.font.width(score)), CHALK); text(ps, c, mc.font, Component.literal("  %d:%02d  ".formatted(s / 60, s % 60)), .5, 34.5 / 16, .042f, GOLD);
        }
        ps.popPose();
    }
    private static Component name(SagaState.House h) { return Component.translatable("quidditch.hogwarts_saga.team." + h.id()).withColor(0xFF000000 | light(h.color)); }
    private static int light(int c) { int r = c >> 16 & 255, g = c >> 8 & 255, b = c & 255; return r + (255 - r) * 2 / 5 << 16 | g + (255 - g) * 2 / 5 << 8 | b + (255 - b) * 2 / 5; }
    private static void text(PoseStack ps, LevelRenderContext c, Font f, Component s, double x, double y, float size, int color) { ps.pushPose(); ps.translate(x, y, 0); ps.scale(size, -size, size); c.submitNodeCollector().submitText(ps, -f.width(s) / 2f, -4, s.getVisualOrderText(), false, Font.DisplayMode.POLYGON_OFFSET, BRIGHT, color, SLATE, 0); ps.popPose(); }
}
