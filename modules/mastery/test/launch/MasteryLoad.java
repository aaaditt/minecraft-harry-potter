import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.knot.Knot;

/** Prepares Fabric for a client without starting the game: no window, no world, no network. */
public final class MasteryLoad {
    public static void main(String[] a) throws Exception {
        ClassLoader game = new Knot(EnvType.CLIENT).init(new String[]{"--gameDir", a[0], "--version", "test", "--accessToken", "0"}); Thread.currentThread().setContextClassLoader(game);
        game.loadClass("dev.saga.mastery.MasteryProbe").getMethod("run").invoke(null); System.exit(0);
    }
}
