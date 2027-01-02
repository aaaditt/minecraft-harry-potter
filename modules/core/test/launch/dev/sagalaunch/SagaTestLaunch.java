package dev.sagalaunch;

import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.knot.Knot;

/** Starts Fabric in the server environment with every mod, then hands over to the game's own test server: a real ticking server without network, account or server files. */
public final class SagaTestLaunch {
    public static void main(String[] args) throws Exception {
        ClassLoader game = new Knot(EnvType.SERVER).init(new String[0]);
        Thread.currentThread().setContextClassLoader(game);
        run(game, "net.minecraft.server.Main", "--initSettings");       // bootstrap, mod initialisers, registry freeze; returns before the server would start
        run(game, "net.minecraft.gametest.Main", args);
    }
    private static void run(ClassLoader game, String cls, String... args) throws Exception {
        game.loadClass(cls).getMethod("main", String[].class).invoke(null, (Object) args);
    }
}
