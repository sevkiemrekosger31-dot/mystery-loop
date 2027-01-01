"""Original score and effects, synthesised to the picture. Nothing is sampled, so nothing can be claimed."""
import re
import subprocess

import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.signal import butter, resample_poly, sosfilt
import soundfile as sf

R = 48000
MOODS = {   # one bass note and three upper notes per bar
    'deep': [(36, 55, 60, 63), (36, 55, 60, 63), (32, 56, 60, 63), (32, 55, 60, 63), (41, 56, 60, 65), (43, 55, 59, 62)],
    'space': [(38, 57, 62, 65), (38, 57, 62, 65), (34, 58, 62, 65), (34, 58, 62, 65), (41, 57, 60, 65), (36, 55, 60, 64)],
    'earth': [(40, 59, 64, 67), (36, 60, 64, 67), (43, 59, 62, 67), (38, 57, 62, 66)],
    'time': [(45, 57, 60, 64), (41, 57, 60, 65), (36, 55, 60, 64), (43, 55, 59, 62)],
    'desert': [(38, 57, 62, 66), (39, 58, 63, 67), (38, 57, 62, 66), (36, 55, 60, 63)],
    'fire': [(33, 57, 60, 64), (33, 57, 60, 64), (32, 56, 59, 64), (29, 57, 60, 65)],
    'night': [(35, 54, 59, 62), (35, 54, 59, 62), (31, 55, 59, 62), (33, 57, 61, 64)],
    'machine': [(40, 55, 59, 64), (40, 55, 59, 64), (36, 55, 60, 64), (35, 54, 59, 63)],
    'noir': [(38, 53, 57, 60, 64), (37, 53, 56, 61, 63), (36, 52, 58, 60, 62), (41, 53, 57, 60, 63)],
    'carnival': [(45, 57, 60, 64), (40, 56, 59, 62), (45, 57, 60, 64), (38, 57, 62, 65), (41, 57, 60, 65), (40, 56, 59, 64)],
    'clock': [(33, 57, 60, 64), (33, 56, 59, 64), (31, 55, 59, 62), (29, 57, 60, 65)],
    'lounge': [(41, 57, 60, 64, 67), (43, 58, 62, 65, 69), (36, 55, 59, 64, 67), (38, 57, 60, 65, 67)],
    'tension': [(28, 52, 55, 59), (28, 52, 56, 59), (29, 53, 56, 60), (28, 52, 55, 58)],
    'dream': [(43, 59, 62, 66, 69), (40, 59, 62, 67, 71), (36, 60, 64, 67, 71), (38, 57, 62, 66, 69)],
    'office': [(45, 57, 61, 64), (42, 57, 61, 66), (38, 57, 62, 66), (40, 56, 59, 64)],
    'tide': [(31, 55, 58, 62), (34, 53, 58, 62), (27, 55, 58, 63), (29, 53, 57, 60)],
}
# Moods with their own rhythm and instrument, so that two videos never sound like the same track.
# bar: seconds; bass and pluck: (place in the bar, note of the chord, loudness); kick, hat: places in the bar; tone: instrument
GROOVES = {
    'noir': dict(bar=2.6, bass=[(0, 0, .34), (.25, 2, .2), (.5, 1, .24), (.75, 3, .2)], pluck=[(.17, 4, .07), (.42, 3, .06), (.92, 4, .05)], kick=[], hat=[.25, .42, .75, .92], tone='vibes'),
    'carnival': dict(bar=1.8, bass=[(0, 0, .38)], pluck=[(1 / 3, 2, .07), (1 / 3, 3, .06), (2 / 3, 2, .07), (2 / 3, 3, .06), (0, 3, .08), (1 / 6, 1, .04), (.5, 3, .05), (5 / 6, 2, .05)], kick=[], hat=[], tone='box'),
    'clock': dict(bar=2.4, bass=[(0, 0, .36), (.625, 0, .2)], pluck=[(.5, 2, .05), (.875, 3, .04)], kick=[0], hat=[k / 8 for k in range(8)], tone='vibes'),
    'lounge': dict(bar=2.4, bass=[(0, 0, .3), (.375, 2, .18), (.5, 0, .22), (.875, 1, .16)], pluck=[(.125, 1, .05), (.125, 3, .05), (.125, 4, .05), (.625, 1, .05), (.625, 3, .05), (.625, 4, .05)], kick=[0, .5], hat=[.25, .75], tone='keys'),
    'tension': dict(bar=2.0, bass=[(k / 16, 0, .20 if k % 4 else .32) for k in range(16)], pluck=[(.9375, 3, .05)], kick=[0], hat=[], tone='wire'),
    'dream': dict(bar=3.0, bass=[(0, 0, .26)], pluck=[(k / 8, 1 + [0, 1, 2, 3, 2, 3, 1, 2][k], .07) for k in range(8)], kick=[], hat=[], tone='harp'),
    'office': dict(bar=1.9, bass=[(0, 0, .3), (.375, 0, .22), (.75, 0, .2)], pluck=[(k / 16, 1 + (k * 2) % 3, .06) for k in (0, 3, 6, 8, 11, 14)], kick=[0, .25, .5, .75], hat=[.125, .375, .625, .875], tone='marimba'),
    'tide': dict(bar=3.4, bass=[(0, 0, .34), (.5, 0, .2)], pluck=[(.25, 3, .05), (.75, 2, .05)], kick=[0, .06], hat=[], tone='harp'),
}
secs = lambda d: np.arange(int(d * R)) / R
hz = lambda m: 440 * 2 ** ((m - 69) / 12)


