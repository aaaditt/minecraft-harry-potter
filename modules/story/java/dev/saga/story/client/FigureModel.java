package dev.saga.story.client;

import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import org.joml.Quaternionf;

import java.util.*;

/**
 * Moves one person, whatever the size: every joint is found by name and may be missing, every length comes from the measures in body.json. On top of the pose: breath, blinking, eyes that wander, a mouth and
 * hands that move while talking, and cloth, hair, beards and hats that lag behind ({@link Sway}).
 */
final class FigureModel extends EntityModel<FigureState> {
    private static final float RAD = Mth.DEG_TO_RAD;
    private final Bodies.Look look; private final Map<String, ModelPart> parts; private final List<Bodies.Soft> soft; private final ModelPart[] cloth; private final Quaternionf[] rest;
    /** Stands in for joints that a body does not have. */
    private final ModelPart none = new ModelPart(List.of(), Map.of());
    private final ModelPart body, chest, head, neck, jaw, armR, armL, foreR, foreL, thighR, thighL, shinR, shinL, skirt, holdR, wand, propR, propL, broom;

    FigureModel(ModelPart root, Bodies.Look look, Map<String, ModelPart> parts, List<Bodies.Soft> soft) {
        super(root); this.look = look; this.parts = parts; this.soft = soft.stream().filter(s -> parts.containsKey(s.bone())).toList(); cloth = new ModelPart[this.soft.size()]; rest = new Quaternionf[cloth.length];
        for (int i = 0; i < cloth.length; i++) { cloth[i] = parts.get(this.soft.get(i).bone()); rest[i] = new Quaternionf().rotationZYX(cloth[i].zRot, cloth[i].yRot, cloth[i].xRot); }
        body = p("body"); chest = p("chest"); head = p("head"); neck = p("neck"); jaw = p("jaw"); armR = p("arm_r"); armL = p("arm_l"); foreR = p("fore_r"); foreL = p("fore_l"); thighR = p("thigh_r"); thighL = p("thigh_l"); shinR = p("shin_r"); shinL = p("shin_l"); skirt = p("skirt"); holdR = p("hold_r"); wand = p("wand_r"); propR = p("prop_r"); propL = p("prop_l"); broom = p("broom");
    }
    private ModelPart p(String n) { return parts.getOrDefault(n, none); }
    ModelPart part(String n) { return parts.get(n); }

    @Override public void setupAnim(FigureState s) {
        super.setupAnim(s); double far = s.distanceToCameraSq; Bodies.Block.least = far > 80 * 80 ? 9 : far > 56 * 56 ? 5 : far > 32 * 32 ? 2.2f : 0;
        float t = s.act == 6 ? 0 : s.ageInTicks + s.seed % 1000, walk = s.walkAnimationPos * .6662f, speed = s.act == 6 ? 0 : Math.min(1, s.walkAnimationSpeed);
        if (look.only()) { hat(s, t); return; }
        if (look.animal() || parts.containsKey("leg_f_r")) { animal(s, t, walk, speed); return; }
        ModelPart hat = parts.get("hat"); if (hat != null) hat.visible = s.act != 3;
        person(s, t, walk, speed); face(s, t); cloth(s, t); if (s.act == 3) { if (Float.isNaN(ground)) ground = lowest(); root.y = 24 - ground; }
    }

