#!/usr/bin/env python3
"""One-off 1.2 migration of the factory presets: the Classic table's frames moved (sine 0, triangle 2, saw 4,
square 7 of 7), so every Classic Wave setting is moved to the position that gives the same blend as in 1.1."""
import gzip, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GZ = os.path.join(ROOT, 'Resources', 'factory_presets.json.gz')


def from11(t):
    p = min(3.0, max(0.0, t * 3.0))
    seg = min(2, int(p))
    f = p - seg
    u = (2 * f, 2 + 2 * f, 4 + 3 * f)[seg]
    return round(u / 7.0, 5)


presets = json.load(gzip.open(GZ))
moved = 0
for pr in presets:
    p = pr['p']
    for o in range(1, 5):
        if p.get(f'osc{o}_table', 'Classic') != 'Classic' or f'osc{o}_wave' not in p:
            continue
        p[f'osc{o}_wave'] = from11(p[f'osc{o}_wave'])
        moved += 1
with gzip.open(GZ, 'wt') as f:
    json.dump(presets, f)
print('moved', moved, 'Classic wave settings')
