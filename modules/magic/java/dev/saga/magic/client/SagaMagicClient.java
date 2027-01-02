package dev.saga.magic.client;

import dev.saga.core.api.*;
import dev.saga.core.api.client.*;
import dev.saga.magic.Net;
import dev.saga.magic.broom.*;
import dev.saga.magic.client.ui.*;
import dev.saga.magic.item.Bench;
import dev.saga.magic.quidditch.Game;
import net.fabricmc.fabric.api.client.networking.v1.*;
import net.minecraft.client.Minecraft;
import net.minecraft.nbt.*;
import net.minecraft.world.item.ItemStack;

import java.util.*;
import java.util.function.Consumer;

/** Client half of the module. Called by core. */
public final class SagaMagicClient {
    private SagaMagicClient() {}
    private static final Map<String, Consumer<CompoundTag>> ON = new HashMap<>();
    public static void initClient() {
        BroomView.init(); Renderers.init(); MapHands.init(); Hud.register(); Marks.init(); Input.init(); ViewScreen.setup(); Brooms.dazed = Quidditch::dazed; BenchView.colors = Bench.WOODS;
        LobbyView.house = Arrays.stream(SagaState.House.values()).map(SagaState.House::id).toArray(String[]::new); LobbyView.role = Arrays.stream(Game.Role.values()).map(r -> r.name().toLowerCase(Locale.ROOT)).toArray(String[]::new); LobbyView.color = Arrays.stream(SagaState.House.values()).mapToInt(h -> h.color).toArray(); PostView.bag = SagaMagicClient::bag;
        Screens.register("spellbook", a -> { Hud.book(); ViewScreen.show(new BookView()); }); Screens.register("map", a -> ViewScreen.send("map_open", new CompoundTag())); ClientSaga.onChange(Hud::book);
        ON.put("say", t -> { Tag x = t.get("text"); var l = Minecraft.getInstance().level; if (x != null && l != null) net.minecraft.network.chat.ComponentSerialization.CODEC.parse(l.registryAccess().createSerializationContext(NbtOps.INSTANCE), x).result().ifPresent(c -> { Hud.say(c.getString()); Minecraft.getInstance().getNarrator().saySystemNow(c); }); });
        ON.put("ward", t -> { Hud.wardFrom = Minecraft.getInstance().level.getGameTime(); Hud.wardTill = Hud.wardFrom + t.getIntOr("ticks", 60); }); ON.put("step", t -> {}); ON.put("loadout", Hud::loadout); ON.put("looks", Hud::looks); ON.put("carry", t -> Input.carrying = t.getBooleanOr("on", false));
        ON.put("handling", t -> { if (BroomView.broom() instanceof Brooms.Flying b) b.saga$handling(handling(t)); else pending = t; }); ON.put("roll", t -> BroomView.roll(t.getIntOr("id", -1), t.getFloatOr("side", 1))); ON.put("cloak", t -> { Hud.cloak = t.getFloatOr("left", 1); Hud.cloakAt = System.currentTimeMillis(); });
        ON.put("bench", t -> ViewScreen.show(new BenchView(t))); ON.put("letter", t -> ViewScreen.show(new LetterView(t))); ON.put("reveal", Marks::reveal); ON.put("signs", Marks::signs); ON.put("needle", Marks::needle); ON.put("hang", t -> { if (t.getBooleanOr("on", false)) Animagi.HANGING.add(t.getIntOr("id", -1)); else Animagi.HANGING.remove(t.getIntOr("id", -1)); });
        ON.put("post", t -> { PostView v = ViewScreen.open(PostView.class); if (v != null) v.fresh(t); else ViewScreen.show(new PostView(t)); }); ON.put("chess", t -> { ChessView v = ViewScreen.open(ChessView.class); if (v != null) v.fresh(t); else ViewScreen.show(new ChessView(t)); }); ON.put("shop", t -> { ShopView v = ViewScreen.open(ShopView.class); if (v != null) v.tag = t; else ViewScreen.show(new ShopView(t)); });
        ON.put("map", MapHands::open); ON.put("reader", MapHands::reader); ON.put("prints", t -> { MapView v = ViewScreen.open(MapView.class); if (v != null) v.prints(t); }); ON.put("lobby", t -> ViewScreen.show(new LobbyView(t))); ON.put("beam", Beams::hear); ON.put("animagus", t -> Animagi.mine = t.getStringOr("form", ""));
        ON.put("match", Quidditch::start); ON.put("board", Quidditch::board); ON.put("daze", t -> Quidditch.daze(t.getIntOr("ticks", 30))); ON.put("cheer", t -> Quidditch.cheer(t.getIntOr("team", 0))); ON.put("match_end", t -> Quidditch.clear()); ON.put("tally", Board::hear); Board.init();
        ClientPlayNetworking.registerGlobalReceiver(Net.ToClient.TYPE, (m, ctx) -> { var h = ON.get(m.op()); if (h == null) Saga.LOG.warn("magic: unknown message {}", m.op()); else if (ctx.client().level != null) h.accept(m.tag()); });
        ClientPlayConnectionEvents.DISCONNECT.register((h, mc) -> mc.execute(() -> { Hud.clear(); Marks.clear(); Input.clear(); Quidditch.clear(); Board.clear(); Beams.clear(); Animagi.clear(); MapHands.clear(); pending = null; }));
        net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents.START_CLIENT_TICK.register(mc -> { if (pending != null && BroomView.broom() instanceof Brooms.Flying b) { b.saga$handling(handling(pending)); pending = null; } });
    }
    /** The rank factors can arrive before the broom does. */
    private static CompoundTag pending;
    private static Flight.Handling handling(CompoundTag t) { return new Flight.Handling(t.getDoubleOr("speed", 1), t.getDoubleOr("turn", 1), t.getDoubleOr("boost", 1), t.getDoubleOr("refill", 1), t.getDoubleOr("crash", 1)); }
    private static final CompoundTag[] BAG = new CompoundTag[36]; private static final ItemStack[] WAS = new ItemStack[36]; private static final int[] COUNT = new int[36];
    private static CompoundTag bag(int i) {
        var p = Minecraft.getInstance().player; if (p == null) return new CompoundTag(); ItemStack s = p.getInventory().getItem(i); if (BAG[i] != null && WAS[i] == s && COUNT[i] == s.getCount()) return BAG[i]; WAS[i] = s; COUNT[i] = s.getCount();
        return BAG[i] = s.isEmpty() ? new CompoundTag() : ItemStack.CODEC.encodeStart(p.registryAccess().createSerializationContext(NbtOps.INSTANCE), s).result().filter(CompoundTag.class::isInstance).map(CompoundTag.class::cast).orElseGet(CompoundTag::new);
    }
}
