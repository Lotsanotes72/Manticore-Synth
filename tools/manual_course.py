# Chapter 13 of the manual: the Sound Design Course. Exec'd by make_manual.py (shares its namespace: s, P, S, tipbox,
# table, small_table, bullets, img, crop ...). Lesson content comes from tools/recipes_out/course.json, which
# build_recipes.py writes from tools/recipes.py, the same code that builds the Recipes presets.
from reportlab.lib.styles import ParagraphStyle

S['why'] = ParagraphStyle('why', fontName='Raj', fontSize=10.5, leading=14, textColor=DIM, leftIndent=28, spaceAfter=6)
S['lstep'] = ParagraphStyle('lstep', fontName='Raj', fontSize=11.5, leading=15.5, textColor=INK, leftIndent=14,
                            firstLineIndent=0, spaceBefore=3, spaceAfter=2)
S['part'] = ParagraphStyle('part', fontName='Cinzel', fontSize=18, leading=23, textColor=AMBER, spaceBefore=2, spaceAfter=8)
S['lsub'] = ParagraphStyle('lsub', fontName='RajSemi', fontSize=12.5, leading=16, textColor=DIM, spaceAfter=8)

course = json.load(open(os.path.join(ROOT, 'tools', 'recipes_out', 'course.json')))

PART_INTRO = {
    'Part 1: Foundations': (
        'Six lessons that teach the core of Manticore by building classic sounds: a bass, an acid line, brass, strings, '
        'keys and an electric piano. Do these in order. Each one introduces a few new tools and reuses the ones before, '
        'and by the end you will have used the grid, lanes, filters, envelopes, LFOs, the matrix, Via, FM, the effects '
        'buses and the four macros.'),
    'Part 2: Rock, Metal and Prog': (
        'Sounds that live next to guitars: riff basses that leave the guitars room, sync and metal leads that bend like a '
        'whammy bar, a talking wah, odd-meter sequences, arpeggios that cascade in dotted eighths, and a pad designed to '
        'sit behind a wall of distortion. These lessons are about mixing as much as synthesis.'),
    'Part 3: Film and Fantasy': (
        'The cinematic toolkit: the braam, bells, lutes and bowed strings from the physical-modelling modules, a drowned '
        'choir, an impact built in layers, a creature roar, magic sparkle and a drone that never repeats. Do them in any '
        'order once Part 1 is done.'),
    'Part 4: Ambient and Sound Design': (
        'Sounds that move on their own: evolving pads, granular clouds, risers, weather, glitch machines, generative '
        'physical-modelling textures, a haunted room and a pad you play on the XY pads. The modulation sources do most '
        'of the playing here.'),
}

SHOTS = {
    2: [('l02_matrix.png', (456, 501, 1400, 944), 'The MATRIX after lesson 2: two ENV 2 routings to VCF 1 Cutoff, the second via Velocity.', 6.2)],
    4: [('l04_lanes.png', (0, 112, 460, 640), 'Lane 1 holds the oscillators (volume at -inf); lanes 2 and 3 take Lane 1 as their Input and filter it two ways.', 3.6)],
    11: [('l11_map.png', (456, 501, 1400, 944), 'MAP 1 in Step Seq mode: seven bars driving the filter.', 6.2),
         ('l11_arp.png', (0, 112, 1400, 944), 'The ARP page for lesson 11: five steps with their own transposition, velocity and gate.', 6.6)],
    16: [('l16_res.png', (456, 112, 1400, 500), 'RES 1 with the Bell profile: the display shows the twelve modes.', 6.2)],
    19: [('l19_mseg.png', (456, 501, 1400, 944), 'MSEG 1 with the Rise and fall shape, looping (Repeat) at Time 4x.', 6.2)],
    25: [('l25_texture.png', None, 'The EFFECTS page: TEXTURE 1 and REVERB 2 in series on Aux 3.', 6.6)],
    31: [('l31_xy.png', None, 'The XY page for lesson 31: XY 1 morphs the tone, XY 2 the space.', 6.6)],
}

