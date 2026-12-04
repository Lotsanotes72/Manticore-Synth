#!/usr/bin/env python3
"""Builds the Sound Design Course: tools/recipes_out/presets.json (the Recipes presets) and course.json (for the manual).
Master levels found by level-matching are kept in tools/recipe_levels.json and applied as each lesson's last step."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from recipes import LESSONS
from recipelib import fmt

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'recipes_out')
LEVELS = os.path.join(HERE, 'recipe_levels.json')


def main():
    os.makedirs(OUT, exist_ok=True)
    levels = json.load(open(LEVELS)) if os.path.exists(LEVELS) else {}
    presets, course = [], []
    for L in LESSONS:
        m = levels.get(L.preset_name())
        if m is not None:
            with L.step('Set the output level.') as s:
                s.set(None, master=m)
                s.explain('Every Recipes preset is level-matched to the factory presets, so set Master (in the Voice &amp; Output '
                          'panel on the SYNTH page) to this value to hear your version at the same loudness as the finished preset.')
        pr = L.to_preset()
        if L.aud:
            pr['aud'] = L.aud
        presets.append(pr)
        course.append(L.to_manual())
    json.dump(presets, open(os.path.join(OUT, 'presets.json'), 'w'), indent=1)
    json.dump(course, open(os.path.join(OUT, 'course.json'), 'w'), indent=1)
    print(f'{len(presets)} lessons built')


if __name__ == '__main__':
    main()


def install():
    """Replace the Recipes category in Resources/factory_presets.json.gz with the freshly built lessons."""
    import gzip
    gz = os.path.join(os.path.dirname(HERE), 'Resources', 'factory_presets.json.gz')
    bank = [p for p in json.load(gzip.open(gz)) if p.get('cat') != 'Recipes']
    new = json.load(open(os.path.join(OUT, 'presets.json')))
    for p in new:
        p.pop('aud', None)
    bank += new
    with gzip.open(gz, 'wb', compresslevel=9) as f:
        f.write(json.dumps(bank, separators=(',', ':')).encode())
    print(f'factory bank: {len(bank)} presets ({len(new)} Recipes)')


if __name__ == '__main__' and '--install' in sys.argv:
    install()
