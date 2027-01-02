package dev.saga.vfx.client;

import dev.saga.vfx.engine.Body;
import dev.saga.vfx.engine.V3;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;

/** An entity as effects see it. Projectiles are followed at their middle. */
record EntityBody(Entity e) implements Body {
    static V3 v(Vec3 a) { return new V3(a.x, a.y, a.z); }
    @Override public boolean alive() { return !e.isRemoved(); }
    @Override public V3 at(float pt) { V3 p = v(e.getPosition(pt)); return e instanceof LivingEntity ? p : p.add(0, e.getBbHeight() / 2, 0); }
    @Override public double width() { return e.getBbWidth(); }
    @Override public double height() { return e.getBbHeight(); }
    @Override public V3 look(float pt) { return v(e instanceof LivingEntity ? e.getViewVector(pt) : e.getDeltaMovement().lengthSqr() > 1e-5 ? e.getDeltaMovement().normalize() : e.getViewVector(pt)); }
    @Override public float[] skin(float pt) { return self() ? null : Skins.of(e, pt); }
    @Override public boolean self() { Minecraft mc = Minecraft.getInstance(); return e == mc.getCameraEntity() && !mc.gameRenderer.mainCamera().isDetached(); }
}
