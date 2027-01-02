package dev.saga.magic.potion;

import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.item.MagicEffects;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.network.chat.Component;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.server.level.ServerPlayer;

import java.util.List;

/** Polyjuice: another face for five minutes. The face is an attachment every client sees. */
public final class Disguise {
    private Disguise() {}
    public static final List<String> FACES = List.of("snape", "mcgonagall", "filch", "umbridge");
    @SuppressWarnings("UnstableApiUsage") public static final AttachmentType<String> FACE = AttachmentRegistry.create(Saga.id("disguise"), b -> b.syncWith(ByteBufCodecs.stringUtf8(32), AttachmentSyncPredicate.all()));
    static void choose(ServerPlayer p) {
        List<Component> c = FACES.stream().map(f -> (Component) Component.translatable("magic.hogwarts_saga.face." + f)).toList();
        Dialogue.open(p, null, new Dialogue.Script(List.of(new Dialogue.Line(Component.translatable("item.hogwarts_saga.polyjuice_potion"), Component.translatable("magic.hogwarts_saga.polyjuice_whose"), "neutral")), c), i -> { if (!p.hasEffect(MagicEffects.POLYJUICE)) return; p.setAttached(FACE, FACES.get(Math.clamp(i, 0, FACES.size() - 1))); Fx.burst(p.level(), "cube_turn", Mag.mid(p), 0xFF7A8A3C, 1.2f); });
    }
    static void init() { SagaTick.every("magic", "disguise", 20, s -> { for (ServerPlayer p : s.getPlayerList().getPlayers()) if (p.hasAttached(FACE) && !p.hasEffect(MagicEffects.POLYJUICE)) { p.removeAttached(FACE); Fx.burst(p.level(), "cube_turn", Mag.mid(p), 0xFF7A8A3C, 1.2f); } }); }
    /** Patrols and Filch take the disguised player for a teacher. */
    public static boolean as(ServerPlayer p, String who) { return who.equals(p.getAttached(FACE)); }
}
