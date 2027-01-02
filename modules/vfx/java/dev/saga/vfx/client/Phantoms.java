package dev.saga.vfx.client;

import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LightBlock;
import net.minecraft.world.level.block.state.BlockState;

/** Light blocks that exist only on this client: they shine but cannot be touched. The server never hears of them. */
final class Phantoms {
    private Phantoms() {}
    private static final Map<BlockPos, Integer> PUT = new HashMap<>(); private static final Map<Integer, BlockPos> CARRIED = new HashMap<>();
    static void put(ClientLevel l, BlockPos p, int light) { if (!l.getChunkSource().hasChunk(p.getX() >> 4, p.getZ() >> 4)) { PUT.remove(p); return; } if (PUT.containsKey(p) && l.getBlockState(p).is(Blocks.LIGHT) || !l.isEmptyBlock(p)) return; BlockState s = Blocks.LIGHT.defaultBlockState().setValue(LightBlock.LEVEL, light); l.setBlock(p, s, 18, 0); PUT.put(p.immutable(), light); }
    static void take(ClientLevel l, BlockPos p) { if (PUT.remove(p) != null && l.getBlockState(p).is(Blocks.LIGHT)) l.setBlock(p, Blocks.AIR.defaultBlockState(), 18, 0); }
    static void forget() { PUT.clear(); CARRIED.clear(); SHORT.clear(); }
    private static final class Flash { BlockPos at; int left, level; } private static final java.util.List<Flash> SHORT = new java.util.ArrayList<>();
    /** The light of a spell on its surroundings. At most four at once, and it goes down in steps, because every change costs the game a look at the light around. */
    static void shine(ClientLevel l, BlockPos p, int level, int ticks) {
        if (SHORT.size() >= 4) return; for (Flash f : SHORT) if (f.at.distManhattan(p) < 3) { f.left = Math.max(f.left, ticks); return; } if (!l.isEmptyBlock(p)) p = p.above(); if (!l.isEmptyBlock(p) || PUT.containsKey(p) || l.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, p) >= level) return;
        put(l, p, level); if (PUT.containsKey(p)) { Flash f = new Flash(); f.at = p.immutable(); f.left = ticks; f.level = level; SHORT.add(f); }
    }
    static void fade(ClientLevel l) { SHORT.removeIf(f -> { if (--f.left <= 0) { take(l, f.at); return true; } if (f.left == 4 && f.level > 7) { take(l, f.at); put(l, f.at, f.level / 2); } return false; }); }
    /** Wand light follows its owner; the nearest four within 40 blocks shine. Every 4 ticks. */
    static void carry(ClientLevel l, Entity viewer) {
        Set<Integer> seen = new HashSet<>(); int n = 0;
        for (Entity e : Effects.with("lumos")) { if (n >= 4 || e.isRemoved() || e.distanceToSqr(viewer) > 1600) continue; n++; seen.add(e.getId()); BlockPos p = BlockPos.containing(e.getEyePosition()), old = CARRIED.get(e.getId()); if (p.equals(old)) continue; if (!l.isEmptyBlock(p) || PUT.containsKey(p)) continue; if (old != null) take(l, old); put(l, p, 13); CARRIED.put(e.getId(), p); }
        CARRIED.entrySet().removeIf(x -> { if (seen.contains(x.getKey())) return false; take(l, x.getValue()); return true; });
    }
}
