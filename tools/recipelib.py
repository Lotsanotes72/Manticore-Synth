"""Builder for the manual's Sound Design Course.

Each lesson is written once, as code: every value a step sets is applied to the lesson's preset AND printed into the
manual by the same call, so the text and the Recipes presets can never disagree. Lessons start from INIT.
"""
import json, os, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAT = json.load(open(os.path.join(ROOT, 'tools', 'params.json')))
BY_ID = {p['id']: p for p in CAT}
BY_NAME = {p['name']: p for p in CAT}
DESTS = [p['name'] for p in CAT if p['mod'] and p['type'] == 'float']
SOURCES = BY_ID['mtx1_src']['choices']
SRC_GROUP = {}
for s in SOURCES[1:]:
    for g, pre in (('Envelopes', 'Env '), ('LFOs', 'LFO '), ('MSEGs', 'MSEG '), ('Mappers', 'Map '), ('Mod Math', 'Math ')):
        if s.startswith(pre):
            SRC_GROUP[s] = g
            break
    else:
        SRC_GROUP[s] = 'Performance'

# where each module family is edited
FX_UNITS = ('MODFX', 'DELAY', 'REVERB', 'TEXTURE', 'COMP', 'FX EQ', 'DIST', 'FILTER')
RACK = ('ENV', 'LFO', 'MSEG', 'MAP', 'MATH')
BUS_NAMES = {1: 'Main', 2: 'Aux 1', 3: 'Aux 2', 4: 'Aux 3'}
CAPTION_OVERRIDE = {'vmode': 'Voice Mode', 'arp_on': 'ARP ON', 'arp_hold': 'HOLD'}
BUTTONS = {'arp_on', 'arp_hold'}


def num(v, dp):
    return str(int(round(v))) if dp <= 0 else f'{v:.{dp}f}'


def fmt(pid, v):
    """Mirror of ParamDef::format in Params.cpp: the text the plug-in shows for a value."""
    d = BY_ID[pid]
    if d['type'] == 'choice':
        return v if isinstance(v, str) else d['choices'][int(v)]
    if d['type'] == 'bool':
        return 'On' if v else 'Off'
    u = d['unit']
    if u == 'Hz':
        if v >= 1000:
            return num(v / 1000, 1 if v >= 10000 else 2) + ' kHz'
        return num(v, 2 if v < 10 else (1 if v < 100 else 0)) + ' Hz'
    if u == 'dB':
        if v <= d['min'] + 0.01 and d['min'] <= -59:
            return '-inf dB'
        return ('+' if v > 0.05 else '') + num(v, 1) + ' dB'
    if u == '%':
        return num(v * 100, 0) + '%'
    if u == '%b':
        return ('+' if v > 0.0005 else '') + num(v * 100, 1 if abs(v * 1000 - round(v * 100) * 10) > 0.5 else 0) + '%'
    if u == 'st':
        return ('+' if v > 0.005 else '') + num(v, 0) + ' st'
    if u == 'ct':
        return ('+' if v > 0.05 else '') + num(v, 0) + ' ct'
    if u == 'ms':
        return num(v / 1000, 2) + ' s' if v >= 1000 else num(v, 1 if v < 10 else 0) + ' ms'
    if u == 's':
        return num(v * 1000, 1 if v < 0.01 else 0) + ' ms' if v < 1 else num(v, 2) + ' s'
    if u == 'x':
        return num(v, 2 if v < 10 else 1) + 'x'
    if u == 'pan':
        return 'C' if abs(v) < 0.005 else num(abs(v) * 100, 0) + (' L' if v < 0 else ' R')
    if u == 'int':
        return str(int(round(v)))
    if u == 'bp':
        return ('+' if v > 0.005 else '') + num(v, 2)
    if u == 'ratio':
        return num(v, 1) + ':1'
    return num(v, 2) + (' ' + u if u else '')


def defaults():
    out = {}
    for d in CAT:
        if d['type'] == 'choice':
            out[d['id']] = d['choices'][int(round(d['def']))]
        elif d['type'] == 'bool':
            out[d['id']] = bool(d['def'])
        else:
            out[d['id']] = d['def']
    return out


