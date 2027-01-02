"""Makes models, textures and animations: python run.py [names ...] [--sheet FOLDER]. Without names: everything. --sheet also writes one preview picture per creature."""
import importlib, sys
from pathlib import Path
from PIL import Image
from kit import save_anims, sheet, view
TEX = Path(__file__).resolve().parents[1] / 'assets/hogwarts_saga/textures/entity'
GROUPS = ('hoofed', 'griff', 'hounds', 'crawlers', 'birds', 'sea', 'little', 'ghosts', 'pupils', 'fears')
def main():
    a = sys.argv[1:]; out = None
    if '--sheet' in a: i = a.index('--sheet'); out = Path(a[i + 1]); out.mkdir(parents=True, exist_ok=True); del a[i:i + 2]
    for g in GROUPS:
        try: mod = importlib.import_module(g)
        except ModuleNotFoundError as e:
            if e.name != g: raise
            continue
        for name, make in mod.MODELS.items():
            if a and name not in a: continue
            m, anims, bounds = make(); m.bake(bounds)
            for n, x in anims.items():
                for b in x['bones']:
                    if b not in m.bones: raise SystemExit(f'{name}: animation {n} moves a bone {b} that does not exist')
            save_anims(name, anims)
            for skin, mats in getattr(m, 'skins', {}).items(): m.repaint(skin, mats)
            if out:
                s = getattr(mod, 'SHOTS', {}).get(name, [('idle', 0, 35, 8), ('idle', 0, 90, 5)]); pics = [(f'{n} {t} yaw {y}', view(m, anims[n], t, y, p, size=(420, 420), **(k[0] if k else {}))) for n, t, y, p, *k in s]; sheet(out / f'{name}.png', pics + [('texture', m.img.convert('RGB').resize((420, 420), 0))], 4)
                cast = getattr(mod, 'CAST', {}).get(name)
                if cast:
                    own, pics = m.img, []
                    for i, (skin, hide) in enumerate(cast): m.img = Image.open(TEX / f'{skin}.png').convert('RGBA'); pics += [(f'{skin} front', view(m, anims['idle'], 0, 25, 6, size=(420, 420), extra=hide)), (f'{skin} back', view(m, anims['walk'], .2, 215, 8, size=(420, 420), extra=hide))]
                    m.img = own; sheet(out / f'{name}_looks.png', pics, 6)
if __name__ == '__main__': main()
