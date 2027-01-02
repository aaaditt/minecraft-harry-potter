import net.fabricmc.api.EnvType;
import net.fabricmc.loader.impl.launch.knot.Knot;

/** Prepares Fabric without starting the game: no window, no world, no network. Then the check runs on the transformed classes. */
public final class CreatureLoad {
    public static void main(String[] a) throws Exception {
        ClassLoader game = new Knot(EnvType.CLIENT).init(new String[]{"--gameDir", a[0], "--version", "test", "--accessToken", "0"}); Thread.currentThread().setContextClassLoader(game);
        game.loadClass("dev.saga.creatures.CreatureCheck").getMethod("main", String[].class).invoke(null, (Object) new String[]{a[1], a[2]});
    }
}
