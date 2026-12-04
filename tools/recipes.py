"""The Sound Design Course: 31 lessons, each built from INIT. Every value set here goes into both the lesson's
Recipes preset and the manual text (see recipelib.py). Run build_recipes.py to produce both."""
from recipelib import Lesson

P1 = 'Part 1: Foundations'
P2 = 'Part 2: Rock, Metal and Prog'
P3 = 'Part 3: Film and Fantasy'
P4 = 'Part 4: Ambient and Sound Design'

SAW, TRI, SQUARE = 4 / 7, 2 / 7, 1.0


def chord_aud(notes, length=7.0, hold=4.0, vel=100):
    return {'len': length, 'notes': [[0.0, n, hold, vel] for n in notes]}


def line_aud(notes, step=0.25, dur=0.22, vel=100, start=0.0, tail=2.0):
    return {'len': start + step * len(notes) + tail, 'notes': [[start + k * step, n, dur, vel] for k, n in enumerate(notes)]}


LESSONS = []


def lesson(*a, **k):
    L = Lesson(*a, **k)
    LESSONS.append(L)
    return L


# =====================================================================================================================
# PART 1: FOUNDATIONS
# =====================================================================================================================
L = lesson(1, 'First Saw Bass', P1, ['Rock', 'Prog'], 'Your first sound: oscillator, filter and amp envelope',
           'A round, punchy saw bass built from nothing, and a tour of the three controls every sound depends on.',
           ['How the grid works and how to place, move and open modules',
            'The Classic table and the Wave knob', 'Tune, Cutoff, Reso and Keytrack', 'ENV 1, the amp envelope',
            'Typing exact values'],
           aud=line_aud([48, 48, 55, 48, 60, 48, 53, 55], step=0.3, dur=0.24))
L.blurb = 'A round, punchy saw bass with a clean sine sub.'
with L.step('Start from a blank page.') as s:
    s.text('Press <b>INIT</b> in the header. You now have the simplest patch: OSC 1 in lane 1, slot 1, flowing down into VCF 1 '
           'in slot 2. Play a few notes. It is a pure sine wave, softened a little by the filter.')
    s.explain('Every lesson in this course starts here, so the values you type are always changes from INIT. If you get lost, '
              'press INIT and start the lesson again, or load the finished preset from the Recipes category to compare.')
with L.step('Turn the sine into a saw.') as s:
    s.text('Click <b>OSC 1</b> in the grid to open it in the editor.')
    s.set('osc1', wave=SAW)
    s.explain('The Classic table holds the four analogue waveforms: sine at 0%, triangle at 29%, saw at 57% and square at 100%, '
              'with blends in between. The saw contains every harmonic, which gives the filter plenty to work with. To type an '
              'exact value, double-click the number under a knob, type it and press Enter.')
with L.step('Drop it into the bass register.') as s:
    s.set('osc1', tune=-12)
    s.explain('Tune moves the oscillator in semitones; -12 is one octave down. Fine (in cents) is for small detuning.')
with L.step('Shape the tone with the filter.') as s:
    s.text('Click <b>VCF 1</b> in the grid.')
    s.set('vcf1', cutoff=650, reso=0.25, keytrack=0.4)
    s.explain('Cutoff sets where the low-pass filter starts removing harmonics: lower is darker. Reso adds a peak at the cutoff, '
              'which gives the note its vocal "bwow". Keytrack lets the cutoff follow the keyboard so high notes do not turn dull: '
              'at 40% the filter opens a little less than one octave for every octave you play.')
with L.step('Make it punch with the amp envelope.') as s:
    s.text('In the modulation rack at the bottom right, choose <b>ENV</b> on the left and <b>1</b> on the right.')
    s.set('env1', attack=0.002, decay=0.45, sustain=0.55, release=0.12)
    s.explain('ENV 1 always controls the volume of the whole voice. A fast attack makes it start instantly, the decay and a '
              'sustain below 100% give each note a natural accent, and a short release keeps riffs tight.')
with L.step('Make room for a sub oscillator.') as s:
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'OSC 2')
    s.explain('A module can sit in only one slot. Choosing VCF 1 for slot 3 moves it down, which frees slot 2. Everything above '
              'the filter in a lane is filtered, so OSC 2 joins OSC 1 before VCF 1.')
with L.step('Tune the sub.') as s:
    s.text('Click <b>OSC 2</b>. It starts as a sine, which is exactly what a sub needs.')
    s.set('osc2', tune=-12, vol=0.55)
    s.explain('A clean sine at the same pitch as the saw makes the fundamental solid without adding buzz. Play low notes and '
              'turn the OSC 2 Volume up and down to hear the floor of the sound move.')
L.playing('Play single-note lines between C2 and C4 (with Tune at -12 they sound an octave lower). Try the Cutoff knob while you play: it is the most expressive control on '
          'any subtractive synth. Save the result with SAVE in the header if you like it.')
L.more('Change OSC 1 Wave to 100% for a hollow square-wave bass, or 80% for a blend of saw and square.',
       'Raise VCF 1 Reso to 60% and lower the Cutoff to 300 Hz for a rubbery, resonant bass.',
       'Set ENV 1 Sustain to 0% and Decay to 0.25 s for a plucked bass that only speaks on the attack.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(2, 'Squelch Bass', P1, ['Prog', 'Rock'], 'The filter envelope, the matrix and Via',
           'A squelchy, resonant acid bass whose filter snaps open on every note, harder when you play harder, with gliding '
           'legato notes.',
           ['ENV 2 as a filter envelope', 'Modulate with, and reading the MATRIX', 'Using Via to make velocity control a routing',
            'Legato voice mode and glide', 'Sending to the delay on an aux bus'],
           aud={'len': 5.5, 'notes': [[0.0, 48, 0.2, 110], [0.25, 48, 0.2, 60], [0.5, 60, 0.3, 120], [0.75, 51, 0.2, 70],
                                      [1.0, 48, 0.45, 100], [1.4, 55, 0.2, 127], [1.65, 53, 0.2, 60], [1.9, 48, 0.3, 90]]})
L.blurb = 'A squelchy acid bass: a resonant Diode filter snapped open by ENV 2, with velocity accents and legato glide.'
with L.step('Start with a saw an octave down.') as s:
    s.text('Press <b>INIT</b>, then open OSC 1.')
    s.set('osc1', wave=SAW, tune=-12)
with L.step('Choose a squelchy filter and close it.') as s:
    s.set('vcf1', model='Diode', cutoff=260, reso=0.72, drive=0.2)
    s.explain('The Diode ladder has a rubbery, slightly gritty resonance, the sound of classic acid lines. With the cutoff this '
              'low the bass is muffled: the envelope in the next step will open it on every note.')
with L.step('Set up ENV 2 as a filter envelope.') as s:
    s.text('In the modulation rack, open <b>ENV 2</b>.')
    s.set('env2', attack=0.001, decay=0.22, sustain=0.0, release=0.1, velocity=0.0)
    s.explain('ENV 2 does nothing until you route it somewhere. This shape jumps to full at the start of the note and falls '
              'to nothing in about a fifth of a second.')
with L.step('Route ENV 2 to the cutoff.') as s:
    s.mod('Env 2', 'VCF 1 Cutoff', 0.38)
    s.explain('Right-clicking a knob is the fastest way to modulate anything: Manticore fills the next free slot in the matrix '
              '(open MATRIX in the modulation rack to see it) at 25%, and an amber arc around the knob shows the sweep. The amount '
              'is a share of the knob\'s whole range, so +38% opens this filter from 260 Hz to about 5 kHz at the peak.')
with L.step('Add velocity accents with Via.') as s:
    s.mod('Env 2', 'VCF 1 Cutoff', 0.22, via='Velocity')
    s.explain('Via multiplies a routing by a second source. This second ENV 2 routing only opens the filter further when you '
              'play hard, so accented notes squelch and soft notes stay round. Via is how you make one source control the '
              'depth of another everywhere in Manticore.')
with L.step('Tighten the amp envelope.') as s:
    s.set('env1', attack=0.001, decay=0.3, sustain=0.7, release=0.08)
with L.step('Play it like a bass: one note at a time, sliding.') as s:
    s.text('On the SYNTH page, find the <b>Voice &amp; Output</b> panel under the macros.')
    s.set(None, vmode='Legato', glide=0.06, glidemode='Legato Only')
    s.explain('Legato plays one note at a time and does not restart the envelopes when notes overlap, so overlapping notes '
              'slide (glide) into each other without a new squelch. Lift between notes to retrigger.')
with L.step('Add a dotted-eighth delay on an aux bus.') as s:
    s.text('INIT already has DELAY 1 on Aux 2. Open the EFFECTS page and click <b>DELAY 1</b>.')
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/8.', divr='1/8.', feedback=0.35, highcut=4500, mix=1.0)
    s.lane(1, send2=0.18)
    s.explain('Effects on an aux bus should be 100% wet: the lane send decides how much of the dry sound reaches them, and '
              'the dry sound reaches the Main bus as usual. The send is on the lane mixer under the grid (or the Lane Sends '
              'panel on the EFFECTS page).')
L.playing('Program sixteenth-note lines around C3 with a mix of soft and hard velocities, and overlap some notes to hear the '
          'slides. Ride the VCF 1 Cutoff and Reso while it plays.')
L.more('Change the filter Model to Ladder for a rounder squelch, or Sallen-Key for a screaming one.',
       'Set OSC 1 Wave to 100% (square) for the other classic acid tone.',
       'Add a second, faster ENV 3 to OSC 1 Tune at -2% for a tiny pitch dip on every attack.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(3, 'Oathsworn Brass', P1, ['Cinematic', 'Prog'], 'Unison, a slow filter envelope and space',
           'A wide synth-brass section that swells into each chord, with a pitch "blat" on the attack and a hall around it.',
           ['Unison voices, Detune and Width', 'A slow filter envelope for swells', 'A tiny pitch envelope for realism',
            'The reverb on Aux 1'],
           aud=chord_aud([48, 52, 55, 60], length=6.0, hold=3.0, vel=100))
L.blurb = 'Wide synth brass that swells into each chord, with a pitch blat on the attack.'
with L.step('A thick saw.') as s:
    s.text('INIT, then open OSC 1.')
    s.set('osc1', wave=SAW, univoices=5, unidetune=0.18, uniwidth=0.7)
    s.explain('Unison stacks up to 16 copies of the oscillator, each slightly detuned and spread across the stereo field. '
              'Five copies at 18% detune sound like a small section rather than one instrument.')
with L.step('Set the filter.') as s:
    s.set('vcf1', cutoff=700, reso=0.15, keytrack=0.6)
with L.step('A slow, swelling filter envelope.') as s:
    s.set('env2', attack=0.12, decay=0.9, sustain=0.45, release=0.4, velocity=0.6)
    s.mod('Env 2', 'VCF 1 Cutoff', 0.32)
    s.explain('Brass gets brighter as the player blows into the note. The 120 ms attack makes the filter bloom open, then it '
              'settles. ENV 2 Velocity at 60% makes louder playing brighter too, just like a real horn.')
with L.step('The amp envelope.') as s:
    s.set('env1', attack=0.05, decay=1.0, sustain=0.85, release=0.35)
with L.step('Add the brass "blat".') as s:
    s.set('env3', attack=0.0005, decay=0.08, sustain=0.0, release=0.05, velocity=0.0)
    s.mod('Env 3', 'OSC 1 Tune', -0.02)
    s.explain('Players lip up into a note. A very short envelope pulling the pitch down by about 2 semitones at the very '
              'start reads as that blat. Keep it subtle: you should feel it more than hear it.')
with L.step('Put it in a hall.') as s:
    s.text('On the EFFECTS page, open <b>REVERB 1</b> (already on Aux 1).')
    s.set('reverb1', model='Classic', size=0.55, decay=2.2, predelay=25, mix=1.0)
    s.lane(1, send1=0.25)
    s.explain('Pre-delay keeps the first 25 ms of each note dry, so the attack stays clear before the room answers.')
L.playing('Play chords in the middle of the keyboard with a firm touch. Short, stabbed chords show off the blat; held chords '
          'show the swell.')
L.more('Raise ENV 2 Attack to 0.4 s for slow, cinematic horn swells.', 'Add OSC 2 with the Brass Swell table an octave down '
       'at 40% volume for weight.', 'Lower Unison to 1 for a solo trumpet line.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(4, 'Silver Strings', P1, ['Cinematic', 'Ambient'], 'Stacking oscillators and routing lanes',
           'A lush string-machine ensemble: two detuned oscillators mixed in one lane and processed by two other lanes in '
           'different ways, through a chorus.',
           ['Stacking oscillators in one lane', 'Lane inputs: processing one lane in two others', 'Silencing a feeder lane',
            'The Main effects bus and the chorus'],
           aud=chord_aud([53, 57, 60, 65], length=7.0, hold=4.0, vel=90))
L.blurb = 'A lush string-machine ensemble processed in two lanes and chorused.'
with L.step('Two detuned saws an octave apart.') as s:
    s.text('INIT. Open OSC 1.')
    s.set('osc1', wave=SAW, univoices=3, unidetune=0.12)
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', wave=SAW, tune=12, fine=7, vol=0.45)
    s.explain('Choosing OSC 2 for slot 2 replaces VCF 1 there; VCF 1 goes back to the pool, ready to use elsewhere. Lane 1 '
              'is now just the raw oscillators. The +7 cent offset keeps the octave from locking into one tone.')
with L.step('Feed lane 1 into lane 2 and filter it warm.') as s:
    s.lane(2, **{'in': 'Lane 1'})
    s.slot(2, 1, 'VCF 1')
    s.set('vcf1', model='SVF', response='LP 12', cutoff=1800, reso=0.1, keytrack=0.5)
    s.explain('The Input box above each lane brings in the output of a lane to its left. Lane 2 now hears lane 1 and runs it '
              'through a gentle 12 dB low-pass: the warm body of the strings.')
with L.step('Feed lane 1 into lane 3 too, for the bite of the bow.') as s:
    s.lane(3, **{'in': 'Lane 1'})
    s.slot(3, 1, 'VCF 2')
    s.set('vcf2', model='SVF', response='BP 12', cutoff=2800, reso=0.3, keytrack=0.3)
    s.lane(3, vol=-9.0)
    s.explain('A band-pass keeps only a band around 2.8 kHz, the rosin-and-string zone. Mixed 9 dB under the body, it adds '
              'definition without harshness.')
