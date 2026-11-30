"""Voiced versions of the 30 plan shots: cut one long recording (3 lines per shot: hook, line, comment CTA)
and sync each shot to its lines. SFX only in the gaps between lines; music only after the last line.

usage: python3 build_r30v.py <voice_44k_mono.wav> [NN ...]
writes src/r30v_NN.html and .frames/r30v_NN.wav
"""
import json
import os
import sys
import wave

import numpy as np

import build_r30 as B
from mix_reel3 import SR, chime, mix, norm, read_wav
from sfx_reel22 import pad, piano
from sfx_reel64 import groove

# speech segments of the recording (seconds), grouped per shot as (hook, line, cta)
SEGS = [(0.0, 1.04), (1.89, 3.94), (4.22, 5.07), (5.59, 6.39), (7.05, 8.96), (9.52, 11.86), (12.25, 13.01), (13.78, 14.98), (15.65, 17.58), (17.93, 18.53),
        (19.23, 20.84), (21.36, 22.58), (23.1, 24.29), (24.79, 25.43), (26.14, 26.99), (27.81, 30.05), (30.36, 30.95), (31.75, 32.83), (33.84, 35.94), (36.42, 37.11),
        (37.89, 38.64), (39.36, 40.86), (41.4, 42.19), (42.97, 43.69), (44.36, 45.63), (46.64, 48.69), (49.2, 49.87), (50.47, 51.21), (51.43, 52.08), (52.93, 54.78),
        (55.56, 56.23), (57.03, 58.36), (58.64, 59.05), (59.88, 61.85), (62.43, 63.19), (64.01, 64.67), (65.09, 65.56), (66.17, 66.93), (67.41, 69.03), (69.6, 70.41),
        (71.08, 71.88), (72.72, 74.73), (75.32, 76.07), (76.79, 77.63), (78.41, 78.58), (79.15, 80.67), (81.13, 81.83), (82.57, 83.35), (84.22, 85.24), (85.96, 87.62),
        (88.14, 88.97), (89.56, 90.27), (90.68, 91.54), (91.87, 92.42), (92.95, 93.42), (93.7, 94.74), (95.31, 96.07), (96.73, 97.71), (98.68, 99.87), (100.52, 101.24),
        (101.81, 103.31), (103.65, 105.22), (105.28, 106.16), (106.8, 108.24), (109.61, 111.42), (111.81, 112.47), (113.71, 115.04), (115.45, 117.01), (117.43, 118.37),
        (119.15, 120.95), (121.19, 122.34), (122.84, 123.5), (124.45, 125.15), (125.84, 127.28), (127.76, 128.47), (129.37, 130.47), (130.95, 133.37), (134.11, 134.73),
        (135.76, 136.59), (136.89, 138.27), (138.56, 139.38), (140.28, 141.29), (142.03, 144.18), (144.72, 145.28), (146.08, 147.13), (147.52, 148.89), (149.32, 149.98),
        (150.88, 152.09), (152.66, 153.97), (154.45, 155.04), (155.87, 156.81), (157.17, 158.1), (158.51, 159.25), (160.05, 160.81), (161.47, 162.82), (163.38, 164.01),
        (164.99, 165.99), (166.78, 168.26), (168.77, 169.67), (170.39, 170.84), (171.07, 171.83), (172.5, 175.21), (175.61, 176.17)]
# segment indexes per shot: hook, line, cta (segment 61 was split in two above, so indexes after it shift by one)
GROUPS = [([0], [1], [2]), ([3, 4], [5], [6]), ([7], [8], [9]), ([10], [11, 12], [13]), ([14], [15], [16]), ([17], [18], [19]), ([20], [21, 22], [23]),
          ([24], [25], [26]), ([27, 28], [29], [30]), ([31, 32], [33], [34]), ([35, 36], [37, 38], [39]), ([40], [41], [42]), ([43, 44], [45], [46]),
          ([47], [48, 49], [50]), ([51, 52, 53], [54, 55], [56]), ([57], [58], [59]), ([60], [61], [62]), ([63], [64], [65]), ([66], [67], [68]),
          ([69], [70], [71]), ([72], [73], [74]), ([75], [76], [77]), ([78], [79], [80]), ([81], [82], [83]), ([84], [85], [86]), ([87], [88], [89]),
          ([90], [91], [92]), ([93], [94], [95]), ([96], [97], [98]), ([99, 100], [101], [102])]


