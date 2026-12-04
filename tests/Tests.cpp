// Offline test / preset-render / screenshot tool for Manticore (Linux build only, not shipped).
#include <JuceHeader.h>
#include "PluginProcessor.h"
#include "PluginEditor.h"

using namespace mc;

static int failures = 0;
#define CHECK(cond, msg) do { if (! (cond)) { ++failures; std::cout << "  FAIL: " << msg << "\n"; } else std::cout << "  ok: " << msg << "\n"; } while (0)

struct Stats { float peak = 0, rms = 0, loudest = -120, tail = 0; bool finite = true; };

static void setP (ManticoreProcessor& p, const juce::String& id, float v)
{
    auto* prm = p.apvts.getParameter (id);
    jassert (prm != nullptr);
    if (prm) prm->setValueNotifyingHost (prm->convertTo0to1 (v));
}

static void setC (ManticoreProcessor& p, const juce::String& id, const juce::String& choice)
{
    const int i = paramIndex (id);
    jassert (i >= 0);
    setP (p, id, (float) params()[(size_t) i].choices.indexOf (choice));
}

// Render a phrase: chord, then a short melody. Returns stats and optionally the audio.
static Stats renderPhrase (ManticoreProcessor& p, double sr, juce::AudioBuffer<float>* keep = nullptr, bool melody = true)
{
    const int block = 256;
    const int total = (int) (sr * (melody ? 6.0 : 3.5));
    p.prepareToPlay (sr, block);
    juce::AudioBuffer<float> out (2, total);
    out.clear();
    struct E { int pos; int note; bool on; };
    std::vector<E> ev;
    const int chord[] { 48, 55, 60, 63 };
    for (int n : chord) { ev.push_back ({ 0, n, true }); ev.push_back ({ (int) (sr * 2.0), n, false }); }
    if (melody)
    {
        const int mel[] { 60, 63, 67, 70, 67, 72 };
        for (int k = 0; k < 6; ++k)
        {
            ev.push_back ({ (int) (sr * (3.4 + 0.3 * k)), mel[k], true });
            ev.push_back ({ (int) (sr * (3.4 + 0.3 * k + 0.26)), mel[k], false });
        }
    }
    juce::AudioBuffer<float> buf (2, block);
    for (int pos = 0; pos < total; pos += block)
    {
        const int n = juce::jmin (block, total - pos);
        buf.setSize (2, n, false, false, true);
        buf.clear();
        juce::MidiBuffer midi;
        for (auto& e : ev)
            if (e.pos >= pos && e.pos < pos + n)
                midi.addEvent (e.on ? juce::MidiMessage::noteOn (1, e.note, (juce::uint8) 100) : juce::MidiMessage::noteOff (1, e.note), e.pos - pos);
        p.processBlock (buf, midi);
        for (int c = 0; c < 2; ++c) out.copyFrom (c, pos, buf, c, 0, n);
    }
    Stats st;
    double sum = 0;
    const int win = (int) (sr * 0.4);
    double wsum = 0;
    for (int i = 0; i < total; ++i)
    {
        const float l = out.getSample (0, i), r = out.getSample (1, i);
        if (! std::isfinite (l) || ! std::isfinite (r)) { st.finite = false; continue; }
        st.peak = juce::jmax (st.peak, std::abs (l), std::abs (r));
        const double e = 0.5 * ((double) l * l + (double) r * r);
        sum += e;
        wsum += e;
        if (i >= win)
        {
            const float ol = out.getSample (0, i - win), orr = out.getSample (1, i - win);
            wsum -= 0.5 * ((double) ol * ol + (double) orr * orr);
            st.loudest = juce::jmax (st.loudest, (float) (10.0 * std::log10 (juce::jmax (1e-12, wsum / win))));
        }
    }
    st.rms = (float) (10.0 * std::log10 (juce::jmax (1e-12, sum / total)));
    double tail = 0;
    for (int i = total - (int) (sr * 0.2); i < total; ++i) tail = juce::jmax (tail, (double) std::abs (out.getSample (0, i)));
    st.tail = (float) tail;
    if (keep) *keep = out;
    return st;
}

static float estimatePitch (const juce::AudioBuffer<float>& b, double sr, int from, int len)
{
    int crossings = 0, first = -1, last = -1;
    for (int i = from + 1; i < from + len; ++i)
        if (b.getSample (0, i - 1) <= 0 && b.getSample (0, i) > 0) { if (first < 0) first = i; last = i; ++crossings; }
    if (crossings < 2) return 0;
    return (float) ((crossings - 1) * sr / (double) (last - first));
}

static void writeWav (const juce::AudioBuffer<float>& b, double sr, const juce::File& f)
{
    f.deleteFile();
    juce::WavAudioFormat wav;
    std::unique_ptr<juce::AudioFormatWriter> w (wav.createWriterFor (new juce::FileOutputStream (f), sr, 2, 24, {}, 0));
    if (w) w->writeFromAudioSampleBuffer (b, 0, b.getNumSamples());
}

// ------------------------------------------------------------------ commands
static void dumpParams (const juce::File& f)
{
    juce::Array<juce::var> arr;
    for (const auto& d : params())
    {
        auto* o = new juce::DynamicObject();
        o->setProperty ("id", d.id);
        o->setProperty ("type", d.type == ParamDef::Choice ? "choice" : d.type == ParamDef::Bool ? "bool" : "float");
        o->setProperty ("min", d.min); o->setProperty ("max", d.max); o->setProperty ("def", d.def);
        o->setProperty ("unit", d.unit);
        o->setProperty ("name", d.name);
        o->setProperty ("tip", d.tip);
        o->setProperty ("caption", d.caption);
        juce::Array<juce::var> ch;
        for (auto& c : d.choices) ch.add (c);
        o->setProperty ("choices", ch);
        o->setProperty ("mod", d.mod);
        arr.add (juce::var (o));
    }
    f.replaceWithText (juce::JSON::toString (juce::var (arr)));
    std::cout << "wrote " << params().size() << " parameters, " << destParams().size() << " mod destinations\n";
}

// ------------------------------------------------------------------ 1.2 engine
static juce::AudioBuffer<float> renderNote (ManticoreProcessor& p, double sr, int note, double secs, bool offline = false)
{
    p.setNonRealtime (offline);
    p.prepareToPlay (sr, 256);
    const int total = (int) (sr * secs);
    juce::AudioBuffer<float> out (2, total), buf (2, 256);
    for (int pos = 0; pos < total; pos += 256)
    {
        const int n = juce::jmin (256, total - pos);
        buf.setSize (2, n, false, false, true);
        buf.clear();
        juce::MidiBuffer midi;
        if (pos == 0) midi.addEvent (juce::MidiMessage::noteOn (1, note, (juce::uint8) 100), 0);
        p.processBlock (buf, midi);
        for (int c = 0; c < 2; ++c) out.copyFrom (c, pos, buf, c, 0, n);
    }
    return out;
}

// frequency of the strongest partial between from and to seconds (DFT scan with parabolic refinement)
static double peakHz (const juce::AudioBuffer<float>& b, double sr, double lo, double hi)
{
    const int start = (int) (sr * 0.3), len = (int) (sr * 0.5);
    auto mag = [&] (double f)
    {
        double re = 0, im = 0;
        for (int i = 0; i < len; ++i)
        {
            const double w = 0.5 - 0.5 * std::cos (2.0 * juce::MathConstants<double>::pi * i / (len - 1));
            const double ph = 2.0 * juce::MathConstants<double>::pi * f * i / sr;
            re += w * b.getSample (0, start + i) * std::cos (ph);
            im -= w * b.getSample (0, start + i) * std::sin (ph);
        }
        return std::sqrt (re * re + im * im);
    };
    double best = lo, bm = 0;
    for (double f = lo; f <= hi; f *= std::pow (2.0, 2.0 / 1200.0)) { const double m = mag (f); if (m > bm) { bm = m; best = f; } }
    double step = best * (std::pow (2.0, 2.0 / 1200.0) - 1.0);
    for (int k = 0; k < 20; ++k)
    {
        const double a = mag (best - step), c = mag (best + step);
        if (a > bm) { best -= step; bm = a; } else if (c > bm) { best += step; bm = c; } else step *= 0.5;
    }
    return best;
}