TOPICS = [
    ['Oscillators, wavetables and Wave', '1, 5, 19, 24'],
    ['Unison, detune and stereo width', '3, 9, 13'],
    ['Filters and filter envelopes', '1, 2, 3, 14'],
    ['Filter models (Diode, Bite, Formant, band-pass, Phaser)', '2, 9, 10, 12, 30'],
    ['FM', '6, 10, 16, 22'],
    ['Physical modelling (EXC, RES, COMB)', '16, 17, 18, 20, 29'],
    ['Noise', '20, 21, 25, 26, 27'],
    ['Lanes, lane inputs and layering', '4, 7, 9, 15, 20'],
    ['Distortion and shaping', '7, 9, 12, 15, 21, 28'],
    ['Ring modulation', '23, 30'],
    ['LFOs (free, synced, random, sample-and-hold)', '5, 10, 13, 21, 23, 27'],
    ['MSEGs', '19, 21, 24, 26'],
    ['Mappers and step sequencing', '11, 28'],
    ['The arpeggiator', '11, 14, 22'],
    ['The matrix and Via', '2, 5, 6, 8'],
    ['Macros', '6, then every lesson'],
    ['Delay, reverb and aux buses', '2, 3, 8, 14, 24'],
    ['TextureVerb', '22, 25, 30'],
    ['Mixing: EQ, high-pass, compression', '7, 13, 20'],
    ['XY pads', '31'],
    ['Haunt, Mutate and Breed', '30, 32'],
]

# ------------------------------------------------------------------ chapter intro
s.append(PageBreak())
s.append(P('13. The Sound Design Course', 'h1'))
s.append(P('Thirty-two lessons that take you from a single oscillator to granular clouds, physical models and self-playing '
           'textures. Every lesson builds a finished, playable sound step by step, gives every value, explains why each step '
           'matters, and ends with ideas to take it further. Each finished sound is also a preset in the <b>Recipes</b> '
           'category of the browser, so you can compare your version with it at any time.', 'lead'))
s.append(P('How the lessons work', 'h2'))
s += bullets([
    '<b>Start from INIT.</b> Every lesson begins by pressing INIT in the header, so each value given is a change from INIT. '
    'INIT is OSC 1 (a sine, Classic table) in lane 1, slot 1, feeding VCF 1 (Ladder, LP 24) in slot 2, with REVERB 1 '
    'waiting on Aux 1 and DELAY 1 on Aux 2.',
    '<b>Type exact values.</b> Double-click the number under any knob, type the value and press Enter. Frequencies accept '
    '"1.2k"; percentages are typed as plain numbers ("57" for 57%).',
    '<b>Opening modules.</b> Click a module in the grid to edit it. Click an empty slot to place a module; right-click a '
    'filled slot to replace it. Modulators (ENV, LFO, MSEG, MAP, MATH) and the MATRIX are chosen in the modulation rack '
    'at the bottom right; effects are on the EFFECTS page.',
    '<b>Modulation amounts</b> are a share of the target knob\'s whole range: +100% sweeps it end to end. For pitch, '
    '+12.5% of the 96-semitone Tune range is one octave and +1% is about one semitone.',
    '<b>Compare with the finished preset.</b> Build your version in A, click B in the toolbar, load the lesson\'s preset '
    'from Recipes, and switch between A and B. The last step of every lesson sets Master to the level the preset uses.',
    '<b>Do Part 1 in order.</b> After that, pick lessons in any order: each says what it teaches.'])
s.append(P('Where to learn what', 'h2'))
s += table([['Topic', 'Lessons']] + TOPICS, [4.6 * inch, 2.4 * inch])

