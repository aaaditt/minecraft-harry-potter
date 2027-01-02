package dev.sagatest.client;

import dev.saga.core.api.*;
import net.minecraft.client.CameraType;
import net.minecraft.core.BlockPos;
import net.minecraft.core.component.DataComponents;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.*;
import net.minecraft.network.syncher.*;
import net.minecraft.resources.Identifier;
import net.minecraft.server.level.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.*;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomModelData;

import java.util.*;
import java.util.function.Consumer;

import static dev.sagatest.client.SagaTestClient.*;

/** Puts everything this module draws in front of the camera of a real game. Started by test/view.py; the pictures are for looking at. */
final class ClientPlan {
    private static double gx, gy, gz;
    private static void server(String name, Consumer<ServerPlayer> run) { once(name, () -> { var s = mc.getSingleplayerServer(); s.executeBlocking(() -> run.accept(s.getPlayerList().getPlayers().getFirst())); }); }
    private static void cmd(String line) { server(line, p -> p.level().getServer().getCommands().performPrefixedCommand(p.level().getServer().createCommandSourceStack(), line)); }
    private static Entity make(ServerPlayer p, String type, double x, double y, double z, float yaw) { Entity e = BuiltInRegistries.ENTITY_TYPE.getOptional(Identifier.parse(type)).orElseThrow().create(p.level(), EntitySpawnReason.COMMAND); e.snapTo(gx + x, gy + y, gz + z, yaw, 0); e.setYHeadRot(yaw); e.setYBodyRot(yaw); if (e instanceof Mob m) m.setNoAi(true); return e; }
    @SuppressWarnings("unchecked") private static void data(Entity e, String field, Object v) { try { var f = e.getClass().getDeclaredField(field); f.setAccessible(true); e.getEntityData().set((EntityDataAccessor<Object>) f.get(null), v); } catch (ReflectiveOperationException x) { throw new IllegalStateException(x); } }
    private static Object call(String cls, String m, Class<?>[] t, Object... a) { try { var q = Class.forName("dev.saga.magic.client." + cls).getDeclaredMethod(m, t); q.setAccessible(true); return q.invoke(null, a); } catch (ReflectiveOperationException x) { throw new IllegalStateException(x); } }
    private static ItemStack stack(String id) { return new ItemStack(BuiltInRegistries.ITEM.getOptional(Identifier.parse(id)).orElseThrow()); }
    private static ItemStack dressed(String id, int house) { ItemStack s = stack("hogwarts_saga:" + id); if (id.equals("house_scarf")) s.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of((float) house), List.of(), List.of(), List.of())); else if (!id.equals("dragonhide_coat")) { var q = s.get(DataComponents.EQUIPPABLE); var k = net.minecraft.resources.ResourceKey.create(q.assetId().orElseThrow().registryKey(), Saga.id(id + "_" + house + "_2_1")); s.set(DataComponents.EQUIPPABLE, net.minecraft.world.item.equipment.Equippable.builder(q.slot()).setAsset(k).build()); } return s; }
    private static void look(double x, double y, double z, float yaw, float pitch) { server("stand", p -> { p.getAbilities().mayfly = true; p.getAbilities().flying = true; p.onUpdateAbilities(); p.connection.teleport(gx + x, gy + y, gz + z, yaw, pitch); }); pause(14); }
    private static void clear() { server("clear", p -> { for (Entity e : p.level().getEntities(p, p.getBoundingBox().inflate(90))) e.discard(); }); pause(6); }
    private static void hold(String id) { server("hold " + id, p -> { p.getInventory().clearContent(); p.setItemInHand(InteractionHand.MAIN_HAND, stack(id)); }); pause(16); }

    private static int ids = 900000; private static final List<Integer> LOCAL = new ArrayList<>();
    /** Only for the picture: these would leave at once without their match or master. */
    private static void local(String type, double x, double y, double z, float yaw, Object... data) { Entity e = BuiltInRegistries.ENTITY_TYPE.getOptional(Identifier.parse(type)).orElseThrow().create(mc.level, EntitySpawnReason.COMMAND); e.setId(ids++); e.snapTo(gx + x, gy + y, gz + z, yaw, 0); e.setYHeadRot(yaw); e.setYBodyRot(yaw); for (int i = 0; i < data.length; i += 2) data(e, (String) data[i], data[i + 1]); mc.level.addEntity(e); LOCAL.add(e.getId()); }
    private static void gone() { once("gone", () -> { LOCAL.forEach(i -> mc.level.removeEntity(i, Entity.RemovalReason.DISCARDED)); LOCAL.clear(); }); }
    static void net() {}
    static void plan(String which) {
        pause(60); cmd("gamemode creative @a"); cmd("time set day"); cmd("weather clear"); server("middle", p -> { gx = p.getX(); gy = p.getY(); gz = p.getZ(); }); once("bare", () -> mc.gui.setScreen(null));
        once("no hints", () -> mc.gui.toastManager().clear());
        server("clothes", p -> { String[] c = {"school_robe", "dress_robe", "dragonhide_coat", "school_robe"}; for (int i = 0; i < 4; i++) { LivingEntity e = (LivingEntity) make(p, i == 3 ? "minecraft:zombie" : "minecraft:armor_stand", i * 1.7 - 2.6, 0, 4, 165); if (e instanceof net.minecraft.world.entity.decoration.ArmorStand a) a.setShowArms(true); e.setItemSlot(EquipmentSlot.CHEST, dressed(c[i], i + 1)); if (i != 2) e.setItemSlot(EquipmentSlot.HEAD, dressed("house_scarf", i + 1)); p.level().addFreshEntity(e); } });
        look(0, 0.1, 0.4, 0, 8); shot("a1_clothes"); once("night vision off", () -> {}); clear();
        server("own robe", p -> { p.setItemSlot(EquipmentSlot.CHEST, dressed("school_robe", 1)); p.setItemSlot(EquipmentSlot.HEAD, dressed("house_scarf", 1)); }); once("behind", () -> mc.options.setCameraType(CameraType.THIRD_PERSON_BACK)); pause(8); once("run", () -> mc.options.keyUp.setDown(true)); pause(16); shot("a2_running"); once("halt", () -> { mc.options.keyUp.setDown(false); mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT); }); pause(12); shot("a3_front"); once("first", () -> mc.options.setCameraType(CameraType.FIRST_PERSON));
        server("bare", p -> { p.setItemSlot(EquipmentSlot.CHEST, ItemStack.EMPTY); p.setItemSlot(EquipmentSlot.HEAD, ItemStack.EMPTY); });
        server("free hands", p -> p.getInventory().clearContent());
        look(0, 0.6, 0, 0, 2); once("people", () -> { for (int i = 0; i < 5; i++) local("hogwarts_saga:match_bot", i * 1.9 - 3.8, 0.7, 5, new float[] {215, 270, 180, 120, 20}[i], "HOUSE", i % 4, "LOOK", i * 2, "ROLE", i == 1 || i == 2 ? 2 : 0); for (int i = 0; i < 3; i++) local("hogwarts_saga:match_ball", i - 1, 0.3, 2.4, 0, "KIND", i); }); pause(8); shot("b1_riders"); gone();
        once("light", () -> { String[] k = {"stag", "lion", "swan", "otter", "horse", "phoenix", "wolf", "hare"}; for (int i = 0; i < 8; i++) local("hogwarts_saga:patronus", i % 4 * 2.6 - 2.6, i / 4 * 2.3, 9, 130, "KIND", k[i]); }); pause(6); shot("b4_patronus"); gone();
        server("snake", p -> p.level().addFreshEntity(make(p, "hogwarts_saga:conjured_serpent", 0.3, 0, 2.6, 100))); pause(20); shot("b5_serpent"); clear();
        server("beasts", p -> { p.level().addFreshEntity(make(p, "hogwarts_saga:knight_statue", -2.4, 0, 5, 200)); p.level().addFreshEntity(make(p, "hogwarts_saga:conjured_serpent", 0, 0, 4, 190)); p.level().addFreshEntity(make(p, "hogwarts_saga:decoy", 2, 0, 3.6, 170)); Entity f = make(p, "hogwarts_saga:lively", 1, 0.1, 2.6, 180); data(f, "TIME", 99); p.level().addFreshEntity(f); Entity h = make(p, "hogwarts_saga:lively", -0.9, 1.1, 2.8, 180); data(h, "KIND", 1); data(h, "TIME", 200); p.level().addFreshEntity(h); });
        look(0, 0.2, 0, 0, 8); pause(26); shot("b2_beasts"); pause(30); shot("b3_howler"); clear();
        for (String i : List.of("hogwarts_saga:butterbeer", "hogwarts_saga:chocolate_frog", "hogwarts_saga:howler", "hogwarts_saga:beater_bat", "hogwarts_saga:frog_card", "four_houses:firebolt", "four_houses:wiggenweld_potion", "four_houses:skele_gro")) { if (BuiltInRegistries.ITEM.containsKey(Identifier.parse(i))) { hold(i); shot("c_" + i.substring(i.indexOf(':') + 1)); } }
        hold("hogwarts_saga:marauders_map"); once("map", () -> { CompoundTag t = new CompoundTag(); t.putBoolean("fresh", true); t.putInt("storey", 1); call("MapHands", "open", new Class[] {CompoundTag.class}, t); }); pause(5); shot("d1_map"); pause(3); shot("d2_map"); pause(20); shot("d3_map"); pause(50); shot("d4_map"); once("close", () -> mc.gui.setScreen(null)); pause(24);
        once("reader", () -> { CompoundTag t = new CompoundTag(); t.putInt("id", mc.player.getId()); t.putBoolean("on", true); call("MapHands", "reader", new Class[] {CompoundTag.class}, t); mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT); }); pause(24); shot("d5_reader"); once("first", () -> mc.options.setCameraType(CameraType.FIRST_PERSON));
        server("gallery", p -> { int n = 0; for (var i : BuiltInRegistries.ITEM) { var id = BuiltInRegistries.ITEM.getKey(i); if (n < 27 && id.getNamespace().equals("four_houses") && (id.getPath().matches("firebolt|nimbus.*|shooting_star|.*potion|essence.*|skele_gro|exploding_fluid|calming_draught|antidote.*"))) p.getInventory().setItem(9 + n++, new ItemStack(i)); } String[] own = {"butterbeer", "pumpkin_juice", "felix_felicis", "marauders_map", "chocolate_frog", "deluminator", "remembrall", "howler", "house_cup", "owl_post_box", "wandmakers_bench", "quaffle", "golden_snitch", "broom_kit"}; for (String s : own) { var o = BuiltInRegistries.ITEM.getOptional(Saga.id(s)); if (o.isPresent() && n < 27) p.getInventory().setItem(9 + n++, new ItemStack(o.get())); } });
        cmd("gamemode survival @a"); pause(10); once("bag", () -> mc.gui.setScreen(new net.minecraft.client.gui.screens.inventory.InventoryScreen(mc.player))); pause(10); shot("e1_bag"); once("shut", () -> mc.gui.setScreen(null));
        once("shop", () -> { String g = ""; for (String[] q : new String[][] {{"broom:firebolt", "39440", "four_houses:firebolt"}, {"butterbeer", "87", "hogwarts_saga:butterbeer"}, {"spell:accio", "986", "four_houses:spell_scroll"}, {"wandmakers_bench", "986", "hogwarts_saga:wandmakers_bench"}}) g += (g.isEmpty() ? "" : ",") + "{key:\"" + q[0] + "\",price:" + q[1] + "L,item:{id:\"" + q[2] + "\",count:1}}"; try { call("ViewScreen", "show", new Class[] {Class.forName("dev.saga.magic.client.ui.View")}, new dev.saga.magic.client.ui.ShopView(TagParser.parseCompoundFully("{id:\"rosmerta\",purse:23456L,galleon:40,sickle:9,knut:3,goods:[" + g + "]}"))); } catch (Exception e) { throw new IllegalStateException(e); } }); pause(16); shot("e2_shop"); once("second", () -> { try { var v = mc.gui.screen().getClass().getField("view").get(mc.gui.screen()); ((dev.saga.magic.client.ui.View) v).act("pick", 2); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } }); pause(8); shot("e3_shop"); once("shut", () -> mc.gui.setScreen(null)); cmd("gamemode creative @a");
        server("empty", p -> p.getInventory().clearContent()); once("match", () -> { int x = (int) gx, y = (int) gy, z = (int) gz; CompoundTag t = new CompoundTag(); t.putInt("home", 0); t.putInt("rival", 3); int[] r = new int[18]; r[3] = x; r[4] = y + 6; r[5] = z - 30; r[12] = x; r[13] = y + 6; r[14] = z + 30; List<Integer> s = new ArrayList<>(); for (int i = 0; i < 4; i++) for (int j = 0; j < 3; j++) { s.add(x - 12 - j * 2); s.add(y + j); s.add(z - 7 + i * 5); } t.putIntArray("rings", r); t.putIntArray("stands", s.stream().mapToInt(i -> i).toArray()); call("Quidditch", "start", new Class[] {CompoundTag.class}, t); });
        look(-4, 0.6, 0, 90, 2); shot("f1_crowd"); once("goal", () -> call("Quidditch", "cheer", new Class[] {int.class}, 0)); pause(12); shot("f2_cheer"); look(56, 6, 0, 90, 4); shot("f3_far"); once("end", () -> call("Quidditch", "clear", new Class[] {}));
        once("all drawn", () -> check(true, "every scene ran"));
    }
}
