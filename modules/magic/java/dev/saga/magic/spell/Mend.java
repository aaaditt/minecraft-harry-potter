package dev.saga.magic.spell;

import com.magicwizard.spell.*;
import dev.saga.core.api.*;
import dev.saga.magic.*;
import dev.saga.magic.secret.Secrets;
import dev.saga.magic.spell.Control.Kind;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.*;
import net.minecraft.world.effect.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.phys.*;

import java.util.*;

import static dev.saga.core.api.Subject.*;

/** Healing, mending, growing and finding the way. */
final class Mend {
    private Mend() {}
    /** The friend looked at, else the caster; also the caster if that friend is well and he is not. */
    private static LivingEntity patient(ServerPlayer p, double range) { LivingEntity t = Ours.target(p, range); return t != null && (Mag.friend(t, p) || t instanceof TamableAnimal || !(t instanceof net.minecraft.world.entity.monster.Enemy) && !Mag.person(t)) && (t.getHealth() < t.getMaxHealth() || t.hasEffect(MobEffects.WITHER) || p.getHealth() >= p.getMaxHealth()) ? t : p; }
    static final Ours EPISKEY = new Ours("episkey", POTIONS, SpellStats.of(12).with("heal", 5)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); LivingEntity t = patient(p, 16); if (t.getHealth() >= t.getMaxHealth() && !(r >= 3 && t.hasEffect(MobEffects.WITHER))) { Mag.say(p, "not_hurt"); return false; } t.heal(pick(r, 5, 6, 6, 8)); if (r >= 3) stopBleeding(l, t); landed(p, t, null, Mag.mid(t)); return true;
        }
    };
    /** FH keeps bleeding in a private list; starting a bleed that is already over ends the old one. */
    static void stopBleeding(ServerLevel l, LivingEntity t) { ActiveSpells.startBleed(l, t, null, 0); t.removeEffect(MobEffects.WITHER); }
    private record Song(ServerPlayer p, LivingEntity t, Vec3 a, Vec3 b, int from, int ticks, float heal, boolean walk) {}
    private static final List<Song> SONGS = new ArrayList<>();
    static final Ours VULNERA = new Ours("vulnera_sanentur", POTIONS, SpellStats.of(45).with("heal", 14)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); LivingEntity t = patient(p, 8); if (t.getHealth() >= t.getMaxHealth()) { Mag.say(p, "not_hurt"); return false; } stopBleeding(l, t); SONGS.removeIf(s -> s.p == p); SONGS.add(new Song(p, t, p.position(), t.position(), Mag.now(), r >= 2 ? 100 : 120, r >= 4 ? 18 : 14, r >= 3)); landed(p, t, null, Mag.mid(t)); return true;
        }
    };
    static void songs() {
        for (Song s : List.copyOf(SONGS)) {
            int t = Mag.now() - s.from; if (t > s.ticks || !s.p.isAlive() || !s.t.isAlive() || s.p.isRemoved() || s.t.isRemoved() || s.p.distanceTo(s.t) > 14) { SONGS.remove(s); continue; }
            if (!s.walk && (s.p.position().distanceTo(s.a) > 1.2 || s.t.position().distanceTo(s.b) > 1.2)) { SONGS.remove(s); Mag.say(s.p, "song_broken"); continue; }
            if (t % 10 == 0) { s.t.heal(s.heal * 10 / s.ticks); if (t % 20 == 0) Fx.burst(s.p.level(), "heal", Mag.mid(s.t), SpellPalette.of("vulnera_sanentur").main(), 0.8f); }
        }
    }
    static final Ours RENNERVATE = new Ours("rennervate", POTIONS, SpellStats.of(15).with("reach", 12)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p), n = 0; double range = r >= 2 ? 16 : 12;
            for (LivingEntity t : Mag.near(l, p.position(), range, e -> e != p && Mag.friend(e, p)).stream().sorted(Comparator.comparingDouble(e -> -Mag.mid(e).subtract(p.getEyePosition()).normalize().dot(p.getLookAngle()))).toList()) {
                boolean down = t.entityTags().contains("saga_downed"), stunned = Control.free(t, Kind.ROOT, Kind.STAGGER, Kind.HANG, Kind.DANCE) | t.removeEffect(MobEffects.SLOWNESS); if (!down && !stunned) continue; landed(p, t, null, Mag.mid(t)); if (r >= 3 && t.getHealth() < 6) t.setHealth(6); if (++n >= (r >= 4 ? 2 : 1)) break;
            }
            LivingEntity t = target(p, range); if (n == 0 && t != null && !(t instanceof net.minecraft.world.entity.monster.Enemy)) { landed(p, t, null, Mag.mid(t)); n = 1; }   // a person who sleeps: the story listens
            if (n == 0) Mag.say(p, "nobody_down"); return n > 0;
        }
    };

    // ---- Reparo
    static boolean item(ItemStack s, double share) { if (!s.isDamaged()) return false; s.setDamageValue(Math.max(0, s.getDamageValue() - Math.max(1, (int) (s.getMaxDamage() * share)))); return true; }
    /** Everything worn and held. */
    static boolean gear(LivingEntity e, double share) { boolean any = false; for (EquipmentSlot x : EquipmentSlot.values()) any |= item(e.getItemBySlot(x), share); return any; }
    static final Ours REPARO = new Ours("reparo", TRANSFIGURATION, SpellStats.of(20).with("share", 0.15)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            if (dev.saga.magic.item.Relics.mend(p)) return true; int r = rank(p); double share = pick(r, 0.15, 0.20, 0.25, 0.35); BlockHitResult h = Mag.aim(p, 12, false); LivingEntity t = target(p, 10); boolean any = false;
            if (t != null && Mag.friend(t, p)) { any = r >= 4 ? gear(t, share) : item(t.getMainHandItem(), share) || item(t.getItemBySlot(EquipmentSlot.CHEST), share); if (any || !(t instanceof Player)) Skills.note(p, TRANSFIGURATION, "fix_gear"); if (any || !(t instanceof Player)) { landed(p, t, null, Mag.mid(t)); return true; } }
            if (h.getType() == HitResult.Type.BLOCK) { int n = TempBlocks.restore(l, h.getBlockPos(), 4, "broken"); any = n > 0 | Secrets.wants(p, h.getBlockPos(), id()) | near(h.getBlockPos()); if (n >= 6) Skills.note(p, TRANSFIGURATION, "bridge"); landed(p, null, h.getBlockPos(), h.getLocation()); }
            if (!any) any = item(p.getOffhandItem(), share); if (!any) for (EquipmentSlot x : List.of(EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.HEAD, EquipmentSlot.FEET)) if (item(p.getItemBySlot(x), share)) { any = true; break; }
            if (!any) for (int i = 0; i < 9 && !any; i++) any = item(p.getInventory().getItem(i), share); if (!any) Mag.say(p, "nothing_broken"); return any;
        }
        /** Something marked by the map or the story stands here. */
        boolean near(BlockPos b) { for (String n : Markers.names()) if (n.contains("reparo") || n.contains("broken") || n.contains("bridge")) for (BlockPos m : Markers.path(n)) if (m.closerThan(b, 4)) return true; return false; }
    };

    // ---- plants and sun
    static final Ours LUMOS_SOLEM = new Ours("lumos_solem", HERBOLOGY, SpellStats.of(20).with("damage", 6).with("radius", 6)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); double rad = r >= 2 ? 7 : 6; Vec3 at = p.position().add(0, 1, 0);
            for (LivingEntity t : Mag.near(l, at, rad, e -> e != p)) { if (Mag.friend(t, p)) { Control.free(t, Kind.ROOT, Kind.SLOW); continue; } if (!foe(p, t)) continue; if (Mag.dark(t)) { Mag.hurt(l, t, p, r >= 3 ? 8 : 6); Mag.push(t, Mag.flat(t.position().subtract(at)).scale(0.5)); } if (r >= 4) Control.give(t, Kind.BLIND, 40); if (Mag.dark(t)) landed(p, t, null, Mag.mid(t)); }
            Control.free(p, Kind.ROOT, Kind.SLOW); return true;
        }
    };
    static final Ours HERBIVICUS = new Ours("herbivicus", HERBOLOGY, SpellStats.of(10)) {
        private static final List<Block> FLOWERS = List.of(Blocks.POPPY, Blocks.DANDELION, Blocks.CORNFLOWER, Blocks.ALLIUM, Blocks.OXEYE_DAISY, Blocks.AZURE_BLUET);
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p), n = r >= 3 ? 2 : 1; BlockHitResult h = Mag.aim(p, 9, false); if (h.getType() != HitResult.Type.BLOCK) return false; BlockPos c = h.getBlockPos(); boolean any = false; int flowers = 0;
            for (BlockPos m : BlockPos.betweenClosed(c.offset(-n, -1, -n), c.offset(n, 1, n))) {
                BlockPos b = m.immutable(); BlockState s = l.getBlockState(b); if (!Mag.mayChange(p, b)) continue;
                for (int i = 0; i < (r >= 2 ? 2 : 1); i++) { BlockState now = l.getBlockState(b); if (now.getBlock() instanceof CropBlock crop && !crop.isMaxAge(now)) { int age = crop.getAge(now) + 1; Protection.bypass(() -> l.setBlock(b, crop.getStateForAge(age), 2)); any = true; } else if (!Saga.inHogwarts(p) && (now.getBlock() instanceof SaplingBlock || now.getBlock() instanceof StemBlock) && now.getBlock() instanceof BonemealableBlock g && g.isValidBonemealTarget(l, b, now, net.minecraft.world.level.block.BonemealSource.INTERACTION)) { g.performBonemeal(l, l.getRandom(), b, now, net.minecraft.world.level.block.BonemealSource.INTERACTION); any = true; } }
                if (s.is(Blocks.GRASS_BLOCK) && l.getBlockState(b.above()).isAir() && flowers < 3 + r && l.getRandom().nextInt(3) == 0) { TempBlocks.put(l, b.above(), FLOWERS.get(l.getRandom().nextInt(FLOWERS.size())).defaultBlockState(), 12000, "flower"); flowers++; any = true; }
            }
            if (r >= 4) for (LivingEntity f : Mag.near(l, h.getLocation(), n + 1.5, e -> e == p || Mag.friend(e, p))) f.heal(2); landed(p, null, c, h.getLocation()); return true;
        }
    };

    // ---- Point Me
    private static final Map<UUID, Integer> SHOWN = new HashMap<>();
    static final Ours POINT_ME = new Ours("point_me", ASTRONOMY, SpellStats.of(1)) {
        @Override public boolean cast(ServerLevel l, ServerPlayer p) {
            int r = rank(p); boolean again = Mag.now() < SHOWN.getOrDefault(p.getUUID(), 0); List<BlockPos> to = new ArrayList<>(); String kind = "goal";
            if (!again) for (var o : Objectives.get(p)) if (o.target() != null && (o.goal() == 0 || o.done() < o.goal())) { to.add(o.target()); break; }
            if (to.isEmpty()) { kind = "secret"; to.addAll(Secrets.nearest(p, r >= 3 ? 2 : 1)); } if (to.isEmpty()) { Mag.say(p, "nothing_to_find"); return false; }
            CompoundTag t = new CompoundTag(); t.putLongArray("at", to.stream().mapToLong(BlockPos::asLong).toArray()); t.putString("kind", kind); t.putInt("ticks", 100); t.putBoolean("distance", r >= 2); t.putBoolean("trail", r >= 4); Net.send(p, "needle", t); SHOWN.put(p.getUUID(), again ? 0 : Mag.now() + 100); return true;
        }
    };
    static void clear() { SONGS.clear(); SHOWN.clear(); }
}