    // ---- lying
    /** How far the lowest part of somebody who lies is under the middle of the body; measured once, as nobody moves then. */
    private float ground = Float.NaN;
    private static final Set<String> AWAY = Set.of("hat", "prop_r", "prop_l", "wand_r", "wand_l", "broom");
    private float lowest() {
        float keep = root.y; float[] hard = {-99, -99, -99}; root.y = 0; Set<String> hangs = new HashSet<>(); Set<String> hair = new HashSet<>(); for (Bodies.Soft f : soft) (f.kind() == 2 ? hair : hangs).add(f.bone()); var v = new org.joml.Vector3f();
        root.visit(new com.mojang.blaze3d.vertex.PoseStack(), (pose, path, i, cube) -> {
            int cloth = 0; for (String n : path.split("/")) { if (AWAY.contains(n)) return; if (hair.contains(n)) cloth = 2; else if (hangs.contains(n)) cloth = 1; }
            int k = cloth; if (cube instanceof Bodies.Block b) b.corners((x, y, z) -> hard[k] = Math.max(hard[k], pose.pose().transformPosition(x, y, z, v).y * 16));
        });
        root.y = keep; return Math.max(hard[0], Math.max(hard[1] - .8f, hard[2] - 3));                                               // cloth may sink a little, the body may not
    }
    private static void set(ModelPart m, float x, float y, float z) { m.setRotation(x, y, z); }
    /** On the back, one knee drawn up, the arms where they fell; everybody a little differently. The two who die in the last chapter have poses of their own. */
    private void lie() {
        int kind = switch (look.id()) { case "snape" -> 4; case "crane" -> 5; default -> Math.floorMod(look.id().hashCode(), 4); }; boolean right = kind % 2 == 0; float q = right ? 1 : -1;
        ModelPart ar = right ? armR : armL, al = right ? armL : armR, fr = right ? foreR : foreL, fl = right ? foreL : foreR, tr = right ? thighR : thighL, tl = right ? thighL : thighR, sr = right ? shinR : shinL, sl = right ? shinL : shinR;
        root.xRot = -Mth.HALF_PI + .05f; root.z = 1 - look.px(look.crown()) / 2; set(chest, 0, 0, 0); set(neck, .1f, 0, 0); set(head, 0, q * .6f, q * .12f); set(tr, 0, 0, q * .1f); set(tl, 0, 0, -q * .08f);
        switch (kind) {
            case 0, 1 -> { set(ar, .2f, 0, q * .85f); set(fr, 0, 0, q * .7f); set(al, -.3f, q * .3f, 0); set(fl, -1.35f, q * 1.25f, 0); set(tr, -.5f, 0, q * .2f); sr.xRot = .85f; }             // one arm beside the head, one on the belly
            case 2, 3 -> { set(ar, .12f, 0, q * .4f); set(fr, -.1f, 0, -q * .35f); set(al, .24f, 0, -q * 1.15f); set(fl, 0, 0, -q * .45f); set(tl, -.35f, 0, -q * .26f); sl.xRot = .6f; }
            case 4 -> { set(head, -.14f, .32f, .06f); set(armR, -.55f, -.35f, 0); set(foreR, -2.05f, -.35f, 0); set(armL, .2f, 0, -.5f); set(foreL, 0, 0, -.25f); set(thighR, -.28f, 0, .14f); shinR.xRot = .5f; }   // a hand at his throat
            default -> { set(head, -.1f, -.75f, -.2f); set(armR, .22f, 0, 1.35f); set(foreR, 0, 0, .55f); set(armL, .2f, 0, -1f); set(foreL, 0, 0, .8f); set(thighL, -.62f, 0, -.34f); shinL.xRot = 1.1f; set(thighR, 0, 0, .16f); }   // flung down
        }
        p("fing_r").zRot = .35f; p("fing_l").zRot = -.35f;
        ModelPart pack = p("pack"); if (pack != none) { pack.x += q * 8.5f; pack.y -= 7; pack.z -= 3.8f; pack.zRot = q * .35f; }      // it slipped off and lies beside the head; nobody lies on top of it
    }
    /** Cloth of somebody who lies: what was behind lies on the floor, what was in front sinks onto the legs, the sides spread. */
    private void flat(ModelPart m, Bodies.Soft f, int i, float ca, float sa) {
        float up = stretch(ca, sa), side = ca >= 0 ? (float) Math.asin(sa) * .2f : Mth.PI - (float) Math.asin(sa) * .2f; boolean first = f.link() == 0; if (!first) { m.xRot = f.kind() == 0 ? up * .5f : 0; return; }
        switch (f.kind()) {                                                                                   // every strip is turned until it lies flat; then it leans sideways, not outwards
            case 0 -> m.setRotation(-(Math.abs(ca) * (ca > 0 ? .1f : .02f) + up * .8f), side, sa * .3f);
            case 1 -> m.setRotation(0, side, sa * .28f);
            case 2 -> m.setRotation(0, side, Math.abs(sa) < .1f ? .7f : sa * .6f + (i % 3 - 1) * .1f);
            default -> {}
        }
    }

