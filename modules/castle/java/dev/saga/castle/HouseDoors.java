package dev.saga.castle;

import dev.saga.core.api.*;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

import java.util.*;

/**
 * How the four common rooms let people in: a password that changes with every chapter, a riddle, a rhythm on a barrel lid, a word spoken to a bare wall.
 * From the inside every door simply opens. Whoever has got in once knows the way until the next chapter begins, so nobody answers twice for nothing.
 */
final class HouseDoors {
    private HouseDoors() {}
    private static final int OPEN_TICKS = 120, RIDDLES = 12, QUICK = 11, SLOW = 45;
    /** Which of the three answers is right, per chapter 1 to 8 (8 = after the story). */
    private static final int[] FAT_LADY = {1, 0, 2, 1, 2, 0, 1, 2}, WALL = {1, 2, 0, 2, 1, 0, 2, 1};
    private static final int[] RIDDLE = {0, 2, 1, 1, 0, 2, 0, 1, 2, 2, 0, 1};
    private static final Map<UUID, Integer> ASKED = new HashMap<>();
    private static final Map<UUID, long[]> KNOCKS = new HashMap<>();
    private static final Set<BlockPos> SWINGING = new HashSet<>();
    private static final Set<UUID> WOKEN = new HashSet<>();

    static void left(UUID p) { ASKED.remove(p); KNOCKS.remove(p); WOKEN.remove(p); }
    private static int chapter(ServerPlayer p) { return Math.clamp(SagaState.get(p).chapter(), 1, 8); }
    private static Component t(String k, Object... a) { return Component.translatable("castle.hogwarts_saga.door." + k, a); }
    private static void say(ServerPlayer p, SagaState.House h, String key) { Dialogue.subtitle(List.of(p), new Dialogue.Line(t(h.id() + ".name"), t(h.id() + "." + key), "neutral"), 70); }