with L.step('Silence the feeder lane.') as s:
    s.lane(1, vol=-60.0)
    s.explain('Lane 1 would otherwise be heard raw as well. At -inf it still feeds lanes 2 and 3, because lane inputs are '
              'taken before the lane volume.')
with L.step('A string-section envelope.') as s:
    s.set('env1', attack=0.35, decay=1.0, sustain=1.0, release=0.9)
with L.step('Chorus on the Main bus.') as s:
    s.fx(1, 1, 'MODFX 1')
    s.set('modfx1', mode='Chorus', rate=0.35, depth=0.6, voices=6, character='Analog', mix=0.45)
    s.explain('The Main bus processes the whole mix after the lanes. A slow six-voice chorus is what turned 1970s string '
              'machines into an ensemble.')
with L.step('A touch of hall.') as s:
    s.set('reverb1', model='Classic', size=0.7, decay=3.0, mix=1.0)
    s.lane(2, send1=0.2)
    s.lane(3, send1=0.2)
L.playing('Play slow, wide chords and let them overlap. The longer you hold, the more the chorus moves.')
L.more('Raise lane 3 to -3 dB and the VCF 2 cutoff to 4 kHz for brighter, closer strings.',
       'Add a slow LFO to VCF 1 Cutoff (+8%) for a breathing section.', 'Set OSC 2 Tune to -12 for a darker cello-and-viola blend.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(5, 'Pulse Keys', P1, ['Prog', 'Rock'], 'LFOs, pulse-width modulation and vibrato on the mod wheel',
           'Warm, shimmering polysynth keys: a pulse wave whose width is swept by an LFO, with vibrato you fade in with the '
           'mod wheel.',
           ['LFO wave, rate and mode', 'Pulse-width modulation with the Pulse Width table', 'Vibrato with Delay and Fade In',
            'Via Mod Wheel for performance control', 'Amp velocity'],
           aud={'len': 7.0, 'mw': 0.8, 'notes': [[0, 60, 1.5, 100], [0, 64, 1.5, 80], [0, 67, 1.5, 90], [1.6, 62, 2.4, 110],
                                                  [1.6, 65, 2.4, 70], [1.6, 69, 2.4, 90]]})
L.blurb = 'Warm, shimmering pulse-wave keys with PWM and mod-wheel vibrato.'
with L.step('Choose the pulse table.') as s:
    s.text('INIT, then open OSC 1.')
    s.set('osc1', table='Pulse Width', wave=0.2)
    s.explain('The Pulse Width table starts at a square wave and narrows to a thin pulse as Wave rises. Narrower pulses sound '
              'thinner and more nasal.')
with L.step('Sweep the width with LFO 1.') as s:
    s.text('In the modulation rack open <b>LFO 1</b>.')
    s.set('lfo1', wave='Triangle', rate=0.7, mode='Free')
    s.mod('LFO 1', 'OSC 1 Wave', 0.25)
    s.explain('A slowly changing pulse width is the shimmer of classic polysynths. Free mode gives every voice its own LFO '
              'that never restarts, so the notes of a chord shimmer independently.')
with L.step('Filter it like keys.') as s:
    s.set('vcf1', cutoff=1600, reso=0.1)
    s.set('env2', attack=0.001, decay=0.8, sustain=0.3, release=0.4)
    s.mod('Env 2', 'VCF 1 Cutoff', 0.2)
with L.step('A keyboard amp envelope that follows your touch.') as s:
    s.set('env1', attack=0.002, decay=2.5, sustain=0.35, release=0.4, velocity=0.7)
    s.explain('ENV 1 Velocity at 70% makes soft notes quieter, so you can play dynamically.')
with L.step('Vibrato that waits, then blooms, on the mod wheel.') as s:
    s.text('Open <b>LFO 2</b>.')
    s.set('lfo2', wave='Sine', rate=5.5, delay=0.3, fade=0.8)
    s.mod('LFO 2', 'OSC 1 Tune', 0.004, via='Mod Wheel')
    s.explain('Delay holds the vibrato off for 0.3 s after each note starts and Fade In brings it in over 0.8 s, which is how '
              'a singer or string player does it. Via Mod Wheel means the wheel sets the depth: at 0 there is no vibrato. '
              'An amount of +0.4% of the 96-semitone Tune range is about 0.4 semitones at full wheel.')
with L.step('A little chorus.') as s:
    s.fx(1, 1, 'MODFX 1')
    s.set('modfx1', mode='Chorus', rate=0.5, depth=0.4, mix=0.35)
L.playing('Play chords in the middle register. Push the mod wheel up on held notes to bring in the vibrato.')
L.more('Set LFO 1 Rate to 4 Hz for a fast, watery shimmer.', 'Change LFO 1 Mode to Retrig so every note starts its sweep '
       'from the same point.', 'Raise ENV 1 Sustain to 80% and Attack to 0.3 s for a pad.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(6, 'Glasswork EP', P1, ['Prog', 'Rock'], 'FM basics and the four macros',
           'A glassy electric piano made with two FM modules, then given the four performance controls every factory '
           'preset shares.',
           ['The FM module: Ratio and Depth', 'Velocity to FM depth for touch-sensitive brightness', 'Key Scale on an envelope',
            'Mapping Ctrl A-D: Tone, Motion, Space and Grit', 'Using Via with a macro'],
           aud={'len': 6.0, 'notes': [[0, 48, 1.2, 70], [0.4, 60, 1.0, 110], [0.4, 64, 1.0, 90], [1.6, 67, 1.5, 127],
                                      [1.6, 72, 1.5, 100], [3.2, 76, 1.0, 60]]})
L.blurb = 'A glassy FM electric piano with touch-sensitive bark and tine.'
with L.step('Replace the oscillator with an FM module.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'FM 1')
    s.set('fm1', ratio=1.0, depth=0.18)
    s.explain('FM 1 is a sine carrier whose phase is bent by a sine modulator at Ratio times its frequency. Ratio 1 with a '
              'low Depth gives the warm, slightly hollow body of an electric piano. More Depth means more harmonics.')
with L.step('Make the bark follow your touch.') as s:
    s.mod('Velocity', 'FM 1 Depth', 0.25)
    s.explain('Hard notes add up to 25% more FM depth, so they get the bright bark of a struck tine, while soft notes stay mellow.')
with L.step('Add the tine with a second FM module.') as s:
    s.slot(1, 2, 'FM 2')
    s.set('fm2', ratio=14.0, depth=0.12, vol=0.0)
    s.set('env3', attack=0.0005, decay=0.15, sustain=0.0, release=0.1, velocity=0.6)
    s.mod('Env 3', 'FM 2 Volume', 0.35)
    s.explain('Ratio 14 gives a high, metallic partial. Its volume starts at 0 and ENV 3 lets it ping for only 150 ms: the '
              '"tink" of the tine hitting the pickup. FM 2 replaces VCF 1 in slot 2, so put the filter back below it next.')
with L.step('Put the filter back underneath.') as s:
    s.slot(1, 3, 'VCF 1')
    s.set('vcf1', cutoff=5000, reso=0.1, keytrack=0.5)
with L.step('A piano envelope that shortens up the keyboard.') as s:
    s.set('env1', attack=0.001, decay=3.5, sustain=0.0, release=0.5, keyscale=0.4, velocity=0.6)
    s.explain('Real piano notes ring for less time the higher they are. Key Scale at +40% shortens the envelope on high '
              'notes. Sustain at 0% lets every note decay naturally even if you hold the key.')
with L.step('Ctrl A, Tone: brightness.') as s:
    s.text('Find the four Ctrl knobs on the SYNTH page. Right-click a target and choose Modulate with &gt; Performance &gt; '
           'Macro A, then set the Amount in the MATRIX.')
    s.macro('A', 'Tone: brightness and bark', ('VCF 1 Cutoff', 0.3), ('FM 1 Depth', 0.15))
with L.step('Ctrl B, Motion: tremolo faded in by the macro.') as s:
    s.set('lfo1', wave='Sine', rate=4.5)
    s.mod('LFO 1', 'FM 1 Volume', -0.3, via='Macro B')
    s.L.macros['B'] = 'Motion: tremolo depth'
    s.explain('Here the macro is the Via, not the source: LFO 1 does the moving and Ctrl B decides how much. This is how '
              'to put any LFO on a performance knob.')
with L.step('Ctrl C, Space: reverb send.') as s:
    s.set('reverb1', model='Classic', size=0.5, decay=1.8, mix=1.0)
    s.macro('C', 'Space: room', ('Lane 1 Send Aux 1', 0.35))
with L.step('Ctrl D, Grit: an amp you can push.') as s:
    s.slot(1, 4, 'SHAPE 1')
    s.set('shape1', mode='Tube', drive=0.45, mix=0.0)
    s.macro('D', 'Grit: tube drive', ('SHAPE 1 Mix', 0.7))
    s.explain('SHAPE 1 sits at the bottom of the lane with Mix at 0, so it is silent until Ctrl D fades the overdriven signal in.')
L.playing('Play with a wide range of velocities. Turn Ctrl B up for a stage-piano tremolo and Ctrl D for a driven, gritty tone. '
          'From now on every lesson ends with these four controls, so your hands learn them once.')
L.more('Set FM 1 Ratio to 2 for a hollower, more bell-like piano.', 'Raise FM 2 Depth to 25% for a harder tine.',
       'Map Ctrl A to the XY pad too (right-click VCF 1 Cutoff &gt; Assign to XY pad) and play brightness with the mouse.')

# =====================================================================================================================
# PART 2: ROCK, METAL AND PROG
# =====================================================================================================================
L = lesson(7, 'Forgeheart Bass', P2, ['Rock', 'Metal', 'Prog'], 'A riff bass that sits under distorted guitars',
           'A gritty, tight bass for heavy riffs: the top end is distorted and carved to leave room for guitars, while a '
           'clean sine sub in its own lane keeps the low end solid.',
           ['Parallel processing: distorted top, clean sub', 'The SHAPE module before a filter', 'Carving with the voice EQ',
            'A compressor on the Main bus'],
           aud=line_aud([40, 40, 40, 43, 40, 40, 46, 45, 40, 40, 52, 40], step=0.2, dur=0.17, vel=115))
L.blurb = 'A gritty riff bass for heavy guitars: distorted top, clean sine sub, carved mids.'
with L.step('The saw that will be distorted.') as s:
    s.text('INIT. Open OSC 1.')
    s.set('osc1', wave=SAW, tune=-12, univoices=2, unidetune=0.08, uniwidth=0.0)
    s.explain('Two unison voices with Width at 0% thicken the tone but keep it mono. Bass should stay in the centre.')
with L.step('Distort it before the filter.') as s:
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'SHAPE 1')
    s.set('shape1', mode='Tube', drive=0.55, tone=0.6, out=-4.0)
    s.explain('Distorting before the filter, like a pedal into an amp, means the filter can tame the fizz the drive creates. '
              'Output trims the level back so the extra loudness does not fool your ears.')
with L.step('Filter and pick attack.') as s:
    s.set('vcf1', cutoff=1600, reso=0.2, keytrack=0.5)
    s.set('env2', attack=0.0005, decay=0.12, sustain=0.0, release=0.05, velocity=0.5)
    s.mod('Env 2', 'VCF 1 Cutoff', 0.18)
    s.explain('A very short filter blip on each note works like a pick attack, so palm-muted eighths stay articulate.')
with L.step('Carve space for the guitars.') as s:
    s.slot(1, 4, 'EQ 1')
    s.set('eq1', lowfreq=150, lowgain=-6.0, midfreq=450, midgain=-4.0, midq=1.2, highfreq=5000, highgain=-3.0)
    s.explain('The low shelf hands the deep end to the clean sub. The cut at 450 Hz removes the boxy zone that clashes with '
              'rhythm guitars, and the gentle top cut leaves 3 to 5 kHz to the guitars\' bite.')
with L.step('A clean sub in its own lane.') as s:
    s.slot(2, 1, 'OSC 2')
    s.set('osc2', tune=-12, vol=0.6)
    s.lane(2, vol=-4.0)
    s.explain('Lane 2 holds only a pure sine at the bass pitch. Distortion never touches it, so the low end stays tight and '
              'in tune however hard lane 1 is driven.')
with L.step('Tight amp envelope and mono legato.') as s:
    s.set('env1', attack=0.001, decay=0.6, sustain=0.8, release=0.08)
    s.set(None, vmode='Legato', glide=0.03, glidemode='Legato Only')
with L.step('Glue it with a compressor.') as s:
    s.fx(1, 1, 'COMP 1')
    s.set('comp1', threshold=-20.0, ratio=4.0, attack=8.0, release=120.0, makeup=3.0)
    s.explain('An 8 ms attack lets the pick transient through before the compressor clamps down, then it evens out the '
              'sustain so every note of the riff sits at the same level.')
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.35))
    s.set('lfo1', wave='Sine', sync=True, div='1/8', mode='Retrig')
    s.mod('LFO 1', 'VCF 1 Cutoff', 0.2, via='Macro B')
    s.L.macros['B'] = 'Motion: eighth-note filter wobble'
    s.macro('C', 'Space: room', ('Lane 1 Send Aux 1', 0.15))
    s.set('reverb1', model='Classic', size=0.35, decay=1.0, mix=1.0)
    s.macro('D', 'Grit: drive', ('SHAPE 1 Drive', 0.4))
L.playing('With Tune at -12, the E2 key sounds the low E of a bass guitar (E1), so play riffs from E2 upward. For drop D '
          'or drop C, play the lower keys rather than retuning the patch, so the sub follows.')
L.more('Change SHAPE 1 Mode to Hard Clip for a more aggressive, fuzz-like bass.',
       'Raise lane 2 to 0 dB for modern metal, where the sub carries the weight.',
       'Set EQ 1 Mid Freq to 1.2 kHz and Mid to +3 dB for a growl that cuts through dense mixes.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(8, 'Tearing Sky Lead', P2, ['Rock', 'Prog', 'Metal'], 'Hard sync, whammy bends and delayed vibrato',
           'A screaming hard-sync lead in the classic prog tradition: each note tears open and settles, bends go a whole '
           'octave like a whammy bar, and vibrato blooms on held notes.',
           ['The Sync wave FX and its envelope sweep', 'Legato glide for guitar-like slides', 'Pitch-bend range',
            'A rhythmic sync sweep on a macro via a synced LFO', 'Ping-pong delay'],
           aud={'len': 6.0, 'mw': 0.7, 'notes': [[0, 72, 0.5, 110], [0.45, 74, 0.4, 100], [0.85, 76, 1.6, 120], [2.6, 79, 1.8, 100]]})