    private void hat(FigureState s, float t) {
        p("hat").yRot = s.yRot * RAD * .6f; p("hat").zRot += Mth.sin(t * .11f) * .04f; p("hat").xRot += Mth.sin(t * .07f) * .04f; p("hat1").xRot += Mth.sin(t * .09f) * .09f; p("hat2").zRot += Mth.sin(t * .13f) * .16f;
        jaw.xRot += mouth(s, t) * .5f; float b = Mth.sin(t * .05f) * .25f - (s.talk > 0 ? .3f * mouth(s, t) : 0); p("brow_r").y += b; p("brow_l").y += b;
    }
    private void animal(FigureState s, float t, float walk, float speed) {
        float a = Mth.cos(walk) * .8f * speed, b = Mth.sin(walk) * .5f * speed; ModelPart turn = parts.containsKey("neck") ? neck : head; turn.yRot += s.yRot * RAD * .7f;
        if (look.animal()) { p("leg_a").xRot = p("leg_d").xRot = a; p("leg_b").xRot = p("leg_c").xRot = -a; head.xRot += Mth.sin(t * .35f) * .08f; p("tail").yRot = Mth.sin(t * .2f) * .25f; jaw.xRot += Math.max(0, Mth.sin(t * .5f)) * .15f; return; }
        p("leg_f_r").xRot += a; p("leg_b_l").xRot += a; p("leg_f_l").xRot -= a; p("leg_b_r").xRot -= a; p("shin_f_r").xRot += Math.max(0, b); p("shin_f_l").xRot += Math.max(0, -b); p("shin_b_r").xRot += Math.max(0, -b); p("shin_b_l").xRot += Math.max(0, b);
        neck.xRot += Mth.sin(t * .05f) * .05f + .1f * speed; head.xRot += s.xRot * RAD * .5f - Mth.sin(t * .05f) * .04f; float ear = Math.max(0, Mth.sin(t * .09f) - .9f) * 4; p("ear_r").zRot += ear * .5f; p("ear_l").zRot -= ear * .3f; p("tail").xRot += Mth.sin(t * .14f) * .12f;
    }