    static void knock(ServerLevel l, BlockPos pos, BlockState s, ServerPlayer p) {
        BlockPos c = HouseDoorBlock.corner(pos, s); SagaState.House h = HouseDoorBlock.house(s); Direction f = s.getValue(HouseDoorBlock.FACING);
        boolean inside = p.position().subtract(Vec3.atCenterOf(pos)).dot(new Vec3(f.getStepX(), 0, f.getStepZ())) < 0;
        String known = "castle.door." + h.id(); int ch = chapter(p);
        SagaState st = SagaState.get(p);
        boolean asked = st.stage() == Stage.C1_MIRROR && st.player(p).house() == h;                       // on the first evening the story itself asks at the door; not twice
        if (inside || asked || st.player(p).stat(known) == ch) { open(l, c, s); return; }
        switch (h) {
            case GRYFFINDOR -> {
                int time = SchoolTime.get(p.level().getServer());
                if (time > SchoolTime.MIDNIGHT && time < 23000 && WOKEN.add(p.getUUID())) { say(p, h, "late"); return; }      // she refuses once, then gives in: no scene may lock anybody out
                ask(l, c, s, p, h, "password." + ch, FAT_LADY[ch - 1]);
            }
            case SLYTHERIN -> ask(l, c, s, p, h, "word." + ch, WALL[ch - 1]);
            case RAVENCLAW -> { int n = ASKED.computeIfAbsent(p.getUUID(), u -> p.getRandom().nextInt(RIDDLES)); ask(l, c, s, p, h, "riddle." + n, RIDDLE[n]); }
            case HUFFLEPUFF -> rhythm(l, c, s, p, h);
        }
    }
    private static void ask(ServerLevel l, BlockPos c, BlockState s, ServerPlayer p, SagaState.House h, String key, int right) {
        String k = h.id() + "." + key;
        Dialogue.open(p, null, new Dialogue.Script(List.of(new Dialogue.Line(t(h.id() + ".name"), t(k), "neutral")), List.of(t(k + ".a"), t(k + ".b"), t(k + ".c"))), i -> {
            if (i < 0 || p.isRemoved()) return;
            if (i == right) welcome(l, c, s, p, h);
            else { say(p, h, "no"); ASKED.computeIfPresent(p.getUUID(), (u, n) -> (n + 1) % RIDDLES); sound(l, c, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.refuse")), 0.8f, 1); }
        });
    }
    /** Two quick knocks, then two slow ones. Three tries without luck and the lid takes pity. */
    private static void rhythm(ServerLevel l, BlockPos c, BlockState s, ServerPlayer p, SagaState.House h) {
        long now = l.getGameTime(); long[] k = KNOCKS.computeIfAbsent(p.getUUID(), u -> new long[6]);                         // count, four times, failures
        if (k[0] > 0 && now - k[(int) k[0]] > SLOW) k[0] = 0;
        if (k[0] == 0) say(p, h, "hum");
        sound(l, c, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.barrel_knock")), 1, 0.94f + 0.04f * k[0]);
        k[(int) ++k[0]] = now; if (k[0] < 4) return;
        k[0] = 0; boolean good = k[2] - k[1] <= QUICK && k[3] - k[2] > QUICK && k[4] - k[3] > QUICK;
        if (good || ++k[5] >= 3) { k[5] = 0; welcome(l, c, s, p, h); return; }
        say(p, h, "no"); sound(l, c, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.castle.vinegar")), 0.9f, 1);
        l.sendParticles(net.minecraft.core.particles.ParticleTypes.SPLASH, p.getX(), p.getY() + 1.6, p.getZ(), 40, 0.3, 0.3, 0.3, 0.1);     // vinegar; it only smells
    }
    private static void welcome(ServerLevel l, BlockPos c, BlockState s, ServerPlayer p, SagaState.House h) {
        SagaState.Player mine = SagaState.get(p).player(p); String known = "castle.door." + h.id(); mine.addStat(known, chapter(p) - mine.stat(known));
        ASKED.remove(p.getUUID()); WOKEN.remove(p.getUUID()); say(p, h, mine.house() == h ? "yes" : "guest"); open(l, c, s);
    }
    private static void sound(ServerLevel l, BlockPos c, SoundEvent e, float v, float pitch) { l.playSound(null, c.above(), e, SoundSource.BLOCKS, v, pitch); }

    private static void set(ServerLevel l, BlockPos corner, BlockState s, boolean open) {
        Direction right = s.getValue(HouseDoorBlock.FACING).getCounterClockWise();
        Protection.bypass(() -> { for (int i = 0; i < 12; i++) { BlockPos q = corner.relative(right, i % 3).above(i / 3); BlockState o = l.getBlockState(q); if (o.is(SagaCastle.HOUSE_DOOR)) l.setBlock(q, o.setValue(HouseDoorBlock.OPEN, open), 2 | 16); } });
    }
    private static void open(ServerLevel l, BlockPos corner, BlockState s) {
        Movers.openDoor(l, corner, s.getValue(HouseDoorBlock.FACING), s.setValue(HouseDoorBlock.OPEN, false)); set(l, corner, s, true); sound(l, corner, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id(switch (HouseDoorBlock.house(s)) { case SLYTHERIN -> "score.castle.stone_door"; case RAVENCLAW -> "score.castle.eagle"; default -> "score.castle.portrait_swing"; })), 0.9f, 1);
        l.scheduleTick(corner, SagaCastle.HOUSE_DOOR, OPEN_TICKS);
    }
    static void shut(ServerLevel l, BlockPos pos, BlockState s) {
        BlockPos c = HouseDoorBlock.corner(pos, s); Direction right = s.getValue(HouseDoorBlock.FACING).getCounterClockWise();
        AABB room = new AABB(Vec3.atLowerCornerOf(c), Vec3.atLowerCornerOf(c.relative(right, 2).above(3))).expandTowards(1, 1, 1).inflate(0.8);
        if (!l.getEntitiesOfClass(net.minecraft.world.entity.LivingEntity.class, room).isEmpty()) { if (SWINGING.remove(c)) Movers.openDoor(l, c, s.getValue(HouseDoorBlock.FACING), s.setValue(HouseDoorBlock.OPEN, false)); l.scheduleTick(pos, SagaCastle.HOUSE_DOOR, 20); return; }
        if (!SWINGING.remove(c)) {                                                                                             // first it swings back, then the blocks return
            SWINGING.add(c.immutable()); Movers.closeDoor(l, c, s.getValue(HouseDoorBlock.FACING), HouseDoorBlock.house(s) == SagaState.House.SLYTHERIN); l.scheduleTick(pos, SagaCastle.HOUSE_DOOR, 24); return;
        }
        Movers.gone(c); set(l, c, s, false); sound(l, c, net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id(HouseDoorBlock.house(s) == SagaState.House.SLYTHERIN ? "score.castle.stone_door" : "score.castle.portrait_close")), 0.9f, 1);
    }
}
