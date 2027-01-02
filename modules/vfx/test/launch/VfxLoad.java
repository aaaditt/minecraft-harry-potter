import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.knot.Knot;

/** Prepares Fabric for a client without starting the game: no window, no world, no network. Then the probe looks at the transformed classes. */
public final class VfxLoad {
    public static void main(String[] a) throws Exception {
        ClassLoader game = new Knot(EnvType.CLIENT).init(new String[]{"--gameDir", a[0], "--version", "test", "--accessToken", "0"}); Thread.currentThread().setContextClassLoader(game);
        game.loadClass("dev.saga.vfx.client.VfxProbe").getMethod("run").invoke(null); System.exit(0);
    }
}
