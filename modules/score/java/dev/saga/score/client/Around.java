package dev.saga.score.client;

import dev.saga.core.api.Saga;
import dev.saga.core.api.Stage;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.score.Place;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.attribute.EnvironmentAttributes;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/** What music and background sound need to know of the moment, looked up once for both. */
record Around(Vec3 at, String place, boolean roof, int hour, Stage stage) {
    boolean night() { return hour < 6 || hour >= 19; }
    String mood() { return stage.mood; }
    /** Nothing cheerful may be heard. */
    boolean grave() { return switch (stage.mood) { case "truce", "white", "grave", "battle", "dark_mark" -> true; default -> false; }; }
    static boolean here(Minecraft mc) { return mc.level != null && mc.player != null && mc.level.dimension() == Saga.HOGWARTS; }
    static Around look(Minecraft mc) {
        ClientLevel l = mc.level; var camera = mc.gameRenderer.mainCamera(); Vec3 at = mc.player.getEyePosition(); BlockPos b = BlockPos.containing(at);
        String biome = l.getBiome(b).unwrapKey().map(k -> k.identifier().getNamespace().equals(Saga.MOD_ID) ? k.identifier().getPath() : "").orElse("");
        boolean roof = l.getHeight(Heightmap.Types.MOTION_BLOCKING, b.getX(), b.getZ()) > b.getY() + 1; float sun = camera.attributeProbe().getValue(EnvironmentAttributes.SUN_ANGLE, 1);
        return new Around(at, Place.of(at.x, at.y - 1.6, at.z, biome, roof), roof, Math.floorMod(Mth.floor(sun / 15) + 12, 24), ClientSaga.get().stage());
    }
}
