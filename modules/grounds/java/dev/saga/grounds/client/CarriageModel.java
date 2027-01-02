package dev.saga.grounds.client;

import dev.saga.core.api.Saga;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.*;
import net.minecraft.client.model.geom.builders.*;

/** Front is -z, the road is at y 24. Shape and picture come from gen/carriage_art.py. */
final class CarriageModel extends EntityModel<CarriageRenderer.State> {
    static final ModelLayerLocation BODY = new ModelLayerLocation(Saga.id("carriage"), "main"), LAMPS = new ModelLayerLocation(Saga.id("carriage"), "lamps");
    private final ModelPart[] wheels;
    CarriageModel(ModelPart r) { super(r); wheels = r.hasChild("wheel_0") ? new ModelPart[]{r.getChild("wheel_0"), r.getChild("wheel_1"), r.getChild("wheel_2"), r.getChild("wheel_3")} : new ModelPart[0]; }
    static LayerDefinition body() { return build(false); }
    static LayerDefinition lamps() { return build(true); }
    private static LayerDefinition build(boolean lamps) {
        MeshDefinition m = new MeshDefinition(); PartDefinition r = m.getRoot(); PartDefinition[] part = new PartDefinition[6]; int n = 0;
        for (float[] b : CarriageShape.BOXES) {
            int k = (int) b[0]; if ((k == 1) != lamps) continue;
            if (part[k] == null) part[k] = r.addOrReplaceChild(k == 0 ? "coach" : k == 1 ? "lamps" : "wheel_" + (k - 2), CubeListBuilder.create(), k < 2 ? PartPose.ZERO : PartPose.offset(k % 2 == 0 ? -17.4f : 15, k > 3 ? 14 : 16, k > 3 ? 14 : -14));
            float q = (float) Math.PI / 180;
            part[k].addOrReplaceChild("b" + n++, CubeListBuilder.create().texOffs((int) b[1], (int) b[2]).addBox(b[3], b[4], b[5], b[6], b[7], b[8]), PartPose.offsetAndRotation(b[9], b[10], b[11], b[12] * q, b[13] * q, b[14] * q));
        }
        return LayerDefinition.create(m, 256, 256);
    }
    @Override public void setupAnim(CarriageRenderer.State s) { super.setupAnim(s); for (int i = 0; i < wheels.length; i++) wheels[i].xRot = s.roll * 16 / (i > 1 ? 10 : 8); }
}
