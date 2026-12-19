"""Builds the demo songs shipped with the release (presets/demos/).

Each demo starts from one of the author's sketches (its sounds, synth line,
Sequencer 2 and tracker parts, LFOs and mix), copies that material to four
patterns and writes a genre drum arrangement on top:
    pattern 1 intro - 2 main groove - 3 variation - 4 fill - 5 breakdown - 6 peak
Each song is 32 bars.
Run:  python testing/make_demos.py
"""
import copy
import io
import os
import sys
import contextlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, ROOT)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
with contextlib.redirect_stdout(io.StringIO()):
    import config.variables as V
    from src import jsncodes as J
    J.capture_preset_defaults()

OUT = os.path.join("presets", "demos")


def steps(s):
    """'x...x...' -> [1, 0, 0, 0, 1, ...] (16 steps)."""
    s = s.replace(" ", "")
    assert len(s) == 16, s
    return [1 if c == "x" else 0 for c in s]


def build(base_file, title, out_name, tempo, song, patterns, volumes, m_vol=0.7):
    d = J.read_preset_file(base_file)
    src = next(p for p in range(32) if any(any(r) for r in d["Patt.mtx_p"][p]))

    # Copy the base pattern's synth / Sequencer 2 / tracker / LFO step data to patterns 0..3
    for key, val in d.items():
        if key == "Patt.mtx_p" or not isinstance(val, list) or len(val) != 32:
            continue
        for p in range(len(patterns)):
            if p != src:
                val[p] = copy.deepcopy(val[src])

    # Drums: one dict per pattern {channel: "x..."}
    mtx = [[[0] * 16 for _ in range(24)] for _ in range(32)]
    for p, chans in enumerate(patterns):
        for ch, pat in chans.items():
            mtx[p][ch] = steps(pat)
    d["Patt.mtx_p"] = mtx

    vols = list(d["Seq.sq1_ch_vols"])
    for ch, v in volumes.items():
        vols[ch] = v
    d["Seq.sq1_ch_vols"] = vols
    d["Seq.tempo"] = tempo
    d["Seq.m_vol"] = m_vol
    d["Seq.tpt"] = len(song)
    d["Seq.apt"] = 1
    d["Seq.patt_state"] = song + [1] * (132 - len(song))
    d["Title"] = title

    # Through the app's own loader and saver, so the file has the current full format
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, "_tmp.btb")
    J.write_preset_file(tmp, d)
    with contextlib.redirect_stdout(io.StringIO()):
        J.load_preset(tmp)
        data = J.preset_data_(title)
    os.remove(tmp)
    path = os.path.join(OUT, out_name)
    J.write_preset_file(path, data)
    print(f"{path}: {tempo} BPM, {len(song)} compases, patrones {song}")


# --- Techno: base "Test 1.9" (909 bank, 130 BPM) -------------------------------------------
# 909 bank: 1 bd02, 6 cp01 clap, 7 cr01 crash, 10 rd01 ride, 11 rs01 rim, 12 hh01, 15 hh02,
#           18 sd01, 20 sd02, 21 oh02
TECHNO = [
    {   # 1 intro: kick + offbeat hats
        1:  "x...x...x...x...",
        12: "..x...x...x...x.",
        11: "............x...",
    },
    {   # 2 main
        1:  "x...x...x...x...",
        6:  "....x.......x...",
        21: "..x...x...x...x.",
        12: "xxxx.x..xx.x.xxx",
        11: "...x......x.....",
        20: ".............x.x",
    },
    {   # 3 variation: ride and an extra kick
        1:  "x...x...x...x.x.",
        6:  "....x.......x...",
        21: "..x...x...x...x.",
        12: "xxxx.x..xx.x.xxx",
        10: "x.x.x.x.x.x.x.x.",
        11: "...x..x...x..x..",
        20: ".............x.x",
    },
    {   # 4 break: no kick, 16th hats, snare roll, crash
        7:  "x...............",
        6:  "....x.......x...",
        15: "xxxxxxxxxxxxxxxx",
        18: "........xxxxxxxx",
    },
    {   # 5 breakdown: no kick, clap and ride, light hats
        6:  "....x.......x...",
        10: "x.x.x.x.x.x.x.x.",
        12: "..x...x...x...x.",
        11: "...x.......x....",
    },
    {   # 6 peak: everything, open hats and 16th hats
        1:  "x...x...x...x...",
        6:  "....x.......x...",
        21: "..x...x...x...x.",
        15: "xxxxxxxxxxxxxxxx",
        10: "x.x.x.x.x.x.x.x.",
        11: "...x..x...x..x..",
        20: ".......x.....x.x",
    },
]