L.blurb = 'A screaming hard-sync lead with octave bends and blooming vibrato.'
with L.step('A synced saw.') as s:
    s.text('INIT. Open OSC 1.')
    s.set('osc1', wave=SAW, fx1='Sync', fx1amt=0.35)
    s.explain('Hard sync restarts the waveform faster than the note, which adds a strong, vocal formant that moves when the '
              'amount changes. The pitch stays put; only the tone changes.')
with L.step('Make each note tear open.') as s:
    s.set('env3', attack=0.001, decay=0.6, sustain=0.2, release=0.3, velocity=0.4)
    s.mod('Env 3', 'OSC 1 FX 1 Amt', 0.4)
    s.explain('ENV 3 pushes the sync amount up at the start of every note and lets it fall back: the "neeyow" of a sync lead.')
with L.step('A second saw for body.') as s:
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', wave=SAW, fine=8, vol=0.45)
with L.step('Filter with a little drive.') as s:
    s.set('vcf1', cutoff=3500, reso=0.15, drive=0.25, keytrack=0.5)
with L.step('Lead envelope and guitar-style playing.') as s:
    s.set('env1', attack=0.003, decay=0.5, sustain=0.85, release=0.25)
    s.set(None, vmode='Legato', glide=0.05, glidemode='Legato Only', pbup=12, pbdn=12)
    s.explain('Bend +/- at 12 semitones turns the pitch wheel into a whammy bar: a full octave either way.')
with L.step('Delayed vibrato on the mod wheel.') as s:
    s.set('lfo1', wave='Sine', rate=5.6, delay=0.25, fade=0.6)
    s.mods(('LFO 1', 'OSC 1 Tune', 0.005, 'Mod Wheel'), ('LFO 1', 'OSC 2 Tune', 0.005, 'Mod Wheel'))
with L.step('Delay and reverb.') as s:
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/8.', divr='1/4', feedback=0.35, highcut=5000, mix=1.0)
    s.set('reverb1', model='Classic', size=0.6, decay=2.5, mix=1.0)
    s.lane(1, send1=0.15, send2=0.25)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.3))
    s.set('lfo2', wave='Triangle', sync=True, div='1/16')
    s.mod('LFO 2', 'OSC 1 FX 1 Amt', 0.3, via='Macro B')
    s.L.macros['B'] = 'Motion: sixteenth-note sync sweep'
    s.macro('C', 'Space: delay and reverb', ('Lane 1 Send Aux 1', 0.2), ('Lane 1 Send Aux 2', 0.2))
    s.macro('D', 'Grit: filter drive', ('VCF 1 Drive', 0.45))
L.playing('Play it like a guitar solo: overlap notes to slide, bend up to target notes, push the mod wheel on long notes.')
L.more('Set OSC 1 FX 2 to Squash at 30% for a fatter, compressed edge.',
       'Raise ENV 3 Decay to 2 s for a slow, sweeping sync on every note.', 'Turn Ctrl B up while holding a chord for a gated, '
       'rhythmic tear.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(9, 'Dreadnought Lead', P2, ['Metal', 'Rock'], 'A double-tracked metal lead with a whammy macro',
           'A huge, aggressive lead for metal solos: two complete chains, one per side, play the part twice like a '
           'double-tracked guitar, and Ctrl B dives everything an octave like a whammy bar.',
           ['Building two full chains for stereo double-tracking', 'Hard Clip into the Bite filter',
            'An octave-down layer', 'A macro as a whammy bar'],
           aud={'len': 5.0, 'mw': 0.5, 'notes': [[0, 64, 0.35, 120], [0.3, 67, 0.3, 110], [0.6, 69, 1.5, 127], [2.2, 71, 1.5, 110]]})
L.blurb = 'A double-tracked metal lead: two drive chains panned wide, an octave-down layer and a whammy macro.'
with L.step('Left chain: two saws an octave apart.') as s:
    s.text('INIT. Open OSC 1.')
    s.set('osc1', wave=SAW)
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', wave=SAW, tune=-12, vol=0.5)
with L.step('Left chain: clip and filter.') as s:
    s.slot(1, 3, 'SHAPE 1')
    s.set('shape1', mode='Hard Clip', drive=0.5, tone=0.55, out=-6.0)
    s.slot(1, 4, 'VCF 1')
    s.set('vcf1', model='Bite', cutoff=2800, reso=0.3, keytrack=0.4)
    s.lane(1, pan=-0.7)
    s.explain('Hard Clip squares off the waveform like a high-gain amp. The Bite filter is built to be driven: it adds its own '
              'snarl and resonance.')
with L.step('Right chain: the same part played again, slightly different.') as s:
    s.slot(2, 1, 'OSC 3')
    s.set('osc3', wave=SAW, fine=-9)
    s.slot(2, 2, 'OSC 4')
    s.set('osc4', wave=SAW, tune=-12, fine=6, vol=0.5)
    s.slot(2, 3, 'SHAPE 2')
    s.set('shape2', mode='Hard Clip', drive=0.5, tone=0.55, out=-6.0)
    s.slot(2, 4, 'VCF 2')
    s.set('vcf2', model='Bite', cutoff=2800, reso=0.3, keytrack=0.4)
    s.lane(2, pan=0.7)
    s.explain('Guitarists record a lead twice and pan the takes apart. A few cents of difference between the two chains does '
              'the same here: the sides never quite match, so the sound is wide and alive rather than one copy in the middle.')
with L.step('Lead envelope, legato and whammy range.') as s:
    s.set('env1', attack=0.002, decay=0.4, sustain=0.9, release=0.2)
    s.set(None, vmode='Legato', glide=0.04, glidemode='Legato Only', pbup=12, pbdn=12)
with L.step('Vibrato on all four oscillators.') as s:
    s.set('lfo1', wave='Sine', rate=5.8, delay=0.2, fade=0.5)
    s.mods(('LFO 1', 'OSC 1 Tune', 0.005, 'Mod Wheel'), ('LFO 1', 'OSC 2 Tune', 0.005, 'Mod Wheel'),
           ('LFO 1', 'OSC 3 Tune', 0.005, 'Mod Wheel'), ('LFO 1', 'OSC 4 Tune', 0.005, 'Mod Wheel'))
with L.step('Delay and a short room.') as s:
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/4', divr='1/4', feedback=0.3, highcut=4000, mix=1.0)
    s.set('reverb1', model='Classic', size=0.45, decay=1.6, mix=1.0)
    s.lane(1, send1=0.12, send2=0.2)
    s.lane(2, send1=0.12, send2=0.2)
with L.step('Map the controls, including a whammy bar.') as s:
    s.macro('A', 'Tone: filters', ('VCF 1 Cutoff', 0.25), ('VCF 2 Cutoff', 0.25))
    s.macro('B', 'Motion: whammy dive, one octave', ('OSC 1 Tune', -0.125), ('OSC 2 Tune', -0.125), ('OSC 3 Tune', -0.125),
            ('OSC 4 Tune', -0.125))
    s.macro('C', 'Space: delay and room', ('Lane 1 Send Aux 2', 0.2), ('Lane 2 Send Aux 2', 0.2))
    s.macro('D', 'Grit: gain', ('SHAPE 1 Drive', 0.35), ('SHAPE 2 Drive', 0.35))
    s.explain('-12.5% of the 96-semitone Tune range is exactly 12 semitones, so Ctrl B at full dives every oscillator an '
              'octave. Map Ctrl B to an expression pedal or a fader with REAPER\'s parameter learn and it plays like a whammy bar.')
L.playing('Play fast runs and long bent notes in the upper middle of the keyboard. Sweep Ctrl B quickly for dive bombs.')
L.more('Set both filters to Sallen-Key for a nastier, more resonant scream.',
       'Change both OSC 2 and OSC 4 to Tune +12 for an octave-up "harmonizer" layer.', 'Lower the pans to 30% for a narrower, '
       'more focused lead that leaves room for rhythm guitars.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(10, 'Djinn Growl', P2, ['Metal', 'Prog'], 'FM growl bass with a synced wobble',
           'A snarling FM bass for djent and modern prog: a sub-octave modulator and feedback make the growl, a formant '
           'filter makes it talk, and a tempo-synced LFO makes it move.',
           ['FM ratios below 1 and Feedback', 'The Formant filter', 'A tempo-synced LFO', 'An LFO amount on a macro'],
           aud=line_aud([45, 45, 45, 48, 45, 45, 43, 45], step=0.5, dur=0.45, vel=110))
L.blurb = 'A snarling FM growl bass with a talking formant filter and synced wobble.'
with L.step('An FM growl source.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'FM 1')
    s.set('fm1', tune=-12, ratio=0.5, depth=0.55, feedback=0.4)
    s.explain('A modulator at half the carrier frequency adds a sub-octave growl. Feedback lets the modulator modulate itself, '
              'turning its sine towards a saw, which roughens the tone.')
with L.step('Make it talk.') as s:
    s.set('vcf1', model='Formant', cutoff=900, reso=0.5, keytrack=0.0)
    s.explain('The Formant filter imitates the resonances of a vocal tract: moving its cutoff moves through the vowels.')
with L.step('Thicken with a tube stage.') as s:
    s.slot(1, 3, 'SHAPE 1')
    s.set('shape1', mode='Tube', drive=0.6, out=-3.0)
with L.step('A clean sub underneath.') as s:
    s.slot(2, 1, 'OSC 1')
    s.set('osc1', tune=-12, vol=0.55)
    s.lane(2, vol=-8.0)
    s.explain('INIT\'s OSC 1 left the grid when FM 1 replaced it, so it is free to use here: a pure sine an octave down in '
              'lane 2, untouched by the growl and mixed 8 dB under it so it supports rather than masks the snarl.')
with L.step('A synced wobble.') as s:
    s.set('lfo1', wave='Sine', sync=True, div='1/8', mode='Retrig', amount=0.4)
    s.mods(('LFO 1', 'FM 1 Depth', 0.25), ('LFO 1', 'VCF 1 Cutoff', 0.2))
    s.explain('Sync locks the LFO to the host tempo at eighth notes, and Retrig restarts it on each note so the wobble lands '
              'on the beat. LFO Amount scales everything the LFO does; it starts at 40% so Ctrl B can push it further.')
with L.step('Envelope and voice.') as s:
    s.set('env1', attack=0.001, decay=0.4, sustain=0.9, release=0.1)
    s.set(None, vmode='Legato', glide=0.05, glidemode='Legato Only')
with L.step('Keep it even.') as s:
    s.fx(1, 1, 'COMP 1')
    s.set('comp1', threshold=-18.0, ratio=5.0, attack=5.0, release=100.0, makeup=2.0)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: vowel', ('VCF 1 Cutoff', 0.3))
    s.macro('B', 'Motion: wobble depth', ('LFO 1 Amount', 0.6))
    s.set('reverb1', model='Classic', size=0.3, decay=0.9, mix=1.0)
    s.macro('C', 'Space: room', ('Lane 1 Send Aux 1', 0.15))
    s.macro('D', 'Grit: growl', ('FM 1 Feedback', 0.4), ('SHAPE 1 Drive', 0.3))
L.playing('Play notes on the beat between A2 and A3 (they sound an octave lower) and ride Ctrl B. Change the tempo in REAPER and the wobble follows.')
L.more('Set LFO 1 Division to 1/8T for triplet wobbles, or 1/16 for a fast stutter.', 'Change FM 1 Ratio to 1.5 for a nasal, '
       'metallic growl.', 'Swap the LFO for MAP 1 in Step Seq mode to program a different vowel on every step.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(11, 'Seven Gates Sequence', P2, ['Prog'], 'Polymeter: a 7-step filter sequence against a 5-step arp',
           'A hypnotic prog sequence that never repeats the same way twice in a bar: a five-step arpeggio with its own '
           'transpositions plays against a seven-step filter pattern.',
           ['The mapper in Step Seq mode', 'The arpeggiator with per-step transposition and velocity',
            'Velocity accents from the arp', 'Polymeter: patterns of different lengths'],
           aud={'len': 8.0, 'notes': [[0, 45, 6.0, 100]]})
L.blurb = 'A 5-step arp against a 7-step filter sequence: odd-meter prog motion from one held note.'
with L.step('Two oscillators into a Diode filter.') as s:
    s.text('INIT. Open OSC 1.')
    s.set('osc1', wave=SAW)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', wave=SQUARE, tune=12, vol=0.35)
    s.set('vcf1', model='Diode', cutoff=450, reso=0.55, keytrack=0.6)
with L.step('A short, plucky envelope.') as s:
    s.set('env1', attack=0.001, decay=0.25, sustain=0.3, release=0.1)
with L.step('Draw a seven-step filter pattern.') as s:
    s.text('Open <b>MAP 1</b> in the modulation rack.')
    s.set('map1', mode='Step Seq', steps=7, div='1/16', smooth=0.1)
    s.mapper(1, [1.0, 0.25, 0.6, 0.0, 0.8, 0.1, 0.45],
             'Draw the seven bars with the mouse at roughly: full, quarter, just over half, zero, high, almost zero, just '
             'under half (the bars run from -1 at the bottom to +1 at the top; these all sit in the upper half).')
    s.mod('Map 1', 'VCF 1 Cutoff', 0.35)
    s.explain('In Step Seq mode the bars play one after another at the Division. Smooth at 10% rounds the jumps slightly so '
              'it squelches rather than clicks.')
with L.step('Turn on the arpeggiator.') as s:
    s.text('Open the ARP page.')
    s.set('arp', on=True, mode='Up', oct=1, div='1/16', steps=5, gate=0.6)
    s.arpsteps([(1, 0, 1.0, 0.6), (1, 12, 0.55, 0.4), (1, 0, 0.75, 0.5), (1, 7, 0.6, 0.5), (1, -5, 0.85, 0.7)],
               'Set the five steps as in the table: transpositions in semitones, velocity and gate for each.')
    s.explain('With one key held, the arp plays that note five steps at a time, shifted by each step\'s transposition. Five '
              'arp steps against seven filter steps realign only every 35 sixteenths, so the line keeps changing shape.')
with L.step('Let the arp\'s velocities accent the filter.') as s:
    s.mod('Velocity', 'VCF 1 Cutoff', 0.2)
with L.step('Dotted-eighth echoes.') as s:
    s.set('delay1', mode='Stereo', sync=True, divl='1/8.', divr='1/4.', feedback=0.4, highcut=5000, mix=1.0)
    s.lane(1, send2=0.25)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.25))
    s.macro('B', 'Motion: calmer pattern as you turn it up', ('MAP 1 Amount', -0.5))
    s.macro('C', 'Space: echoes', ('Lane 1 Send Aux 2', 0.3))
    s.macro('D', 'Grit: filter drive', ('VCF 1 Drive', 0.5))
