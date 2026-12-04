#pragma once
#include <JuceHeader.h>
#include <array>

namespace mc::dsp
{
// 24 built-in band-limited wavetables. Each has 8 morph frames and 18 mip levels spaced half an octave apart
// (mip m holds harmonics 1 .. harmonics(m), 512 down to 1), plus a 64-partial magnitude spectrum per frame for the
// additive engine. Cycles are 2048 samples with guard samples on both sides for 4-point (cubic) interpolation.
struct Wavetable
{
    static constexpr int N = 2048, F = 8, M = 18, H = 64, Stride = N + 3;
    juce::String name;
    std::vector<float> data;          // F * M * Stride: [x(N-1)] x(0) .. x(N-1) [x(0) x(1)]
    float spec[F][H] {};
    const float* cycle (int frame, int mip) const { return data.data() + ((size_t) frame * M + (size_t) mip) * Stride + 1; }
    static int harmonics (int mip) { return juce::jmax (1, (int) std::floor (512.0 / std::pow (2.0, mip * 0.5) + 1e-6)); }
};

class WavetableBank
{
public:
    static const WavetableBank& get();
    const Wavetable& table (int i) const { return tables[(size_t) juce::jlimit (0, (int) tables.size() - 1, i)]; }
    int size() const { return (int) tables.size(); }
    // the richest mip whose highest harmonic fits under the allowed number of harmonics
    static int mipFor (float allowedHarmonics)
    {
        static const auto counts = []
        {
            std::array<float, Wavetable::M> c {};
            for (int m = 0; m < Wavetable::M; ++m) c[(size_t) m] = (float) Wavetable::harmonics (m);
            return c;
        }();
        int m = 0;
        while (m < Wavetable::M - 1 && counts[(size_t) m] > allowedHarmonics) ++m;
        return m;
    }
private:
    WavetableBank();
    std::vector<Wavetable> tables;
};

// 4-point Hermite (Catmull-Rom) read of one cycle at phase [0,1)
inline float readCycle (const float* a, float phase)
{
    const float x = phase * (float) Wavetable::N;
    int i = (int) x;
    const float t = x - (float) i;
    i &= (Wavetable::N - 1);
    const float y0 = a[i - 1], y1 = a[i], y2 = a[i + 1], y3 = a[i + 2];
    const float c1 = 0.5f * (y2 - y0);
    const float c2 = y0 - 2.5f * y1 + 2.0f * y2 - 0.5f * y3;
    const float c3 = 0.5f * (y3 - y0) + 1.5f * (y1 - y2);
    return ((c3 * t + c2) * t + c1) * t + y1;
}

// Read one sample: frame position fpos in [0, F-1], phase in [0,1)
inline float readTable (const Wavetable& t, float fpos, int mip, float phase)
{
    const int f0 = juce::jlimit (0, Wavetable::F - 1, (int) fpos);
    const int f1 = juce::jmin (Wavetable::F - 1, f0 + 1);
    const float ff = fpos - (float) f0;
    const float va = readCycle (t.cycle (f0, mip), phase);
    if (ff <= 0.0001f || f0 == f1) return va;
    const float vb = readCycle (t.cycle (f1, mip), phase);
    return va + ff * (vb - va);
}

// Fast sine for phase in turns (any real value)
struct SineTable
{
    static constexpr int N = 4096;
    float t[N + 1];
    SineTable() { for (int i = 0; i <= N; ++i) t[i] = (float) std::sin (juce::MathConstants<double>::twoPi * i / N); }
    static const SineTable& get() { static SineTable s; return s; }
};
inline float fastSin (float turns)
{
    const auto& s = SineTable::get();
    float p = turns - std::floor (turns);
    const float x = p * (float) SineTable::N;
    const int i = (int) x;
    const float fr = x - (float) i;
    return s.t[i] + fr * (s.t[i + 1] - s.t[i]);
}

// Small fast PRNG
struct Rng
{
    uint32_t s = 0x9E3779B9u;
    explicit Rng (uint32_t seed = 1) : s (seed * 2654435761u + 12345u) {}
    inline uint32_t next() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return s; }
    inline float uni() { return (float) (next() >> 8) * (1.0f / 16777216.0f); }       // [0,1)
    inline float bi() { return uni() * 2.0f - 1.0f; }                                 // [-1,1)
};
}
