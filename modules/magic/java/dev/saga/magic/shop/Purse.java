package dev.saga.magic.shop;

import com.magicwizard.quest.*;
import com.magicwizard.shop.Money;
import dev.saga.core.api.Rewards;
import dev.saga.magic.Mag;
import net.minecraft.network.chat.*;
import net.minecraft.server.level.ServerPlayer;

import java.util.*;

/** Coins. Everything is counted in knuts; the coins themselves are The Four Houses' items. */
public final class Purse {
    private Purse() {}
    public static final long SICKLE = 29, GALLEON = 17 * SICKLE;
    /** Repeatable income: three galleons for a day, then small change. */
    static final long DAY = 3 * GALLEON;
    public static long total(ServerPlayer p) { return Money.total(p); }
    public static void give(ServerPlayer p, long knuts) { for (QuestItem c : Money.coins(knuts)) { int left = c.count(); while (left > 0) { int n = Math.min(64, left); Rewards.deliver(p, new QuestItem(c.item(), n, "").stack()); left -= n; } } }
    /** Coins that can be earned again and again. Returns what was paid. */
    public static long earn(ServerPlayer p, long knuts) {
        var d = Mag.data(p); long day = p.level().getServer().overworld().getGameTime() / 24000; if (d.getLongOr("earn_day", -1) != day) { d.putLong("earn_day", day); d.putLong("earned", 0); } long left = Math.max(0, DAY - d.getLongOr("earned", 0)), pay = Math.max(Math.min(knuts, left), Math.min(knuts, 5)); d.putLong("earned", d.getLongOr("earned", 0) + pay); Mag.dirty(p); give(p, pay); return pay;
    }
    public static boolean pay(ServerPlayer p, long knuts) { return p.hasInfiniteMaterials() || knuts <= 0 || Money.pay(p, Money.coins(knuts)); }
    public static boolean can(ServerPlayer p, long knuts) { return p.hasInfiniteMaterials() || total(p) >= knuts; }
    /** "2 G 5 S" as text for messages. */
    public static Component text(long k) { MutableComponent c = Component.empty(); long g = k / GALLEON, s = k % GALLEON / SICKLE, n = k % SICKLE; List<Component> l = new ArrayList<>(); if (g > 0) l.add(Component.translatable("magic.hogwarts_saga.galleons", g)); if (s > 0) l.add(Component.translatable("magic.hogwarts_saga.sickles", s)); if (n > 0 || l.isEmpty()) l.add(Component.translatable("magic.hogwarts_saga.knuts", n)); for (int i = 0; i < l.size(); i++) { if (i > 0) c.append(" "); c.append(l.get(i)); } return c; }
}