L.playing('Hold a single note and let it run, then change the note on the downbeat of each bar. Set the session tempo between '
          '100 and 140 BPM.')
L.more('Change the arp Order to As Played and hold a two-note fifth for a wider pattern.', 'Set MAP 1 Steps to 5 to lock the '
       'filter to the arp (no more polymeter), then try 3, 6 and 9.', 'Set the arp Rate to 1/16T for a triplet feel.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(12, 'Wah Wraith', P2, ['Rock', 'Prog'], 'A wah pedal on the mod wheel, and an auto-wah',
           'A fuzz-and-wah lead every guitarist will recognise: a resonant band-pass sweeping like a wah pedal under the mod '
           'wheel, into a fuzz, with an optional tempo-synced auto-wah.',
           ['A band-pass filter as a wah', 'The mod wheel as an expression pedal', 'Order of effects: wah into fuzz',
            'Aftertouch as a second hand'],
           aud={'len': 5.0, 'mw': 0.6, 'notes': [[0, 64, 0.5, 110], [0.5, 67, 0.5, 100], [1.0, 69, 2.5, 120]]})
L.blurb = 'A wah-into-fuzz lead: mod wheel is the pedal, Ctrl B an auto-wah.'
with L.step('Two oscillators, saw and square.') as s:
    s.text('INIT.')
    s.set('osc1', wave=SAW)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', wave=SQUARE, fine=6, vol=0.5)
with L.step('The wah: a resonant band-pass with no keytracking.') as s:
    s.set('vcf1', model='SVF', response='BP 12', cutoff=450, reso=0.7, keytrack=0.0)
    s.explain('A wah pedal is a peaky band-pass filter swept between about 400 Hz and 2 kHz. Keytrack at 0% keeps the pedal '
              'position independent of the note, like the real thing.')
with L.step('The pedal: mod wheel to cutoff, aftertouch for an extra push.') as s:
    s.mods(('Mod Wheel', 'VCF 1 Cutoff', 0.25), ('Aftertouch', 'VCF 1 Cutoff', 0.12))
    s.explain('Mod wheel at 0 is the heel-down "wuh", full is the toe-down "wah". With +25% the sweep runs from 450 Hz to '
              'about 3.4 kHz. Pressing into the keys pushes it a little further if your keyboard sends aftertouch.')
with L.step('Fuzz after the wah.') as s:
    s.slot(1, 4, 'SHAPE 1')
    s.set('shape1', mode='Asym Fold', drive=0.4, tone=0.6, out=-3.0)
    s.explain('Order matters. Wah into fuzz, as most guitarists wire it, makes the fuzz react to the swept band, which '
              'gives the vocal, squawky character. Put the SHAPE above the filter and the wah would only colour a fixed fuzz.')
with L.step('Lead envelope, legato and bends.') as s:
    s.set('env1', attack=0.003, decay=0.5, sustain=0.85, release=0.2)
    s.set(None, vmode='Legato', glide=0.03, glidemode='Legato Only', pbup=2, pbdn=2)
with L.step('Space.') as s:
    s.set('delay1', mode='Stereo', sync=True, divl='1/8', divr='1/4', feedback=0.3, mix=1.0)
    s.set('reverb1', model='Classic', size=0.4, decay=1.4, mix=1.0)
    s.lane(1, send1=0.1, send2=0.15)
with L.step('Map the controls, including an auto-wah.') as s:
    s.macro('A', 'Tone: pedal position', ('VCF 1 Cutoff', 0.2))
    s.set('lfo1', wave='Triangle', sync=True, div='1/8', mode='Retrig')
    s.mod('LFO 1', 'VCF 1 Cutoff', 0.22, via='Macro B')
    s.L.macros['B'] = 'Motion: eighth-note auto-wah'
    s.macro('C', 'Space: delay and room', ('Lane 1 Send Aux 2', 0.25))
    s.macro('D', 'Grit: fuzz', ('SHAPE 1 Drive', 0.4))
L.playing('Play a pentatonic lick and rock the mod wheel in time like a pedal. Leave the wheel half-way for the classic '
          '"cocked wah" tone.')
L.more('Change VCF 1 Model to Formant for a talk-box voice, and sweep it with the wheel.',
       'Route Env 2 (A 0.01 s, D 0.3 s, S 0) to the cutoff instead of the wheel for an envelope-follower funk wah.',
       'Raise VCF 1 Reso to 85% for a narrower, wilder sweep.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(13, 'Rampart Pad', P2, ['Rock', 'Metal', 'Prog', 'Cinematic'], 'A pad that leaves room for guitars',
           'A wide, slowly moving pad designed to sit behind loud guitars: it gives up the low end and the guitars\' '
           'presence range, lives at the sides of the stereo field, and moves just enough to stay alive.',
           ['Mixing with filters: high-pass to stay out of the bass', 'Cutting the guitars\' presence range on the Main bus',
            'Two filters in series', 'Slow random movement with Free LFOs', 'A phaser'],
           aud=chord_aud([52, 59, 64, 67], length=9.0, hold=6.0, vel=90))
L.blurb = 'A wide, moving pad built to sit behind distorted guitars.'
with L.step('A wide supersaw and a soft octave layer.') as s:
    s.text('INIT.')
    s.set('osc1', wave=SAW, univoices=7, unidetune=0.25, uniwidth=1.0)
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', table='Sine Stack', wave=0.3, tune=12, vol=0.4)
with L.step('High-pass first: give the bass and guitars their low end.') as s:
    s.slot(1, 3, 'VCF 1')
    s.set('vcf1', model='SVF', response='HP 12', cutoff=220, reso=0.1, keytrack=0.0)
with L.step('Then a gentle low-pass.') as s:
    s.slot(1, 4, 'VCF 2')
    s.set('vcf2', model='Ladder', response='LP 24', cutoff=3000, reso=0.15, keytrack=0.3)
    s.explain('Two filters in series give you a band: everything below 220 Hz and above about 3 kHz is softened, which is '
              'exactly where kick, bass and guitar bite live.')
with L.step('A slow pad envelope.') as s:
    s.set('env1', attack=1.2, decay=2.0, sustain=0.9, release=2.5)
with L.step('Make it breathe.') as s:
    s.set('lfo1', wave='Triangle', rate=0.15, mode='Free')
    s.set('lfo2', wave='Smooth Rnd', rate=0.3, mode='Free')
    s.mods(('LFO 1', 'VCF 2 Cutoff', 0.12), ('LFO 2', 'OSC 2 Pan', 0.4))
    s.explain('Free LFOs run independently for every voice, so each note of a chord moves on its own. Smooth Rnd wanders '
              'without a pattern, so the octave layer drifts around the stereo field.')
with L.step('Cut a pocket for the guitars, then phase it.') as s:
    s.fx(1, 1, 'FX EQ 1')
    s.set('fxeq1', m1freq=2500, m1gain=-4.0, m1q=1.0)
    s.fx(1, 2, 'MODFX 1')
    s.set('modfx1', mode='Phaser', rate=0.1, depth=0.5, mix=0.35)
    s.explain('Distorted guitars carry their presence between 2 and 4 kHz. A 4 dB dip there lets the pad fill the space '
              'around them instead of fighting them.')
with L.step('A big, dark room.') as s:
    s.set('reverb1', model='Lush', size=0.75, decay=4.0, damping=0.55, mix=1.0)
    s.lane(1, send1=0.35)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: brightness', ('VCF 2 Cutoff', 0.25))
    s.macro('B', 'Motion: more phaser', ('MODFX 1 Mix', 0.4), ('MODFX 1 Depth', 0.3))
    s.macro('C', 'Space: reverb', ('Lane 1 Send Aux 1', 0.35))
    s.macro('D', 'Character: lets the low end back in for sparse sections', ('VCF 1 Cutoff', -0.25))
L.playing('Hold chords under a riff. Solo it and it may sound thin: that is the point. Listen in the full mix, then try Ctrl D '
          'for quiet passages where the pad can be full-range.')
L.more('Change OSC 1 to the Dark Pad table for a softer, more cinematic bed.', 'Set VCF 1 Cutoff to 400 Hz for very dense mixes.',
       'Add Haunt at low Depth for a pad that never sits still.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(14, 'Clockwork Citadel', P2, ['Prog', 'Rock'], 'A chord cascade from one finger',
           'A shimmering, delay-drenched prog arpeggio: each step of the arp transposes the held note to build a whole '
           'chord shape, so a single finger plays a cascading pattern, echoed in dotted eighths.',
           ['Arp steps as chord tones', 'Rests and accents in an arp pattern', 'A plucky filter envelope',
            'Dotted-eighth delay for "echo rhythm" parts'],
           aud={'len': 8.0, 'notes': [[0, 57, 3.0, 100], [3.2, 53, 3.0, 100]]})
L.blurb = 'A cascading one-finger arp that plays chord tones, echoed in dotted eighths.'
with L.step('A bright, plucky tone.') as s:
    s.text('INIT.')
    s.set('osc1', wave=SAW)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', wave=SQUARE, tune=12, vol=0.35)
    s.set('vcf1', cutoff=900, reso=0.3, keytrack=0.5)
    s.set('env2', attack=0.0005, decay=0.18, sustain=0.0, release=0.1)
    s.mod('Env 2', 'VCF 1 Cutoff', 0.4)
    s.set('env1', attack=0.001, decay=0.35, sustain=0.0, release=0.25)
with L.step('An eight-step chord shape.') as s:
    s.set('arp', on=True, mode='As Played', oct=1, div='1/16', steps=8, gate=0.7)
    s.arpsteps([(1, 0, 1.0, 0.7), (1, 7, 0.6, 0.6), (1, 12, 0.75, 0.6), (1, 15, 0.6, 0.6), (1, 19, 0.9, 0.7),
                (1, 15, 0.55, 0.6), (0, 0, 0.8, 0.8), (1, 7, 0.7, 0.6)],
               'Program the eight steps as in the table. Step 7 is a rest.')
    s.explain('The transpositions 0, 7, 12, 15 and 19 are root, fifth, octave, minor tenth and twelfth: a minor chord spread '
              'over two octaves. Hold A and you hear A minor; hold F and you hear F minor. Change the 15s to 16s for major.')
with L.step('Dotted-eighth echoes.') as s:
    s.set('delay1', mode='Stereo', sync=True, divl='1/8.', divr='1/4.', feedback=0.45, highcut=6000, mix=1.0)
    s.lane(1, send2=0.35)
    s.explain('A dotted-eighth delay fills the gaps between sixteenth notes with a second, offset pattern: the "echo '
              'rhythm" sound of many prog and arena-rock guitar parts.')
with L.step('A touch of hall.') as s:
    s.set('reverb1', model='Lush', size=0.6, decay=3.0, mix=1.0)
    s.lane(1, send1=0.2)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.3))
    s.macro('B', 'Motion: longer notes', ('ENV 1 Decay', 0.25))
    s.macro('C', 'Space: echoes and hall', ('Lane 1 Send Aux 2', 0.3), ('Lane 1 Send Aux 1', 0.2))
    s.macro('D', 'Grit: filter drive', ('VCF 1 Drive', 0.5))
L.playing('Hold one note per bar and move the bass line underneath. 110 to 130 BPM suits the delay.')
L.more('Change the arp Rate to 1/8 and the delay to 1/4. for a slower, statelier pattern.', 'Swap steps 4 and 6 to 16 for a '
       'major chord.', 'Set Octaves to 2 to repeat the shape an octave up every other cycle.')

# =====================================================================================================================
# PART 3: FILM AND FANTASY
# =====================================================================================================================
L = lesson(15, 'Leviathan Braam', P3, ['Cinematic', 'Metal'], 'The trailer braam',
           'The huge, brassy blast of modern trailers: three low oscillators distorted together and swept open by a slow '
           'filter envelope, in a vast hall.',
           ['Building a dense source in one lane', 'Processing it in a second lane', 'A slow filter swell',
            'The Lush reverb'],
           aud=chord_aud([36, 43, 48], length=8.0, hold=5.0, vel=120))
L.blurb = 'A huge trailer braam: three distorted low oscillators swept open in a vast hall.'
with L.step('Three low oscillators.') as s:
    s.text('INIT.')
    s.set('osc1', wave=SAW, tune=-12, univoices=4, unidetune=0.15)
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', table='Growl', wave=0.5, tune=-24, vol=0.6)
    s.slot(1, 3, 'OSC 3')
    s.set('osc3', table='Brass Swell', wave=0.7, tune=-12, vol=0.5)
    s.explain('A detuned saw for size, the Growl table an octave lower for snarl and the Brass Swell table for the horn colour. '
              'Choosing OSC 2 for slot 2 took VCF 1 out of the grid; it comes back in lane 2.')
with L.step('Distort them together.') as s:
    s.slot(1, 4, 'SHAPE 1')
    s.set('shape1', mode='Tube', drive=0.5, out=-3.0)
    s.explain('Distorting the three oscillators together creates intermodulation between them, the gnarly beating that '
              'makes a braam sound like a wall of brass rather than three synths.')
with L.step('Filter the stack in lane 2.') as s:
    s.lane(2, **{'in': 'Lane 1'})
    s.slot(2, 1, 'VCF 1')
    s.set('vcf1', model='Ladder', cutoff=180, reso=0.35, drive=0.3, keytrack=0.0)
    s.lane(1, vol=-60.0)