DEFAULT_MSEG = {'pts': [[0, 0, 0], [0.15, 1, 0.4], [1, 0.5, 0], [2, 0, 0.4]], 'ls': 1, 'le': 2}


def module_label(pid):
    """'OSC 1' for osc1_wave, 'Lane 2' for lane2_vol, 'Voice' for glide ..."""
    d = BY_ID[pid]
    name, cap = d['name'], d.get('caption', '')
    if pid.startswith(('osc', 'fm', 'noise', 'exc', 'res', 'comb', 'vcf', 'shape', 'ring', 'eq', 'env', 'lfo', 'mseg',
                       'map', 'math', 'modfx', 'delay', 'reverb', 'texture', 'comp', 'fxeq', 'dist', 'fxfilter')):
        return name[: len(name) - len(cap)].strip() if cap and name.endswith(cap) else name
    if pid.startswith('lane'):
        return 'Lane ' + pid[4]
    if pid.startswith('aux'):
        return 'Aux returns'
    if pid.startswith('arp'):
        return 'ARP page'
    if pid.startswith('xy'):
        return f'XY {pid[2]} pad'
    if pid.startswith('macro'):
        return 'Macros'
    return 'Voice &amp; Output panel'


class Step:
    def __init__(self, lesson, lead):
        self.L, self.lead, self.parts, self.why, self.tip = lesson, lead, [], None, None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.L.steps.append({'lead': self.lead, 'parts': self.parts, 'why': self.why, 'tip': self.tip})
        return False

    # ------------------------------------------------------------ helpers
    def _apply(self, pid, v):
        d = BY_ID[pid]
        if d['type'] == 'choice' and not isinstance(v, str):
            v = d['choices'][int(v)]
        if d['type'] == 'choice' and v not in d['choices']:
            raise ValueError(f'{self.L.name}: {pid} has no choice {v!r}')
        if d['type'] == 'float':
            v = float(v)
            if not (d['min'] - 1e-6 <= v <= d['max'] + 1e-6):
                raise ValueError(f'{self.L.name}: {pid}={v} outside {d["min"]}..{d["max"]}')
        self.L.v[pid] = v
        self.L.touched.add(pid)

    def text(self, t):
        self.parts.append(t)
        return self

    def set(self, prefix, **kw):
        """set('osc1', wave=0.57, univoices=5) -> 'OSC 1: Wave 57%, Unison 5.'"""
        items = []
        label = None
        for k, v in kw.items():
            pid = f'{prefix}_{k}' if prefix else k
            if pid not in BY_ID:
                raise KeyError(f'{self.L.name}: unknown parameter {pid}')
            label = label or module_label(pid)
            self._apply(pid, v)
            cap = CAPTION_OVERRIDE.get(pid, BY_ID[pid]['caption'])
            if pid in BUTTONS:
                items.append(f'press <b>{cap}</b>' if self.L.v[pid] else f'<b>{cap}</b> off')
            else:
                items.append(f'{cap} <b>{fmt(pid, self.L.v[pid])}</b>')
        where = label
        self.parts.append(f'<b>{where}</b>: ' + ', '.join(items) + '.')
        return self

    def slot(self, lane, slot, module):
        pid = f'slot_l{lane}s{slot}'
        moved_from = None
        if module != 'Empty':
            for l in range(1, 5):
                for sl in range(1, 5):
                    if (l, sl) != (lane, slot) and self.L.v[f'slot_l{l}s{sl}'] == module:
                        self.L.v[f'slot_l{l}s{sl}'] = 'Empty'      # the grid menu moves a module that is already placed
                        moved_from = (l, sl)
        replaced = self.L.v[pid]
        self._apply(pid, module)
        if module == 'Empty':
            self.parts.append(f'Right-click lane {lane}, slot {slot} and choose <b>Empty slot</b>.')
        else:
            t = f'{"Right-click" if replaced != "Empty" else "Click"} lane {lane}, slot {slot} and choose <b>{module}</b>'
            notes = []
            if moved_from:
                notes.append(f'it moves from lane {moved_from[0]}, slot {moved_from[1]}')
            if replaced not in ('Empty', module):
                notes.append(f'{replaced} leaves the grid')
            self.parts.append(t + (f' ({"; ".join(notes)})' if notes else '') + '.')
        return self

    def lane(self, l, **kw):
        names = {'vol': 'Volume', 'pan': 'Pan', 'send1': 'Aux 1', 'send2': 'Aux 2', 'send3': 'Aux 3', 'in': 'Input', 'inlvl': 'In Level'}
        items = []
        for k, v in kw.items():
            pid = f'lane{l}_{k}'
            self._apply(pid, v)
            items.append(f'{names[k]} <b>{fmt(pid, self.L.v[pid])}</b>')
        self.parts.append(f'<b>Lane {l}</b> mixer: ' + ', '.join(items) + '.')
        return self

    def fx(self, bus, slot, unit):
        pid = f'fxslot_b{bus}s{slot}'
        self._apply(pid, unit)
        self.parts.append(f'On the EFFECTS page, click <b>{BUS_NAMES[bus]}</b> slot {slot} and choose <b>{unit}</b>.')
        return self

    def ret(self, aux, db):
        pid = f'aux{aux}_ret'
        self._apply(pid, db)
        self.parts.append(f'<b>Aux {aux} Return</b> <b>{fmt(pid, db)}</b>.')
        return self

    def mod(self, src, dst, amt, via='None', quiet=False):
        if dst not in DESTS:
            raise ValueError(f'{self.L.name}: unknown target {dst!r}')
        if src not in SOURCES or via not in SOURCES:
            raise ValueError(f'{self.L.name}: unknown source {src!r}/{via!r}')
        n = len(self.L.mtx) + 1
        if n > 24:
            raise ValueError(f'{self.L.name}: matrix full')
        self.L.mtx.append((src, via, dst, amt))
        pid = f'mtx{n}_amt'
        a = fmt(pid, amt)
        if quiet:
            t = f'<b>{src}</b> to <b>{dst}</b> at <b>{a}</b>' + (f' via <b>{via}</b>' if via != 'None' else '')
        else:
            t = (f'Right-click <b>{dst}</b> &gt; Modulate with &gt; {SRC_GROUP[src]} &gt; <b>{src}</b>, then set matrix slot {n} '
                 f'Amount to <b>{a}</b>' + (f' and its Via to <b>{via}</b>' if via != 'None' else '') + '.')
        self.parts.append(t)
        return self

    def mods(self, *routes):
        """compact form for several routings at once: (src, dst, amt[, via])"""
        bits = []
        for r in routes:
            src, dst, amt = r[:3]
            via = r[3] if len(r) > 3 else 'None'
            before = len(self.parts)
            self.mod(src, dst, amt, via, quiet=True)
            bits.append(self.parts.pop())
        self.parts.append('Add these routings (right-click each target, Modulate with, then set the Amount in the MATRIX): '
                          + '; '.join(bits) + '.')
        return self

    def macro(self, letter, label, *routes):
        self.L.macros[letter] = label
        bits = []
        for dst, amt in routes:
            self.mod('Macro ' + letter, dst, amt, quiet=True)
            bits.append(self.parts.pop().replace(f'<b>Macro {letter}</b> to ', ''))
        role, _, what = label.partition(': ')
        self.parts.append(f'<b>Ctrl {letter}</b> ({role.lower()}: {what}): ' + '; '.join(bits) + '.')
        return self

    def mseg(self, i, pts, ls, le, how):
        self.L.mseg[i] = {'pts': [[round(x, 4), round(y, 4), round(c, 3)] for x, y, c in pts], 'ls': ls, 'le': le}
        self.parts.append(how)
        return self

    def mapper(self, i, values, how):
        vals = list(values) + [0.0] * (32 - len(values))
        self.L.map[i] = [round(max(-1, min(1, v)), 4) for v in vals[:32]]
        self.parts.append(how)
        return self

    def arpsteps(self, steps, how=None):
        """steps: list of (on, trans, vel, gate) for steps 1..n"""
        rows = []
        for k, (on, tr, vel, g) in enumerate(steps):
            self._apply(f'arp_s{k + 1}_on', bool(on))
            self._apply(f'arp_s{k + 1}_tr', tr)
            self._apply(f'arp_s{k + 1}_vel', vel)
            self._apply(f'arp_s{k + 1}_gate', g)
            rows.append(f'{k + 1}: ' + (('rest' if not on else f'{fmt("arp_s1_tr", tr)}, vel {fmt("arp_s1_vel", vel)}, gate {fmt("arp_s1_gate", g)}')))
        self.L.arp_table = [(k + 1, bool(on), fmt('arp_s1_tr', tr), fmt('arp_s1_vel', vel), fmt('arp_s1_gate', g))
                            for k, (on, tr, vel, g) in enumerate(steps)]
        self.parts.append(how or 'Set the steps as in the table below.')
        return self

    def xy(self, pad, axis, k, dst, amt):
        if dst not in DESTS:
            raise ValueError(f'{self.L.name}: unknown XY target {dst!r}')
        self._apply(f'xy{pad}_{axis}{k}_dst', dst)
        self._apply(f'xy{pad}_{axis}{k}_amt', amt)
        self.parts.append(f'XY {pad} {axis.upper()} axis, target box {k}: <b>{dst}</b> at <b>{fmt("xy1_x1_amt", amt)}</b>.')
        return self

    def explain(self, t):
        self.why = t
        return self

    def hint(self, t):
        self.tip = t
        return self


