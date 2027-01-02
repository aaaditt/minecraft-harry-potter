# Windows. A thin leaded pane for flat walls and a full pane for round ones, both clear or lit by lamps behind (amber). Runs inside props.py. Also registers what art.py draws.
def leads(t, x, y): d = ((x + y) % 8 == 0) | ((x - y) % 8 == 0); t[d, :3] = C('3a3d42')[:3]; t[d, 3] = 255
tone('pane_clear', 'c4d6d2', 5, 5, leads, 0, 70); tone('pane_edge', 'd8b06a', 6, 5, leads, 0, 150); tone('pane_lit', 'f2b04c', 8, 5, leads, 0, 205); tone('pane_lake', '2f7a5c', 6, 5, leads, 0, 120)
def pane(mt, g): m = M('x'); m.b(0, 0, 7.4, 16, 16, 8.6, mt, glow=g); return m
def cube(mt, g):
    m = M('x'); m.b(0, 0, 0, 16, 16, 16, mt, glow=g); [f.__setitem__('cullface', k) for k, f in m.e[-1]['faces'].items()]; return m
prop('leaded_window', 'Leaded Window', [pane('pane_clear', 0), pane('pane_edge', 0), pane('pane_lake', 0)], (0, 0, 7, 16, 16, 9), sound='glass'); prop('lit_window', 'Lit Leaded Window', pane('pane_lit', 11), (0, 0, 7, 16, 16, 9), light=13, sound='glass')
prop('leaded_glass', 'Leaded Glass', cube('pane_clear', 0), sound='glass'); prop('lit_leaded_glass', 'Lit Leaded Glass', cube('pane_lit', 11), light=13, sound='glass')
for k in 'rybg': P['great_banner_' + HOUSE_OF[k]] = dict(name=f'Great {HN[k]} Banner', n=2, shape=[0, 0, 13, 16, 16, 16], light=0, high=0, solid=False, sound='wool')
P['serpent_sign'] = dict(name='Serpent Sign', n=1, shape=[0, 0, 0, 16, 16, 2], light=6, high=0, solid=False, sound='stone')
