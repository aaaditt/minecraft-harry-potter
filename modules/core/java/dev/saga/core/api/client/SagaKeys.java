package dev.saga.core.api.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.saga.core.api.Saga;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;

/** All saga key bindings, in one place so they cannot clash. FH keeps J and Z. magic leaves FH's "next spell" (R, which Iris uses) and
 * "previous spell" (G, vanilla quick actions) unbound: they step through every known spell. Iris also uses K and O; Replay Mod uses M. */
public final class SagaKeys {
    private SagaKeys() {}
    public static final KeyMapping.Category CATEGORY = KeyMapping.Category.register(Saga.id("main"));
    /** Main menu: objective, map, travel, skills, journal. Used by guide. */
    public static final KeyMapping MENU = key("menu", InputConstants.KEY_H);
    /** Call or put away your broom. Used by magic. */
    public static final KeyMapping BROOM = key("broom", InputConstants.KEY_B);
    /** Hold and press 1 to 4: cast that slot of the loadout at once. Tap: select the next slot. Used by magic. */
    public static final KeyMapping QUICK = key("quick", InputConstants.KEY_V);
    /** Next loadout: duel, explore, friend. Used by magic. */
    public static final KeyMapping LOADOUT = key("loadout", InputConstants.KEY_N);
    /** Sidestep dash, from Duelling rank 1; barrel roll on a broom. Used by magic. */
    public static final KeyMapping SIDESTEP = key("sidestep", InputConstants.KEY_LALT);
    /** Point something out to your friend. Used by guide. */
    public static final KeyMapping PING = key("ping", InputConstants.KEY_Y);
    private static KeyMapping key(String name, int code) { return KeyMappingHelper.registerKeyMapping(new KeyMapping("key.hogwarts_saga." + name, code, CATEGORY)); }
    /** Core calls this first in the client entrypoint. */
    public static void init() {}
}