static void engine12Tests()
{
    auto E = [] (Kind k, int i) { return (float) gridEntryOf (k, i); };
    {
        std::cout << "Voice oversampling\n";
        struct Case { const char* name; std::function<void (ManticoreProcessor&)> set; int at48, at96; };
        std::vector<Case> cases {
            { "Init (Ladder)", [] (ManticoreProcessor&) {}, 2, 1 },
            { "clean SVF", [] (ManticoreProcessor& p) { setP (p, pid (Kind::Vcf, 0, vp::model), 2.0f); }, 1, 1 },
            { "SVF with Drive", [] (ManticoreProcessor& p) { setP (p, pid (Kind::Vcf, 0, vp::model), 2.0f); setP (p, pid (Kind::Vcf, 0, vp::drive), 0.3f); }, 2, 1 },
            { "FM", [&] (ManticoreProcessor& p) { setP (p, id::slot (1, 0), E (Kind::FM, 0)); }, 4, 2 },
            { "Sync", [] (ManticoreProcessor& p) { setP (p, pid (Kind::Vcf, 0, vp::model), 2.0f); setP (p, pid (Kind::Osc, 0, op::fx1Type), 1.0f); setP (p, pid (Kind::Osc, 0, op::fx1Amt), 0.5f); }, 4, 2 },
            { "Shape", [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Vcf, 0, vp::model), 2.0f); setP (p, id::slot (0, 3), E (Kind::Shape, 0)); }, 2, 1 },
        };
        for (auto& c : cases)
            for (double r : { 48000.0, 96000.0 })
            {
                ManticoreProcessor p;
                p.loadInit();
                c.set (p);
                renderNote (p, r, 60, 0.1);
                const int want = r < 60000 ? c.at48 : c.at96;
                CHECK (p.engine.oversampling() == want, juce::String (c.name) + " at " + juce::String (r / 1000.0, 0) + " kHz runs at " + juce::String (p.engine.oversampling()) + "x");
            }
        ManticoreProcessor p;
        p.loadInit();
        renderNote (p, 48000.0, 60, 0.1, true);
        CHECK (p.engine.oversampling() == 4, "offline render (freeze) uses 4x");
        // switching factor while a note plays: no blow-up, no big jump
        p.loadInit();
        p.setNonRealtime (false);
        p.prepareToPlay (48000.0, 256);
        juce::AudioBuffer<float> buf (2, 256);
        float worst = 0, prev = 0;
        bool fin = true;
        for (int b = 0; b < 200; ++b)
        {
            buf.clear();
            juce::MidiBuffer midi;
            if (b == 0) midi.addEvent (juce::MidiMessage::noteOn (1, 48, (juce::uint8) 100), 0);
            if (b == 60) setP (p, id::slot (1, 0), E (Kind::FM, 0));
            if (b == 120) setP (p, id::slot (1, 0), 0.0f);
            p.processBlock (buf, midi);
            for (int i = 0; i < 256; ++i) { const float x = buf.getSample (0, i); fin = fin && std::isfinite (x); if (b > 2) worst = juce::jmax (worst, std::abs (x - prev)); prev = x; }
        }
        CHECK (fin && worst < 0.5f, "switching 2x/4x/2x mid-note stays smooth (largest step " + juce::String (worst, 3) + ")");
    }
    {
        std::cout << "Ladder filters\n";
        for (int model : { 0, 1, 3 })
            for (double r : { 44100.0, 48000.0, 96000.0 })
                for (float fc : { 1000.0f, 4000.0f })
                {
                    ManticoreProcessor p;
                    p.loadInit();
                    setP (p, id::slot (0, 0), E (Kind::Exc, 0)); setP (p, pid (Kind::Exc, 0, xp::mode), 0.0f);
                    setP (p, pid (Kind::Vcf, 0, vp::model), (float) model); setP (p, pid (Kind::Vcf, 0, vp::cutoff), fc);
                    setP (p, pid (Kind::Vcf, 0, vp::reso), 1.0f); setP (p, pid (Kind::Vcf, 0, vp::keytrack), 0.0f);
                    auto out = renderNote (p, r, 60, 0.9);
                    const double f = peakHz (out, r, fc * 0.7, fc * 1.3);
                    const double cents = 1200.0 * std::log2 (f / fc);
                    CHECK (std::abs (cents) < 15.0, juce::String (model == 0 ? "Ladder" : model == 1 ? "Cascade" : "Diode") + " self-oscillates in tune at "
                           + juce::String ((int) fc) + " Hz, " + juce::String (r / 1000.0, 1) + " kHz (" + juce::String (cents, 1) + " cents)");
                }
    }
    {
        std::cout << "Classic table\n";
        const auto& T = mc::dsp::WavetableBank::get().table (0);
        // frame 4 is an exact saw: harmonic k at 1/k
        const float* c = T.cycle (4, 0);
        const int N = mc::dsp::Wavetable::N;
        double worst = 0;
        double a1 = 0;
        for (int k = 1; k <= 16; ++k)
        {
            double re = 0, im = 0;
            for (int i = 0; i < N; ++i) { re += c[i] * std::cos (2.0 * juce::MathConstants<double>::pi * k * i / N); im += c[i] * std::sin (2.0 * juce::MathConstants<double>::pi * k * i / N); }
            const double a = std::sqrt (re * re + im * im);
            if (k == 1) a1 = a;
            worst = juce::jmax (worst, std::abs (20.0 * std::log10 (a / a1 * k)));
        }
        CHECK (worst < 0.05, "frame 4 is a true saw (worst harmonic " + juce::String (worst, 3) + " dB off 1/k)");
        float lo = 1e9f, hi = 0;
        for (int note = 36; note <= 96; ++note)
        {
            const float f0 = 440.0f * std::exp2 ((note - 69) / 12.0f);
            const float top = f0 * (float) mc::dsp::Wavetable::harmonics (mc::dsp::WavetableBank::mipFor (20000.0f / f0));
            lo = juce::jmin (lo, top); hi = juce::jmax (hi, top);
        }
        CHECK (hi <= 20000.0f && lo >= 13900.0f, "highest harmonic stays between " + juce::String (lo / 1000.0f, 1) + " and " + juce::String (hi / 1000.0f, 1) + " kHz (C2-C7)");
        CHECK (mc::dsp::Wavetable::harmonics (0) == 512 && mc::dsp::Wavetable::harmonics (2) == 256 && mc::dsp::Wavetable::harmonics (17) >= 1, "half-octave mip ladder");
    }
    {
        std::cout << "1.1 sessions\n";
        ManticoreProcessor a;
        a.loadInit();
        setP (a, pid (Kind::Osc, 0, op::wave), 2.0f / 3.0f);     // 1.1's saw position
        auto st = a.apvts.copyState();
        st.setProperty ("presetName", "Old", nullptr);
        juce::MemoryBlock mb;
        if (auto xml = st.createXml()) juce::AudioProcessor::copyXmlToBinary (*xml, mb);   // no "engine" tag, like a 1.1 session
        ManticoreProcessor b;
        b.setStateInformation (mb.getData(), (int) mb.getSize());
        const float w = b.apvts.getRawParameterValue (pid (Kind::Osc, 0, op::wave))->load();
        CHECK (std::abs (w - 4.0f / 7.0f) < 1e-3f, "a 1.1 Classic saw (0.667) loads as the 1.2 saw (" + juce::String (w, 4) + ")");
        juce::MemoryBlock mb2;
        b.getStateInformation (mb2);
        ManticoreProcessor c2;
        c2.setStateInformation (mb2.getData(), (int) mb2.getSize());
        CHECK (std::abs (c2.apvts.getRawParameterValue (pid (Kind::Osc, 0, op::wave))->load() - w) < 1e-5f, "a 1.2 session is not migrated twice");
    }
}