# --- Drum and bass: base "yt5" (808 bank) at 174 BPM -----------------------------------------
# 808 bank: 0 Kick Basic, 5 Snare Low (ghosts), 7 Snare Bright, 9 Open Hat Short, 11 Hihat,
#           12 Cymbal, 15/17 Congas, 19 Maracas, 20/21/22 Toms, 23 808 sub
DNB = [
    {   # 1 intro: hats, shaker and congas
        11: "x.x.x.x.x.x.x.x.",
        19: "..x...x...x...x.",
        15: ".........x......",
        17: ".......x........",
    },
    {   # 2 main two-step
        0:  "x.........x.....",
        23: "x.........x.....",
        7:  "....x.......x...",
        5:  ".......x.x....x.",
        11: "x.x.x.x.x.x.x.xx",
        9:  "..x.......x.....",
    },
    {   # 3 variation: syncopated kick, 16th hats, cymbal
        0:  "x......x..x.....",
        23: "x.........x.....",
        7:  "....x.......x...",
        5:  "......x.......xx",
        11: "xxxxxxxxxxxxxxxx",
        12: "x...............",
        19: "..x...x...x...x.",
    },
    {   # 4 fill: tom run and snare roll into the next bar
        0:  "x...............",
        7:  "....x.........xx",
        5:  "......x.....x...",
        22: "........xx......",
        20: "..........xx....",
        21: "............xx..",
        11: "x.x.x.x.........",
    },
    {   # 5 breakdown: no kick or snare, percussion only
        12: "x...............",
        11: "x.x.x.x.x.x.x.x.",
        19: "..x...x...x...x.",
        15: "...x.....x......",
        17: ".......x......x.",
    },
    {   # 6 peak: rolling kick, ghost snares, open hats
        0:  "x.........x..x..",
        23: "x.........x.....",
        7:  "....x.......x...",
        5:  ".x....x..x....x.",
        11: "xxxxxxxxxxxxxxxx",
        9:  "..x.......x.....",
        19: "..x...x...x...x.",
    },
]

if __name__ == "__main__":
    build("presets/Test 1.9.btb", "Demo - Techno", "Demo - Techno.btb", 130,
          [1, 1, 1, 1, 2, 2, 2, 4, 2, 2, 3, 3, 3, 3, 3, 4,
           5, 5, 5, 5, 6, 6, 6, 6, 6, 6, 3, 3, 2, 2, 1, 1], TECHNO,
          {1: 0.95, 6: 0.8, 21: 0.6, 12: 0.55, 11: 0.6, 10: 0.45, 15: 0.5, 18: 0.7, 7: 0.6, 20: 0.7})
    build("presets/yt5.json", "Demo - Drum n Bass", "Demo - Drum n Bass.btb", 174,
          [1, 1, 1, 4, 2, 2, 2, 3, 2, 2, 3, 4, 5, 5, 5, 5,
           6, 6, 6, 3, 6, 6, 6, 4, 2, 3, 2, 3, 5, 5, 1, 1], DNB,
          {0: 0.95, 23: 0.8, 7: 0.85, 5: 0.45, 11: 0.5, 9: 0.55, 12: 0.5, 19: 0.45,
           15: 0.6, 17: 0.6, 20: 0.75, 21: 0.75, 22: 0.75})