# ------------------------------------------------------------------ lessons
part = None
for L in course:
    if L['part'] != part:
        part = L['part']
        s.append(PageBreak())
        s.append(P(part, 'part'))
        s.append(P(PART_INTRO[part], 'lead'))
        rows = [['Lesson', 'You will make']]
        for M in course:
            if M['part'] == part:
                rows.append([f"{M['num']}. {M['name']}", M['title']])
        s += table(rows, [2.3 * inch, 4.7 * inch])
    s.append(PageBreak())
    s.append(P(f"Lesson {L['num']}: {L['name']}", 'h1'))
    s.append(P(L['title'], 'lsub'))
    s.append(P(L['goal'], 'lead'))
    info = ('<b>You will learn:</b> ' + '; '.join(L['learn']) + '.<br/><b>Finished preset:</b> Recipes &gt; ' + L['preset']
            + '<br/><b>The finished grid:</b> ' + ' &nbsp;|&nbsp; '.join(L['grid']))
    s += tipbox('LESSON ' + str(L['num']), info)
    for n, st in enumerate(L['steps'], 1):
        s.append(P(f"<b>{n}. {st['lead']}</b> " + ' '.join(st['parts']), 'lstep'))
        if st.get('why'):
            s.append(P(st['why'], 'why'))
        if st.get('tip'):
            s += tipbox('TIP', st['tip'], PALE_AMBER, AMBER)
    if L.get('arp'):
        rows = [['Step', 'On', 'Trans', 'Velocity', 'Gate']]
        for k, on, tr, vel, g in L['arp']:
            rows.append([str(k), 'On' if on else 'Off (rest)', tr if on else '-', vel if on else '-', g if on else '-'])
        s += small_table(rows, [0.7 * inch, 1.2 * inch, 1.0 * inch, 1.0 * inch, 1.0 * inch])
    for name, box, cap, w in SHOTS.get(L['num'], []):
        if box:
            name = crop(name, box, name.replace('.png', '_crop.png'))
        s.append(CondPageBreak(3.0 * inch))
        s += img(name, width=w * inch, caption=cap)
    if L.get('macros'):
        rows = [['Control', 'What it does']]
        for k in sorted(L['macros']):
            role, _, what = L['macros'][k].partition(': ')
            rows.append([f'Ctrl {k}', f'<b>{role}</b>: {what}' if what else role])
        s.append(CondPageBreak(1.4 * inch))
        s += small_table(rows, [1.0 * inch, 6.0 * inch])
    if L.get('play'):
        s += tipbox('PLAY IT', L['play'], PALE_AMBER, AMBER)
    if L.get('further'):
        s.append(P('Take it further', 'h2'))
        s += bullets(L['further'])

# ------------------------------------------------------------------ lesson 32
s.append(PageBreak())
s.append(P('Part 5: Make It Yours', 'part'))
s.append(P('Lesson 32: Mutate, Breed and Haunt', 'h1'))
s.append(P('Turning one good sound into a family of them', 'lsub'))
s.append(P('The fastest way to find new sounds is to start from one you already like and let Manticore propose relatives. '
           'This lesson is a workflow rather than a patch: use any lesson\'s result, or any factory preset.', 'lead'))
wf = [
    ('Pick a parent.', 'Load a sound you like, for example your Rampart Pad from lesson 13. Save it first, so you can always '
     'return to it.'),
    ('Decide what must not change.', 'Close the padlocks on whatever already works. For a pad whose movement and effects are '
     'right, close <b>Layout</b> (on the Generator Grid), <b>Modulators</b> and <b>Effects</b>. Now Mutate and Breed can only '
     'touch the oscillator, filter and lane settings.'),
    ('Mutate gently.', 'Set <b>Strength</b> to about 20% and press <b>MUTATE</b> four or five times, listening to each '
     'result. Each press is a new, level-matched variation of the original (the name gains a marker such as ~3). If you go '
     'too far, press <b>UNDO</b>.'),
    ('Keep two candidates.', 'When you hear one you like, press <b>A &gt; B</b> to copy it into B. Click A and keep '
     'mutating. Now A and B hold two different relatives.'),
    ('Breed them.', 'Press <b>BREED</b>. The child takes some lanes, modulators and effects from each parent and blends the '
     'values they share. Breed again for another child; the other parent stays in its slot.'),
    ('Breed with your favourites.', 'Star five or six sounds you love in the browser (the Recipes presets are a good start). '
     'Then press the BREED button with the star: Manticore picks one of them at random and crosses it with the current '
     'sound. Press it repeatedly for an endless supply of related sounds.'),
    ('Vary one module.', 'Open a single module, such as LFO 1 or REVERB 1, and press the <b>MUTATE</b> button at the top '
     'right of its editor. Only that module changes, which is the quickest way to try new movement or a new space.'),
    ('Haunt and capture.', 'Press <b>HAUNT</b> with Depth around 40% and let the sound drift while you play. When it lands '
     'somewhere special, press <b>CAPTURE</b>: the drifted settings become the real ones and Haunt turns off.'),
    ('Save the keepers.', 'Press <b>SAVE</b>, name the sound, give it a category, genre tags and a description of what the '
     'four Ctrl knobs do. It appears in the User category and can be starred like any preset.'),
]
for n, (lead, text) in enumerate(wf, 1):
    s.append(P(f'<b>{n}. {lead}</b> {text}', 'lstep'))
s += tipbox('A HABIT WORTH FORMING', 'Mutate is best for refining, Breed for exploring and Haunt for discovering movement '
            'you would never have programmed. Whenever a lesson\'s sound is finished, spend two minutes mutating and breeding '
            'it before you move on: you will learn what each control does by hearing it change.', PALE_AMBER, AMBER)