static void unitTests()
{
    const double sr = 48000.0;
    {
        std::cout << "Init patch\n";
        ManticoreProcessor p;
        p.loadInit();
        juce::AudioBuffer<float> b;
        auto st = renderPhrase (p, sr, &b, false);
        CHECK (st.finite, "finite output");
        CHECK (st.peak > 0.05f && st.peak < 2.0f, "audible, sane level (peak " + juce::String (st.peak, 3) + ")");
        // single note pitch check with a sine
        ManticoreProcessor q;
        q.loadInit();
        setC (q, "osc1_table", "Classic");
        setP (q, "osc1_wave", 0.0f);
        setP (q, id::slot (0, 1), 0);
        q.prepareToPlay (sr, 512);
        juce::AudioBuffer<float> buf (2, 512);
        juce::AudioBuffer<float> all (2, 48128);
        for (int pos = 0; pos < 48000; pos += 512)
        {
            buf.clear();
            juce::MidiBuffer m;
            if (pos == 0) m.addEvent (juce::MidiMessage::noteOn (1, 69, (juce::uint8) 100), 0);
            q.processBlock (buf, m);
            for (int c = 0; c < 2; ++c) all.copyFrom (c, pos, buf, c, 0, 512);
        }
        const float f = estimatePitch (all, sr, 4800, 38000);
        CHECK (std::abs (f - 440.0f) < 1.0f, "A4 sine pitch = " + juce::String (f, 2) + " Hz");
    }
    {
        std::cout << "Every generator module in the grid\n";
        const auto& entries = gridEntries();
        for (size_t e = 1; e < entries.size(); e += 1)
        {
            const auto ge = entries[e];
            if (ge.inst != 0) continue;
            ManticoreProcessor p;
            p.loadInit();
            // OSC 1 in slot 1, the module under test in slot 2 (or slot 1 for generators)
            const bool gen = ge.kind == Kind::Osc || ge.kind == Kind::FM || ge.kind == Kind::Noise || ge.kind == Kind::Exc;
            if (gen) { setP (p, id::slot (0, 0), (float) e); setP (p, id::slot (0, 1), 0); }
            else { setP (p, id::slot (0, 0), ge.kind == Kind::Res || ge.kind == Kind::Comb ? 11.0f : 1.0f); setP (p, id::slot (0, 1), (float) e); }
            auto st = renderPhrase (p, sr, nullptr, false);
            CHECK (st.finite && st.peak > 0.005f && st.peak < 4.0f, moduleName (ge.kind, 0) + " peak " + juce::String (st.peak, 3));
        }
        // every filter model and response
        const auto& vdef = params()[(size_t) paramIndex ("vcf1_model")];
        for (int m = 0; m < vdef.choices.size(); ++m)
            for (int r = 0; r < 12; r += 1)
            {
                ManticoreProcessor p;
                p.loadInit();
                setP (p, "vcf1_model", (float) m);
                setP (p, "vcf1_response", (float) r);
                setP (p, "vcf1_reso", 0.95f);
                setP (p, "vcf1_drive", 0.6f);
                auto st = renderPhrase (p, sr, nullptr, false);
                if (! (st.finite && st.peak < 8.0f))
                {
                    ++failures;
                    std::cout << "  FAIL: filter " << vdef.choices[m] << " response " << r << " peak " << st.peak << "\n";
                }
            }
        std::cout << "  ok: all filter models x responses finite at high resonance\n";
    }
    {
        std::cout << "Every effect on the main bus\n";
        const auto& entries = fxEntries();
        for (size_t e = 1; e < entries.size(); ++e)
        {
            if (entries[e].inst != 0) continue;
            ManticoreProcessor p;
            p.loadInit();
            setP (p, id::fxSlot (0, 0), (float) e);
            auto st = renderPhrase (p, sr, nullptr, false);
            CHECK (st.finite && st.peak > 0.01f && st.peak < 4.0f, moduleName (entries[e].kind, 0) + " peak " + juce::String (st.peak, 3));
        }
    }
    {
        std::cout << "Modulation\n";
        ManticoreProcessor p;
        p.loadInit();
        setC (p, "mtx1_src", "LFO 1");
        setP (p, "mtx1_dst", (float) destOfParam (paramIndex ("vcf1_cutoff")));
        setP (p, "mtx1_amt", 0.5f);
        setC (p, "mtx2_src", "MSEG 1");
        setP (p, "mtx2_dst", (float) destOfParam (paramIndex ("osc1_wave")));
        setP (p, "mtx2_amt", 1.0f);
        setC (p, "mtx3_src", "Macro A");
        setP (p, "mtx3_dst", (float) destOfParam (paramIndex ("reverb1_mix")));
        setP (p, "mtx3_amt", 1.0f);
        auto st = renderPhrase (p, sr, nullptr, false);
        CHECK (st.finite && st.peak > 0.05f, "LFO/MSEG/Macro routes render");
    }
    {
        std::cout << "Arpeggiator\n";
        ManticoreProcessor p;
        p.loadInit();
        setP (p, id::arpOn, 1);
        juce::AudioBuffer<float> b;
        auto st = renderPhrase (p, sr, &b, false);
        CHECK (st.finite && st.peak > 0.05f, "arp produces sound");
        int onsets = 0; float prev = 0;
        for (int i = 0; i < (int) (sr * 2.0); i += 256)
        {
            float pk = 0;
            for (int k = 0; k < 256; ++k) pk = juce::jmax (pk, std::abs (b.getSample (0, i + k)));
            if (pk > 0.05f && prev < pk * 0.5f) ++onsets;
            prev = pk;
        }
        CHECK (onsets >= 6, "arp steps heard: " + juce::String (onsets));
    }
    {
        std::cout << "Mono / legato\n";
        ManticoreProcessor p;
        p.loadInit();
        setC (p, id::vmode, "Legato");
        setP (p, id::glide, 0.1f);
        auto st = renderPhrase (p, sr, nullptr, true);
        CHECK (st.finite && st.peak > 0.05f, "legato with glide renders");
    }
    {
        std::cout << "State round trip\n";
        ManticoreProcessor a;
        if (PresetBank::get().numFactory() > 3) a.loadFactoryPreset (3); else a.loadInit();
        a.mseg[1].y[1] = 0.33f;
        a.shapesChanged();
        juce::MemoryBlock mb;
        a.getStateInformation (mb);
        ManticoreProcessor b;
        b.setStateInformation (mb.getData(), (int) mb.getSize());
        bool same = true;
        for (const auto& d : params())
            if (std::abs (a.apvts.getRawParameterValue (d.id)->load() - b.apvts.getRawParameterValue (d.id)->load()) > 1e-4f * juce::jmax (1.0f, std::abs (a.apvts.getRawParameterValue (d.id)->load()))) { same = false; std::cout << "    differs: " << d.id << "\n"; }
        CHECK (same, "all parameters restored");
        CHECK (std::abs (b.mseg[1].y[1] - 0.33f) < 1e-3f, "MSEG shape restored");
        CHECK (b.currentPresetName() == a.currentPresetName(), "preset name restored");
    }
    {
        std::cout << "Sample rates\n";
        for (double r : { 44100.0, 96000.0, 192000.0 })
        {
            ManticoreProcessor p;
            p.loadInit();
            auto st = renderPhrase (p, r, nullptr, false);
            CHECK (st.finite && st.peak > 0.05f, juce::String (r, 0) + " Hz renders");
        }
    }
    engine12Tests();
}


// ------------------------------------------------------------------ Mutate / Breed / Haunt / XY
static int countDiff (const Patch& a, const Patch& b, std::function<bool (int)> filter = nullptr)
{
    int n = 0;
    for (int i = 0; i < (int) a.v.size(); ++i)
        if ((! filter || filter (i)) && std::abs (a.v[(size_t) i] - b.v[(size_t) i]) > 1e-5f * (1.0f + std::abs (a.v[(size_t) i]))) ++n;
    return n;
}

