package dev.saga.core.compat;

import dev.saga.core.CoreItems;
import dev.saga.core.Later;
import dev.saga.core.PlayerData;
import dev.saga.core.api.Fx;
import dev.saga.core.api.Rewards;
import net.fabricmc.fabric.api.entity.event.v1.ServerPlayerEvents;
import net.minecraft.core.component.DataComponents;
import net.minecraft.resources.Identifier;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

/** One letter per player: HPWW's, swapped in its slot for ours, or ours alone. Also gives late joiners the four HPWW spells its load function only gives to players online. */
public final class Letter {
    private Letter() {}
    private static final Identifier MAIL = Identifier.fromNamespaceAndPath("hpww", "mail");
    private static final String[] SPELLS = {"depulso", "levioso", "expelliarmus", "lumos"};

    public static void init() {
        ServerPlayerEvents.JOIN.register(p -> {
            MinecraftServer s = p.level().getServer();
            if (WheelGuard.INSTALLED) for (String spell : SPELLS) {
                var a = s.getAdvancements().get(Identifier.fromNamespaceAndPath("hpww", "spells/unlocked/" + spell + "_unlocked"));
                if (a != null) a.value().criteria().keySet().forEach(c -> p.getAdvancements().award(a, c));
            }
            if (!PlayerData.of(p).flag("letter_given")) look(s, p.getUUID(), 0);
        });
    }
    /** HPWW gives its letter in the first tick or two. After five seconds without one, ours comes by itself. */
    private static void look(MinecraftServer s, java.util.UUID id, int waited) {
        Later.run(s, 5, () -> {
            ServerPlayer p = s.getPlayerList().getPlayer(id);                 // the same player after dying is another object
            if (p == null || PlayerData.of(p).flag("letter_given")) return;
            var inv = p.getInventory();
            if (!p.isAlive()) { look(s, id, waited); return; }
            if (WheelGuard.INSTALLED && !WheelGuard.open(p)) for (int i = 0; i < inv.getContainerSize(); i++) if (MAIL.equals(inv.getItem(i).get(DataComponents.ITEM_MODEL))) {
                inv.setItem(i, new ItemStack(CoreItems.LETTER)); given(p); return;
            }
            if (waited >= 100) { Rewards.deliver(p, new ItemStack(CoreItems.LETTER)); given(p); } else look(s, id, waited + 5);
        });
    }
    private static void given(ServerPlayer p) {
        PlayerData.of(p).setFlag("letter_given", true);
        p.level().playSound(null, p.blockPosition(), net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.place.owl_rustle")), net.minecraft.sounds.SoundSource.NEUTRAL, 1, 1);
        Fx.burst(p.level(), "feather_light", p.getEyePosition(), 0xFFF3E9D2, 1);
    }
}