with L.step('The swell.') as s:
    s.set('env2', attack=0.6, decay=2.5, sustain=0.35, release=2.0, velocity=0.5)
    s.mod('Env 2', 'VCF 1 Cutoff', 0.45)
    s.set('env1', attack=0.08, decay=3.0, sustain=0.7, release=2.5)
    s.explain('The filter opens over 0.6 s, the "BRAAAM" itself, then settles to a darker sustain. Play harder for a brighter blast.')
with L.step('A vast hall.') as s:
    s.set('reverb1', model='Lush', size=0.8, decay=5.0, predelay=40, damping=0.5, mix=1.0)
    s.lane(2, send1=0.3)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: blast', ('VCF 1 Cutoff', 0.3))
    s.set('lfo1', wave='Smooth Rnd', rate=0.4, mode='Free')
    s.mod('LFO 1', 'VCF 1 Cutoff', 0.12, via='Macro B')
    s.L.macros['B'] = 'Motion: unstable, wavering blast'
    s.macro('C', 'Space: hall', ('Lane 2 Send Aux 1', 0.3))
    s.macro('D', 'Grit: distortion', ('SHAPE 1 Drive', 0.4), ('VCF 1 Drive', 0.3))
L.playing('Play power chords (root and fifth) from C1 to C3 with a hard touch, on the downbeat of a cue. Stack two '
          'instances an octave apart for even more weight.')
L.more('Raise ENV 2 Attack to 1.5 s for a slow, rising tension braam.', 'Add RING 1 at +6 st and 20% mix under SHAPE 1 '
       '(move SHAPE 1 down a slot) for an alien, inharmonic blast.', 'Set the reverb Decay to 12 s for an endless tail.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(16, 'Cathedral Bell', P3, ['Cinematic', 'Game'], 'Physical modelling: an exciter striking a resonator',
           'A great, slowly decaying bronze bell: a mallet strikes a twelve-mode bell body, with an FM shimmer layer for '
           'the shimmering upper partials.',
           ['EXC (exciter) and RES (resonator) modules', 'Resonator profiles, Decay, Damping and Spread',
            'Velocity to strike hardness', 'Layering FM for inharmonic shimmer'],
           aud={'len': 9.0, 'notes': [[0, 48, 0.4, 120], [3.0, 55, 0.4, 90], [5.0, 60, 0.4, 110]]})
