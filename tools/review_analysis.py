"""Analysis for the Manticore technical review.

Usage: python3 tools/review_analysis.py <dir44> <dir48> <dir96> <srcheck dir>  -> prints JSON with every measurement.
The directories come from `ManticoreTests review <dir> <rate>` and `ManticoreTests srcheck <dir>`.
"""
import json, sys, wave, glob, os
import numpy as np


def load(f):
    w = wave.open(f)
    sr, n, sw, ch = w.getframerate(), w.getnframes(), w.getsampwidth(), w.getnchannels()
    raw = np.frombuffer(w.readframes(n), dtype=np.uint8)
    if sw == 3:
        b = raw.reshape(-1, 3).astype(np.int32)
        a = b[:, 0] | (b[:, 1] << 8) | (b[:, 2] << 16)
        a = np.where(a >= 1 << 23, a - (1 << 24), a).astype(float) / (1 << 23)
    elif sw == 2:
        a = raw.view(np.int16).astype(float) / 32768
    else:
        a = raw.view(np.int32).astype(float) / 2 ** 31
    return a.reshape(-1, ch).T, sr


def hz(note):
    return 440 * 2 ** ((note - 69) / 12)


def spectrum(x, sr, start=0.4, n=32768):
    s = int(start * sr)
    seg = x[s:s + n]
    if len(seg) < n:
        seg = x[-n:]
    X = np.abs(np.fft.rfft(seg * np.blackman(len(seg)))) ** 2
    return X, np.fft.rfftfreq(len(seg), 1 / sr)


def harm_mask(fr, f0, sr):
    m = np.zeros_like(fr, bool)
    k = 1
    while k * f0 < sr / 2:
        m |= np.abs(fr - k * f0) < f0 * 0.01 + 6
        k += 1
    return m


def alias_db(x, sr, f0, start=0.4):
    X, fr = spectrum(x, sr, start)
    m = harm_mask(fr, f0, sr)
    good, bad = X[m].sum(), X[(~m) & (fr > 40)].sum()
    return float(10 * np.log10(bad / (good + 1e-30) + 1e-20))


def top_harmonic_khz(x, sr, f0):
    """Highest harmonic of a saw that is within 12 dB of its ideal 1/k level."""
    X, fr = spectrum(x, sr)
    k, top = 1, 0.0
    ref = None
    while k * f0 < sr / 2:
        sel = np.abs(fr - k * f0) < f0 * 0.01 + 6
        lv = 10 * np.log10(X[sel].max() + 1e-30)
        if ref is None:
            ref = lv
        if lv > ref - 20 * np.log10(k) - 12:
            top = k * f0
        k += 1
    return round(top / 1000, 2)


def rms_db(x):
    return float(20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12))


