#pragma once
#include <JuceHeader.h>
#include <vector>
#include <cmath>

namespace mc::dsp
{
// Linear-phase halfband FIR decimator (2 -> 1), Kaiser-windowed sinc.
// A halfband filter has every second tap exactly zero, so only the centre tap and the odd taps are computed.
class HalfbandDecimator
{
public:
    // passEdge: highest frequency to keep, as a fraction of the INPUT rate (< 0.25). attenDb: stop-band attenuation.
    void design (double passEdge, double attenDb, int maxInput)
    {
        const double df = juce::jmax (0.005, 0.5 - 2.0 * passEdge);                 // transition width (cycles/sample)
        int taps = (int) std::ceil ((attenDb - 7.95) / (14.36 * df)) + 1;
        taps = juce::jlimit (11, 255, taps);
        while ((taps - 3) % 4 != 0) ++taps;                                          // 4K+3: odd, centre tap on an even offset
        const double beta = attenDb > 50.0 ? 0.1102 * (attenDb - 8.7)
                                           : 0.5842 * std::pow (attenDb - 21.0, 0.4) + 0.07886 * (attenDb - 21.0);
        N = taps;
        half = (N - 1) / 2;
        g.clear();
        double sum = 0.5;
        for (int j = 1; j <= half; j += 2)
        {
            const double x = (double) j / half;
            const double w = bessel0 (beta * std::sqrt (juce::jmax (0.0, 1.0 - x * x))) / bessel0 (beta);
            const double h = std::sin (juce::MathConstants<double>::pi * 0.5 * j) / (juce::MathConstants<double>::pi * j) * w;
            g.push_back ((float) h);
            sum += 2.0 * h;
        }
        for (auto& c : g) c = (float) (c / sum);                                     // unity gain at DC
        centre = (float) (0.5 / sum);
        hist.assign ((size_t) (N - 1 + maxInput + 2), 0.0f);
        reset();
    }

    void reset() { std::fill (hist.begin(), hist.end(), 0.0f); }
    int latencyInputSamples() const { return half; }

    // in: 2 * nOut samples. out may alias nothing in in.
    void process (const float* in, float* out, int nOut)
    {
        const int nIn = nOut * 2;
        float* s = hist.data();
        std::copy (in, in + nIn, s + (N - 1));
        for (int m = 0; m < nOut; ++m)
        {
            const float* c = s + 2 * m + half;        // centre of the window for output m
            float y = centre * c[0];
            int j = 1;
            for (const float h : g) { y += h * (c[-j] + c[j]); j += 2; }
            out[m] = y;
        }
        std::copy (s + nIn, s + nIn + (N - 1), s);    // keep the last N-1 inputs
    }

    int taps() const { return N; }

private:
    static double bessel0 (double x)
    {
        double sum = 1.0, t = 1.0;
        for (int k = 1; k < 64; ++k) { t *= (x / (2.0 * k)) * (x / (2.0 * k)); sum += t; if (t < 1e-14 * sum) break; }
        return sum;
    }
    int N = 3, half = 1;
    float centre = 0.5f;
    std::vector<float> g;       // taps at offsets 1, 3, 5 ... (symmetric)
    std::vector<float> hist;
};

// Brings one bus channel from the voices' oversampled rate back to the host rate (factor 2 or 4).
class BusDecimator
{
public:
    void prepare (double hostRate, int maxBlock)
    {
        const double keep = juce::jmin (20000.0, hostRate * 0.45);
        last.design (keep / (2.0 * hostRate), 110.0, maxBlock * 2);         // 2x -> 1x: the steep one
        first.design (keep / (4.0 * hostRate), 110.0, maxBlock * 4);        // 4x -> 2x: wide transition, short
        mid.assign ((size_t) maxBlock * 2 + 8, 0.0f);
    }
    void reset() { first.reset(); last.reset(); }
    void process (int factor, const float* in, float* out, int nOut)
    {
        if (factor == 4) { first.process (in, mid.data(), nOut * 2); last.process (mid.data(), out, nOut); }
        else last.process (in, out, nOut);
    }
private:
    HalfbandDecimator first, last;
    std::vector<float> mid;
};
}