L.blurb = 'A great bronze bell: a mallet striking a modelled bell body, with FM shimmer.'
with L.step('A mallet.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'EXC 1')
    s.set('exc1', mode='Mallet', decay=8.0, color=0.3, level=0.8)
    s.explain('An exciter makes the strike: a short burst of energy. On its own it is just a click. Color sets how hard the '
              'mallet is (negative is felt, positive is metal).')
with L.step('The bell body.') as s:
    s.slot(1, 2, 'RES 1')
    s.set('res1', profile='Bell', decay=6.0, damping=0.25, bright=0.2, spread=0.15, mix=1.0)
    s.explain('The resonator is the bell itself: twelve tuned modes that ring when struck. Decay is how long it rings, '
              'Damping makes the high modes die faster than the low ones, and Spread detunes the modes and the two stereo '
              'channels for an older, beaten bell.')
with L.step('Soften the very top.') as s:
    s.slot(1, 3, 'VCF 1')
    s.set('vcf1', model='SVF', response='LP 12', cutoff=8000, reso=0.0, keytrack=0.5)
with L.step('Let it ring.') as s:
    s.set('env1', attack=0.0005, decay=8.0, sustain=0.0, release=6.0)
    s.explain('The resonator decides the ring time; ENV 1 just needs to stay open long enough. A long release lets bells '
              'ring on after you lift the key.')
with L.step('Play harder, strike harder.') as s:
    s.mod('Velocity', 'EXC 1 Color', 0.4)
with L.step('An FM shimmer layer.') as s:
    s.slot(2, 1, 'FM 1')
    s.set('fm1', ratio=3.5, depth=0.2, vol=0.25)
    s.lane(2, vol=-8.0)
    s.set('env3', attack=0.0005, decay=2.5, sustain=0.0, release=2.0)
    s.mod('Env 3', 'FM 1 Depth', 0.2)
    s.explain('Ratio 3.5 is inharmonic, so it adds the shimmering, clangorous partials real bells have, fading as ENV 3 '
              'decays.')
with L.step('A cathedral.') as s:
    s.set('reverb1', model='Classic', size=0.85, decay=4.0, predelay=30, mix=1.0)
    s.lane(1, send1=0.35)
    s.lane(2, send1=0.35)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: strike hardness', ('EXC 1 Color', 0.4), ('VCF 1 Cutoff', 0.15))
    s.set('lfo1', wave='Sine', rate=3.0, mode='Free')
    s.mod('LFO 1', 'RES 1 Fine', 0.04, via='Macro B')
    s.L.macros['B'] = 'Motion: bell wobble'
    s.macro('C', 'Space: cathedral', ('Lane 1 Send Aux 1', 0.3), ('Lane 2 Send Aux 1', 0.3))
    s.macro('D', 'Character: older, beaten bell', ('RES 1 Spread', 0.4))
L.playing('Play single notes from C2 to C4 and let them ring. Low notes make tower bells, high notes hand bells.')
L.more('Change the RES 1 Profile to Gong for a temple gong, or Vibes for a softer bar.', 'Set RES 1 Decay to 12 s for an '
       'endless toll.', 'Change EXC 1 Mode to Pattern at Rate 4 Hz for a tremolo, struck again and again.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(17, 'Wayfarer Lute', P3, ['Cinematic', 'Game'], 'A plucked string with the comb filter',
           'A warm, wooden lute or harp: a short noise burst plucks a tuned comb filter (the Karplus-Strong string model), '
           'with a body EQ and touch-sensitive brightness.',
           ['How a comb filter becomes a string', 'Feedback and Damping as sustain and brightness', 'Body EQ',
            'Velocity on more than one target', 'Alternate for round-robin variation'],
           aud=line_aud([55, 59, 62, 67, 62, 59, 57, 62], step=0.35, dur=0.3, vel=90))
L.blurb = 'A warm plucked lute: a burst exciting a tuned comb string, with body EQ.'
with L.step('The pluck.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'EXC 1')
    s.set('exc1', mode='Burst', decay=15.0, color=0.3, level=1.0)
with L.step('The string.') as s:
    s.slot(1, 2, 'COMB 1')
    s.set('comb1', mode='Comb', feedback=0.99, damping=0.2, mix=1.0, vol=1.0)
    s.explain('A comb filter is a very short delay that feeds back into itself, tuned to the note you play. Hit it with a '
              'burst of noise and it rings at that pitch, exactly like a plucked string. Feedback is sustain; Damping darkens '
              'each pass, so the tone mellows as it decays, just as a real string does.')
with L.step('Shape the tone.') as s:
    s.slot(1, 3, 'VCF 1')
    s.set('vcf1', model='SVF', response='LP 12', cutoff=5000, reso=0.0, keytrack=0.5)
    s.slot(1, 4, 'EQ 1')
    s.set('eq1', lowfreq=200, lowgain=3.0, midfreq=800, midgain=-3.0, midq=1.0)
    s.explain('A little low warmth and a dip at 800 Hz suggest a wooden body rather than a steel wire.')
with L.step('Envelope and level.') as s:
    s.set('env1', attack=0.0005, decay=3.5, sustain=0.0, release=1.2)
    s.lane(1, vol=6.0)
    s.explain('A plucked string puts out much less energy than an oscillator playing continuously, so give the lane '
              '6 dB more level. Physical models often need this.')
with L.step('Touch and variation.') as s:
    s.mods(('Velocity', 'EXC 1 Color', 0.4), ('Velocity', 'COMB 1 Damping', -0.2), ('Alternate', 'EXC 1 Color', 0.1))
    s.explain('Harder plucks are brighter twice over: a harder burst and less damping. Alternate flips between +1 and -1 on '
              'each note, so repeated notes are never identical, like a player alternating fingers.')
with L.step('A small room.') as s:
    s.set('reverb1', model='Classic', size=0.4, decay=1.8, mix=1.0)
    s.lane(1, send1=0.2)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: brightness', ('COMB 1 Damping', -0.25), ('VCF 1 Cutoff', 0.15))
    s.set('lfo1', wave='Sine', rate=5.0, delay=0.3, fade=0.5)
    s.mod('LFO 1', 'COMB 1 Fine', 0.06, via='Macro B')
    s.L.macros['B'] = 'Motion: string vibrato'
    s.macro('C', 'Space: room', ('Lane 1 Send Aux 1', 0.3))
    s.macro('D', 'Character: brighter, longer ring', ('COMB 1 Damping', -0.15))
L.playing('Play arpeggiated chords in the middle register with varied velocity, like fingerpicking.')
L.more('Lower COMB 1 Damping to 10% and raise Feedback to 0.99 for a ringing steel-strung harp.', 'Set COMB 1 Feedback to '
       '-0.95 for a hollow, octave-lower koto-like tone.', 'Change EXC 1 Mode to Mallet for a hammered dulcimer.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(18, 'Shadowbow Cellos', P3, ['Cinematic', 'Game'], 'Bowed strings: a bow exciter and a string body',
           'A dark, expressive low string section: a continuous bow excites a string resonator, layered with a sampled-'
           'sounding Bowed String wavetable, with vibrato on the mod wheel.',
           ['The Bow exciter mode', 'The String resonator profile', 'Layering a modelled and a wavetable source',
            'Vibrato on a resonator'],
           aud={'len': 8.0, 'mw': 0.6, 'notes': [[0, 36, 3.0, 90], [0, 43, 3.0, 80], [3.3, 38, 3.0, 100], [3.3, 45, 3.0, 85]]})
L.blurb = 'A dark low string section: a bowed modelled string layered with the Bowed String table.'
with L.step('The bow.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'EXC 1')
    s.set('exc1', mode='Bow', decay=250.0, color=-0.2, level=0.7)
    s.explain('In Bow mode the exciter is a continuous, slightly rough friction noise for as long as you hold the key. Decay '
              'sets how slowly the bow pressure fades in.')
with L.step('The string body.') as s:
    s.slot(1, 2, 'RES 1')
    s.set('res1', profile='String', decay=2.5, damping=0.5, bright=-0.1, spread=0.2, input=-6.0)
    s.explain('A continuously excited resonator sustains for as long as the bow moves. Input trims how hard the bow drives it.')
with L.step('Move the filter to a second lane with a wavetable layer.') as s:
    s.slot(2, 1, 'OSC 1')
    s.set('osc1', table='Bowed String', wave=0.4, univoices=3, unidetune=0.1, vol=0.45)
    s.slot(2, 2, 'VCF 1')
    s.set('vcf1', cutoff=1800, reso=0.1, keytrack=0.5)
    s.explain('RES 1 replaced VCF 1 in lane 1, so VCF 1 is free for lane 2. Lane 2 adds a smoother wavetable section under '
              'the rough modelled bow: the two together sound fuller than either.')
with L.step('A bowed envelope.') as s:
    s.set('env1', attack=0.35, decay=1.0, sustain=1.0, release=0.8)
with L.step('Vibrato on both layers.') as s:
    s.set('lfo1', wave='Sine', rate=5.0, delay=0.4, fade=1.0)
    s.mods(('LFO 1', 'OSC 1 Tune', 0.004, 'Mod Wheel'), ('LFO 1', 'RES 1 Fine', 0.03, 'Mod Wheel'))
    s.explain('A resonator is tuned too, so moving its Fine gives the modelled string vibrato. +3% of the 200-cent Fine range '
              'is about 6 cents either way.')
with L.step('A scoring stage.') as s:
    s.set('reverb1', model='Classic', size=0.75, decay=3.2, predelay=20, mix=1.0)
    s.lane(1, send1=0.3)
    s.lane(2, send1=0.3)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: bow pressure', ('EXC 1 Color', 0.4), ('VCF 1 Cutoff', 0.2))
    s.macro('B', 'Motion: bowing swell', ('EXC 1 Level', 0.25))
    s.macro('C', 'Space: stage', ('Lane 1 Send Aux 1', 0.3), ('Lane 2 Send Aux 1', 0.3))
    s.macro('D', 'Character: more rosin', ('EXC 1 Color', 0.3), ('RES 1 Bright', 0.3))
L.playing('Play slow intervals and chords from C1 to C3. Use Ctrl B like a bow-pressure fader for swells.')
L.more('Set ENV 1 Attack to 0.05 s and Release to 0.2 s for spiccato-like short notes.', 'Transpose up and lower RES 1 '
       'Damping to 30% for violins.', 'Add Expression to Lane 1 Volume if you have an expression pedal.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(19, 'Choir of the Drowned', P3, ['Cinematic', 'Ambient', 'Game'], 'An ethereal choir with moving vowels',
           'A haunting, distant choir: vocal wavetables through a formant filter whose vowel is swept by a looping MSEG, '
           'chorused and drowned in a lush hall.',
           ['The Choir and Formant Vox tables', 'Drawing with an MSEG and its ready-made shapes',
            'A looping MSEG for slow motion', 'One modulator driving two targets'],
           aud=chord_aud([57, 60, 64, 69], length=10.0, hold=7.0, vel=85))
L.blurb = 'A haunting, distant choir with slowly moving vowels.'
with L.step('The voices.') as s:
    s.text('INIT.')
    s.set('osc1', table='Choir', wave=0.3, univoices=6, unidetune=0.15, uniwidth=0.9)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', table='Formant Vox', wave=0.0, tune=12, vol=0.35)
with L.step('A formant filter.') as s:
    s.set('vcf1', model='Formant', cutoff=900, reso=0.4, keytrack=0.0)
with L.step('Draw the vowel movement with MSEG 1.') as s:
    s.text('Open <b>MSEG 1</b>. Right-click the empty display and choose <b>Rise and fall</b>.')
    s.set('mseg1', loop='Repeat', time=4.0)
    s.mseg(1, [(0, 0, 0), (1, 1, -0.3), (2, 0, 0.3)], 0, 2,
           'Rise and fall draws a smooth hump over two grid units. Repeat loops it, and Time 4x stretches each unit to 4 '
           'seconds, so the vowel cycle takes 8 seconds.')
    s.mods(('MSEG 1', 'VCF 1 Cutoff', 0.3), ('MSEG 1', 'OSC 1 Wave', 0.3))
    s.explain('The same slow shape opens the formant filter and morphs the choir wavetable, so the vowel and the voice '
              'change together: "ooo" to "aah" and back.')
with L.step('A slow choral envelope.') as s:
    s.set('env1', attack=0.8, decay=2.0, sustain=0.9, release=2.5)
with L.step('Chorus, a dark filter and a drowned hall.') as s:
    s.fx(1, 1, 'MODFX 1')
    s.set('modfx1', mode='Chorus', rate=0.25, depth=0.5, voices=6, mix=0.4)
    s.fx(1, 2, 'FILTER 1')
    s.set('fxfilter1', type='Low Pass', cutoff=3500, reso=0.1)
    s.set('reverb1', model='Lush', size=0.85, decay=6.0, predelay=30, mix=1.0)
    s.lane(1, send1=0.4)
    s.explain('FILTER 1 on the Main bus takes the air off the very top, as if the choir were heard from underwater or '
              'through stone.')
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: surface', ('FILTER 1 Cutoff', 0.3))
    s.macro('B', 'Motion: faster vowels', ('MSEG 1 Time', -0.35))
    s.macro('C', 'Space: hall', ('Lane 1 Send Aux 1', 0.35))
    s.macro('D', 'Character: more voices', ('OSC 1 Detune', 0.3))
L.playing('Play slow, open chords and hold them. Each note moves through the vowels on its own cycle.')
L.more('Change MSEG 1 Loop to One Shot for a single "ooo-aah" on every note.', 'Set OSC 1 Table to Ghost for a spectral, '
       'inhuman choir.', 'Add TEXTURE 1 on Aux 3 with Pitch -12 for a sub-choir drone.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(20, 'Colossus Impact', P3, ['Cinematic', 'Game'], 'A cinematic hit in three layers',
           'A trailer impact built like a sound designer builds one: a struck metal body, a sub boom that drops in pitch '
           'and a noise crack, each in its own lane, fired by one key.',
           ['Layering in lanes: body, sub and transient', 'A pitch envelope for the sub drop', 'An envelope on a volume',
            'One Shot envelopes'],
           aud={'len': 9.0, 'notes': [[0, 36, 0.3, 127], [4.5, 31, 0.3, 110]]})
L.blurb = 'A three-layer trailer impact: struck metal, a falling sub boom and a noise crack.'
with L.step('Layer 1, the metal body.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'EXC 1')
    s.set('exc1', mode='Impulse', color=-0.3, level=1.0)
    s.slot(1, 2, 'RES 1')
    s.set('res1', profile='Gong', tune=-24, decay=5.0, damping=0.3, spread=0.3, input=6.0)
    s.explain('An impulse is the hardest possible strike. The Gong profile two octaves down gives a huge, inharmonic body.')
with L.step('Layer 2, the sub boom.') as s:
    s.slot(2, 1, 'OSC 1')
    s.set('osc1', tune=-24, vol=0.8)
    s.slot(2, 2, 'VCF 1')
    s.set('vcf1', cutoff=400, reso=0.1, keytrack=0.0)
    s.set('env3', attack=0.0005, decay=0.6, sustain=0.0, release=0.3, velocity=0.0)
    s.mod('Env 3', 'OSC 1 Tune', 0.125)
    s.explain('The sine starts an octave above its tuning (+12.5% of the Tune range is 12 semitones) and falls as ENV 3 '
              'decays: the "doom" of a cinematic hit. OSC 1 and VCF 1 were freed when EXC 1 and RES 1 took their slots.')
with L.step('Layer 3, the crack.') as s:
    s.slot(3, 1, 'NOISE 1')
    s.set('noise1', type='White', vol=0.0)
    s.slot(3, 2, 'VCF 2')
    s.set('vcf2', model='SVF', response='LP 12', cutoff=4000, reso=0.0, keytrack=0.0)
    s.set('env4', attack=0.0005, decay=0.3, sustain=0.0, release=0.2)
    s.mod('Env 4', 'NOISE 1 Volume', 0.6)
    s.explain('Noise at 0 volume opened only by a 0.3 s envelope makes the initial crack that sells the transient.')
with L.step('Fire the whole hit with one key.') as s:
    s.set('env1', attack=0.0005, decay=6.0, sustain=0.0, release=4.0, oneshot=True)
    s.explain('One Shot plays the whole envelope however briefly the key is held, so the hit always completes.')
with L.step('A colossal space.') as s:
    s.set('reverb1', model='Lush', size=1.0, decay=6.0, predelay=10, mix=1.0)
    s.lane(1, send1=0.45)
    s.lane(3, send1=0.45)
    s.fx(1, 1, 'COMP 1')
    s.set('comp1', threshold=-16.0, ratio=3.0, attack=20.0, release=300.0, makeup=2.0)
    s.explain('The sub stays out of the reverb so the low end stays tight. The slow-attack compressor lets the crack through, '
              'then lifts the tail.')
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: brighter crack', ('VCF 2 Cutoff', 0.3), ('EXC 1 Color', 0.4))
    s.macro('B', 'Motion: longer drop', ('ENV 3 Decay', 0.3))
    s.macro('C', 'Space: hall', ('Lane 1 Send Aux 1', 0.3), ('Lane 3 Send Aux 1', 0.3))
    s.macro('D', 'Character: bigger body', ('RES 1 Decay', 0.25), ('RES 1 Spread', 0.3))
L.playing('Hit single low notes (C1 to C2) on the cut. Pitch changes the size: lower is bigger.')
L.more('Add DIST 1 (Tube, Mix 40%) on the Main bus before COMP 1 for a dirtier, more aggressive hit.',
       'Change the RES 1 Profile to Plate for a metallic slam.', 'Set ENV 3 Decay to 2 s for a long, falling "downer" boom.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(21, 'Wyrm Roar', P3, ['Cinematic', 'Game', 'Metal'], 'A creature roar',
           'A dragon-like roar: saw and noise through a formant filter, with a rising-and-falling pitch and vowel, a '
           'growling jitter from a sample-and-hold LFO and folding distortion.',
           ['Noise as breath', 'A one-shot MSEG for a gesture', 'Sample-and-hold jitter', 'Wavefolding'],
           aud={'len': 6.0, 'notes': [[0, 40, 2.5, 120]]})
L.blurb = 'A dragon roar: saw and breath through a formant filter, with rising pitch, growl jitter and folding.'
with L.step('Voice and breath.') as s:
    s.text('INIT.')
    s.set('osc1', wave=SAW, tune=-12, univoices=3, unidetune=0.2)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'NOISE 1')
    s.set('noise1', type='Pink', vol=0.45)
with L.step('A throat.') as s:
    s.set('vcf1', model='Formant', cutoff=500, reso=0.6, keytrack=0.0)
with L.step('Fold it.') as s:
    s.slot(1, 4, 'SHAPE 1')
    s.set('shape1', mode='Asym Fold', drive=0.45, out=-4.0)
    s.explain('Folding wraps the waveform back on itself instead of clipping it, adding harsh, screaming upper harmonics that '
              'move as the input changes.')
with L.step('The roar gesture.') as s:
    s.text('Open <b>MSEG 1</b>, right-click and choose <b>Rise and fall</b>.')
    s.set('mseg1', loop='One Shot', time=1.5)
    s.mseg(1, [(0, 0, 0), (1, 1, -0.3), (2, 0, 0.3)], 0, 2,
           'Time 1.5x makes the gesture 3 seconds long: 1.5 s up, 1.5 s down.')
    s.mods(('MSEG 1', 'OSC 1 Tune', 0.06), ('MSEG 1', 'VCF 1 Cutoff', 0.35))
    s.explain('The pitch rises about 6 semitones while the throat opens from "ooh" to "aah", then both fall back: the shape '
              'of a roar.')
with L.step('Growl jitter.') as s:
    s.set('lfo1', wave='S&H', rate=18.0, mode='Free')
    s.mods(('LFO 1', 'OSC 1 Tune', 0.015), ('LFO 1', 'VCF 1 Cutoff', 0.08))
    s.explain('Sample and hold jumps to a new random value 18 times a second. Small random pitch and throat jumps make the '
              'rough, rattling texture of a growl.')
with L.step('Envelope.') as s:
    s.set('env1', attack=0.15, decay=2.0, sustain=0.6, release=0.8)
with L.step('Distort and place it in a cavern.') as s:
    s.fx(1, 1, 'DIST 1')
    s.set('dist1', mode='Fuzz', drive=0.3, tone=0.5, mix=0.5)
    s.set('reverb1', model='Classic', size=0.9, decay=3.5, mix=1.0)
    s.lane(1, send1=0.3)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: throat', ('VCF 1 Cutoff', 0.25))
    s.macro('B', 'Motion: faster growl', ('LFO 1 Rate', 0.25))
    s.macro('C', 'Space: cavern', ('Lane 1 Send Aux 1', 0.3))
    s.macro('D', 'Grit: fold', ('SHAPE 1 Drive', 0.4))
L.playing('Hold one low note (E1 to E2) for two or three seconds. Layer two notes a fifth apart for a bigger beast.')
L.more('Lower OSC 1 Tune to -24 for a giant, or raise it to 0 for a smaller creature.', 'Add RING 1 under VCF 1 (Source Sine, '
       'Tune -5 st, Mix 30%) for an alien voice.', 'Set MSEG 1 Time to 0.5x for short barks.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(22, 'Faerie Dust', P3, ['Cinematic', 'Game', 'Ambient'], 'Magic sparkle: random arps and shimmer',
           'Glittering, magical sparkles: high FM bell tones scattered by a random 32nd-note arpeggio, flung around the '
           'stereo field and turned into a shimmering halo by the granular TextureVerb pitched up an octave.',
           ['The arp in Random order with Hold', 'Random per note to scatter pan', 'TextureVerb as a shimmer effect',
            'Three aux buses at once'],
           aud={'len': 8.0, 'notes': [[0, 72, 4.0, 90], [0, 76, 4.0, 90], [0, 79, 4.0, 90]]})
L.blurb = 'Glittering magic: random FM bell sparkles with a shimmering octave-up halo.'
with L.step('A small FM bell.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'FM 1')
    s.set('fm1', ratio=3.5, depth=0.25, feedback=0.1, vol=0.6)
    s.set('vcf1', model='SVF', response='HP 12', cutoff=1000, reso=0.1, keytrack=0.0)
    s.set('env1', attack=0.001, decay=0.4, sustain=0.0, release=0.6)
with L.step('Scatter it.') as s:
    s.set('arp', on=True, mode='Random', oct=2, div='1/32', steps=8, gate=0.5, hold=True)
    s.mod('Random', 'FM 1 Pan', 0.7)
    s.explain('Random order across two octaves at 32nd notes, with Hold so the sparkle keeps going after you let go. '
              'Random gives each note a new value, so every sparkle lands somewhere different in the stereo field.')
with L.step('Shimmer, sparkle and echo on the three aux buses.') as s:
    s.fx(4, 1, 'TEXTURE 1')
    s.set('texture1', grain=90.0, density=0.7, pitch=12.0, spread=0.6, reverse=0.3, feedback=0.6, mix=1.0)
    s.set('reverb1', model='Lush', size=0.8, decay=5.0, mix=1.0)
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/8', divr='1/8', feedback=0.4, mix=1.0)
    s.lane(1, send1=0.3, send2=0.2, send3=0.4)
    s.explain('TextureVerb chops the sound into grains, plays them an octave up, scatters and reverses some, and feeds the '
              'result back into itself: each pass climbs another octave, which is the classic shimmer.')
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: bell brightness', ('FM 1 Depth', 0.25))
    s.macro('B', 'Motion: shimmer feedback', ('TEXTURE 1 Feedback', 0.3))
    s.macro('C', 'Space: hall', ('Lane 1 Send Aux 1', 0.3))
    s.macro('D', 'Character: grain scatter', ('TEXTURE 1 Spread', 0.35), ('TEXTURE 1 Density', 0.2))
L.playing('Hold a high chord briefly; Hold keeps it sparkling. Press HOLD on the ARP page off and on to stop it.')
L.more('Change the arp Rate to 1/16 for a gentler twinkle.', 'Set TEXTURE 1 Pitch to +7 for a fifth-up halo.',
       'Use FM 1 Ratio 2 for a purer, glassy sparkle.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(23, 'Abyssal Drone', P3, ['Cinematic', 'Ambient', 'Game'], 'A tension drone that never repeats',
           'A deep, uneasy drone for horror and suspense: dark wavetables ring-modulated at a tritone, under a resonant '
           'filter, all drifting on slow random LFOs at unrelated speeds.',
           ['Ring modulation for unease', 'Several slow Smooth Rnd LFOs at unrelated rates', 'Very long envelopes',
            'A long Lush reverb'],
           aud={'len': 12.0, 'notes': [[0, 33, 9.0, 100], [0, 40, 9.0, 80]]})
L.blurb = 'A deep, uneasy horror drone: dark tables ring-modulated at a tritone, always drifting.'
with L.step('The dark source.') as s:
    s.text('INIT.')
    s.set('osc1', table='Dark Pad', wave=0.5, tune=-24, univoices=4, unidetune=0.3)
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', table='Ghost', wave=0.0, tune=-12, vol=0.4)
with L.step('Ring it at a tritone.') as s:
    s.slot(1, 3, 'RING 1')
    s.set('ring1', source='Sine', tune=6.0, mix=0.3)
    s.explain('A ring modulator multiplies the signal by a sine, producing sum and difference frequencies. At 6 semitones, '
              'the tritone, those land on the most unstable intervals there are: instant unease.')
with L.step('A resonant filter.') as s:
    s.slot(1, 4, 'VCF 1')
    s.set('vcf1', cutoff=300, reso=0.45, keytrack=0.0)
with L.step('Let everything drift.') as s:
    s.set('lfo1', wave='Smooth Rnd', rate=0.08, mode='Free')
    s.set('lfo2', wave='Smooth Rnd', rate=0.05, mode='Free')
    s.set('lfo3', wave='Smooth Rnd', rate=0.11, mode='Free')
    s.mods(('LFO 1', 'VCF 1 Cutoff', 0.15), ('LFO 2', 'OSC 1 Wave', 0.3), ('LFO 3', 'RING 1 Mix', 0.2))
    s.explain('Three random LFOs at rates with no common multiple never line up the same way twice, so the drone keeps '
              'changing for as long as it plays.')
with L.step('Endless envelopes.') as s:
    s.set('env1', attack=3.0, decay=2.0, sustain=1.0, release=6.0)
with L.step('A vast, cold space.') as s:
    s.set('reverb1', model='Lush', size=0.9, decay=12.0, damping=0.6, mix=1.0)
    s.lane(1, send1=0.4)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.25))
    s.macro('B', 'Motion: stiller drift as you turn it up', ('LFO 1 Amount', -0.5), ('LFO 2 Amount', -0.5))
    s.macro('C', 'Space: depth', ('Lane 1 Send Aux 1', 0.35))
    s.macro('D', 'Character: dissonance', ('RING 1 Mix', 0.4))
L.playing('Hold one or two low notes (A0 to E2) for as long as the scene needs. Then press HAUNT in the toolbar (Depth 40%, '
          'Speed 25%) and the whole patch begins to wander as well.')
L.more('Set RING 1 Tune to +1 st for a grinding, close dissonance, or +7 st for something nobler.',
       'Add TEXTURE 1 on Aux 3 with Pitch -12 and Freeze for a frozen sub layer.', 'Change OSC 1 Table to Metallic for an '
       'industrial drone.')

# =====================================================================================================================
# PART 4: AMBIENT AND SOUND DESIGN
# =====================================================================================================================
L = lesson(24, 'Tidal Glass', P4, ['Ambient', 'Cinematic'], 'An evolving wavetable pad',
           'A glassy pad that slowly changes colour like light through water: a looping MSEG morphs one wavetable while a '
           'slow LFO morphs another, with echoes and a huge reverb.',
           ['Wavetable morphing as the main movement', 'A looping MSEG and an LFO at different speeds',
            'Panning with a random LFO', 'Delay into reverb'],
           aud=chord_aud([60, 64, 67, 71], length=12.0, hold=8.0, vel=90))
L.blurb = 'A glassy pad that slowly changes colour, like light through water.'
with L.step('Two wavetables.') as s:
    s.text('INIT.')
    s.set('osc1', table='Glass', wave=0.0, univoices=5, unidetune=0.2, uniwidth=1.0)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', table='Spline Shapes', wave=0.5, tune=12, vol=0.35)
with L.step('Morph OSC 1 with a looping MSEG.') as s:
    s.text('Open <b>MSEG 1</b>, right-click and choose <b>Rise and fall</b>.')
    s.set('mseg1', loop='Repeat', time=3.0)
    s.mseg(1, [(0, 0, 0), (1, 1, -0.3), (2, 0, 0.3)], 0, 2, 'With Repeat and Time 3x the hump takes 6 seconds and repeats.')
    s.mod('MSEG 1', 'OSC 1 Wave', 0.8)
with L.step('Morph OSC 2 with a slower LFO.') as s:
    s.set('lfo1', wave='Triangle', rate=0.07, mode='Free')
    s.set('lfo2', wave='Smooth Rnd', rate=0.2, mode='Free')
    s.mods(('LFO 1', 'OSC 2 Wave', 0.4), ('LFO 2', 'OSC 2 Pan', 0.5))
    s.explain('A 6-second MSEG against a 14-second LFO means the two layers drift in and out of step, so the blend keeps '
              'changing over minutes.')
with L.step('Soft filter and slow envelope.') as s:
    s.set('vcf1', model='SVF', response='LP 12', cutoff=2400, reso=0.2, keytrack=0.3)
    s.set('env1', attack=1.5, decay=3.0, sustain=0.85, release=4.0)
with L.step('Echoes into a huge reverb.') as s:
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/4', divr='1/4', feedback=0.45, highcut=4000, mix=1.0)
    s.set('reverb1', model='Lush', size=0.9, decay=8.0, mix=1.0)
    s.lane(1, send1=0.45, send2=0.25)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.25))
    s.macro('B', 'Motion: faster tide', ('MSEG 1 Time', -0.3), ('LFO 1 Rate', 0.15))
    s.macro('C', 'Space: echoes and reverb', ('Lane 1 Send Aux 1', 0.3), ('Lane 1 Send Aux 2', 0.25))
    s.macro('D', 'Character: shimmer', ('OSC 2 Volume', 0.3))