static void evolveTests (bool heavy)
{
    auto& bank = PresetBank::get();
    const auto& defs = params();
    const auto& pcs = paramClasses();
    auto pitchOrMacro = [&] (int i)
    {
        const auto& d = defs[(size_t) i];
        return d.caption == "Tune" && d.kind != Kind::Ring ? true : d.caption == "Fine" || pcs[(size_t) i].group == PGroup::Macro
            || d.id == id::transpose || d.id == id::arpOn;
    };
    {
        std::cout << "Mutate\n";
        ManticoreProcessor p;
        p.loadFactoryPreset (bank.findFactory ("Wyrmglass Cathedral") >= 0 ? bank.findFactory ("Wyrmglass Cathedral") : 10);
        const auto before = p.currentPatch();
        const auto lb = p.measure (before);
        juce::String msg;
        p.setMutateStrength (0.5f);
        CHECK (p.mutate (msg), "mutate succeeds: " + msg);
        const auto after = p.currentPatch();
        CHECK (countDiff (before, after) > 5, "mutate changed " + juce::String (countDiff (before, after)) + " parameters");
        CHECK (countDiff (before, after, pitchOrMacro) == 0, "pitch, macros, transpose and arp on/off untouched");
        const auto la = p.measure (after);
        CHECK (la.audible() && std::abs (la.loud - lb.loud) < 2.0f, "level matched (" + juce::String (lb.loud, 1) + " -> " + juce::String (la.loud, 1) + " dB)");
        CHECK (p.currentPresetName().endsWith ("~1"), "name gets a mutation marker: " + p.currentPresetName());
        CHECK (p.mutate (msg) && p.currentPresetName().endsWith ("~2"), "second mutation counts up: " + p.currentPresetName());
        // undo / redo
        p.undo(); p.undo();
        CHECK (countDiff (before, p.currentPatch()) == 0, "two undos restore the preset");
        p.redo();
        CHECK (countDiff (after, p.currentPatch()) == 0, "redo restores the first mutation");
    }
    {
        std::cout << "Padlocks\n";
        ManticoreProcessor p;
        p.loadFactoryPreset (40);
        for (int b = 0; b < kNumLocks; ++b) p.setLocked (b, b != kLockMod);
        const auto before = p.currentPatch();
        juce::String msg;
        p.setMutateStrength (0.9f);
        p.mutate (msg);
        const auto after = p.currentPatch();
        const int modChanged = countDiff (before, after, [&] (int i) { return pcs[(size_t) i].group == PGroup::ModModule; });
        const int other = countDiff (before, after, [&] (int i)
        {
            const auto g = pcs[(size_t) i].group;
            return g != PGroup::ModModule && ! defs[(size_t) i].id.endsWith ("_vol") && defs[(size_t) i].id != id::master;
        });
        CHECK (modChanged > 0, "unlocked modulators changed (" + juce::String (modChanged) + ")");
        CHECK (other == 0, "everything locked stayed put (" + juce::String (other) + " changed)");
        // the layout lock keeps every slot
        ManticoreProcessor q;
        q.loadFactoryPreset (77);
        q.setLocked (kLockGrid, true);
        q.setMutateStrength (1.0f);
        const auto qb = q.currentPatch();
        for (int k = 0; k < 6; ++k) q.mutate (msg);
        const int slots = countDiff (qb, q.currentPatch(), [&] (int i) { auto g = pcs[(size_t) i].group; return g == PGroup::Slot || g == PGroup::LaneIn; });
        CHECK (slots == 0, "Layout padlock: no module moved after 6 strong mutations");
    }
    {
        std::cout << "Mutate one module\n";
        ManticoreProcessor p;
        p.loadFactoryPreset (5);
        const auto before = p.currentPatch();
        juce::String msg;
        p.setMutateStrength (0.7f);
        p.mutateModule (Kind::Env, 1, msg);
        const auto after = p.currentPatch();
        const int inMod = countDiff (before, after, [&] (int i) { return defs[(size_t) i].kind == Kind::Env && defs[(size_t) i].inst == 1; });
        const int outside = countDiff (before, after, [&] (int i)
        {
            return ! (defs[(size_t) i].kind == Kind::Env && defs[(size_t) i].inst == 1) && ! defs[(size_t) i].id.endsWith ("_vol") && defs[(size_t) i].id != id::master;
        });
        CHECK (inMod > 0 && outside == 0, "only ENV 2 changed (" + juce::String (inMod) + " inside, " + juce::String (outside) + " outside)");
    }
    {
        std::cout << "Breed\n";
        ManticoreProcessor p;
        const int ia = bank.findFactory ("Phantom Tapestry") >= 0 ? bank.findFactory ("Phantom Tapestry") : 20;
        const int ib = bank.findFactory ("Kingsbane Mallets") >= 0 ? bank.findFactory ("Kingsbane Mallets") : 300;
        p.loadFactoryPreset (ia);
        const auto A = p.currentPatch();
        const auto la = p.measure (A);
        p.abSelect (1);
        p.loadFactoryPreset (ib);
        const auto B = p.currentPatch();
        const auto lbb = p.measure (B);
        juce::String msg;
        CHECK (p.breed (msg), "breed succeeds: " + msg);
        const auto C = p.currentPatch();
        CHECK (countDiff (C, A) > 10 && countDiff (C, B) > 10, "child differs from both parents");
        const auto lc = p.measure (C);
        CHECK (lc.audible() && std::abs (lc.loud - 0.5f * (la.loud + lbb.loud)) < 2.5f, "child level near the parents' average ("
               + juce::String (lc.loud, 1) + " vs " + juce::String (0.5f * (la.loud + lbb.loud), 1) + ")");
        CHECK (p.abCurrent() == 1, "child sits in the current slot");
        std::cout << "    child name: " << p.currentPresetName() << "\n";
        // duplicates in the child grid are never inactive
        GridMap gm; gm.build (C.v.data());
        int placed = 0, dup = 0;
        bool seen[64] {};
        for (int l = 0; l < kNumLanes; ++l)
            for (int s = 0; s < kNumSlots; ++s)
            {
                const int e = juce::roundToInt (C.v[(size_t) paramIndex (id::slot (l, s))]);
                if (e <= 0) continue;
                ++placed;
                if (seen[e]) ++dup;
                seen[e] = true;
            }
        CHECK (placed > 0 && dup == 0, "child grid: " + juce::String (placed) + " modules, no duplicates");
        // locked section comes from the current sound
        p.setLocked (kLockFx, true);
        const auto cur = p.currentPatch();
        p.breed (msg);
        const int fxd = countDiff (cur, p.currentPatch(), [&] (int i) { auto g = pcs[(size_t) i].group; return g == PGroup::FxModule || g == PGroup::FxSlot || g == PGroup::AuxRet; });
        CHECK (fxd == 0, "Effects padlock: effects kept from the current sound");
        // same sound in both slots is refused
        p.abCopyToOther();
        CHECK (! p.breed (msg), "identical slots are refused");
        CHECK (bredName ("Emberfall", "Specter Abyss") == "Emberfall Abyss", "child names come from the parents");
    }
    {
        std::cout << "Haunt\n";
        ManticoreProcessor p;
        p.loadFactoryPreset (bank.findFactory ("Wyrmglass Cathedral") >= 0 ? bank.findFactory ("Wyrmglass Cathedral") : 10);
        setP (p, id::mtx (0, "src"), (float) sLfo1);
        setP (p, id::mtx (0, "dst"), (float) destOfParam (pidx (Kind::Osc, 0, op::wave)));
        setP (p, id::mtx (0, "amt"), 0.3f);
        p.setLocked (kLockFx, true);
        setP (p, id::hauntOn, 1.0f);
        setP (p, id::hauntSpeed, 1.0f);
        setP (p, id::hauntDepth, 1.0f);
        const auto stored = p.currentPatch();
        auto st = renderPhrase (p, 48000.0, nullptr, false);
        CHECK (st.finite, "haunted render is finite");
        int drifting = 0, badPitch = 0, badLocked = 0;
        GridMap gm; gm.build (stored.v.data());
        for (int i = 0; i < (int) defs.size(); ++i)
        {
            const float o = p.engine.hauntOffset (i);
            if (o == 0.0f) continue;
            ++drifting;
            if (defs[(size_t) i].caption == "Tune" || defs[(size_t) i].caption == "Fine" || pcs[(size_t) i].group == PGroup::Perform) ++badPitch;
            if (lockBitOf (i, gm) == kLockFx) ++badLocked;
        }
        CHECK (drifting > 20, juce::String (drifting) + " controls drifting");
        CHECK (badPitch == 0, "pitch never drifts");
        CHECK (badLocked == 0, "locked effects don't drift");
        CHECK (p.engine.hauntOffset (paramIndex (id::mtx (0, "amt"))) != 0.0f, "matrix amount drifts");
        CHECK (p.engine.hauntOffset (paramIndex (id::mtx (5, "amt"))) == 0.0f || juce::roundToInt (stored.v[(size_t) paramIndex (id::mtx (5, "src"))]) > 0,
               "empty matrix rows don't drift");
        CHECK (countDiff (stored, p.currentPatch()) == 0, "stored settings never move while haunting");
        // Follow with nothing playing settles home
        ManticoreProcessor f;
        f.loadFactoryPreset (10);
        setP (f, id::hauntOn, 1.0f); setP (f, id::hauntFollow, 1.0f); setP (f, id::hauntDepth, 1.0f);
        f.prepareToPlay (48000.0, 512);
        juce::AudioBuffer<float> buf (2, 512);
        juce::MidiBuffer none;
        for (int k = 0; k < 600; ++k) { buf.clear(); f.processBlock (buf, none); }
        float maxOff = 0;
        for (int i = 0; i < (int) defs.size(); ++i) maxOff = juce::jmax (maxOff, std::abs (f.engine.hauntOffset (i)) / juce::jmax (0.1f, pcs[(size_t) i].hauntScale));
        CHECK (maxOff < 0.04f, "Follow with no notes keeps the drift small (" + juce::String (maxOff, 3) + ")");
        // Capture
        juce::String msg;
        CHECK (p.capture (msg), "capture: " + msg);
        CHECK (countDiff (stored, p.currentPatch()) > 10 && ! p.isHaunting(), "capture wrote the drift and turned Haunt off");
        // presets keep Haunt settings
        setP (p, id::hauntOn, 1.0f);
        p.loadFactoryPreset (3);
        CHECK (p.isHaunting(), "loading a preset keeps Haunt running");
        p.undo();
        CHECK (p.isHaunting(), "undo keeps Haunt running");
    }
    {
        std::cout << "XY pads\n";
        ManticoreProcessor p;
        p.loadInit();
        setP (p, pid (Kind::Vcf, 0, vp::cutoff), 300.0f);
        setP (p, id::xyTarget (0, 0, 0, "dst"), (float) destOfParam (pidx (Kind::Vcf, 0, vp::cutoff)));
        setP (p, id::xyTarget (0, 0, 0, "amt"), 0.8f);
        auto bright = [&] (float x)
        {
            setP (p, id::xyPos (0, 0), x);
            juce::AudioBuffer<float> b;
            renderPhrase (p, 48000.0, &b, false);
            double e = 0, d = 0;
            for (int i = 4800; i < 60000; ++i)
            {
                const double x = b.getSample (0, i), dx = x - b.getSample (0, i - 1);
                e += x * x; d += dx * dx;
            }
            return (float) std::sqrt (d / juce::jmax (1e-12, e));      // rises with brightness
        };
        const float c0 = bright (0.5f), c1 = bright (1.0f);
        setP (p, id::xyPos (0, 0), 0.5f);
        setP (p, pid (Kind::Vcf, 0, vp::cutoff), 20000.0f);
        const float open = bright (0.5f);
        setP (p, pid (Kind::Vcf, 0, vp::cutoff), 300.0f);
        CHECK (c1 > c0 * 1.1f && std::abs (c1 - open) < 0.03f * open, "XY 1 X at the edge opens the filter like turning the knob ("
               + juce::String (c0, 4) + " -> " + juce::String (c1, 4) + ", open " + juce::String (open, 4) + ")");
        // XY as a matrix source on an effect
        setP (p, id::fxSlot (0, 0), (float) fxEntryOf (Kind::FxFilter, 0));
        setP (p, id::mtx (0, "src"), (float) sXY2Y);
        setP (p, id::mtx (0, "dst"), (float) destOfParam (pidx (Kind::FxFilter, 0, ffp::cutoff)));
        setP (p, id::mtx (0, "amt"), -0.9f);
        setP (p, id::xyPos (1, 1), 1.0f);
        auto st = renderPhrase (p, 48000.0, nullptr, false);
        CHECK (st.finite && st.peak > 0.01f, "XY source on an effect renders");
    }
    if (heavy)
    {
        std::cout << "Mutate / Breed sweep across presets\n";
        juce::Random r (7);
        int tried = 0, ok = 0, audible = 0;
        double sumDev = 0, maxDev = 0, ms = 0;
        for (int k = 0; k < 60; ++k)
        {
            ManticoreProcessor p;
            const int idx = r.nextInt (bank.numFactory());
            p.loadFactoryPreset (idx);
            const auto lb = p.measure (p.currentPatch());
            p.setMutateStrength (k % 3 == 0 ? 0.2f : k % 3 == 1 ? 0.5f : 0.9f);
            juce::String msg;
            const auto t0 = juce::Time::getMillisecondCounterHiRes();
            bool done;
            if (k % 4 == 3)
            {
                p.abSelect (1);
                p.loadFactoryPreset (r.nextInt (bank.numFactory()));
                done = p.breed (msg);
            }
            else done = p.mutate (msg);
            ms += juce::Time::getMillisecondCounterHiRes() - t0;
            ++tried;
            if (! done) { std::cout << "    failed on " << bank.factory()[(size_t) idx].name << ": " << msg << "\n"; continue; }
            ++ok;
            const auto la = p.measure (p.currentPatch());
            if (la.audible()) ++audible;
            if (k % 4 != 3 && lb.audible() && la.audible())
            {
                const double dev = std::abs (la.loud - lb.loud);
                if (dev > 2.5) std::cout << "    level " << juce::String (lb.loud, 1) << " -> " << juce::String (la.loud, 1) << " peak " << juce::String (la.peak, 2)
                                         << " master " << juce::String (p.currentPatch().v[(size_t) paramIndex (id::master)], 1) << "  " << bank.factory()[(size_t) idx].name << "\n";
                sumDev += dev; maxDev = juce::jmax (maxDev, dev);
            }
        }
        std::cout << "    " << ok << "/" << tried << " succeeded, " << audible << " audible, mean level error "
                  << juce::String (sumDev / juce::jmax (1, ok - 15), 2) << " dB, max " << juce::String (maxDev, 2) << " dB, "
                  << juce::String (ms / tried, 0) << " ms per press\n";
        CHECK (ok >= tried - 2 && audible == ok, "sweep: playable results");
        CHECK (maxDev < 4.0, "sweep: level stays matched");
    }
}

