"""Signal et automatique : mêmes valeurs que GNU Octave (packages control et signal). « --relever » les recalcule."""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from minilab.interpreteur import Interpreter  # noqa: E402

REFERENCES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reference_signal.json")
G = "G = tf([1 2], [1 3 5 2]); "
CAS = [
    G + "v = pole(G)", G + "v = zero(G)", G + "v = dcgain(G)", "[n, d] = tfdata(feedback(tf(2, [1 1]), 1), 'v'); v = [n d]",
    G + "t = 0:0.5:5; v = step(G, t)", G + "t = 0:0.5:5; v = impulse(G, t)", G + "t = 0:0.01:2; y = lsim(G, t, t); v = y(1:50:end)",
    "H = tf(1, [1 -0.5], 0.1); v = step(H, 0.5)", G + "[m, p] = bode(G, [0.1 1 10]); v = [m(:); p(:)]",
    "[Gm, Pm, Wg, Wp] = margin(tf(10, [1 6 5 0])); v = [Gm Pm Wg Wp]", "[w, z] = damp(tf(1, [1 0.4 4])); v = [w z]",
    "[b, a] = butter(4, 0.25); v = [b a]", "[b, a] = butter(3, 0.4, 'high'); v = [b a]", "[b, a] = butter(2, [0.2 0.5]); v = [b a]",
    "[b, a] = butter(2, [0.2 0.5], 'stop'); v = [b a]", "[b, a] = butter(3, 100, 's'); v = [b/1e6 a/1e6]",
    "[b, a] = cheby1(4, 1, 0.3); v = [b a]", "[b, a] = cheby1(3, 0.5, 0.6, 'high'); v = [b a]",
    "v = fir1(8, 0.3)", "v = fir1(10, [0.2 0.6])", "v = fir1(8, 0.5, 'high')",
    "v = [hamming(5) hann(5) blackman(5) bartlett(5) kaiser(5, 2)]",
    "[b, a] = butter(3, 0.3); v = filtfilt(b, a, sin((0:29)/3) + (0:29)/20)",
    "[h, w] = freqz([1 1]/2, 1, 4); v = [h; w]", "v = impz([1], [1 -0.5], 5)",
    "[p, l] = findpeaks([1 3 2 5 4 4 6 1]); v = [p l]",
    "x = sin(2*pi*(0:63)/8); [p, f] = periodogram(x, [], 64, 8); v = [p(9) f(9) sum(p)]",
    "x = sin(2*pi*(0:255)/8); [p, f] = pwelch(x, hamming(64), 32, 64, 8); v = [p(9) sum(p)]",
    "v = [mag2db(10) db2mag(20) pow2db(100) db2pow(30)]", "v = [square([0 1 4]) sawtooth([0 1 4]) rectpuls([-1 0 0.4]) tripuls([0 0.25 1])]",
    "v = [downsample(1:10, 3) upsample([1 2], 3)]",
]


# Octave s'écarte de Matlab (zéros de tête, algorithme de fir1, recouvrement de pwelch, hanning) : valeurs relevées avec SciPy
MATLAB = {"[n, d] = tfdata(feedback(tf(2, [1 1]), 1), 'v'); v = [n d]": [0.0, 2.0, 1.0, 3.0, 0.0, 0.0, 0.0, 0.0], "[b, a] = butter(3, 100, 's'); v = [b/1e6 a/1e6]": [0.0, 0.0, 0.0, 1.0, 1e-06, 0.0002, 0.02, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "v = fir1(8, 0.3)": [-0.004086370035, 0.007688553215, 0.0892604557, 0.2433312342, 0.3276122538, 0.2433312342, 0.0892604557, 0.007688553215, -0.004086370035, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "v = fir1(10, [0.2 0.6])": [1.478656147e-18, 0.005751808383, -0.07700178964, -0.1980381347, 0.1250266605, 0.4741505154, 0.1250266605, -0.1980381347, -0.07700178964, 0.005751808383, 1.478656147e-18, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "v = fir1(8, 0.5, 'high')": [-1.551078848e-18, 0.02266398546, -3.140934667e-17, -0.2739770826, 0.4973738058, -0.2739770826, -3.140934667e-17, 0.02266398546, -1.551078848e-18, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], "x = sin(2*pi*(0:255)/8); [p, f] = pwelch(x, hamming(64), 32, 64, 8); v = [p(9) sum(p)]": [2.901884354, 3.999972778, 0.0, 0.0], "v = hanning(5)": [0.25, 0.75, 1, 0.75, 0.25, 0, 0, 0, 0, 0]}


def calculer(code):
    out = []
    Interpreter(write=out.append).run(code + "; v = v(:); fprintf('@ '); fprintf('%.10g ', [real(v); imag(v)]);")
    return [float(x) for x in "".join(out).split("@")[-1].split()]


def proches(a, b):
    return len(a) == len(b) and all(x == y or abs(x - y) <= 1e-6 * max(1.0, abs(y)) for x, y in zip(a, b))


if "--relever" in sys.argv:
    refs = {}
    for cas in CAS:
        if cas in MATLAB:
            continue
        code = f"pkg load control signal; {cas}; v = double(v(:)); fprintf('\\n@ '); fprintf('%.10g ', [real(v); imag(v)]);"
        r = subprocess.run(["octave-cli", "-q", "--eval", code], capture_output=True, text=True)
        if "@" in r.stdout:
            refs[cas] = [float(x) for x in r.stdout.split("@")[-1].split()]
        else:
            print("Octave refuse :", cas, r.stderr[:150])
    with open(REFERENCES, "w", encoding="utf-8") as f:
        json.dump(refs, f, indent=0)

with open(REFERENCES, encoding="utf-8") as f:
    refs = json.load(f)
bad = 0
refs.update(MATLAB)
for cas, attendu in refs.items():
    try:
        obtenu = calculer(cas)
    except Exception as e:
        obtenu = str(e)
    if isinstance(obtenu, str) or not proches(obtenu, attendu):
        bad += 1
        print("ECHEC", cas, "\n   MiniLab", str(obtenu)[:300], "\n   Octave ", str(attendu)[:300])
print(f"signal : {len(refs) - bad}/{len(refs)} conformes")
sys.exit(1 if bad else 0)
