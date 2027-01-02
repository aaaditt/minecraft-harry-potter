package dev.saga.creatures;

import dev.saga.core.api.SagaState;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.goal.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Twelve faces, one odd thing each. They walk the day's round, look at spells, cheer for points of their house, wave at housemates. */
public final class Student extends Creature {
   
    private static final SagaState.House[] HOUSE = {SagaState.House.GRYFFINDOR, SagaState.House.SLYTHERIN, SagaState.House.RAVENCLAW, SagaState.House.HUFFLEPUFF};
    /** The round of the moment, set by Students. */
    List<Vec3> round = List.of(); int step, dir = 1; private int stay, still, lost, wait;
    public Student(EntityType<? extends Student> t, Level l) { super(t, l); getNavigation().setCanOpenDoors(true); getNavigation().setRequiredPathLength(40); }
    @Override protected void registerGoals() { goalSelector.addGoal(0, new FloatGoal(this)); goalSelector.addGoal(1, new OpenDoorGoal(this, true)); goalSelector.addGoal(6, new LookAtPlayerGoal(this, Player.class, 6, 0.02f)); }
    @Override protected boolean immortal() { return true; }
    @Override protected String walk(double v) { return v > 0.17 ? "run" : "walk"; }
    @Override protected int looks() { return 12; }
    @Override protected String[] acts() { return new String[]{"wave", "cheer", "jump", "look_up"}; }
    /** Every look has a body of its own, with its own skin and animations: student, student_2 to student_12. */
    @Override public String model() { int i = Math.floorMod(look(), 12); return i == 0 ? "student" : "student_" + (i + 1); }
    @Override public String skin() { return model(); }
    SagaState.House house() { return HOUSE[Math.floorMod(look(), 4)]; }
    void show(String act, int still) { if (this.still > 0) return; this.still = still; getNavigation().stop(); act(act); }
    @Override protected void think(ServerLevel l) {
        if (still > 0) { still--; return; }
        if (stay > 0) { if (--stay == 0) base(""); }
        else if (wait > 0) wait--;
        else if (every(10) && !round.isEmpty()) {
            Vec3 goal = round.get(Math.floorMod(step, round.size()));
            if (position().distanceToSqr(goal) < 5 || lost > 3) {
                lost = 0;
                if (step + dir < 0 || step + dir >= round.size()) dir = -dir; step = Math.max(0, Math.min(round.size() - 1, step + dir)); if (chance(3)) { getNavigation().stop(); stay = 100 + random.nextInt(240); base(chance(3) ? "sit" : chance(2) ? "read" : ""); }
            } else if (getNavigation().isDone()) { getNavigation().moveTo(goal.x, goal.y, goal.z, 0.8 + 0.05 * (getId() % 5)); lost++; wait = 20 * lost; }       // four tries, each with a longer rest, then the next place
        }
        if (every(40)) { ServerPlayer p = near(5); if (p != null && base().isEmpty() && house() == SagaState.get(p).player(p).house() && Bonds.ready(p, "wave", 900)) { face(p.position()); show("wave", 34); sound(CreatureSounds.STUDENT, 0.6f, 1 + 0.03f * (look() % 7 - 3)); } }
    }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p) || !Bonds.ready(p, "student", 40)) return InteractionResult.SUCCESS;
        face(p.position()); if (base().isEmpty()) show("wave", 50); sound(CreatureSounds.STUDENT, 0.7f, 1 + 0.03f * (look() % 7 - 3)); int c = Math.max(1, Math.min(8, SagaState.get(p).chapter()));
        // one line of its own, or one about what the school talks about in this chapter
        Bonds.say(p, "student", chance(2) ? "student.odd." + (Math.floorMod(look(), 12) + 1) : "student.chapter." + c + "." + (1 + random.nextInt(3)), "neutral", 90); return InteractionResult.SUCCESS;
    }
    @Override protected void struck(ServerLevel l, ServerPlayer p) { show("jump", 24); if (Bonds.ready(p, "student.hit", 100)) Bonds.say(p, "student", "student.hit", "stern", 60); }
}