L.playing('Hold rich chords (add the 7th or 9th) and let them evolve. It shines on long, sparse ambient parts.')
L.more('Change OSC 1 to the Bell Partials table for a chiming pad.', 'Switch OSC 1 Engine to Additive and set Stretch to '
       '+0.2 for an inharmonic, glassy shimmer.', 'Draw your own MSEG shape: a fast rise and long fall makes a "breathing" pad.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(25, 'Frozen Breath', P4, ['Ambient', 'Cinematic'], 'A granular cloud',
           'A cloud of breathy, frozen texture: a filtered noise-and-choir source fed into TextureVerb, which scatters, '
           'reverses and smears it into a granular haze you can freeze.',
           ['TextureVerb: Grain, Density, Spread, Jitter and Reverse', 'Freeze', 'An effect chain on an aux bus',
            'Macros on effects'],
           aud={'len': 10.0, 'notes': [[0, 60, 5.0, 90], [0, 67, 5.0, 80]]})
L.blurb = 'A granular cloud of breathy, frozen texture you can stop in time.'
with L.step('A breathy source.') as s:
    s.text('INIT.')
    s.set('osc1', table='Choir', wave=0.2)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'NOISE 1')
    s.set('noise1', type='Pink', vol=0.3)
    s.set('vcf1', model='SVF', response='BP 12', cutoff=1200, reso=0.45, keytrack=0.5)
    s.set('env1', attack=2.0, decay=2.0, sustain=1.0, release=5.0)
with L.step('Build the cloud on Aux 3.') as s:
    s.fx(4, 1, 'TEXTURE 1')
    s.set('texture1', grain=220.0, density=0.8, pitch=0.0, spread=0.5, reverse=0.5, feedback=0.7, jitter=0.6, damping=0.4,
          mix=1.0)
    s.fx(4, 2, 'REVERB 2')
    s.set('reverb2', model='Lush', size=0.8, decay=8.0, mix=0.4)
    s.lane(1, send3=0.6)
    s.explain('Grain is how long each fragment is, Density how many overlap, Spread how far apart in time they are taken, '
              'Jitter how irregular the timing is and Reverse how many play backwards. Feedback recirculates the cloud so '
              'it builds. REVERB 2 after it on the same bus melts the grains together.')
with L.step('Freeze it.') as s:
    s.text('Turn on <b>Freeze</b> on TEXTURE 1 while a chord is sounding, then let go of the keys. The cloud keeps '
           'churning on what it last heard. Play new notes over it, then turn Freeze off to let it fade. (Freeze is a '
           'switch, so it is left off in the preset; automate it in REAPER for timed freezes.)')
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: source band', ('VCF 1 Cutoff', 0.3))
    s.macro('B', 'Motion: grains pitch up, to +12 st', ('TEXTURE 1 Pitch', 0.25))
    s.macro('C', 'Space: cloud', ('Lane 1 Send Aux 3', 0.3), ('TEXTURE 1 Feedback', 0.2))
    s.macro('D', 'Character: longer grains', ('TEXTURE 1 Grain', 0.3))
L.playing('Play slow chords, freeze, then play a melody over the frozen cloud.')
L.more('Set TEXTURE 1 Pitch to -12 for a dark, subterranean cloud.', 'Feed a plucked recipe (lesson 17) into the same '
       'TextureVerb settings for a granular harp.', 'Set Grain to 30 ms and Jitter to 100% for a crackling, insect-like texture.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(26, 'Ascension Riser', P4, ['Cinematic', 'Game'], 'A tempo-free riser',
           'An eight-second riser: detuned saws and noise climb an octave while the filter opens, the detune widens and the '
           'reverb grows, all driven by one MSEG ramp.',
           ['Drawing a custom MSEG shape', 'One modulator driving five targets', 'Modulating sends',
            'Building tension with several parameters at once'],
           aud={'len': 12.0, 'notes': [[0, 48, 8.5, 110]]})
L.blurb = 'An eight-second riser: saws and noise climb as the filter, detune and reverb grow.'
with L.step('The source.') as s:
    s.text('INIT.')
    s.set('osc1', wave=SAW, univoices=7, unidetune=0.15, uniwidth=1.0)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'NOISE 1')
    s.set('noise1', type='White', vol=0.1)
    s.set('vcf1', cutoff=200, reso=0.4, keytrack=0.0)
with L.step('Draw an eight-second ramp.') as s:
    s.text('Open <b>MSEG 1</b>. Right-click and choose <b>Ramp down (saw)</b>, which draws a line from top to bottom. Drag '
           'the first point to the bottom and the last point to the top: now it ramps up.')
    s.set('mseg1', loop='One Shot', time=8.0)
    s.mseg(1, [(0, 0, 0), (1, 1, 0)], 0, 1, 'The ramp is one grid unit long; Time 8x makes it last 8 seconds.')
with L.step('Let the ramp drive everything.') as s:
    s.mods(('MSEG 1', 'VCF 1 Cutoff', 0.6), ('MSEG 1', 'OSC 1 Tune', 0.125), ('MSEG 1', 'NOISE 1 Volume', 0.4),
           ('MSEG 1', 'OSC 1 Detune', 0.3), ('MSEG 1', 'Lane 1 Send Aux 1', 0.4))
    s.explain('Tension comes from many things rising together: pitch (one octave), brightness, noise, width and space. '
              'Any one alone sounds like a filter sweep; all five sound like something is coming.')
with L.step('Envelope.') as s:
    s.set('env1', attack=0.5, decay=1.0, sustain=1.0, release=3.0)
with L.step('Space.') as s:
    s.set('reverb1', model='Lush', size=0.85, decay=6.0, mix=1.0)
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/8', divr='1/8', feedback=0.5, mix=1.0)
    s.lane(1, send1=0.1, send2=0.15)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.2))
    s.macro('B', 'Motion: faster rise', ('MSEG 1 Time', -0.4))
    s.macro('C', 'Space: echoes', ('Lane 1 Send Aux 2', 0.3))
    s.macro('D', 'Grit: more noise', ('NOISE 1 Volume', 0.3))
L.playing('Start the note eight seconds before the drop. Release on the downbeat and let the reverb tail carry it.')
L.more('For a downlifter, drag the MSEG points back the other way (start high, end low) so everything falls.',
       'Turn on MSEG 1 Sync and set Time to 4x: the one-unit ramp then lasts four beats, exactly one bar of 4/4 at the '
       'host tempo (8x makes it two bars), so it always lands on the downbeat.', 'Add LFO 1 (Square, synced, 1/16) to Lane 1 Volume via MSEG 1 for a stuttering, accelerating gate.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(27, 'Northwind', P4, ['Ambient', 'Cinematic', 'Game'], 'Wind and weather from noise',
           'A convincing, ever-changing wind: whistling band-passed noise and a low rumble, gusting on random LFOs, with a '
           'diffuse comb adding eerie overtones.',
           ['Noise colours', 'Resonant band-pass for whistling', 'Random LFOs as weather', 'The Diffuse comb mode',
            'Filter Spread for stereo'],
           aud={'len': 12.0, 'notes': [[0, 60, 9.0, 100]]})
L.blurb = 'An ever-changing wind: whistling, gusting noise with a low rumble.'
with L.step('The whistle.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'NOISE 1')
    s.set('noise1', type='Pink', vol=0.6, width=1.0)
    s.set('vcf1', model='SVF', response='BP 12', cutoff=700, reso=0.75, keytrack=0.0)
with L.step('Gusts.') as s:
    s.set('lfo1', wave='Smooth Rnd', rate=0.25, mode='Free')
    s.set('lfo2', wave='Smooth Rnd', rate=0.13, mode='Free')
    s.set('lfo3', wave='Smooth Rnd', rate=0.4, mode='Free')
    s.mods(('LFO 1', 'VCF 1 Cutoff', 0.25), ('LFO 2', 'NOISE 1 Volume', 0.25), ('LFO 3', 'VCF 1 Spread', 0.5))
    s.explain('The whistle wanders in pitch, the level gusts on a slower cycle, and Spread separates the left and right '
              'filters so the wind moves across the stereo field.')
with L.step('Eerie overtones.') as s:
    s.slot(1, 3, 'COMB 1')
    s.set('comb1', mode='Diffuse', feedback=0.6, damping=0.5, mix=0.3)
    s.explain('Diffuse mode spreads the comb across four delay lines, a small metallic space that rings faintly in the wind '
              'like air across a chimney.')
with L.step('A low rumble.') as s:
    s.slot(2, 1, 'NOISE 2')
    s.set('noise2', type='Brown', vol=0.4)
    s.slot(2, 2, 'VCF 2')
    s.set('vcf2', model='Ladder', cutoff=250, reso=0.1, keytrack=0.0)
with L.step('Envelope and space.') as s:
    s.set('env1', attack=1.5, decay=1.0, sustain=1.0, release=3.0)
    s.set('reverb1', model='Classic', size=0.8, decay=4.0, mix=1.0)
    s.lane(1, send1=0.3)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: whistle pitch', ('VCF 1 Cutoff', 0.25))
    s.macro('B', 'Motion: stronger gusts', ('LFO 1 Rate', 0.2), ('LFO 2 Rate', 0.2))
    s.macro('C', 'Space: open plain', ('Lane 1 Send Aux 1', 0.3))
    s.macro('D', 'Character: from whistling breeze to roaring storm', ('VCF 1 Reso', -0.4), ('NOISE 2 Volume', 0.3))
L.playing('Hold any key: pitch does not matter. Layer two notes for two independent winds.')
L.more('Change NOISE 1 to Crackle (Density 30%) and lower VCF 1 to 2 kHz for rain on a roof.', 'Set VCF 1 Reso to 90% for a '
       'howling, ghostly wind.', 'Map the mod wheel to VCF 1 Cutoff and perform the gusts by hand.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(28, 'Broken Automaton', P4, ['Game', 'Prog'], 'A glitch rhythm from step sequencers',
           'A stuttering, broken-machine rhythm: a mapper gates the volume in a sixteen-step pattern, a second mapper jumps '
           'the pitch, and a synced sample-and-hold LFO crushes and morphs every step differently.',
           ['A mapper as a rhythmic gate', 'A second mapper as a pitch sequencer', 'Synced sample-and-hold',
            'The Decimate shaper for lo-fi crunch', 'A synced square LFO for ping-pong panning'],
           aud={'len': 8.0, 'notes': [[0, 48, 6.0, 100]]})
L.blurb = 'A stuttering, broken-machine glitch rhythm from one held note.'
with L.step('A digital source, crunched.') as s:
    s.text('INIT.')
    s.set('osc1', table='Digital Bits', wave=0.4)
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'SHAPE 1')
    s.set('shape1', mode='Decimate', drive=0.4, mix=1.0)
    s.set('vcf1', model='SVF', response='LP 12', cutoff=4000, reso=0.2)
    s.explain('Decimate holds samples to lower the effective sample rate: deliberately aliased, metallic crunch.')