def main(d44, d48, d96, dsrc):
    R = {}
    D = {44100: d44, 48000: d48, 96000: d96}

    def L(rate, name):
        return load(os.path.join(D[rate], name + '.wav'))

    keys = [36, 48, 60, 72, 84, 96, 108]
    # 1. saw / additive bandwidth and aliasing
    R['saw'] = {}
    for rate in D:
        rows = []
        for k in keys:
            (x, _), sr = L(rate, f'saw_{k}')
            (a, _), _ = L(rate, f'add_{k}')
            rows.append({'note': k, 'f0': round(hz(k), 1), 'top_khz': top_harmonic_khz(x, sr, hz(k)),
                         'alias_db': round(alias_db(x, sr, hz(k)), 1),
                         'add_top_khz': top_harmonic_khz(a, sr, hz(k)), 'add_alias_db': round(alias_db(a, sr, hz(k)), 1)})
        R['saw'][rate] = rows
    # theoretical mip bandwidth (matches the code's mipFor)
    def mip_top(f0, sr):
        allowed = 0.5 * sr / f0
        m = 0
        while m < 9 and (512 >> m) > allowed:
            m += 1
        return (512 >> m) * f0
    R['mip_curve'] = [{'note': n, 'top_khz': round(mip_top(hz(n), 48000) / 1000, 2), 'ideal_khz': 24.0} for n in range(36, 109)]

    fxn = ["Off", "Sync", "Phase Dist", "Bend +", "Bend -", "Mirror", "Pulse", "Formant", "Quantize", "Fold", "Squash", "Crush", "Ring"]
    R['wfx'] = {}
    for rate in D:
        R['wfx'][rate] = [{'fx': fxn[fx], **{str(k): round(alias_db(L(rate, f'wfx{fx}_{k}')[0][0], rate, hz(k)), 1) for k in (69, 81, 93)}}
                          for fx in range(1, 13)]
    # how close the Classic table gets to a textbook saw: harmonic levels 1-16 vs 1/k
    def saw_dev(x, sr, f0):
        X, fr = spectrum(x, sr)
        lv = [10 * np.log10(X[np.abs(fr - k * f0) < f0 * 0.01 + 6].max()) for k in range(1, 17)]
        ideal = [lv[0] - 20 * np.log10(k) for k in range(1, 17)]
        return round(float(np.sqrt(np.mean((np.array(lv) - np.array(ideal)) ** 2))), 1), [round(l - lv[0], 1) for l in lv[:6]]
    R['saw_purity'] = {n: saw_dev(L(48000, n)[0][0], 48000, hz(48)) for n in ('frame4', 'frame5', 'saw_48')}

    R['fm'] = {}
    for rate in D:
        rows = []
        for ratio in ('1.0', '2.0', '3.5'):
            for depth in ('0.3', '0.6', '0.9'):
                row = {'ratio': ratio, 'depth': depth}
                for k in (57, 69, 81):
                    (x, _), sr = L(rate, f'fm_r{ratio}_d{depth}_{k}')
                    f0 = hz(k) / 2 if ratio == '3.5' else hz(k)   # 3.5 ratio: spectrum on multiples of f0/2
                    row[str(k)] = round(alias_db(x, sr, f0), 1)
                rows.append(row)
        R['fm'][rate] = rows
    def ring_alias(x, sr, f0, fc):
        X, fr = spectrum(x, sr)
        m = np.zeros_like(fr, bool)
        k = 0
        while k * f0 < sr / 2 + fc:
            for f in (k * f0 + fc, abs(k * f0 - fc), k * f0):
                m |= np.abs(fr - f) < f0 * 0.01 + 6
            k += 1
        return float(10 * np.log10(X[(~m) & (fr > 40)].sum() / (X[m].sum() + 1e-30) + 1e-20))
    R['ring'] = {rate: {str(k): round(ring_alias(L(rate, f'ring_{k}')[0][0], rate, hz(k), hz(k) * 2 ** (7 / 12)), 1) for k in (69, 81)} for rate in D}

    models = ["Ladder", "Cascade", "SVF", "Diode", "Sallen-Key", "OTA", "Steiner", "Bite", "Smooth", "Formant", "Phaser", "Vintage LPG", "Twin Peak"]
    R['vcf'] = {}
    for rate in D:
        rows = []
        for m in range(13):
            row = {'model': models[m]}
            for dr in ('0.0', '0.5', '1.0'):
                (x, _), sr = L(rate, f'vcf{m}_dr{dr}')
                row['alias_' + dr] = round(alias_db(x, sr, hz(81)), 1)
                row['level_' + dr] = round(rms_db(x[int(0.3 * sr):]), 1)
            rows.append(row)
        R['vcf'][rate] = rows
    # self oscillation / stability at reso 1
    R['selfosc'] = {}
    for rate in D:
        rows = []
        for m in range(13):
            (x, y), sr = L(rate, f'selfosc{m}')
            X, fr = spectrum(x, sr, 1.0, 65536)
            band = (fr > 600) & (fr < 1600)
            pk = fr[band][np.argmax(X[band])]
            # prominence of the strongest component near the cutoff vs the median of the band
            prom = 10 * np.log10(X[band].max() / (np.median(X[band]) + 1e-30))
            early, late = rms_db(x[int(0.5 * sr):int(1.5 * sr)]), rms_db(x[int(3 * sr):])
            rows.append({'model': models[m], 'peak_hz': round(float(pk)), 'prominence_db': round(float(prom), 1),
                         'peak_abs': round(float(np.abs(x).max()), 2), 'growth_db': round(late - early, 2),
                         'finite': bool(np.isfinite(x).all())})
        R['selfosc'][rate] = rows
    # frequency response from noise
    R['fresp'] = {}
    for rate in D:
        rows = []
        for m in range(13):
            (x, _), sr = L(rate, f'fresp{m}')
            seg = x[int(0.5 * sr):]
            n = 8192
            frames = [seg[i:i + n] * np.hanning(n) for i in range(0, len(seg) - n, n // 2)]
            P = np.mean([np.abs(np.fft.rfft(f)) ** 2 for f in frames], axis=0)
            fr = np.fft.rfftfreq(n, 1 / sr)
            def lv(f):
                sel = (fr > f / 1.06) & (fr < f * 1.06)
                return 10 * np.log10(P[sel].mean() + 1e-30)
            ref = lv(150)
            rows.append({'model': models[m], 'at_1k': round(lv(1000) - ref, 1), 'at_2k': round(lv(2000) - ref, 1),
                         'at_4k': round(lv(4000) - ref, 1), 'at_8k': round(lv(8000) - ref, 1),
                         'slope_db_oct': round(lv(8000) - lv(4000), 1)})
        R['fresp'][rate] = rows
    # cutoff sweep: discontinuities (max second difference vs its median)
    (x, _), sr = L(48000, 'sweep')
    d2 = np.abs(np.diff(x[:int(0.3 * sr)], 2))
    R['sweep'] = {'max_over_p99': round(float(d2.max() / (np.percentile(d2, 99) + 1e-12)), 2)}

    shn = ["Tube", "Hard Clip", "Wavefold", "Asym Fold", "Sine Shaper", "Rectify", "Bitcrush", "Decimate"]
    R['shape'] = {rate: [{'mode': shn[m], **{str(k): round(alias_db(L(rate, f'shape{m}_{k}')[0][0], rate, hz(k)), 1) for k in (69, 81)}}
                         for m in range(8)] for rate in D}

    # polyphony, unison, voice identity
    (x, y), sr = L(48000, 'chord16')
    (xd, yd), _ = L(48000, 'chord16_drive')
    (ux, uy), _ = L(48000, 'unison16')
    seg = slice(int(0.3 * sr), None)
    corr = float(np.corrcoef(ux[seg], uy[seg])[0, 1])
    mono = rms_db(0.5 * (ux[seg] + uy[seg])) - 0.5 * (rms_db(ux[seg]) + rms_db(uy[seg]))
    (a, _), _ = L(48000, 'repeat8')
    (b, _), _ = L(48000, 'repeat8b')
    R['voices'] = {'chord16_peak_dbfs': round(20 * np.log10(np.abs(np.r_[x, y]).max()), 1),
                   'chord16_rms_dbfs': round(rms_db(x[seg]), 1),
                   'chord16_drive_peak_dbfs': round(20 * np.log10(np.abs(np.r_[xd, yd]).max()), 1),
                   'unison_corr': round(corr, 3), 'unison_mono_loss_db': round(mono, 2),
                   'repeat_null_db': round(rms_db(a - b) - rms_db(a), 1)}

    # reverb impulse responses
    R['reverb'] = {}
    for model in (0, 1):
        (x, y), sr = L(48000, f'rvb{model}')
        on = int(np.argmax(np.abs(x) > 1e-4))
        h = x[on:]
        hy = y[on:]
        edc = np.cumsum(h[::-1] ** 2)[::-1]
        edc_db = 10 * np.log10(edc / edc[0] + 1e-30)
        t = np.arange(len(h)) / sr
        i5, i25 = np.argmax(edc_db < -5), np.argmax(edc_db < -25)
        rt60 = (t[i25] - t[i5]) * 3
        # normalised echo density (Abel & Huang) over 20 ms windows
        def ned(t0):
            w = h[int(t0 * sr):int((t0 + 0.02) * sr)]
            sd = np.std(w)
            return float(np.mean(np.abs(w) > sd) / 0.3173)
        tail = h[int(0.3 * sr):int(1.5 * sr)]
        T = np.abs(np.fft.rfft(tail * np.hanning(len(tail))))
        fr = np.fft.rfftfreq(len(tail), 1 / sr)
        sel = (fr > 300) & (fr < 6000)
        db = 20 * np.log10(T[sel] + 1e-30)
        # ripple: deviation from a 1/3-octave smoothed curve
        sm = np.array([db[(fr[sel] > f / 1.12) & (fr[sel] < f * 1.12)].mean() for f in fr[sel]])
        R['reverb'][model] = {'rt60_s': round(float(rt60), 2), 'set_s': 2.5, 'ned_10ms': round(ned(0.01), 2), 'ned_50ms': round(ned(0.05), 2),
                              'ned_200ms': round(ned(0.2), 2), 'tail_ripple_db': round(float(np.std(db - sm)), 1),
                              'lr_corr_tail': round(float(np.corrcoef(h[int(0.3 * sr):int(1.5 * sr)], hy[int(0.3 * sr):int(1.5 * sr)])[0, 1]), 3)}
    # delay: echo levels
    (x, _), sr = L(48000, 'dly')
    on = int(np.argmax(np.abs(x) > 1e-4))
    echoes = []
    for k in range(1, 6):
        c = on + int(k * 0.25 * sr)
        w = x[c - 400:c + 2000]
        echoes.append(round(20 * np.log10(np.abs(w).max() + 1e-12), 1))
    R['delay'] = {'echo_peaks_db': echoes}
    # chorus sidebands on a sine
    (x, _), sr = L(48000, 'chorus')
    (xd, _), _ = L(48000, 'chorus_dry')
    def spread(sig):
        X, fr = spectrum(sig, sr, 0.5, 65536)
        sel = (fr > hz(81) - 60) & (fr < hz(81) + 60)
        thr = X[sel].max() / 100   # -20 dB
        f = fr[sel][X[sel] > thr]
        return round(float(f.max() - f.min()), 1)
    R['chorus'] = {'spread_hz_wet': spread(x), 'spread_hz_dry': spread(xd)}
    # long-run stability
    R['long'] = {}
    for n in ('long_comb', 'long_dly', 'long_tex'):
        (x, _), sr = L(48000, n)
        R['long'][n] = {'finite': bool(np.isfinite(x).all()), 'peak': round(float(np.abs(x).max()), 2),
                        'rms_5_15': round(rms_db(x[5 * sr:15 * sr]), 1), 'rms_50_60': round(rms_db(x[50 * sr:]), 1)}
    # CPU
    R['cpu'] = {}
    for rate in D:
        rows = []
        for line in open(os.path.join(D[rate], 'cpu.csv')).read().split('\n')[1:]:
            if not line.strip():
                continue
            c, v, a, s = line.split(',')
            rows.append({'case': c, 'pct_of_core': round(100 * float(s) / float(a), 1)})
        R['cpu'][rate] = rows
    # sample-rate consistency across presets
    rows = []
    for f in sorted(glob.glob(os.path.join(dsrc, '*_48000.wav'))):
        idx = os.path.basename(f).split('_')[0]
        out = {'preset': int(idx)}
        ref = None
        for rate in (44100, 48000, 96000):
            (x, y), sr = load(os.path.join(dsrc, f'{idx}_{rate}.wav'))
            m = 0.5 * (x + y)
            X = np.abs(np.fft.rfft(m * np.hanning(len(m)))) ** 2
            fr = np.fft.rfftfreq(len(m), 1 / sr)
            sel = fr < 16000
            cen = float((X[sel] * fr[sel]).sum() / (X[sel].sum() + 1e-30))
            out[f'loud_{rate}'] = round(rms_db(m), 2)
            out[f'cent_{rate}'] = round(cen)
        rows.append(out)
    R['srcheck'] = rows
    print(json.dumps(R))


if __name__ == '__main__':
    main(*sys.argv[1:5])