static void renderPresets (const juce::File& outJson, const juce::File& wavDir)
{
    auto& bank = PresetBank::get();
    juce::Array<juce::var> arr;
    const double sr = 48000.0;
    if (wavDir != juce::File()) wavDir.createDirectory();
    const auto t0 = juce::Time::getMillisecondCounterHiRes();
    for (int i = 0; i < bank.numFactory(); ++i)
    {
        ManticoreProcessor p;
        p.loadFactoryPreset (i);
        juce::AudioBuffer<float> b;
        const auto t1 = juce::Time::getMillisecondCounterHiRes();
        auto st = renderPhrase (p, sr, wavDir != juce::File() ? &b : nullptr, true);
        const auto ms = juce::Time::getMillisecondCounterHiRes() - t1;
        auto* o = new juce::DynamicObject();
        o->setProperty ("name", bank.factory()[(size_t) i].name);
        o->setProperty ("peak", st.peak);
        o->setProperty ("rms", st.rms);
        o->setProperty ("loudest", st.loudest);
        o->setProperty ("tail", st.tail);
        o->setProperty ("finite", st.finite);
        o->setProperty ("cpu", ms / 6000.0);
        arr.add (juce::var (o));
        if (wavDir != juce::File()) writeWav (b, sr, wavDir.getChildFile (juce::String (i).paddedLeft ('0', 3) + ".wav"));
        if (i % 50 == 0) std::cout << "  rendered " << i << "/" << bank.numFactory() << "\n" << std::flush;
    }
    outJson.replaceWithText (juce::JSON::toString (juce::var (arr)));
    std::cout << "rendered " << bank.numFactory() << " presets in " << (juce::Time::getMillisecondCounterHiRes() - t0) / 1000.0 << " s\n";
}

static void screenshots (const juce::File& dir, float scale, const juce::File& list)
{
    // each line: preset|page|kindIndex|inst|modTab|file|scale
    dir.createDirectory();
    juce::StringArray lines;
    lines.addLines (list.loadFileAsString());
    for (auto line : lines)
    {
        juce::StringArray f;
        f.addTokens (line, "|", "");
        if (f.size() < 6) continue;
        ManticoreProcessor p;
        const int idx = PresetBank::get().findFactory (f[0]);
        if (idx >= 0) p.loadFactoryPreset (idx); else p.loadInit();
        const juce::String flags = f.size() > 7 ? f[7] : juce::String();
        if (flags.contains ("locks"))
            for (int b : { (int) kLockGrid, (int) kLockLane1 + 1, (int) kLockMod }) p.setLocked (b, true);
        if (flags.contains ("xydemo"))
        {
            auto dst = [&] (Kind k, int i, int l) { return (float) destOfParam (pidx (k, i, l)); };
            setP (p, id::xyTarget (0, 0, 0, "dst"), dst (Kind::Vcf, 0, vp::cutoff)); setP (p, id::xyTarget (0, 0, 0, "amt"), 0.55f);
            setP (p, id::xyTarget (0, 0, 1, "dst"), dst (Kind::Osc, 0, op::wave));   setP (p, id::xyTarget (0, 0, 1, "amt"), 0.4f);
            setP (p, id::xyTarget (0, 1, 0, "dst"), dst (Kind::Vcf, 0, vp::reso));   setP (p, id::xyTarget (0, 1, 0, "amt"), 0.35f);
            setP (p, id::xyTarget (0, 1, 1, "dst"), dst (Kind::Osc, 0, op::uniDetune)); setP (p, id::xyTarget (0, 1, 1, "amt"), -0.3f);
            setP (p, id::xyTarget (1, 0, 0, "dst"), dst (Kind::Osc, 1, op::fx1Amt));  setP (p, id::xyTarget (1, 0, 0, "amt"), 0.7f);
            setP (p, id::xyTarget (1, 1, 0, "dst"), dst (Kind::Env, 0, envp::release)); setP (p, id::xyTarget (1, 1, 0, "amt"), 0.25f);
            setP (p, id::xyPos (0, 0), 0.72f); setP (p, id::xyPos (0, 1), 0.64f);
            setP (p, id::xyPos (1, 0), 0.30f); setP (p, id::xyPos (1, 1), 0.58f);
        }
        if (flags.contains ("haunt"))
        {
            setP (p, id::hauntOn, 1.0f); setP (p, id::hauntDepth, 0.9f); setP (p, id::hauntSpeed, 0.9f);
            p.prepareToPlay (48000.0, 512);
            juce::AudioBuffer<float> buf (2, 512);
            for (int k = 0; k < 400; ++k)
            {
                buf.clear();
                juce::MidiBuffer m;
                if (k == 0) for (int n : { 48, 55, 60 }) m.addEvent (juce::MidiMessage::noteOn (1, n, (juce::uint8) 100), 0);
                p.processBlock (buf, m);
            }
        }
        std::unique_ptr<ManticoreEditor> ed (dynamic_cast<ManticoreEditor*> (p.createEditor()));
        const float sc = f.size() > 6 ? f[6].getFloatValue() : scale;
        ed->setSize ((int) (ManticoreEditor::kBaseW * sc), (int) (ManticoreEditor::kBaseH * sc));
        ed->setPage (f[1].getIntValue());
        ed->selectModule ((Kind) f[2].getIntValue(), f[3].getIntValue());
        ed->selectModTab (f[4].getIntValue());
        for (auto* c : ed->getChildren()) c->resized();
        if (flags.contains ("haunt") || flags.contains ("tick")) ed->tickForTests();
        auto img = ed->createComponentSnapshot (ed->getLocalBounds(), true, 1.0f);
        juce::FileOutputStream os (dir.getChildFile (f[5] + ".png"));
        os.setPosition (0); os.truncate();
        juce::PNGImageFormat().writeImageToStream (img, os);
        std::cout << "  " << f[5] << "\n";
    }
}

static void cpuTest()
{
    auto& bank = PresetBank::get();
    std::vector<std::pair<double, juce::String>> res;
    for (int i = 0; i < bank.numFactory(); i += juce::jmax (1, bank.numFactory() / 40))
    {
        ManticoreProcessor p;
        p.loadFactoryPreset (i);
        const auto t = juce::Time::getMillisecondCounterHiRes();
        renderPhrase (p, 48000.0, nullptr, true);
        res.push_back ({ (juce::Time::getMillisecondCounterHiRes() - t) / 6000.0, bank.factory()[(size_t) i].name });
    }
    std::sort (res.begin(), res.end());
    for (auto& [c, n] : res) std::cout << "  " << juce::String (c * 100.0, 1) << "% realtime  " << n << "\n";
}