class Lesson:
    def __init__(self, num, name, part, cat_tags, title, goal, learn, aud=None):
        self.num, self.name, self.part, self.title = num, name, part, title
        self.tags = cat_tags
        self.goal, self.learn = goal, learn
        self.v = defaults()
        self.touched = set()
        self.mtx = []
        self.mseg = {}
        self.map = {}
        self.macros = {}
        self.steps = []
        self.play = None
        self.further = []
        self.arp_table = None
        self.aud = aud
        self.blurb = ''

    def step(self, lead):
        return Step(self, lead)

    def playing(self, t):
        self.play = t

    def more(self, *items):
        self.further.extend(items)

    # ------------------------------------------------------------ outputs
    def preset_name(self):
        return f'{self.num:02d} {self.name}'

    def grid_summary(self):
        lanes = []
        for l in range(1, 5):
            mods = [self.v[f'slot_l{l}s{s}'] for s in range(1, 5) if self.v[f'slot_l{l}s{s}'] != 'Empty']
            inp = self.v[f'lane{l}_in']
            if not mods and inp == 'Off':
                continue
            chain = ([f'from {inp}'] if inp != 'Off' else []) + mods
            lanes.append(f'Lane {l}: ' + ' &gt; '.join(chain))
        return lanes

    def to_preset(self):
        d = defaults()
        p = {k: v for k, v in self.v.items() if v != d[k] or k.startswith('slot_') or k.startswith('fxslot_') or k == 'master'}
        p = {k: v for k, v in p.items() if not k.startswith('mtx')}
        for n, (src, via, dst, amt) in enumerate(self.mtx, 1):
            p[f'mtx{n}_src'] = src
            p[f'mtx{n}_via'] = via
            p[f'mtx{n}_dst'] = DESTS.index(dst) + 1
            p[f'mtx{n}_amt'] = round(amt, 4)
        for k, v in list(p.items()):
            if isinstance(v, float):
                p[k] = round(v, 5)
        desc = self.blurb or self.goal
        macro_line = ''
        if self.macros:
            parts = []
            for k, v in sorted(self.macros.items()):
                role, _, what = v.partition(': ')
                parts.append(f'Ctrl {k} {role.lower()}: {what}.' if what else f'Ctrl {k}: {role}.')
            macro_line = '\n' + '\n'.join(parts)
        o = {'name': self.preset_name(), 'cat': 'Recipes', 'tags': self.tags,
             'desc': (desc + f' Built step by step in lesson {self.num} of the manual\'s Sound Design Course.' + macro_line).strip(),
             'macros': self.macros, 'p': p}
        if self.mseg:
            o['mseg'] = [{'i': i - 1, **m} for i, m in sorted(self.mseg.items())]
        if self.map:
            o['map'] = [{'i': i - 1, 'v': v} for i, v in sorted(self.map.items())]
        return o

    def to_manual(self):
        return {'num': self.num, 'name': self.name, 'preset': self.preset_name(), 'part': self.part, 'title': self.title,
                'goal': self.goal, 'learn': self.learn, 'steps': self.steps, 'grid': self.grid_summary(), 'play': self.play,
                'further': self.further, 'arp': self.arp_table, 'macros': self.macros}