class Cut(float):
    """The start of a cut line, ('', None, 0). Effects placed on it stay silent, also with an offset."""
    def __add__(self, other):
        return Cut(float(self) + other)
    __radd__ = __add__

    def __sub__(self, other):
        return Cut(float(self) - other)


def lp(a, f, o=2):
    return a if not len(a) else sosfilt(butter(o, f, fs=R, output='sos'), a)


def bp(a, lo, hi, o=2):
    return a if not len(a) else sosfilt(butter(o, [lo, hi], fs=R, btype='band', output='sos'), a)


def hp(a, f, o=2):
    return a if not len(a) else sosfilt(butter(o, f, fs=R, btype='high', output='sos'), a)


def ramp(a, fade_in, fade_out):
    if len(a) < 2:
        return a
    k = min(1., len(a) / max(1, (fade_in + fade_out) * R))
    fade_in, fade_out = fade_in * k, fade_out * k
    e, i, o = np.ones(len(a)), int(fade_in * R), int(fade_out * R)
    if i:
        e[:i] = np.linspace(0, 1, i)
    if o:
        e[-o:] *= np.linspace(1, 0, o)
    return a * e


class Mix:
    """`q` holds (start, end) of every narration line, so effects are placed by line, never by fixed seconds."""

    def __init__(self, seconds, seed, q=(), loop=True):
        self.n, self.q, self.loop = int(round(seconds * R)), list(q), loop
        self.seconds = self.n / R
        self.music, self.effects = np.zeros((self.n, 2), np.float32), np.zeros((self.n, 2), np.float32)
        self.rng = np.random.default_rng(seed)

    def put(self, bus, a, t, gain=1., pan=0.):
        i = int(round(t * R))
        if i < 0:
            a, i = a[-i:], 0
        a = (a * gain).astype(np.float32)
        left, right = np.sqrt((1 - pan) / 2) * 1.41, np.sqrt((1 + pan) / 2) * 1.41
        while len(a) and i < self.n:                     # in a Short, tails return at the start, so the loop has no seam
            part, a = a[:self.n - i], a[self.n - i:]
            bus[i:i + len(part), 0] += part * left
            bus[i:i + len(part), 1] += part * right
            if not self.loop:
                break
            i = 0

    def fx(self, a, t, gain=1., pan=0.):
        if isinstance(t, Cut) or not len(a):
            return
        self.put(self.effects, a, t, gain, pan)

    def at(self, line, delay=0.):
        a, b = self.q[line]
        return (Cut(a) if b <= a else a) + delay

    # --- sounds, all returned as arrays: m.fx(m.boom(), m.at(3), .8) ---------
    def noise(self, d):
        return self.rng.normal(size=max(0, int(d * R)))

    def kick(self):
        q = secs(.45)
        return np.sin(2 * np.pi * (46 * q + 60 * (1 - np.exp(-q * 32)) / 32)) * np.exp(-q * 9)

    def boom(self, d=2., f=44):
        q = secs(d)
        return np.sin(2 * np.pi * (f * q + 70 * (1 - np.exp(-q * 22)) / 22)) * np.exp(-q * 2.6) + lp(self.noise(d), 180) * np.exp(-q * 7) * 2.5

    def whoosh(self, d=1., lo=300, hi=5000, up=True):
        q = secs(d)
        n, o, seg = self.noise(d), np.zeros(len(q)), np.linspace(0, 1, len(q))
        for i in range(24):
            c = lo * (hi / lo) ** ((i + .5) / 24 if up else 1 - (i + .5) / 24)
            o += bp(n, c * .8, c * 1.25) * np.exp(-((seg - (i + .5) / 24) * 18) ** 2)
        return o * np.sin(np.pi * seg ** .7) ** .8 * 3

    def ping(self, m=74, d=1.2):
        q = secs(d)
        return (np.sin(2 * np.pi * hz(m) * q) + .4 * np.sin(2 * np.pi * hz(m + 12) * q) + .2 * np.sin(2 * np.pi * hz(m + 19) * q)) * np.exp(-q * 3.4) * .5

    def tick(self, f=1700):
        q = secs(.09)
        return np.sin(2 * np.pi * f * q) * np.exp(-q * 90) + .4 * bp(self.noise(.09), 3000, 9000) * np.exp(-q * 160)

    def knock(self, f=180):
        q = secs(.2)
        return (np.sin(2 * np.pi * f * q) * np.exp(-q * 30) + .5 * bp(self.noise(.2), 400, 2500) * np.exp(-q * 55)) * .9

    def clank(self, f=420):
        q = secs(.9)
        return sum(a * np.sin(2 * np.pi * f * k * q) * np.exp(-q * d) for k, a, d in ((1, .5, 6), (2.76, .5, 8), (5.4, .35, 12), (8.9, .2, 18))) * .8

    def crack(self):
        q = secs(1.2)
        return hp(self.noise(1.2), 900) * np.exp(-q * 14) * 1.1 + lp(self.noise(1.2), 420) * np.exp(-q * 4) * 3.2

    def explosion(self, d=3.4):
        q = secs(d)
        return self.boom(d, 30) * 1.2 + lp(self.noise(d), 260) * np.exp(-q * 1.5) * 4 + hp(self.noise(d), 700) * np.exp(-q * 9) * .8

    def rush(self, d, lo=300, hi=3000):
        """Water, wind or gas."""
        return ramp(bp(self.noise(d), lo, hi) * 2.2 + lp(self.noise(d), 160) * 3, min(.4, d / 4), min(.4, d / 4))

    def rumble(self, d, f=90):
        return ramp(lp(self.noise(d), f, 3) * 9, d * .15, d * .3)

    def flames(self, d):
        crackle = hp(self.noise(d), 1800) * (gaussian_filter1d((self.rng.random(int(d * R)) > .9996).astype(float), 90) * 260)
        return ramp(lp(self.noise(d), 500) * 1.8 + crackle, min(.3, d / 4), min(.5, d / 4))

    def groan(self, d, f0=64, f1=50):
        """Metal under load."""
        q = secs(d)
        f = np.linspace(f0, f1, len(q)) * (1 + .05 * gaussian_filter1d(self.noise(d), 900) * 30)
        ph = 2 * np.pi * np.cumsum(f) / R
        x = sum(np.sin(ph * k + self.rng.random() * 6) / k ** .8 for k in (1, 2.02, 3.1, 4.3, 5.9))
        am = np.clip(gaussian_filter1d(self.noise(d), 2600) * 60 + .55, 0, 1.4)
        return lp(np.tanh(x * .9), 1500) * am * np.sin(np.pi * np.linspace(0, 1, len(q))) ** .6 * .35

    def bell(self, d=1.8, f=784):
        q = secs(d)
        return sum(a * np.sin(2 * np.pi * f * k * q) * np.exp(-q * e) for k, a, e in ((1, 1, 2.4), (2.003, .5, 3.4), (2.68, .35, 5), (4.005, .2, 7), (.5, .35, 2))) * .42

    def alarm(self, d=1.2, f=440):
        q = secs(d)
        return ramp(np.tanh(3 * np.sin(2 * np.pi * f * q)) * (np.sin(2 * np.pi * 4 * q) > 0) * .14, .01, .02)

    def horn(self, d=2.2, f=110):
        q = secs(d)
        return ramp(lp(sum(np.sin(2 * np.pi * f * k * q + k) / k for k in range(1, 9)), 900) * .4, .12, .5)

    def crowd(self, d):
        x = sum(bp(self.noise(d), c * .9, c * 1.1) * (.6 + .4 * np.sin(2 * np.pi * secs(d) * r + r * 9)) for c, r in ((420, .7), (640, 1.1), (900, .5), (1300, 1.6)))
        return ramp(x * 1.6, d * .3, d * .4)

    def heart(self):
        a, out = self.boom(1.2, 34), np.zeros(int(1.6 * R))
        out[:len(a)] += a
        k = int(.34 * R)
        out[k:] += (self.boom(1.26, 30) * .7)[:len(out) - k]
        return out

    # --- score ----------------------------------------------------------------
    def score(self, mood='deep', a=0., b=None, energy=1., quiet=()):
        """Music from a to b seconds. energy 0 is only the pad, 1 is the full pulse. quiet: (from, to) stretches with none."""
        b = self.seconds if b is None else b
        if b - a < .8:                                       # the lines in between were cut
            return
        chords, groove = MOODS[mood], GROOVES.get(mood)
        bars = max(2, round((b - a) / (groove['bar'] if groove else 2)))
        bar = (b - a) / bars
        for n in range(bars):
            t0 = a + n * bar
            if any(u <= t0 + bar / 2 < v for u, v in quiet):
                continue
            ch = chords[n % len(chords)] if n < bars - 1 else chords[0]
            q = secs(bar * 1.6)
            env, w = np.minimum(1, q / .5) * np.clip((bar * 1.6 - q) / (bar * .6), 0, 1), np.zeros(len(q))
            for j, m in enumerate(ch):
                for d in (-.05, .06):
                    phase = 2 * np.pi * hz(m + d) * q
                    w += np.sin(phase + .6 * np.sin(phase)) * (.5 if j == 0 else .22)
            self.put(self.music, lp(w, 900 + 500 * (n % 4)) * env, t0, .11)
            if energy <= 0:
                continue
            if groove:
                self._groove(groove, ch, t0, bar, energy, n)
                continue
            for k in range(8):
                q = secs(.24)
                self.put(self.music, np.sin(2 * np.pi * hz(ch[0]) * q) * np.exp(-q * 11) * np.minimum(1, q / .004), t0 + k * bar / 8, (.30 if k % 2 == 0 else .17) * energy)
            for k in range(16):
                if self.rng.random() < .72:
                    q = secs(.5)
                    m = ch[1 + (k * 5 + n) % 3] + 12 * (1 + (k % 3 == 0))
                    self.put(self.music, np.sin(2 * np.pi * hz(m) * q) * np.exp(-q * 9), t0 + k * bar / 16, .035 * (.5 + energy / 2), (k % 5 - 2) * .3)
            if n and energy > .4:
                for k in range(4):
                    self.put(self.music, self.kick(), t0 + k * bar / 4, .42 * energy)


    def note(self, tone, m, d=1.2):
        q = secs(d)
        s = lambda k, fall, g=1.: g * np.sin(2 * np.pi * hz(m) * k * q) * np.exp(-q * fall)
        x = {'vibes': lambda: (s(1, 2.4) + s(4, 5, .25)) * (1 + .25 * np.sin(2 * np.pi * 5.2 * q)),
             'box': lambda: s(2, 5) + s(5.4, 9, .35) + s(1, 6, .3),
             'keys': lambda: np.tanh(1.4 * (s(1, 3) + s(2, 5, .3) + s(3, 7, .12))) * .8,
             'wire': lambda: lp(sum(s(k, 5, 1 / k) for k in range(1, 9)), 1500) * .8,
             'harp': lambda: s(1, 3.2) + s(2, 5, .4) + s(3, 7, .18),
             'marimba': lambda: s(1, 9) + s(3.93, 16, .45) + s(9.2, 26, .15)}[tone]()
        return ramp(x, .003, .05)

    def _groove(self, g, ch, t0, bar, energy, n):
        for at, k, v in g['bass']:
            q = secs(.55)
            m = ch[k] - (12 if k else 0)
            self.put(self.music, np.sin(2 * np.pi * hz(m) * q) * np.exp(-q * 6) * np.minimum(1, q / .004), t0 + at * bar, v * energy)
        for at, k, v in g['pluck']:
            if self.rng.random() < .88:
                self.put(self.music, self.note(g['tone'], ch[min(k, len(ch) - 1)] + 12), t0 + at * bar, v * (.6 + .4 * energy), (k % 3 - 1) * .4)
        for at in g['kick']:
            if n:
                self.put(self.music, self.kick(), t0 + at * bar, .38 * energy)
        for at in g['hat']:
            q = secs(.07)
            self.put(self.music, hp(self.noise(.07), 5000) * np.exp(-q * 70), t0 + at * bar, .05 * energy, .25)