    // ---- the pose
    private static void add(ModelPart m, float x, float y, float z) { m.xRot += x; m.yRot += y; m.zRot += z; }
    /** The usual way this person holds arms, hands and things. */
    private void hold(float k, boolean right, boolean left) { for (var e : look.hold().entrySet()) { boolean r = e.getKey().endsWith("_r"); if (r ? !right : !left) continue; float[] v = e.getValue(); add(p(e.getKey()), v[0] * k, v[1] * k, v[2] * k); } }
    private void person(FigureState s, float t, float walk, float speed) {
        boolean four = parts.containsKey("thigh_fr"), stone = s.act == 6; int act = s.flying ? 9 : four && s.act < 4 ? 0 : s.act; float in = Mth.clamp(s.since / 8f, 0, 1); in = in * in * (3 - 2 * in); float sc = look.scale();
        boolean aims = s.armed && act == 0, armsFree = act == 0 || act == 1 || act == 2 && look.ghost(); boolean thingsR = armsFree && !aims, thingsL = armsFree || act == 4 || aims;
        propR.visible = thingsR; propL.visible = thingsL; wand.visible = look.borrowed() ? s.armed || look.id().equals("voldemort") : aims || act == 4; broom.visible = act == 9;
        hold(1, thingsR, thingsL);
        float breath = Mth.sin(t * .067f); chest.xRot += breath * .012f; float yaw = Mth.clamp(s.yRot, -70, 70) * RAD; head.yRot += yaw; head.xRot += s.xRot * RAD * .8f; neck.yRot += parts.containsKey("head") && !parts.get("head").isEmpty() ? 0 : yaw;
        // walking: whoever carries something keeps that arm still
        float swing = Mth.cos(walk) * .75f * speed, kr = thingsR && busy("_r") ? .2f : 1, kl = thingsL && busy("_l") ? .2f : 1;
        add(armR, -swing * kr + breath * .02f, 0, .05f + breath * .015f); add(armL, swing * kl - breath * .02f, 0, -.05f - breath * .015f); foreR.xRot -= .3f * speed * kr; foreL.xRot -= .3f * speed * kl;
        if (four) { p("thigh_fr").xRot += swing; p("thigh_bl").xRot += swing; p("thigh_fl").xRot -= swing; p("thigh_br").xRot -= swing; float b = Mth.sin(walk) * .6f * speed; p("shin_fr").xRot += Math.max(0, b); p("shin_bl").xRot += Math.max(0, b); p("shin_fl").xRot += Math.max(0, -b); p("shin_br").xRot += Math.max(0, -b); }
        else {
            thighR.xRot += swing * .8f; thighL.xRot -= swing * .8f; float b = Mth.sin(walk); shinR.xRot += Math.max(0, b) * .75f * speed; shinL.xRot += Math.max(0, -b) * .75f * speed; root.y -= Math.abs(Mth.sin(walk)) * .5f * speed; chest.yRot += swing * .1f; head.yRot -= swing * .1f; body.zRot += b * .025f * speed; chest.xRot += .05f * speed; head.xRot -= .05f * speed;
        }
        if (look.ghost() && act != 3) { root.y -= 2.5f + Mth.sin(t * .06f) * 1.2f; float k = .22f + Mth.sin(t * .08f) * .06f; thighR.xRot += k; thighL.xRot += k * .7f; shinR.xRot += .25f; shinL.xRot += .35f; }
        switch (act) {
            case 1 -> {                                                                                   // sits: the hips a little above the seat, the knees bent as far as there is room under them
                float hip = look.px(look.hip()), knee = 1.5f * Mth.clamp((s.drop + 2) / Math.max(3, hip * .5f), 0, 1); root.y += (hip - 2.2f) * in; add(thighR, -1.5f * in, .1f * in, 0); add(thighL, -1.5f * in, -.1f * in, 0); shinR.xRot += knee * in; shinL.xRot += knee * in; skirt.xRot -= 1.4f * in; sit(knee * in);
                if (!busy("_r")) { armR.xRot -= .45f * in; foreR.xRot -= .5f * in; } if (!busy("_l")) { armL.xRot -= .45f * in; foreL.xRot -= .5f * in; }
            }
            case 2 -> {                                                                                   // kneels, or for a ghost bows
                float shin = look.px(look.hip()) * .5f; if (!look.ghost()) { root.y += (shin * .86f - look.px(look.crown()) * .1f) * in; add(thighR, -.05f * in, 0, 0); add(thighL, -.05f * in, 0, 0); shinR.xRot += 1.55f * in; shinL.xRot += 1.55f * in; shorter(1 - .46f * in); }
                chest.xRot += .16f * in; head.xRot += .22f * in; add(armR, -.55f * in, 0, 0); add(armL, -.55f * in, 0, 0); foreR.xRot -= .75f * in; foreL.xRot -= .75f * in; foreR.yRot += .45f * in; foreL.yRot -= .45f * in;
            }
            case 3 -> lie();
            case 4 -> { armR.xRot = Mth.lerp(in, armR.xRot, -2.6f + Mth.sin(t * .05f) * .03f); armR.zRot = Mth.lerp(in, armR.zRot, .1f); foreR.xRot = Mth.lerp(in, foreR.xRot, -.15f); holdR.xRot = 1.2f * in; head.xRot -= .28f * in; p("fing_r").zRot = .7f * in; }                 // wand up
            case 5 -> { chest.xRot += .3f * in; head.xRot += .12f * in; float shake = Mth.sin(t * 1.1f) * .035f * in; add(armR, -1.35f * in + shake, -.3f * in, 0); add(armL, -1.35f * in - shake, .3f * in, 0); foreR.xRot -= 1.5f * in; foreL.xRot -= 1.5f * in; thighR.xRot -= .3f * in; thighL.xRot -= .3f * in; shinR.xRot += .5f * in; shinL.xRot += .5f * in; root.y += Math.min(.8f, 9 / look.px(look.hip())) * in; }   // afraid
            case 6 -> { head.xRot = -.2f; head.yRot = .2f; add(armR, -1.25f, -.2f, 0); foreR.xRot -= .35f; add(armL, -.6f, 0, 0); foreL.xRot -= .5f; }                              // stone: caught in the middle of a movement
            case 7 -> { fold(in); }                                                                       // arms folded
            case 8 -> { float b = t * .26f; root.yRot = Mth.sin(b * .5f) * .5f * in; root.y -= Math.abs(Mth.sin(b)) * .9f * in; add(armR, -1.2f * in, 0, .5f * in); foreR.xRot -= .3f * in; add(armL, -.9f * in, .3f * in, 0); foreL.xRot -= .7f * in; chest.zRot += Mth.sin(b) * .06f; head.zRot -= Mth.sin(b) * .06f; thighR.xRot -= Math.max(0, Mth.sin(b)) * .35f * in; shinR.xRot += Math.max(0, Mth.sin(b)) * .5f * in; thighL.xRot -= Math.max(0, -Mth.sin(b)) * .35f * in; shinL.xRot += Math.max(0, -Mth.sin(b)) * .5f * in; }   // dances
            case 9 -> { float lean = .5f + Mth.sin(t * .1f) * .04f; body.xRot += .15f; chest.xRot += lean; head.xRot -= lean + .1f; add(armR, -1.0f, -.2f, 0); add(armL, -1.0f, .2f, 0); foreR.xRot -= .35f; foreL.xRot -= .35f; p("fing_r").zRot = 1; p("fing_l").zRot = -1; add(thighR, -.75f, .18f, 0); add(thighL, -.75f, -.18f, 0); shinR.xRot += 1.35f; shinL.xRot += 1.35f; skirt.xRot += .45f; root.y += Mth.sin(t * .13f) * .8f; }   // on a broom
            default -> {}
        }
        if (s.talk > 0 && (act == 0 || act == 1)) gesture(s, t);
        else if (act == 0 && !aims && speed < .05f && !four && !look.ghost()) idle(t);
        if (aims) { float hit = Mth.sin(Mth.sqrt(s.swing) * Mth.PI); armR.xRot = Mth.lerp(s.aim, armR.xRot, -1.45f + s.xRot * RAD) - hit * .6f; armR.yRot = Mth.lerp(s.aim, armR.yRot, -.1f + yaw); armR.zRot += hit * .3f; foreR.xRot = -.12f - .5f * (1 - s.aim); if (!look.borrowed()) { holdR.xRot = 1.25f; p("fing_r").zRot = .8f; } }
    }
    private boolean busy(String side) { return look.hold().containsKey("fore" + side) && Math.abs(look.hold().get("fore" + side)[0]) > .5f; }
    private void fold(float in) { add(armR, -.55f * in, -.3f * in, 0); add(armL, -.5f * in, .3f * in, 0); add(foreR, -1.25f * in, -.75f * in, 0); add(foreL, -1.35f * in, .75f * in, 0); }
    /** Whoever waits shifts the weight, and now and then lifts a free hand to the chin or looks down at the own sleeve. */
    private void idle(float t) {
        float w = Mth.sin(t * .021f) * .035f; body.zRot += w; chest.zRot -= w * .9f; thighR.zRot -= w; thighL.zRot -= w; float q = t % 620, k = q < 90 ? Mth.sin(q / 90 * Mth.PI) : 0, j = q > 330 && q < 410 ? Mth.sin((q - 330) / 80 * Mth.PI) : 0; k = Math.min(1, k * 1.6f); j = Math.min(1, j * 1.6f);
        if (k > 0 && !busy("_r")) { armR.xRot -= .75f * k; armR.yRot -= .25f * k; foreR.xRot -= 1.75f * k; foreR.yRot -= .3f * k; head.xRot += .1f * k; head.zRot += .05f * k; }
        if (j > 0 && !busy("_l")) { armL.xRot -= .4f * j; foreL.xRot -= 1.2f * j; foreL.yRot += .7f * j; head.xRot += .28f * j; head.yRot -= .2f * j; }
    }
    /** Free hands speak too. */
    private void gesture(FigureState s, float t) {
        float a = Mth.sin(t * .17f), b = Mth.sin(t * .11f + 1.3f), k = s.talk == 2 ? .4f : s.talk == 1 ? .6f : 1; head.xRot += Mth.sin(t * .33f) * .035f; head.zRot += b * .03f;
        if (!busy("_r")) { armR.xRot -= Math.max(0, a) * .35f * k; foreR.xRot -= (.35f + Math.max(0, a) * .7f) * k; foreR.yRot += b * .25f * k; } if (!busy("_l")) { armL.xRot -= Math.max(0, -a) * .3f * k; foreL.xRot -= (.25f + Math.max(0, -a) * .6f) * k; }
    }

