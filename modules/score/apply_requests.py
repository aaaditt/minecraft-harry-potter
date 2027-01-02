#!/usr/bin/env python3
"""The edits this module asks of the others, as a program. REQUESTS.md says why.

  python modules/score/apply_requests.py                  says what would change and what does not fit any more; writes nothing
  python modules/score/apply_requests.py --apply          does it
  python modules/score/apply_requests.py --root <folder>  works on a copy of the repository

Each edit fits exactly once or is reported and left out; one that is already there is passed over, so it may run again. Run it again after vfx/gen/sounds.py or another gen script has written its sounds.json."""
import argparse, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE / 'gen'))
def S(n): return f'net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id("score.{n}"))'
J = 'modules/{0}/java/dev/saga/{0}/{1}.java'
EDITS = [ # module, file, old, new
 ('castle', 'HouseDoors', 'SoundEvents.VILLAGER_NO, 0.6f, 0.8f', S('castle.refuse') + ', 0.8f, 1'),
 ('castle', 'HouseDoors', 'SoundEvents.NOTE_BLOCK_BASEDRUM.value(), 1, 0.8f + 0.1f * k[0]', S('castle.barrel_knock') + ', 1, 0.94f + 0.04f * k[0]'),
 ('castle', 'HouseDoors', 'SoundEvents.GENERIC_SPLASH, 0.8f, 1.2f', S('castle.vinegar') + ', 0.9f, 1'),
 ('castle', 'HouseDoors', 'HouseDoorBlock.house(s) == SagaState.House.SLYTHERIN ? SoundEvents.GRINDSTONE_USE : SoundEvents.WOODEN_DOOR_OPEN, 0.7f, 0.7f', 'net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id(switch (HouseDoorBlock.house(s)) { case SLYTHERIN -> "score.castle.stone_door"; case RAVENCLAW -> "score.castle.eagle"; default -> "score.castle.portrait_swing"; })), 0.9f, 1'),
 ('castle', 'HouseDoors', 'SoundEvents.WOODEN_DOOR_CLOSE, 0.7f, 0.7f', 'net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id(HouseDoorBlock.house(s) == SagaState.House.SLYTHERIN ? "score.castle.stone_door" : "score.castle.portrait_close")), 0.9f, 1'),
 ('castle', 'Movers', 'SoundEvents.GRINDSTONE_USE, SoundSource.BLOCKS, 0.7f, 0.5f', S('castle.gargoyle') + ', SoundSource.BLOCKS, 0.9f, 1'),
 ('castle', 'MovingCastle', 'SoundEvents.PISTON_EXTEND, SoundSource.BLOCKS, 0.7f, open ? 0.6f : 0.5f', S('castle.stair_moves') + ', SoundSource.BLOCKS, 0.8f, open ? 1.04f : 0.94f'),
 ('castle', 'MovingCastle', 'SoundEvents.STONE_PLACE, SoundSource.BLOCKS, 0.5f, 0.5f', S('castle.wall_wakes') + ', SoundSource.BLOCKS, 0.9f, 0.9f + 0.1f * w.passes'),
 ('castle', 'MovingCastle', 'Fx.sound(l, "vfx.burst.rubble", v, 0.7f, 0.6f);', 'Fx.sound(l, "score.castle.wall_opens", v, 1, 1);'),
 ('castle', 'MovingCastle', 'if (!WALL.isEmpty()) { if (now > wallUntil && !near(l, c.offset(0, 1, -3), 5)) closeWall(server); return; }', 'if (!WALL.isEmpty()) { if (now > wallUntil && !near(l, c.offset(0, 1, -3), 5)) { closeWall(server); Fx.sound(l, "score.castle.wall_shuts", Vec3.atCenterOf(c).add(0, 1, -2), 0.9f, 1); } return; }'),
 ('castle', 'PensieveBlock', 'SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.BLOCKS, 0.8f, 0.7f', S('castle.pensieve') + ', SoundSource.BLOCKS, 0.9f, 1'),
 ('castle', 'PropBlock', 'SoundEvents.SPYGLASS_USE, SoundSource.BLOCKS, 1, 1', S('castle.telescope') + ', SoundSource.BLOCKS, 0.9f, 1'),
 ('castle', 'PropBlock', 'SoundEvents.PLAYER_BURP, SoundSource.PLAYERS, 0.4f, 1', S('castle.eat') + ', SoundSource.PLAYERS, 0.8f, 1'),
 ('castle', 'PropBlock', 'if (food() && s.getValue(variant) == 0) Protection.bypass(() -> l.setBlock(pos, s.setValue(variant, 1 + Math.floorMod(pos.getX() * 5 + pos.getZ() * 3, row.looks() - 1)), 2 | 16));', 'if (food() && s.getValue(variant) == 0) { Protection.bypass(() -> l.setBlock(pos, s.setValue(variant, 1 + Math.floorMod(pos.getX() * 5 + pos.getZ() * 3, row.looks() - 1)), 2 | 16)); l.playSound(null, pos, ' + S('castle.feast') + ', SoundSource.BLOCKS, 0.5f, 1); }'),
 ('castle', 'TrunkBlock', 'SoundEvents.CHEST_OPEN, SoundSource.BLOCKS, 0.5f, 0.9f', S('castle.trunk') + ', SoundSource.BLOCKS, 0.9f, 1'),
 ('core', 'compat/Letter', 'net.minecraft.sounds.SoundEvents.PHANTOM_FLAP, net.minecraft.sounds.SoundSource.NEUTRAL, 0.6f, 1.5f', S('place.owl_rustle') + ', net.minecraft.sounds.SoundSource.NEUTRAL, 1, 1'),
 ('core', 'CoreItems', 'SoundEvents.BOOK_PAGE_TURN, SoundSource.PLAYERS, 1, 1', S('item.letter') + ', SoundSource.PLAYERS, 0.9f, 1'),
 ('core', 'CoreItems', 'SoundEvents.PORTAL_TRIGGER, SoundSource.PLAYERS, 0.25f, 1.6f', S('item.portkey') + ', SoundSource.PLAYERS, 0.9f, 1'),
 ('core', 'TravelImpl', 'net.minecraft.sounds.SoundEvents.PLAYER_TELEPORT, net.minecraft.sounds.SoundSource.PLAYERS, 0.5f, 0.8f', S('item.arrive') + ', net.minecraft.sounds.SoundSource.PLAYERS, 0.8f, 1'),
 ('forest', 'Places', 'SoundEvents.AZALEA_LEAVES_PLACE, SoundSource.NEUTRAL, 1, 1.4f', S('forest.moss') + ', SoundSource.NEUTRAL, 1, 1'),
 ('forest', 'Places', 'SoundEvents.BOOK_PAGE_TURN, SoundSource.BLOCKS, 1, 0.8f', S('item.parchment') + ', SoundSource.BLOCKS, 1, 0.9f'),
 ('grounds', 'Carriage', 'SoundEvents.HORSE_STEP, SoundSource.NEUTRAL, .35f, .8f + random.nextFloat() * .15f', S('grounds.hoof') + ', SoundSource.NEUTRAL, .8f, .94f + random.nextFloat() * .12f'),
 ('grounds', 'Carriage', 'SoundEvents.WOOD_STEP, SoundSource.NEUTRAL, .3f, .5f', S('grounds.wheel') + ', SoundSource.NEUTRAL, .7f, .95f + random.nextFloat() * .1f'),
 ('grounds', 'client/EdgeWind', 'SoundEvents.BREEZE_WHIRL, SoundSource.WEATHER, .3f + (float) s * .6f, .6f + r.nextFloat() * .15f', S('grounds.edge_wind') + ', SoundSource.WEATHER, .4f + (float) s * .6f, .92f + r.nextFloat() * .15f'),
 ('grounds', 'GroundsProp', 'open ? SoundEvents.WOODEN_DOOR_OPEN : SoundEvents.WOODEN_DOOR_CLOSE, SoundSource.BLOCKS, 1, 0.7f', 'net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id(open ? "score.grounds.hut_door" : "score.grounds.hut_shut")), SoundSource.BLOCKS, 1, 1'),
 ('grounds', 'GroundsProp', 'SoundEvents.PARROT_FLY, SoundSource.BLOCKS, 0.25f, 0.6f + r.nextFloat() * 0.2f', S('place.owl_rustle') + ', SoundSource.BLOCKS, 0.5f, 0.94f + r.nextFloat() * 0.12f'),
 ('guide', 'client/SagaGuideClient', 'play(SoundEvents.BOOK_PAGE_TURN, 1.2f)', 'play(' + S('ui.task') + ', 1)'),
 ('guide', 'client/SagaGuideClient', 'play(SoundEvents.NOTE_BLOCK_CHIME.value(), 1.2f)', 'play(' + S('ui.ask') + ', 1)'),
 ('guide', 'client/SagaGuideClient', 'play(SoundEvents.NOTE_BLOCK_BELL.value(), 1.5f)', 'play(' + S('ui.ping') + ', 1)'),
 ('magic', 'item/Decoy', 'SoundEvents.GOAT_SCREAMING_AMBIENT, position(), 1.4f, 1.7f', S('item.decoy') + ', position(), 1, 1'),
 ('magic', 'item/Deluminator', 'SoundEvents.FLINTANDSTEEL_USE, p.position(), 0.8f, 1.6f', S('item.deluminator') + ', p.position(), 0.9f, 1'),
 ('magic', 'item/Jokes', 'SoundEvents.FISHING_BOBBER_THROW, p.position(), 0.7f, 1.4f', S('item.ears') + ', p.position(), 0.9f, 1'),
 ('magic', 'item/Jokes', 'SoundEvents.GOAT_SCREAMING_AMBIENT, p.position(), 0.8f, 1.2f', S('item.bad_bean') + ', p.position(), 0.9f, 1'),
 ('magic', 'item/Lively', 'SoundEvents.FIRECHARGE_USE, position(), 0.5f, 1.4f', S('item.burning_letter') + ', position(), 0.9f, 1'),
 ('magic', 'item/Lively', 'SoundEvents.ITEM_PICKUP, position(), 0.4f, 1.3f', S('item.caught') + ', position(), 0.8f, 1'),
 ('magic', 'item/MagicItems', 'net.minecraft.sounds.SoundEvents.HONEYCOMB_WAX_ON, net.minecraft.sounds.SoundSource.PLAYERS, 1, 1', S('item.polish') + ', net.minecraft.sounds.SoundSource.PLAYERS, 0.9f, 1'),
 ('magic', 'item/ThrownThing', 'SoundEvents.SLIME_BLOCK_BREAK, at, 1, 0.6f', S('item.dungbomb') + ', at, 1, 1'),
 ('magic', 'map/MapItem', 'net.minecraft.sounds.SoundEvents.BOOK_PAGE_TURN, p.position(), 0.8f, 0.8f', S('ui.map') + ', p.position(), 0.9f, 1'),
 ('magic', 'secret/Chess', 'net.minecraft.sounds.SoundEvents.STONE_BREAK, p.position(), 1, 0.6f', S('castle.chess_smash') + ', p.position(), 0.9f, 1'),
 ('magic', 'secret/Secrets', 'SoundEvents.ALLAY_AMBIENT_WITH_ITEM, p.position(), 1, 1.8f', S('castle.pear') + ', p.position(), 1, 1'),
 ('magic', 'secret/Secrets', 'SoundEvents.IRON_TRAPDOOR_OPEN, p.position(), 0.7f, 0.8f + c[1] * 0.12f', S('castle.lock_click') + ', p.position(), 0.8f, 0.9f + c[1] * 0.05f'),
 ('magic', 'spell/ConjuredSerpent', 'return SoundEvents.CAT_HISS_BABY.value();', 'return ' + S('creature.serpent') + ';'),
 ('magic', 'spell/FhRanks', 'net.minecraft.sounds.SoundEvents.CHAIN_BREAK, at, 1.4f, 0.6f', S('castle.chandelier') + ', at, 1.2f, 1'),
 ('magic', 'spell/KnightStatue', 'return SoundEvents.STONE_HIT;', 'return ' + S('creature.knight_hit') + ';'),
 ('magic', 'spell/KnightStatue', 'return SoundEvents.STONE_BREAK;', 'return ' + S('creature.knight_falls') + ';'),
 ('magic', 'spell/KnightStatue', 'playSound(SoundEvents.STONE_STEP, 0.6f, 0.7f)', 'playSound(' + S('creature.knight_step') + ', 0.8f, 0.95f + random.nextFloat() * 0.1f)'),
 ('mastery', 'client/SkillScreen', 'SimpleSoundInstance.forUI(SoundEvents.BOOK_PAGE_TURN, 1)', 'SimpleSoundInstance.forUI(' + S('ui.page') + ', 1)'),
 ('story', 'Medals', 'net.minecraft.sounds.SoundEvents.ARMOR_EQUIP_CHAIN, net.minecraft.sounds.SoundSource.PLAYERS, .7f, 1.3f', S('item.medal') + ', net.minecraft.sounds.SoundSource.PLAYERS, .9f, 1'),
 ('story', 'server/StoryProp', 'model().equals("brick") ? net.minecraft.sounds.SoundEvents.DEEPSLATE_BRICKS_HIT : net.minecraft.sounds.SoundEvents.ITEM_FRAME_ROTATE_ITEM, net.minecraft.sounds.SoundSource.PLAYERS, .5f, 1.1f', 'net.minecraft.sounds.SoundEvent.createVariableRangeEvent(dev.saga.core.api.Saga.id(model().equals("brick") ? "score.grounds.brick" : "score.castle.prop")), net.minecraft.sounds.SoundSource.PLAYERS, .8f, 1'),
# the engine repeats the caption of a long sound twice a second while getSoundEvent() is there: a caption at the beginning is enough
 ('vfx', 'client/Ambience', '        float goal; final float speed; final int follow; int layer;', '        float goal; final float speed; final int follow; int layer; private int age;\n        @Override public net.minecraft.client.sounds.WeighedSoundEvents getSoundEvent() { return age > 15 ? null : super.getSoundEvent(); }'),
 ('vfx', 'client/Ambience', '        @Override public void tick() {\n            if (follow >= 0)', '        @Override public void tick() {\n            age++; if (follow >= 0)'),
 ('vfx', 'client/Presence', 'float goal; Drone() {', 'float goal; private int age; @Override public net.minecraft.client.sounds.WeighedSoundEvents getSoundEvent() { return age > 15 ? null : super.getSoundEvent(); }\n        Drone() {'),
 ('vfx', 'client/Presence', '@Override public void tick() { volume += Math.clamp(goal - volume, -.03f, .012f);', '@Override public void tick() { age++; volume += Math.clamp(goal - volume, -.03f, .012f);'),
 ('bosses', 'client/FightMusic', '        private float target = 1, speed;', '        private float target = 1, speed; private int age;\n        @Override public net.minecraft.client.sounds.WeighedSoundEvents getSoundEvent() { return age > 15 ? null : super.getSoundEvent(); }'),
 ('bosses', 'client/FightMusic', '@Override public void tick() { volume = target > volume', '@Override public void tick() { age++; volume = target > volume'),
]
# too loud beside the rest: the event gets a volume. Measured as the loudest 200 ms; what belongs to a hand or a room should lie near -12 to -17
VOLUME = {
 'creatures': {'creatures.whistle': .5, 'creatures.blast': .65, 'creatures.owl': .8, 'creatures.owl_screech': .8, 'creatures.fang_whine': .75, 'creatures.boggart_change': .85},
 'magic': {'magic.whistle': .55, 'magic.owl': .55, 'magic.secret': .8, 'magic.howler': .9}, 'forest': {'forest.car_horn': .6, 'forest.car_engine': .7, 'forest.willow_knot': .85},
 'mastery': {'mastery.coin': .6, 'mastery.touch': .6, 'mastery.tell_open': .7, 'mastery.tell_ward': .7, 'mastery.mandrake_cry': .8, 'mastery.bell': .75, 'mastery.vine_listen': .7, 'mastery.beast_alert': .8, 'mastery.ring': .75, 'mastery.note': .8, 'mastery.fire': .8},
 'vfx': {'vfx.place.door': .55, 'vfx.mood.owl': .7, 'vfx.mood.birds': .6, 'vfx.mood.crow': .75, 'vfx.mood.note': .7, 'vfx.cast.shield': .8, 'vfx.burst.glass_ripple': .35, 'vfx.burst.revelio_wave': .8, 'vfx.tell.open': .85},
 'bosses': {f'bosses.music.{n}': .62 for n in ('troll', 'basilisk', 'dementors', 'dragon', 'voldemort_return', 'nagini', 'voldemort_final')}, 'story': {'story.waltz': .75},
}
# too quiet, and the game cannot make a file louder: the files themselves are raised to this (loudest 200 ms)
RAISE = {'creatures': {'creatures.snort': -17, 'creatures.skrewt': -16, 'creatures.sketch': -18, 'creatures.aragog': -15, 'creatures.bowtruckle': -17, 'creatures.fang': -16}, 'magic': {'magic.frog': -17}, 'mastery': {'mastery.eat': -17, 'mastery.pick': -17}, 'vfx': {'vfx.burst.key_click': -18, 'vfx.mood.clock': -21}}
SUBTITLE = {
 'vfx': {'vfx.dread.drone': 'Darkness hums', 'vfx.dread.heart': 'Your heart beats', 'vfx.struggle.win': 'Your spell pushes forward', 'vfx.struggle.lose': 'Your spell gives way', 'vfx.place.castle': 'The castle murmurs', 'vfx.place.dungeon': 'Water seeps through stone', 'vfx.place.forest': 'The forest rustles', 'vfx.place.lake': 'Wind over the lake', 'vfx.place.chamber': 'The Chamber echoes', 'vfx.place.village': 'The village goes about its day',
         'vfx.mood.wind': 'Cold wind blows', 'vfx.mood.choir': 'Voices in the dark', 'vfx.mood.clock': 'A clock ticks', 'vfx.mood.crowd': 'A crowd chatters', 'vfx.mood.note': 'A single note hangs in the air'},
 'bosses': {'bosses.music.troll': 'Music: The troll', 'bosses.music.basilisk': 'Music: The serpent', 'bosses.music.dementors': 'Music: A hundred shadows', 'bosses.music.dragon': 'Music: The dragon', 'bosses.music.voldemort_return': 'Music: He returns', 'bosses.music.nagini': 'Music: The snake', 'bosses.music.voldemort_final': 'Music: The last duel', 'bosses.music.wind': 'Wind sweeps the courtyard'},
}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('--apply', action='store_true'); p.add_argument('--root', default=str(HERE.parents[1])); a = p.parse_args(); root = Path(a.root); done = old = 0; lost = []
    for m, f, was, new in EDITS:
        q = root / J.format(m, f); t = q.read_bytes().decode('utf-8') if q.is_file() else ''
        if new in t: old += 1
        elif t.count(was) != 1: lost.append(f'{m}/{f}: found {t.count(was)} times: {was[:90]}')
        else:
            done += 1
            if a.apply: q.write_bytes(t.replace(was, new).encode('utf-8'))
    for m in sorted({*VOLUME, *SUBTITLE}):
        q = root / f'modules/{m}/assets/hogwarts_saga/sounds.json'; lq = root / f'modules/{m}/assets/hogwarts_saga/lang/en_us.json'
        if not q.is_file(): lost.append(f'{q} is missing'); continue
        raw = q.read_text('utf-8'); d = json.loads(raw); lr = lq.read_text('utf-8'); lang = json.loads(lr); n = 0
        for e, v in VOLUME.get(m, {}).items():
            if e not in d: lost.append(f'{m}: no event {e}'); continue
            s = [{'name': x} if isinstance(x, str) else dict(x) for x in d[e]['sounds']]; want = [{**x, 'volume': v} for x in s]; n += want != s; d[e]['sounds'] = want
        for e, text in SUBTITLE.get(m, {}).items():
            if e not in d: lost.append(f'{m}: no event {e}'); continue
            k = d[e].setdefault('subtitle', f'subtitles.hogwarts_saga.{e}'); n += k not in lang; lang.setdefault(k, text)
        done += n
        if a.apply and n: ind = lambda r: len(r.split('\n')[1]) - len(r.split('\n')[1].lstrip()) if r.count('\n') > 3 else None; q.write_text(json.dumps(d, indent=ind(raw), ensure_ascii=False) + '\n', 'utf-8', newline='\n'); lq.write_text(json.dumps(lang, indent=ind(lr), ensure_ascii=False) + '\n', 'utf-8', newline='\n')
    files = [(m, root / f'modules/{m}/assets/hogwarts_saga', e, to) for m, x in RAISE.items() for e, to in x.items()]
    import numpy as np, sound
    for m, base, e, to in files:
        try: takes = json.loads((base / 'sounds.json').read_text('utf-8'))[e]['sounds']
        except (OSError, KeyError): lost.append(f'{m}: no event {e}'); continue
        for t in takes:
            f = base / 'sounds' / ((t if isinstance(t, str) else t['name']).split(':')[-1] + '.ogg')
            if not f.is_file(): lost.append(f'{f.name} is missing'); continue
            x = sound.read(f); now = sound.peak_loudness(x)
            if now > to - 1: old += 1; continue
            done += 1
            if a.apply:
                for _ in range(3): x = x * 10 ** ((to - sound.peak_loudness(x)) / 20); x = np.where(np.abs(x) > .6, np.sign(x) * (.6 + .32 * np.tanh((np.abs(x) - .6) / .32)), x)
                sound.write(f, x, 3)
    print(f'{done} {"done" if a.apply else "to do"}, {old} were there already'); print('\n'.join('DOES NOT FIT: ' + l for l in lost)); return bool(lost)
if __name__ == '__main__': sys.exit(main())