int main (int argc, char** argv)
{
    juce::ScopedJuceInitialiser_GUI init;
    const juce::String cmd = argc > 1 ? argv[1] : "unit";
    if (cmd == "params") dumpParams (juce::File (argv[2]));
    else if (cmd == "evolve") { evolveTests (true); std::cout << (failures == 0 ? "ALL PASSED\n" : juce::String (failures) + " FAILURES\n"); }
    else if (cmd == "unit") { unitTests(); evolveTests (false); std::cout << (failures == 0 ? "ALL PASSED\n" : juce::String (failures) + " FAILURES\n"); }
    else if (cmd == "render") renderPresets (juce::File (argv[2]), argc > 3 ? juce::File (argv[3]) : juce::File());
    else if (cmd == "gui") screenshots (juce::File (argv[2]), 1.0f, juce::File (argv[3]));
    else if (cmd == "cpu") cpuTest();
    else if (cmd == "meas")
    {
        auto& bank = PresetBank::get();
        juce::Random r (7);
        for (int k = 0; k < 12; ++k)
        {
            ManticoreProcessor p;
            const int idx = r.nextInt (bank.numFactory());
            p.loadFactoryPreset (idx);
            auto base = p.currentPatch();
            auto m1 = p.measure (base), m2 = p.measure (base);
            Patch c = base;
            MutateOptions o; o.strength = 0.9f;
            mutatePatch (c, o, r);
            auto lc = p.measure (c);
            Patch c2 = c;
            p.levelMatch (c2, m1.loud, lc);
            auto l2 = p.measure (c2);
            std::cout << bank.factory()[(size_t) idx].name << ": base " << m1.loud << " / " << m2.loud << "  cand " << lc.loud << " pk " << lc.peak
                      << "  matched " << l2.loud << " master " << c2.v[(size_t) paramIndex (id::master)] << "\n";
        }
    }
    else if (cmd == "probe")
    {
        // held single notes through specific signal paths, for aliasing analysis (tools: numpy)
        juce::File dir (argv[2]); dir.createDirectory();
        const double sr = argc > 3 ? juce::String (argv[3]).getDoubleValue() : 48000.0;
        struct Case { const char* name; std::function<void (ManticoreProcessor&)> set; };
        auto open = [] (ManticoreProcessor& p) { setP (p, pid (Kind::Vcf, 0, vp::cutoff), 20000.0f); setP (p, pid (Kind::Vcf, 0, vp::reso), 0.0f); };
        std::vector<Case> cases {
            { "saw", [&] (ManticoreProcessor& p) { open (p); } },
            { "sync", [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Osc, 0, op::fx1Type), 1); setP (p, pid (Kind::Osc, 0, op::fx1Amt), 0.6f); } },
            { "fold", [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Osc, 0, op::fx1Type), 9); setP (p, pid (Kind::Osc, 0, op::fx1Amt), 0.8f); } },
            { "ladder_drive", [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Vcf, 0, vp::cutoff), 6000.0f); setP (p, pid (Kind::Vcf, 0, vp::reso), 0.5f); setP (p, pid (Kind::Vcf, 0, vp::drive), 1.0f); } },
            { "shaper", [&] (ManticoreProcessor& p) { open (p); setP (p, id::slot (0, 2), (float) gridEntryOf (Kind::Shape, 0));
                                                      setP (p, pid (Kind::Shape, 0, sp::drive), 0.8f); setP (p, pid (Kind::Shape, 0, sp::mix), 1.0f); } },
            { "fm", [&] (ManticoreProcessor& p) { open (p); setP (p, id::slot (0, 0), (float) gridEntryOf (Kind::FM, 0));
                                                  setP (p, pid (Kind::FM, 0, fmp::ratio), 3.0f); setP (p, pid (Kind::FM, 0, fmp::depth), 0.9f); } },
        };
        for (auto& c : cases)
            for (int note : { 81, 93, 105 })
            {
                ManticoreProcessor p;
                p.loadInit();
                c.set (p);
                p.prepareToPlay (sr, 512);
                const int total = (int) (sr * 1.5);
                juce::AudioBuffer<float> out (2, total), blk (2, 512);
                for (int pos = 0; pos < total; pos += 512)
                {
                    const int n = juce::jmin (512, total - pos);
                    blk.setSize (2, n, false, false, true); blk.clear();
                    juce::MidiBuffer m;
                    if (pos == 0) m.addEvent (juce::MidiMessage::noteOn (1, note, (juce::uint8) 100), 0);
                    p.processBlock (blk, m);
                    for (int ch = 0; ch < 2; ++ch) out.copyFrom (ch, pos, blk, ch, 0, n);
                }
                writeWav (out, sr, dir.getChildFile (juce::String (c.name) + "_" + juce::String (note) + ".wav"));
            }
    }
    else if (cmd == "review")
    {
        // Technical review renders: held notes / chords / impulses through chosen signal paths, at a given sample rate.
        // Writes <dir>/<case>.wav and appends CPU timings to <dir>/cpu.csv. Analysis: tools/review_analysis.py
        juce::File dir (argv[2]); dir.createDirectory();
        const double sr = juce::String (argv[3]).getDoubleValue();
        const juce::String only = argc > 4 ? juce::String (argv[4]) : juce::String();
        juce::FileOutputStream cpu (dir.getChildFile ("cpu.csv"));
        cpu.setPosition (0); cpu.truncate();
        cpu << "case,voices,seconds_audio,seconds_cpu\n";
        auto E = [] (Kind k, int i) { return (float) gridEntryOf (k, i); };
        auto open = [] (ManticoreProcessor& p) { setP (p, pid (Kind::Vcf, 0, vp::cutoff), 20000.0f); setP (p, pid (Kind::Vcf, 0, vp::reso), 0.0f);
                                                 setP (p, pid (Kind::Osc, 0, op::wave), 4.0f / 7.0f); };   // Classic at its saw point (presets use 0.66)
        auto render = [&] (const juce::String& name, std::function<void (ManticoreProcessor&)> set, std::vector<int> notes, double secs,
                           double offAt = -1, int vel = 100, bool time = false)
        {
            if (only.isNotEmpty() && ! name.startsWith (only)) return;
            ManticoreProcessor p;
            p.loadInit();
            set (p);
            p.prepareToPlay (sr, 512);
            const int total = (int) (sr * secs), off = offAt < 0 ? -1 : (int) (sr * offAt);
            juce::AudioBuffer<float> out (2, total), blk (2, 512);
            const auto t0 = juce::Time::getMillisecondCounterHiRes();
            for (int pos = 0; pos < total; pos += 512)
            {
                const int n = juce::jmin (512, total - pos);
                blk.setSize (2, n, false, false, true); blk.clear();
                juce::MidiBuffer m;
                if (pos == 0) for (int nt : notes) m.addEvent (juce::MidiMessage::noteOn (1, nt, (juce::uint8) vel), 0);
                if (off >= pos && off < pos + n) for (int nt : notes) m.addEvent (juce::MidiMessage::noteOff (1, nt), off - pos);
                p.processBlock (blk, m);
                for (int ch = 0; ch < 2; ++ch) out.copyFrom (ch, pos, blk, ch, 0, n);
            }
            const double ms = juce::Time::getMillisecondCounterHiRes() - t0;
            if (time) cpu << name << "," << (int) notes.size() << "," << secs << "," << ms * 0.001 << "\n";
            writeWav (out, sr, dir.getChildFile (name + ".wav"));
        };
        const std::vector<int> keys { 36, 48, 60, 72, 81, 84, 96, 108 };
        // 1. plain saw across the keyboard, and the additive engine
        for (int k : keys) render ("saw_" + juce::String (k), open, { k }, 1.0);
        for (int k : keys) render ("raw_" + juce::String (k), [&] (ManticoreProcessor& p) { open (p); setP (p, id::slot (0, 1), 0.0f); }, { k }, 1.0);
        for (int k : keys) render ("svf_" + juce::String (k), [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Vcf, 0, vp::model), 2.0f); }, { k }, 1.0);
        for (int k : keys) render ("add_" + juce::String (k), [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Osc, 0, op::engine), 1); }, { k }, 1.0);
        // 2. wave FX at amount 0.7, three pitches
        for (int fx = 1; fx <= 12; ++fx)
            for (int k : { 69, 81, 93 })
                render ("wfx" + juce::String (fx) + "_" + juce::String (k), [&] (ManticoreProcessor& p) {
                    open (p); setP (p, pid (Kind::Osc, 0, op::fx1Type), (float) fx); setP (p, pid (Kind::Osc, 0, op::fx1Amt), 0.7f); }, { k }, 1.0);
        // wavetable frame sweep with an LFO (all tables, frame morph smoothness)
        for (int t : { 0, 6, 7, 12 })
            render ("morph_t" + juce::String (t), [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Osc, 0, op::table), (float) t);
                setP (p, id::mtx (0, "src"), (float) sLfo1); setP (p, id::mtx (0, "dst"), (float) destOfParam (pidx (Kind::Osc, 0, op::wave)));
                setP (p, id::mtx (0, "amt"), 1.0f); setP (p, pid (Kind::Lfo, 0, lfop::rate), 3.0f); }, { 81 }, 1.0);
        // 3. FM: ratio x depth x pitch
        for (float ratio : { 1.0f, 2.0f, 3.5f })
            for (float depth : { 0.3f, 0.6f, 0.9f })
                for (int k : { 57, 69, 81 })
                    render ("fm_r" + juce::String (ratio, 1) + "_d" + juce::String (depth, 1) + "_" + juce::String (k), [&] (ManticoreProcessor& p) {
                        open (p); setP (p, id::slot (0, 0), E (Kind::FM, 0)); setP (p, pid (Kind::FM, 0, fmp::ratio), ratio); setP (p, pid (Kind::FM, 0, fmp::depth), depth); }, { k }, 1.0);
        // ring mod module (sine carrier at +7 semitones) on a saw
        for (int k : { 69, 81 })
            render ("ring_" + juce::String (k), [&] (ManticoreProcessor& p) { open (p); setP (p, id::slot (0, 2), E (Kind::Ring, 0));
                setP (p, pid (Kind::Ring, 0, gp::tune), 7.0f); setP (p, pid (Kind::Ring, 0, gp::mix), 1.0f); }, { k }, 1.0);
        // 4. filters: 13 models, LP24, cutoff 3 kHz, reso 0.5, drive 0 / 0.5 / 1, saw at A5
        for (int m = 0; m < 13; ++m)
            for (float dr : { 0.0f, 0.5f, 1.0f })
                render ("vcf" + juce::String (m) + "_dr" + juce::String (dr, 1), [&] (ManticoreProcessor& p) {
                    setP (p, pid (Kind::Osc, 0, op::wave), 4.0f / 7.0f);
                    setP (p, pid (Kind::Vcf, 0, vp::model), (float) m); setP (p, pid (Kind::Vcf, 0, vp::cutoff), 3000.0f);
                    setP (p, pid (Kind::Vcf, 0, vp::reso), 0.5f); setP (p, pid (Kind::Vcf, 0, vp::drive), dr); }, { 81 }, 1.0);
        // pure frames: Classic frames 4 and 5, and wave 0.6667, for the saw purity check
        for (int f : { 4, 5 })
            render ("frame" + juce::String (f), [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Osc, 0, op::wave), (float) f / 7.0f); }, { 48 }, 1.0);
        // self-oscillation: reso 1, cutoff 1 kHz, saw at A2 held
        for (int m = 0; m < 13; ++m)
            render ("selfosc" + juce::String (m), [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Osc, 0, op::wave), 4.0f / 7.0f);
                setP (p, pid (Kind::Vcf, 0, vp::model), (float) m); setP (p, pid (Kind::Vcf, 0, vp::cutoff), 1000.0f);
                setP (p, pid (Kind::Vcf, 0, vp::reso), 1.0f); setP (p, pid (Kind::Vcf, 0, vp::keytrack), 0.0f); }, { 45 }, 4.0);
        // self-oscillation from a single impulse (no input afterwards): pitch accuracy at 1 kHz and 4 kHz
        for (int m = 0; m < 13; ++m)
            for (float fc : { 1000.0f, 4000.0f })
                render ("ring" + juce::String (m) + "_" + juce::String ((int) fc), [&] (ManticoreProcessor& p) {
                    setP (p, id::slot (0, 0), E (Kind::Exc, 0)); setP (p, pid (Kind::Exc, 0, xp::mode), 0.0f);
                    setP (p, pid (Kind::Vcf, 0, vp::model), (float) m); setP (p, pid (Kind::Vcf, 0, vp::cutoff), fc);
                    setP (p, pid (Kind::Vcf, 0, vp::reso), 1.0f); setP (p, pid (Kind::Vcf, 0, vp::keytrack), 0.0f); }, { 60 }, 2.0);
        // frequency response: white noise through each model, LP24 cutoff 1 kHz reso 0.3
        for (int m = 0; m < 13; ++m)
            render ("fresp" + juce::String (m), [&] (ManticoreProcessor& p) {
                setP (p, id::slot (0, 0), E (Kind::Noise, 0)); setP (p, pid (Kind::Noise, 0, np::type), 0.0f);
                setP (p, pid (Kind::Vcf, 0, vp::model), (float) m); setP (p, pid (Kind::Vcf, 0, vp::cutoff), 1000.0f);
                setP (p, pid (Kind::Vcf, 0, vp::reso), 0.3f); setP (p, pid (Kind::Vcf, 0, vp::keytrack), 0.0f); }, { 60 }, 3.0);
        // fast cutoff sweeps (env 2 -> cutoff, 20 ms decay), for clicks / zipper
        render ("sweep", [&] (ManticoreProcessor& p) {
                    setP (p, pid (Kind::Osc, 0, op::wave), 4.0f / 7.0f);
            setP (p, pid (Kind::Vcf, 0, vp::cutoff), 150.0f); setP (p, pid (Kind::Vcf, 0, vp::reso), 0.7f);
            setP (p, id::mtx (0, "src"), (float) (sEnv1 + 1)); setP (p, id::mtx (0, "dst"), (float) destOfParam (pidx (Kind::Vcf, 0, vp::cutoff)));
            setP (p, id::mtx (0, "amt"), 1.0f); setP (p, pid (Kind::Env, 1, envp::attack), 0.001f); setP (p, pid (Kind::Env, 1, envp::decay), 0.02f);
            setP (p, pid (Kind::Env, 1, envp::sustain), 0.0f); }, { 45 }, 0.5);
        // 5. shaper modes, drive 0.8, saw at A5 / A6
        for (int m = 0; m < 8; ++m)
            for (int k : { 69, 81 })
                render ("shape" + juce::String (m) + "_" + juce::String (k), [&] (ManticoreProcessor& p) { open (p);
                    setP (p, id::slot (0, 2), E (Kind::Shape, 0)); setP (p, pid (Kind::Shape, 0, sp::mode), (float) m);
                    setP (p, pid (Kind::Shape, 0, sp::drive), 0.8f); setP (p, pid (Kind::Shape, 0, sp::mix), 1.0f); }, { k }, 1.0);
        // 6. polyphony and unison
        render ("chord16", [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Osc, 0, op::wave), 4.0f / 7.0f); }, { 36, 40, 43, 48, 52, 55, 60, 64, 67, 72, 76, 79, 84, 88, 91, 96 }, 1.0, -1, 127);
        render ("chord16_drive", [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Osc, 0, op::wave), 4.0f / 7.0f); setP (p, pid (Kind::Vcf, 0, vp::drive), 1.0f); setP (p, pid (Kind::Vcf, 0, vp::cutoff), 4000.0f); },
                { 36, 40, 43, 48, 52, 55, 60, 64, 67, 72, 76, 79, 84, 88, 91, 96 }, 1.0, -1, 127);
        render ("unison16", [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Osc, 0, op::uniVoices), 16.0f);
            setP (p, pid (Kind::Osc, 0, op::uniDetune), 0.4f); setP (p, pid (Kind::Osc, 0, op::uniWidth), 1.0f); }, { 48 }, 2.0);
        render ("repeat8", open, { 60 }, 0.25);         // single note; voice-to-voice identity checked by rendering twice
        render ("repeat8b", open, { 60 }, 0.25);
        // 7. effects on the main bus, fed by a single impulse (exciter Impulse mode, filter open)
        auto impulse = [&] (ManticoreProcessor& p) { open (p); setP (p, id::slot (0, 0), E (Kind::Exc, 0)); setP (p, pid (Kind::Exc, 0, xp::mode), 0.0f);
                                                      setP (p, pid (Kind::Exc, 0, xp::level), 1.0f); setP (p, pid (Kind::Exc, 0, xp::width), 0.0f); };
        for (int model : { 0, 1 })
            render ("rvb" + juce::String (model), [&] (ManticoreProcessor& p) { impulse (p); setP (p, id::fxSlot (0, 0), (float) fxEntryOf (Kind::Reverb, 0));
                setP (p, pid (Kind::Reverb, 0, rvb::model), (float) model); setP (p, pid (Kind::Reverb, 0, rvb::mix), 1.0f);
                setP (p, pid (Kind::Reverb, 0, rvb::decay), 2.5f); setP (p, pid (Kind::Reverb, 0, rvb::predelay), 0.0f); setP (p, pid (Kind::Reverb, 0, rvb::lowCut), 20.0f); }, { 60 }, 5.0, 0.05);
        render ("dly", [&] (ManticoreProcessor& p) { impulse (p); setP (p, id::fxSlot (0, 0), (float) fxEntryOf (Kind::Delay, 0));
            setP (p, pid (Kind::Delay, 0, dly::sync), 0.0f); setP (p, pid (Kind::Delay, 0, dly::timeMs), 250.0f); setP (p, pid (Kind::Delay, 0, dly::mix), 1.0f);
            setP (p, pid (Kind::Delay, 0, dly::feedback), 0.6f); setP (p, pid (Kind::Delay, 0, dly::modDepth), 0.0f); }, { 60 }, 3.0, 0.05);
        // chorus on a sine (sidebands = pitch modulation)
        render ("chorus", [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Osc, 0, op::table), 19.0f);
            setP (p, id::fxSlot (0, 0), (float) fxEntryOf (Kind::ModFx, 0)); setP (p, pid (Kind::ModFx, 0, mfx::mix), 0.5f); }, { 81 }, 3.0);
        render ("chorus_dry", [&] (ManticoreProcessor& p) { open (p); setP (p, pid (Kind::Osc, 0, op::table), 19.0f); }, { 81 }, 3.0);
        // 8. long-run stability: max comb feedback, delay 105%, reso 1 Ladder, Texture feedback, 60 s
        render ("long_comb", [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Osc, 0, op::wave), 4.0f / 7.0f); setP (p, id::slot (0, 2), E (Kind::Comb, 0)); setP (p, pid (Kind::Comb, 0, cp::feedback), 1.0f);
            setP (p, pid (Kind::Comb, 0, cp::damping), 0.0f); }, { 48 }, 60.0, 0.5);
        render ("long_dly", [&] (ManticoreProcessor& p) { open (p); setP (p, id::fxSlot (0, 0), (float) fxEntryOf (Kind::Delay, 0));
            setP (p, pid (Kind::Delay, 0, dly::feedback), 1.05f); setP (p, pid (Kind::Delay, 0, dly::mix), 0.5f); }, { 48 }, 60.0, 0.5);
        render ("long_tex", [&] (ManticoreProcessor& p) { open (p); setP (p, id::fxSlot (0, 0), (float) fxEntryOf (Kind::Texture, 0));
            setP (p, pid (Kind::Texture, 0, txp::feedback), 1.0f); setP (p, pid (Kind::Texture, 0, txp::mix), 1.0f); }, { 48 }, 60.0, 0.5);
        // 9. CPU: 8 voices x 4 s per module
        const std::vector<int> eight { 48, 52, 55, 60, 64, 67, 72, 76 };
        render ("cpu_init", [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Osc, 0, op::wave), 4.0f / 7.0f); }, eight, 4.0, -1, 100, true);
        render ("cpu_uni8", [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Osc, 0, op::uniVoices), 8.0f); }, eight, 4.0, -1, 100, true);
        render ("cpu_add", [&] (ManticoreProcessor& p) { setP (p, pid (Kind::Osc, 0, op::engine), 1.0f); }, eight, 4.0, -1, 100, true);
        render ("cpu_fm", [&] (ManticoreProcessor& p) { setP (p, id::slot (0, 0), E (Kind::FM, 0)); }, eight, 4.0, -1, 100, true);
        render ("cpu_shape", [&] (ManticoreProcessor& p) { setP (p, id::slot (0, 2), E (Kind::Shape, 0)); }, eight, 4.0, -1, 100, true);
        render ("cpu_res", [&] (ManticoreProcessor& p) { setP (p, id::slot (0, 0), E (Kind::Exc, 0)); setP (p, id::slot (0, 2), E (Kind::Res, 0)); }, eight, 4.0, -1, 100, true);
        render ("cpu_full", [&] (ManticoreProcessor& p) {
            for (int l = 0; l < 4; ++l) { setP (p, id::slot (l, 0), E (Kind::Osc, l)); setP (p, id::slot (l, 1), E (Kind::Vcf, l)); setP (p, id::slot (l, 2), E (Kind::Shape, l));
                                          setP (p, pid (Kind::Osc, l, op::uniVoices), 4.0f); }
            setP (p, id::fxSlot (0, 0), (float) fxEntryOf (Kind::ModFx, 0)); setP (p, id::fxSlot (0, 1), (float) fxEntryOf (Kind::Reverb, 0)); }, eight, 4.0, -1, 100, true);
        render ("cpu_fx", [&] (ManticoreProcessor& p) { setP (p, id::fxSlot (0, 0), (float) fxEntryOf (Kind::ModFx, 0)); setP (p, id::fxSlot (0, 1), (float) fxEntryOf (Kind::Delay, 0));
            setP (p, id::fxSlot (0, 2), (float) fxEntryOf (Kind::Reverb, 0)); setP (p, id::fxSlot (0, 3), (float) fxEntryOf (Kind::Texture, 0)); }, { 60 }, 4.0, -1, 100, true);
        cpu.flush();
    }
    else if (cmd == "srcheck")
    {
        juce::File dir (argv[2]); dir.createDirectory();
        auto& bank = PresetBank::get();
        for (int i = 0; i < bank.numFactory(); i += 10)
            for (double sr : { 44100.0, 48000.0, 96000.0 })
            {
                ManticoreProcessor p;
                p.loadFactoryPreset (i);
                juce::AudioBuffer<float> b;
                renderPhrase (p, sr, &b, false);
                writeWav (b, sr, dir.getChildFile (juce::String (i).paddedLeft ('0', 3) + "_" + juce::String ((int) sr) + ".wav"));
            }
    }
    else if (cmd == "one")
    {
        ManticoreProcessor p;
        p.loadFactoryPreset (PresetBank::get().findFactory (argv[2]));
        juce::AudioBuffer<float> b;
        auto st = renderPhrase (p, 48000.0, &b, true);
        writeWav (b, 48000.0, juce::File (argv[3]));
        std::cout << "peak " << st.peak << " loudest " << st.loudest << "\n";
    }
    else if (cmd == "audition")
    {
        // audition <presets.json> <outdir>: renders the standard phrase (stats like 'render') and, when a preset has an
        // "aud" object {len, notes: [[time, note, dur, vel]...], mw: mod wheel}, that phrase too
        auto arr = juce::JSON::parse (juce::File (argv[2]));
        juce::File out (argv[3]);
        out.createDirectory();
        juce::String stats = "[";
        for (int i = 0; i < arr.size(); ++i)
        {
            const auto& v = arr[i];
            ManticoreProcessor p;
            p.applyPresetVar (v);
            juce::AudioBuffer<float> b;
            auto st = renderPhrase (p, 48000.0, &b, true);
            writeWav (b, 48000.0, out.getChildFile (juce::String (i) + "_std.wav"));
            stats << (i ? "," : "") << "{\"name\":" << juce::JSON::toString (v["name"]) << ",\"peak\":" << st.peak
                  << ",\"loudest\":" << st.loudest << ",\"finite\":" << (st.finite ? "true" : "false") << "}";
            const auto aud = v["aud"];
            if (aud.isObject())
            {
                ManticoreProcessor q;
                q.applyPresetVar (v);
                const double sr = 48000.0;
                const int total = (int) (sr * (double) aud["len"]);
                q.prepareToPlay (sr, 256);
                if (aud.hasProperty ("macros"))
                    for (int k = 0; k < 4; ++k)
                        if (auto* prm = q.apvts.getParameter (juce::String ("macro_") + juce::String::charToString ((juce::juce_wchar) ('a' + k))))
                            prm->setValueNotifyingHost ((float) (double) aud["macros"][k]);
                juce::AudioBuffer<float> o (2, total), buf (2, 256);
                o.clear();
                struct E { int pos; int note; int vel; bool on; };
                std::vector<E> ev;
                if (auto* ns = aud["notes"].getArray())
                    for (auto& nv : *ns)
                    {
                        const int t0 = (int) (sr * (double) nv[0]);
                        ev.push_back ({ t0, (int) nv[1], (int) nv[3], true });
                        ev.push_back ({ t0 + (int) (sr * (double) nv[2]), (int) nv[1], 0, false });
                    }
                const float mw = aud.hasProperty ("mw") ? (float) (double) aud["mw"] : 0.0f;
                for (int pos = 0; pos < total; pos += 256)
                {
                    const int n = juce::jmin (256, total - pos);
                    buf.setSize (2, n, false, false, true);
                    buf.clear();
                    juce::MidiBuffer midi;
                    if (pos == 0 && mw > 0) midi.addEvent (juce::MidiMessage::controllerEvent (1, 1, juce::roundToInt (mw * 127)), 0);
                    for (auto& e : ev)
                        if (e.pos >= pos && e.pos < pos + n)
                            midi.addEvent (e.on ? juce::MidiMessage::noteOn (1, e.note, (juce::uint8) e.vel) : juce::MidiMessage::noteOff (1, e.note), e.pos - pos);
                    q.processBlock (buf, midi);
                    for (int c = 0; c < 2; ++c) o.copyFrom (c, pos, buf, c, 0, n);
                }
                writeWav (o, sr, out.getChildFile (juce::String (i) + "_aud.wav"));
            }
            std::cout << "." << std::flush;
        }
        stats << "]";
        out.getChildFile ("stats.json").replaceWithText (stats);
        std::cout << "\n";
    }
    juce::DeletedAtShutdown::deleteAll();
    return failures == 0 ? 0 : 1;
}