    // ---- the face
    /** 0 closed to 1 open. */
    private static float mouth(FigureState s, float t) { if (s.talk == 0 || s.act == 6) return 0; float word = Mth.sin(t * .19f) + Mth.sin(t * .31f + 2) < -1.1f ? 0 : 1; return word * Mth.clamp(.35f + .45f * Mth.sin(t * 1.15f) + .3f * Mth.sin(t * .71f + 1), 0, 1); }
    private void face(FigureState s, float t) {
        jaw.xRot += mouth(s, t) * .3f; float every = t % 83, twice = t % 211, shut = s.act == 6 ? 0 : Math.max(blink(every), blink(twice - 40)), low = s.act == 3 ? 1 : look.lid(); if (s.act == 5) low *= .3f;
        // moods: afraid, cold, neutral, stern, warm
        int mood = s.talk > 0 ? s.talk - 1 : s.act == 5 ? 0 : 2; float tilt = mood == 0 ? -.28f : mood == 1 ? .12f : mood == 3 ? .26f : mood == 4 ? -.08f : 0, lift = mood == 0 ? -.45f : mood == 3 ? .4f : mood == 1 ? .15f : mood == 4 ? -.3f : 0; lift -= s.talk > 0 ? Math.max(0, Mth.sin(t * .23f)) * .25f : 0;
        float look1 = Mth.sin(Mth.floor(t / 37) * 2.4f) * .2f * Mth.clamp(Mth.sin(t * .05f) * 3, 0, 1), side = Mth.clamp(s.yRot / 70, -1, 1) * .22f;
        for (String q : new String[]{"_r", "_l"}) { ModelPart lid = p("lid" + q), eye = p("eye" + q), brow = p("brow" + q); if (!look.borrowed()) lid.yScale = Mth.lerp(shut, low, 1); else { lid.yScale = 1; if (lid != none) lid.visible = shut > .5f || s.act == 3; } eye.x += side + look1; brow.y += lift; brow.zRot += q.equals("_r") ? tilt : -tilt; }
    }
    private static float blink(float t) { return t < 0 || t > 5 ? 0 : 1 - Math.abs(t - 2.5f) / 2.5f; }