with L.step('A sixteen-step gate.') as s:
    s.text('Open <b>MAP 1</b>.')
    s.set('map1', mode='Step Seq', steps=16, div='1/16')
    s.mapper(1, [0, -1, 0, 0, -1, 0, -1, -1, 0, 0, -1, 0, -1, 0, 0, -1],
             'Draw the 16 bars: on the steps marked "down" pull the bar to the bottom, leave the others at the centre line. '
             'Pattern: on, down, on, on, down, on, down, down, on, on, down, on, down, on, on, down.')
    s.mod('Map 1', 'Lane 1 Volume', 0.6)
    s.explain('A bar at the centre leaves the lane at full volume; a bar at the bottom pulls it down by 60% of the volume '
              'range, which is effectively silence. The result is a stuttering rhythmic gate.')
with L.step('A pitch sequence.') as s:
    s.text('Open <b>MAP 2</b>, right-click and choose <b>Random</b>.')
    s.set('map2', mode='Step Seq', steps=12, div='1/16')
    s.mapper(2, [0.0, 0.58, 0.0, 1.0, 0.25, 0.0, -0.42, 0.58, 0.0, 0.83, 0.0, -0.17],
             'The finished preset has its own random pattern; yours will differ, which is the point. Steps 12 makes it '
             'cycle against the 16-step gate.')
    s.mod('Map 2', 'OSC 1 Tune', 0.125)
    s.explain('With +12.5% (12 semitones) a full bar is an octave up. Intervals that fall between semitones sound broken and '
              'mechanical, which suits this patch.')
with L.step('Crush and morph every step.') as s:
    s.set('lfo1', wave='S&H', sync=True, div='1/16', mode='Retrig')
    s.set('lfo2', wave='Square', sync=True, div='1/8', mode='Retrig')
    s.mods(('LFO 1', 'SHAPE 1 Drive', 0.3), ('LFO 1', 'OSC 1 Wave', 0.4), ('LFO 2', 'Lane 1 Pan', 0.4))
    s.explain('LFO 1 picks a new random value on every sixteenth, so each step has its own crunch and timbre. LFO 2, a '
              'synced square, throws the lane left and right every eighth note.')
with L.step('Envelope and echoes.') as s:
    s.set('env1', attack=0.001, decay=1.0, sustain=1.0, release=0.2)
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/16', divr='1/16', feedback=0.3, mix=1.0)
    s.lane(1, send2=0.2)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.25))
    s.macro('B', 'Motion: fewer pitch jumps as you turn it up', ('MAP 2 Amount', -0.6))
    s.macro('C', 'Space: echoes', ('Lane 1 Send Aux 2', 0.3))
    s.macro('D', 'Grit: crunch', ('SHAPE 1 Drive', 0.35))
L.playing('Hold one note; change notes on the bar. Works from 90 to 160 BPM.')
L.more('Set MAP 1 Division to 1/32 for a buzzing, tape-stop-like stutter.', 'Set Map 2 Steps to 7 for an even more '
       'irregular melody.', 'Change OSC 1 to an FM module (Ratio 2.5) for metallic glitches.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(29, 'Clockwork Rain', P4, ['Ambient', 'Game'], 'A generative physical-modelling texture',
           'A gently self-playing texture of tiny glass and metal strikes, like rain on a clockwork machine: a patterned '
           'exciter strikes a glass resonator, and random LFOs keep changing the strike and the body.',
           ['The Pattern exciter mode', 'Random modulation of physical parameters', 'Comb Diffuse as a small metal room',
            'Generative patches'],
           aud={'len': 10.0, 'notes': [[0, 72, 7.0, 90], [0, 79, 7.0, 80]]})
L.blurb = 'A self-playing texture of tiny glass and metal strikes, like rain on clockwork.'
with L.step('Repeated strikes.') as s:
    s.text('INIT.')
    s.slot(1, 1, 'EXC 1')
    s.set('exc1', mode='Pattern', rate=9.0, decay=5.0, color=0.5, level=0.7)
    s.explain('Pattern mode strikes again and again at Rate, 9 times a second here, for as long as you hold the key.')
with L.step('A glass body.') as s:
    s.slot(1, 2, 'RES 1')
    s.set('res1', profile='Glass', decay=1.8, damping=0.3, spread=0.4, mix=1.0)
with L.step('A small metal room.') as s:
    s.slot(1, 3, 'COMB 1')
    s.set('comb1', mode='Diffuse', feedback=0.75, damping=0.4, mix=0.35)
    s.slot(1, 4, 'VCF 1')
    s.set('vcf1', model='SVF', response='LP 12', cutoff=9000, reso=0.0, keytrack=0.0)
with L.step('Make every strike different.') as s:
    s.set('lfo1', wave='S&H', rate=2.7, mode='Free')
    s.set('lfo2', wave='S&H', rate=3.9, mode='Free')
    s.set('lfo3', wave='Smooth Rnd', rate=0.3, mode='Free')
    s.mods(('LFO 1', 'RES 1 Bright', 0.4), ('LFO 2', 'EXC 1 Color', 0.5), ('LFO 3', 'EXC 1 Rate', 0.15))
    s.explain('Two sample-and-hold LFOs at unrelated rates change the body\'s brightness and the strike\'s hardness, while '
              'a slow random LFO speeds up and slows down the rain. Nothing repeats.')
with L.step('Envelope and space.') as s:
    s.set('env1', attack=0.2, decay=1.0, sustain=1.0, release=3.0)
    s.set('reverb1', model='Classic', size=0.6, decay=3.0, mix=1.0)
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/8.', divr='1/8.', feedback=0.4, mix=1.0)
    s.lane(1, send1=0.3, send2=0.25)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: brightness', ('VCF 1 Cutoff', 0.15), ('RES 1 Bright', 0.3))
    s.macro('B', 'Motion: heavier rain', ('EXC 1 Rate', 0.25))
    s.macro('C', 'Space: echoes', ('Lane 1 Send Aux 1', 0.25), ('Lane 1 Send Aux 2', 0.25))
    s.macro('D', 'Character: metal', ('COMB 1 Mix', 0.4))
L.playing('Hold two or three high notes, a fifth or an octave apart, and leave them. Each note is its own tuned body.')
L.more('Change RES 1 Profile to Marimba for wooden rain.', 'Set EXC 1 Rate to 2 Hz for a slow, music-box-like drip.',
       'Route Key Follow to EXC 1 Rate (+20%) so higher notes rain faster.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(30, 'Seance Room', P4, ['Ambient', 'Cinematic', 'Game'], 'A haunted texture, and Haunt',
           'A ghostly, inharmonic texture: additive partials stretched off the harmonic series, ring-modulated and phased, '
           'with a reversed, octave-down TextureVerb shadow. Then Haunt makes the whole patch wander.',
           ['The Additive engine and Stretch', 'The Phaser filter model', 'TextureVerb pitched down and reversed',
            'Haunt with Follow and Capture'],
           aud=chord_aud([62, 68, 73], length=10.0, hold=7.0, vel=90))
L.blurb = 'A ghostly, inharmonic texture made to be haunted.'
with L.step('Stretched partials.') as s:
    s.text('INIT.')
    s.set('osc1', table='Ghost', engine='Additive', partials=24, stretch=-0.3, wave=0.3)
    s.explain('The Additive engine rebuilds the table from sine partials. Negative Stretch squeezes them below the harmonic '
              'series, so the tone sounds hollow, ghostly and slightly out of this world.')
with L.step('Ring and phase.') as s:
    s.slot(1, 3, 'VCF 1')
    s.slot(1, 2, 'RING 1')
    s.set('ring1', source='Triangle', tune=6.0, fine=50.0, mix=0.4)
    s.set('vcf1', model='Phaser', cutoff=800, reso=0.6, keytrack=0.0)
    s.explain('The Phaser model is eight all-pass stages with feedback: sweeping notches rather than a slope.')
with L.step('Drift.') as s:
    s.set('lfo1', wave='Smooth Rnd', rate=0.1, mode='Free')
    s.mods(('LFO 1', 'VCF 1 Cutoff', 0.2), ('LFO 1', 'RING 1 Fine', 0.2))
with L.step('Slow envelope and a reversed shadow.') as s:
    s.set('env1', attack=2.0, decay=1.0, sustain=1.0, release=5.0)
    s.fx(4, 1, 'TEXTURE 1')
    s.set('texture1', pitch=-12.0, reverse=0.6, feedback=0.5, grain=200.0, mix=1.0)
    s.set('reverb1', model='Lush', size=0.85, decay=7.0, mix=1.0)
    s.lane(1, send1=0.35, send3=0.35)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: phaser', ('VCF 1 Cutoff', 0.25))
    s.macro('B', 'Motion: drift', ('LFO 1 Rate', 0.2))
    s.macro('C', 'Space: shadow and hall', ('Lane 1 Send Aux 3', 0.3), ('Lane 1 Send Aux 1', 0.25))
    s.macro('D', 'Character: stranger', ('RING 1 Mix', 0.4), ('OSC 1 Stretch', -0.2))
with L.step('Now haunt it.') as s:
    s.text('Press <b>HAUNT</b> in the toolbar and set <b>Depth</b> to about 45% and <b>Speed</b> to about 30%. Every unlocked '
           'control starts to wander around its setting; pale blue ghost pointers show where each knob has drifted. Turn on '
           '<b>FOLLOW</b> and the drift grows when you play hard and settles when you stop. When it lands somewhere you love, '
           'press <b>CAPTURE</b> to keep it. (Haunt is a performance setting, so it is not stored in the preset.)')
L.playing('Hold a cluster or a tritone in the middle of the keyboard and let it breathe. With Follow on, dig in to make it stir.')
L.more('Set OSC 1 Stretch to +0.4 for a brighter, bell-like ghost.', 'Close the Modulators padlock before haunting so only '
       'the sound, not the movement, wanders.', 'Set TEXTURE 1 Pitch to -24 and Feedback to 80% for a deep, bottomless shadow.')

# ---------------------------------------------------------------------------------------------------------------------
L = lesson(31, 'Wanderer Compass', P4, ['Ambient', 'Prog', 'Cinematic'], 'A one-hand morph on the XY pads',
           'A pad designed to be played with the mouse as much as the keys: XY 1 morphs the tone between four characters '
           '(dark, bright, resonant and folded) and XY 2 moves it through space.',
           ['Assigning several targets to an XY pad', 'Designing for four corners', 'XY pads as global performance sources'],
           aud=chord_aud([55, 59, 62, 66], length=8.0, hold=5.0, vel=90))
L.blurb = 'A pad played as much with the mouse as the keys: XY 1 morphs four characters, XY 2 moves the space.'
with L.step('The sound at the centre.') as s:
    s.text('INIT.')
    s.set('osc1', table='Phase Warp', wave=0.0, univoices=3, unidetune=0.15)
    s.slot(1, 2, 'OSC 2')
    s.set('osc2', table='Organ Bars', wave=0.5, tune=12, vol=0.4)
    s.slot(1, 3, 'VCF 1')
    s.set('vcf1', cutoff=1200, reso=0.25, keytrack=0.5)
    s.slot(1, 4, 'SHAPE 1')
    s.set('shape1', mode='Wavefold', drive=0.5, mix=0.0)
    s.set('env1', attack=0.4, decay=1.5, sustain=0.9, release=1.5)
with L.step('XY 1: left to right is dark to bright.') as s:
    s.text('Open the XY page.')
    s.xy(1, 'x', 1, 'OSC 1 Wave', 0.6)
    s.xy(1, 'x', 2, 'VCF 1 Cutoff', 0.35)
    s.explain('The centre of a pad is the sound as stored. Moving right pushes each X target up by its amount, moving left '
              'pushes it down by the same amount.')
with L.step('XY 1: bottom to top is smooth to resonant and folded.') as s:
    s.xy(1, 'y', 1, 'VCF 1 Reso', 0.3)
    s.xy(1, 'y', 2, 'SHAPE 1 Mix', 0.6)
    s.explain('Now the four corners are four different sounds: dark and smooth bottom left, bright and smooth bottom right, '
              'dark and folded top left, bright, folded and screaming top right.')
with L.step('XY 2: space.') as s:
    s.set('reverb1', model='Lush', size=0.8, decay=5.0, mix=1.0)
    s.set('delay1', mode='Ping Pong', sync=True, divl='1/8.', divr='1/8.', feedback=0.45, mix=1.0)
    s.lane(1, send1=0.2, send2=0.1)
    s.xy(2, 'x', 1, 'Lane 1 Send Aux 1', 0.5)
    s.xy(2, 'y', 1, 'Lane 1 Send Aux 2', 0.4)
with L.step('Map the controls.') as s:
    s.macro('A', 'Tone: filter', ('VCF 1 Cutoff', 0.25))
    s.set('lfo1', wave='Triangle', rate=0.2, mode='Free')
    s.mod('LFO 1', 'OSC 1 Wave', 0.25, via='Macro B')
    s.L.macros['B'] = 'Motion: slow wavetable sweep'
    s.macro('C', 'Space: reverb', ('Lane 1 Send Aux 1', 0.3))
    s.macro('D', 'Grit: fold', ('SHAPE 1 Mix', 0.5))
L.playing('Hold a chord with the left hand and drag the XY 1 dot slowly around the corners with the mouse. Record the movement '
          'as automation of XY 1 X and XY 1 Y in REAPER.')
L.more('Assign OSC 2 Volume (+40%) to XY 1 Y as well, so the top of the pad adds the organ layer.', 'Use XY 1 X as a modulation '
       'source in the MATRIX (for example to LFO 1 Rate) so the pad position also changes the speed of movement.',
       'Link the pads to a hardware XY controller with REAPER\'s parameter learn.')