def peak_of(path):
    """Highest peak of the encoded sound, between the samples too."""
    report = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-vn', '-af', 'ebur128=framelog=quiet:peak=true+sample', '-f', 'null', '-'],
                            capture_output=True, text=True).stderr
    return max(float(v) for v in re.findall(r'Peak:\s+(-?[\d.]+) dBFS', report))


def finish(m, voices, folder, target, bed_level=.46, fx_level=.42):
    """Narration on top, everything else ducked under it, -14 LUFS."""
    voice = np.zeros(m.n, np.float32)
    for (a, _), x in zip(m.q, voices):
        if not len(x):                                   # a cut line
            continue
        x = resample_poly(x, 160, 147).astype(np.float32)
        k = int(a * R)
        x = x[:m.n - k]
        voice[k:k + len(x)] += x
    sf.write(folder / 'voice_raw.wav', voice, R)
    chain = ('highpass=f=66,equalizer=f=240:t=q:w=1.2:g=-1.5,equalizer=f=3400:t=q:w=1.3:g=1.6,deesser=i=0.25,'
             'acompressor=threshold=-20dB:ratio=2.6:attack=8:release=140:makeup=1.8,aresample=48000')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(folder / 'voice_raw.wav'), '-af', chain, str(folder / 'voice.wav')], check=True)
    voice, _ = sf.read(folder / 'voice.wav', dtype='float32')
    voice = np.pad(voice, (0, max(0, m.n - len(voice))))[:m.n]
    voice *= .13 / np.sqrt((voice[abs(voice) > .01] ** 2).mean())
    blocks = np.sqrt((np.pad(voice, (0, -len(voice) % 800)).reshape(-1, 800) ** 2).mean(1))
    edge = 'wrap' if m.loop else 'nearest'
    talk = gaussian_filter1d(maximum_filter1d(np.clip(blocks / .035, 0, 1), 15, mode=edge), 4, mode=edge)
    duck = np.interp(np.arange(m.n) / 800, np.arange(len(talk)), talk).astype(np.float32)[:, None]
    bed = m.music * (1 - .55 * duck) * bed_level + m.effects * (1 - .68 * duck) * fx_level
    rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
    on = duck[:, 0] > .8
    room = float(rms(voice[on]) - rms(bed[on]))
    if room < 8:                                          # the narrator is always at least 8 dB above everything else
        bed *= 10 ** ((room - 8) / 20)
    if not m.loop:
        k = int(2.5 * R)
        bed[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None]
    sf.write(folder / 'mix.wav', (bed + voice[:, None]).astype(np.float32), R)
    report = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(folder / 'mix.wav'), '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'],
                            capture_output=True, text=True).stderr
    loudness = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', report)[-1])
    for limit in (.84, .74, .65, .56):                     # the encoder adds a little on top of sharp sounds: leave room for it
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(folder / 'mix.wav'), '-af',
                        f'volume={-14 - loudness:.2f}dB,alimiter=limit={limit}:attack=3:release=60:level=0,aresample=48000', '-c:a', 'aac', '-b:a', '192k',
                        str(target)], check=True)
        if peak_of(target) <= -.9:
            break
    return dict(voice_db=round(float(rms(voice[on])), 1), bed_db=round(float(rms(bed[on])), 1))
