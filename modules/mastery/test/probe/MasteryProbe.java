package dev.saga.mastery;

import com.google.gson.JsonParser;
import com.mojang.serialization.JsonOps;
import dev.saga.core.api.*;
import io.netty.buffer.Unpooled;
import net.minecraft.SharedConstants;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.RegistryFriendlyByteBuf;
import net.minecraft.server.Bootstrap;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.DefaultAttributes;
import net.minecraft.world.phys.Vec3;

import java.lang.reflect.Method;
import java.util.*;

/** Checks that need the game's classes and Fabric, but not a running game. */
public final class MasteryProbe {
    static int bad;
    static void check(String what, boolean ok) { System.out.println((ok ? "PASS " : "FAIL ") + what); if (!ok) bad++; }
    public static void run() throws Exception {
        SharedConstants.tryDetectVersion(); Bootstrap.bootStrap();
        try { SagaMastery.init(); check("server part starts", true); } catch (Throwable t) { t.printStackTrace(System.out); check("server part starts", false); }
        boolean mixed = false; for (Method m : Entity.class.getDeclaredMethods()) if (m.getName().contains("saga$ease")) mixed = true; check("the web mixin is in Entity", mixed);
        check("a figure has attributes and is never saved", DefaultAttributes.hasSupplier(Things.ACTOR) && !Things.ACTOR.canSerialize() && !Things.PROP.canSerialize() && !Things.THROWN.canSerialize());
        for (String i : List.of("gillyweed", "mandrake", "snare_seed", "earmuffs", "star_chart")) check("item " + i, BuiltInRegistries.ITEM.containsKey(Saga.id(i)));
        for (String c : List.of("lent", "healer")) check("component " + c, BuiltInRegistries.DATA_COMPONENT_TYPE.containsKey(Saga.id(c)));
        boolean s = true; for (String n : Things.SOUND_NAMES) s &= BuiltInRegistries.SOUND_EVENT.containsKey(Saga.id("mastery." + n)) && Things.sound("mastery." + n) != null; check("sounds registered", s);
        var b = new RegistryFriendlyByteBuf(Unpooled.buffer(), RegistryAccess.fromRegistryOfRegistries(BuiltInRegistries.REGISTRY));
        CompoundTag t = new CompoundTag(); t.putIntArray("rank", new int[]{1, 2, 3}); Net.State st = new Net.State(t, -2); Net.State.CODEC.encode(b, st); check("state packet", Net.State.CODEC.decode(b).equals(st) && b.readableBytes() == 0);
        Net.Action a = new Net.Action(4, 8, 2); Net.Action.CODEC.encode(b, a); check("action packet", Net.Action.CODEC.decode(b).equals(a) && b.readableBytes() == 0);
        // Progress of a player, there and back, without a player.
        Method read = Data.class.getDeclaredMethod("read", CompoundTag.class); read.setAccessible(true); CompoundTag p = new CompoundTag(), c = new CompoundTag(); c.putInt("rank", 9); c.putInt("xp", -5); c.putIntArray("grade", new int[]{0, 3}); c.putString("src", "note:a|note:b"); p.put("charms", c);
        Data d = (Data) read.invoke(null, p); var x = d.get(Subject.CHARMS); check("damaged saves are repaired", x.rank == 4 && x.xp == 0 && x.grade[1] == 3 && x.sources.size() == 2 && d.get(Subject.DUELLING).rank == 0);
        check("empty saves are fine", ((Data) read.invoke(null, new CompoundTag())).subjects.size() == 9);
        try { Class.forName("dev.saga.mastery.client.PropRenderer"); Class.forName("dev.saga.mastery.client.ActorRenderer"); dev.saga.mastery.client.SagaMasteryClient.initClient(); check("client part starts", true); } catch (Throwable e) { e.printStackTrace(System.out); check("client part starts", false); }
        System.out.println(bad == 0 ? "ALL PASS" : bad + " FAILED");
    }
}