def span(ix):
    return max(0.0, SEGS[ix[0]][0] - 0.03), SEGS[ix[-1]][1] + 0.05


def main(voice_path, ids):
    voice = read_wav(voice_path)
    tpl = open(os.path.join(B.SRC, 'r30_tpl.html'), encoding='utf8').read()
    for n in ids:
        s = dict(B.SHOTS[n]); hook, line, cta = (span(g) for g in GROUPS[n - 1])
        t_h = 0.05; t_l = t_h + (hook[1] - hook[0]) + 0.25
        end = max(t_l + (line[1] - line[0]) + 0.35, 5.6)
        t_c = end + 0.35; dur = round(t_c + (cta[1] - cta[0]) + 1.6, 2)
        s['END'], s['DUR'] = round(end, 2), dur
        open(os.path.join(B.SRC, f'r30v_{n:02d}.html'), 'w', encoding='utf8').write(tpl.replace('/*SHOT*/{}', json.dumps(s, ensure_ascii=False)))
        clip = lambda a, b: voice[int(a * SR):int(b * SR)]
        vo = [(t_h, clip(*hook)), (t_l, clip(*line)), (t_c, clip(*cta))]
        busy = [(t, t + len(x) / SR) for t, x in vo]
        hit = {'land': 'pop', 'pop': 'pop'}
        fx = []
        old_end = B.END; B.END = end
        for t, k in B.events(s):
            if all(t + 0.35 < a - 0.05 or t > b + 0.05 for a, b in busy) and t < end:
                fx.append((t, k))
        B.END = old_end
        sounds = {'land': lambda: 0.45 * B.pop(), 'pop': lambda: 0.4 * B.pop(), 'peel': lambda: 0.6 * B.tear(), 'snip': lambda: 0.5 * B.snip(), 'wilt': lambda: 0.5 * B.wilt(),
                  'whoosh': lambda: 0.4 * B.whoosh(0.4), 'chime': lambda: 0.4 * chime(0.8), 'sparkle': lambda: 0.4 * B.sparkle(0.6), 'clack': lambda: 0.7 * B.clack(),
                  'swish': lambda: 0.3 * B.whoosh(0.3), 'chirp': lambda: 0.5 * B.chirp(), 'tap': lambda: 0.5 * B.tap(1318, 0.4)}
        tail = dur - busy[-1][1]
        if s['style'] == 'energetic':
            outro = 0.5 * groove(tail + 0.3)
        else:
            outro = mix((0, 0.35 * pad((130.8, 196, 261.6, 329.6), tail + 0.3)), *[(i * 0.16, 0.3 * piano(f)) for i, f in enumerate((523, 659, 784, 1046))])
        parts = [(t, norm(x, -3)) for t, x in vo] + [(t, norm(sounds[k](), -14)) for t, k in fx]
        parts += [(end - 0.25, norm(0.4 * B.whoosh(0.3), -16)), (busy[-1][1] + 0.05, norm(chime(1.2), -12)), (busy[-1][1] + 0.1, norm(outro, -13))]
        y = mix(*parts)[:int(dur * SR)]
        y = np.concatenate([y, np.zeros(max(0, int(dur * SR) - len(y)))])
        tt = np.arange(len(y)) / SR; y = norm(y * np.minimum(1, (dur - tt) / 0.35), -1.5)
        with wave.open(os.path.join(B.FR, f'r30v_{n:02d}.wav'), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        print(n, 'END', s['END'], 'DUR', dur, 'fx', len(fx))


if __name__ == '__main__':
    main(sys.argv[1], [int(a) for a in sys.argv[2:]] or sorted(B.SHOTS))
