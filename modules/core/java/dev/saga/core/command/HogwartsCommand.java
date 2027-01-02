package dev.saga.core.command;

import dev.saga.core.TravelImpl;
import net.fabricmc.fabric.api.command.v2.CommandRegistrationCallback;

import static net.minecraft.commands.Commands.literal;

/** /hogwarts, for everyone: there, and back to the exact place you came from. */
public final class HogwartsCommand {
    private HogwartsCommand() {}
    public static void init() {
        CommandRegistrationCallback.EVENT.register((d, c, sel) -> d.register(literal("hogwarts").executes(x -> TravelImpl.toggle(x.getSource().getPlayerOrException()) ? 1 : 0)));
    }
}