    // ---- everything that hangs
    private float fold, shorten = 1;
    private void sit(float knee) { fold = knee; } private void shorter(float k) { shorten = k; }
    private void cloth(FigureState s, float t) {
        float knee = fold, less = shorten; fold = 0; shorten = 1; boolean stone = s.act == 6, lies = s.act == 3, sits = s.act == 1; float[] w = s.sway; if (skirt != none) skirt.yScale *= less;
        for (int i = 0; i < cloth.length; i++) {
            Bodies.Soft f = soft.get(i); ModelPart m = cloth[i]; float g = f.gain(), a = f.angle(), ca = Mth.cos(a), sa = Mth.sin(a), air = stone || lies ? 0 : Mth.sin(t * .07f + a * 1.7f + f.link() * .9f) * .025f; int slow = f.kind() == 1 || f.kind() == 2 ? 3 : 0; float pz = stone || lies ? 0 : w[slow], px = stone || lies ? 0 : w[slow + 1], twist = stone || lies ? 0 : w[slow + 2];
            if (lies && f.kind() < 3) { flat(m, f, i, ca, sa); continue; }
            float out = -px * sa - pz * ca;                                                               // how far the wind of the walk pushes this side away from the body
            switch (f.kind()) {
                case 0 -> {
                    if (f.link() > 0) { if (sits && knee > 0) { m.rotateBy(new Quaternionf(rest(i - 1)).conjugate().rotateX(knee).mul(rest(i - 1))); } else m.xRot -= Math.max(-.1f, out) * .35f * g; m.xRot += air; if (sits) break; m.xRot += Math.max(0, stretch(ca, sa)) * .35f; break; }
                    m.xRot -= Math.max(-.12f, out) * .5f * g + stretch(ca, sa) * .8f - air; m.yRot += twist * .35f; m.zRot -= px * .5f * Math.abs(ca); if (less < 1) m.xRot -= .16f * (1 - less) / .46f; if (s.ghost()) m.xRot += ca < 0 ? -.12f : .06f;
                }
                case 1 -> { float free = Math.max(0, out) * (f.link() == 0 ? .75f : .28f) * g; m.xRot -= free + (f.link() == 0 ? .02f : 0) - air * (1 + f.link() * .6f); if (f.link() == 0) { m.yRot += twist * .3f; m.zRot -= px * .4f * Math.abs(ca); float sh = sits ? .52f : less; m.yScale *= sh; } }
                case 2 -> { m.xRot -= Math.max(-.05f, out) * (f.link() == 0 ? .3f : .22f) * g - air * g; if (f.link() == 0) { m.yRot += twist * .25f; m.xRot += Math.min(0, head.xRot) * .5f * ca; } }
                case 3 -> { m.xRot += pz * .45f * g + air * 2 * g; m.zRot -= px * .5f * g + twist * .3f * g; }
                case 4 -> { if (f.link() == 0 && !lies) m.xRot -= head.xRot * .75f + jaw.xRot * .8f; m.xRot += Math.max(-.05f, pz) * .16f + air * .7f; m.zRot -= twist * .2f + px * .2f; }
                case 5 -> { m.xRot += (stone || lies ? 0 : w[3]) * -.25f * g + air * 1.6f * g; m.zRot += (stone || lies ? 0 : w[5]) * .35f * g + air * g; }
                default -> {}
            }
        }
        if (parts.containsKey("skirt_r")) { p("skirt_r").xRot += thighR.xRot * .7f; p("skirt_l").xRot += thighL.xRot * .7f; }
    }
    private Quaternionf rest(int i) { return rest[Math.max(0, i)]; }
    /** How far the legs push a side of the skirt outwards. */
    private float stretch(float ca, float sa) {
        if (look.ghost() || fold > 0 || skirt.xRot < -.5f) return 0; float r = -thighR.xRot * ca, l = -thighL.xRot * ca, wr = .5f + .5f * sa, wl = .5f - .5f * sa; return Mth.clamp(Math.max(0, Math.max(r * Math.min(1, wr * 1.6f), l * Math.min(1, wl * 1.6f))), 0, .9f);
    }
}
