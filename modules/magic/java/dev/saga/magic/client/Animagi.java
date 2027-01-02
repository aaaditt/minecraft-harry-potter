package dev.saga.magic.client;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.core.api.Saga;
import dev.saga.magic.animagus.Animagus;
import dev.saga.magic.item.CloakItem;
import dev.saga.magic.potion.Disguise;
import net.fabricmc.fabric.api.client.rendering.v1.RenderStateDataKey;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.state.*;
import net.minecraft.client.renderer.state.level.CameraRenderState;
import net.minecraft.core.ClientAsset;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.*;

import java.util.*;

/** Players who are not to be seen, wear another face, or have four legs. */
public final class Animagi {
    private Animagi() {}
    /** The form this player has earned, or "". */
    static String mine = ""; static final Set<Integer> HANGING = new HashSet<>();
    public static final RenderStateDataKey<Boolean> HIDDEN = RenderStateDataKey.create(() -> "saga cloak"); public static final RenderStateDataKey<EntityRenderState> ANIMAL = RenderStateDataKey.create(() -> "saga animagus");
    private static final Map<Player, LivingEntity> BODY = new WeakHashMap<>(); private static final Map<Player, Integer> SEEN = new WeakHashMap<>();
    static Animagus.Form own() { LocalPlayer p = Minecraft.getInstance().player; return p == null ? null : Animagus.form(p); }
    static boolean hands() { LocalPlayer p = Minecraft.getInstance().player; return p != null && (CloakItem.hidden(p) || Animagus.form(p) != null); }

    private static EntityType<?> type(Animagus.Form f) { return switch (f) { case CAT -> EntityTypes.CAT; case DOG -> EntityTypes.WOLF; case HARE -> EntityTypes.RABBIT; case OWL -> BuiltInRegistries.ENTITY_TYPE.getOptional(Saga.id("owl")).orElse((EntityType) EntityTypes.PARROT); case BEETLE -> EntityTypes.ENDERMITE; }; }
    public static void extract(Player p, AvatarRenderState s, float pt) {
        s.setData(HIDDEN, CloakItem.hidden(p)); MapHands.extract(p, s, pt); String face = p.getAttached(Disguise.FACE); if (face != null && Disguise.FACES.contains(face)) { s.skin = new PlayerSkin(new ClientAsset.ResourceTexture(Saga.id("magic/face"), Saga.id("textures/entity/disguise/" + face + ".png")), null, null, PlayerModelType.WIDE, true); s.showCape = false; s.nameTag = null; }
        Animagus.Form f = Animagus.form(p); if (f == null) { s.setData(ANIMAL, null); BODY.remove(p); return; } LivingEntity b = BODY.get(p); EntityType<?> t = type(f); if (b == null || b.getType() != t || b.level() != p.level()) { if (!(t.create(p.level(), EntitySpawnReason.LOAD) instanceof LivingEntity x)) return; b = x; b.setId(p.getId()); /* in no world: without a number the game stops */ BODY.put(p, b); }
        b.setPos(p.getX(), p.getY(), p.getZ()); b.xo = p.xo; b.yo = p.yo; b.zo = p.zo; b.xOld = p.xOld; b.yOld = p.yOld; b.zOld = p.zOld; b.setYRot(p.getYRot()); b.yRotO = p.yRotO; b.setXRot(p.getXRot()); b.xRotO = p.xRotO; b.yBodyRot = p.yBodyRot; b.yBodyRotO = p.yBodyRotO; b.yHeadRot = p.yHeadRot; b.yHeadRotO = p.yHeadRotO; b.tickCount = p.tickCount; b.setOnGround(p.onGround());
        if (SEEN.getOrDefault(p, -1) != p.tickCount) { SEEN.put(p, p.tickCount); b.walkAnimation.update(Math.min(1, (float) p.position().subtract(p.xo, p.yo, p.zo).horizontalDistance() * 4), 0.4f, 1); } s.setData(ANIMAL, Minecraft.getInstance().getEntityRenderDispatcher().extractEntity(b, pt));
    }
    /** True if the player himself must not be drawn. */
    public static boolean submit(LivingEntityRenderState s, PoseStack ps, SubmitNodeCollector c, CameraRenderState cam) {
        if (!(s instanceof AvatarRenderState)) return false; if (s.getDataOrDefault(HIDDEN, false)) return true; EntityRenderState a = s.getData(ANIMAL); if (a == null) return false; a.nameTag = s.nameTag; a.nameTagAttachment = s.nameTagAttachment; Minecraft.getInstance().getEntityRenderDispatcher().getRenderer(a).submit(a, ps, c, cam); return true;
    }
    static void clear() { mine = ""; HANGING.clear(); BODY.clear(); }
    public static boolean hangs(Entity e) { return !HANGING.isEmpty() && HANGING.contains(e.getId()); }
    public static boolean noHands() { return hands(); }
    public static boolean wheel(double dy) { return Input.wheel(dy); }
}
