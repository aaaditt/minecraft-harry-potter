package dev.saga.creatures;

import com.magicwizard.entity.AcromantulaEntity;
import com.magicwizard.entity.ModEntities;
import dev.saga.core.api.*;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntitySpawnReason;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Old, blind, polite. Answers two questions from chapter 2 on; the third thing you hear is his children coming down the trees. Cannot be fought. */
public final class Aragog extends Creature {
    private int answers, talking; private ServerPlayer guest;
    public Aragog(EntityType<? extends Aragog> t, Level l) { super(t, l); }
    @Override protected boolean blinks() { return false; }
    @Override protected boolean immortal() { return true; }
    @Override public boolean isPushable() { return false; }
    @Override protected String[] acts() { return new String[]{"speak", "rise"}; }
    @Override protected void think(ServerLevel l) { if (talking > 0 && --talking == 0) guest = null; if (guest != null && (guest.isRemoved() || distanceTo(guest) > 14)) { guest = null; talking = 0; } if (every(20)) { ServerPlayer p = near(12); if (p != null) turn(p.position().subtract(position()), 10); } if (chance(500)) sound(CreatureSounds.ARAGOG, 0.7f, 0.8f); }
    private static Dialogue.Line line(String k) { return new Dialogue.Line(Component.translatable("entity.hogwarts_saga.aragog"), Component.translatable("line.hogwarts_saga.aragog." + k), "stern"); }
    @Override protected InteractionResult mobInteract(Player who, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || scene()) return InteractionResult.PASS; if (!(who instanceof ServerPlayer p)) return InteractionResult.SUCCESS; if (guest != null) return InteractionResult.SUCCESS;
        act("speak"); sound(CreatureSounds.ARAGOG, 1, 0.8f);
        if (!Bonds.ready(p, "aragog", 2400)) { Bonds.say(p, "aragog", "aragog.again", "cold", 90); children(p); return InteractionResult.SUCCESS; }
        guest = p; talking = 1800; answers = 0; ask(p, "hello"); return InteractionResult.SUCCESS;
    }
    private void ask(ServerPlayer p, String said) {
        List<Component> q = new java.util.ArrayList<>(); for (int i = 1; i <= 4; i++) q.add(Component.translatable("line.hogwarts_saga.aragog.ask." + i));
        Dialogue.open(p, this, new Dialogue.Script(List.of(line(said)), q), i -> {
            if (guest != p || p.isRemoved() || isRemoved()) return; if (i < 0 || i > 3) { guest = null; return; } act("speak"); sound(CreatureSounds.ARAGOG, 1, 0.8f);
            if (++answers < 2) { ask(p, "answer." + (i + 1)); return; }
            Dialogue.open(p, this, new Dialogue.Script(List.of(line("answer." + (i + 1)), line("end")), List.of()), j -> { guest = null; if (isRemoved() || p.isRemoved()) return; children(p); });
        });
    }
    private void children(ServerPlayer p) {
        if (!(level() instanceof ServerLevel l) || !Bonds.ready(p, "aragog.children", 1200)) return; act("rise"); List<Vec3> at = Residents.points("npc.acromantula.1", blockPosition());
        int have = l.getEntitiesOfClass(AcromantulaEntity.class, getBoundingBox().inflate(28)).size(); for (int i = 0; i < Math.min(3, 6 - have); i++) { AcromantulaEntity a = ModEntities.ACROMANTULA.create(l, EntitySpawnReason.EVENT); if (a == null) return; Vec3 v = at.get(i % at.size()).add(i * 0.4, 0, 0); a.snapTo(v.x, v.y, v.z, 0, 0); a.markNatural(); if (target(p)) a.setTarget(p); l.addFreshEntity(a); }
    }
}
