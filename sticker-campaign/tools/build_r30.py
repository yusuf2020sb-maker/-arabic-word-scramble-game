"""Build the 30-reel plan as motion-graphics shots from the real sticker packs (no AI video credits).

Writes src/r30_NN.html from src/r30_tpl.html and a matching soundtrack .frames/r30_NN.wav.
usage: python3 build_r30.py [NN ...]   (default: all 30)
"""
import json
import os
import sys
import wave

import numpy as np

from mix_reel3 import SR, chime, mix, norm, pop, sparkle, whoosh
from sfx_reel18 import clack, tear
from sfx_reel22 import pad, piano
from sfx_reel42 import jazz
from sfx_reel64 import clunk, groove, snip
from sfx_reel65 import tick
from sfx_reel66 import tap

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'src')
FR = os.path.join(HERE, '..', '.frames')

SHOTS = {
    1: dict(style='calm', theme='burgundy', mode='peel', hook='ورد ما يذبل؟ 🌹', sub='٦٣ ستيكر ورد فنتج', kw='ورد', st=['roses/r44.png', 'roses/r28.png', 'roses/r47.png', 'roses/r22.png']),
    2: dict(style='calm', theme='kraft', mode='drop', surface='envelope', hook='طابع… ينكتب عليه اسمك؟', sub='٣٥ طابع قابل للتعديل', kw='طابع', st=['stamps/s32.png', 'stamps/s6.png', 'stamps/s26.png', 'stamps/s36.png'], hookSize=104),
    3: dict(style='calm', theme='green', mode='drop', surface='tray', hook='ريحة النعناع وصلت؟', sub='٣٦ ستيكر شاي وأعشاب', kw='شاي', st=['tea/t24.png', 'tea/t30.png', 'tea/t7.png', 'tea/t37.png', 'tea/t13.png'], fx=['steam'], steamY=800),
    4: dict(style='calm', theme='cream', mode='drop', surface='rug', hook='يا حليله بيت جدتي!', sub='٥٠ ستيكر تراثي', kw='تراث', st=['heritage/h49.png', 'heritage/h50.png', 'heritage/h6.png', 'heritage/h54.png', 'heritage/h48.png']),
    5: dict(style='energetic', theme='orange', mode='drop', surface='tray', hook='طالعة من الفرن! 🔥', sub='٦٨ ستيكر قهوة وحلويات', kw='حلا', st=['sweets/b73.png', 'sweets/b40.png', 'sweets/b69.png', 'sweets/b67.png', 'sweets/b65.png'], fx=['steam'], steamY=760),
    6: dict(style='energetic', theme='orange', mode='drop', surface='planner', hook='قهوتك تتكلم؟ ☕', sub='١١٤ ستيكر قهوة وميمز', kw='قهوة', st=['coffee/p33.png', 'coffee/p48.png', 'coffee/p46.png', 'coffee/p53.png']),
    7: dict(style='calm', theme='cream', mode='drop', surface='journal', hook='صفحة فاضية؟', sub='٦٨ ستيكر جورنال فنتج', kw='جورنال', st=['journal/j6.png', 'journal/j11.png', 'journal/j46.png', 'journal/j26.png', 'journal/j56.png'], hookSize=140),
    8: dict(style='calm', theme='night', mode='drop', surface='journal', hook='أجواء الشتاء بدأت…', sub='١٣٦ ستيكر للبيت الدافي', kw='دافي', st=['home/b19.png', 'home/b31.png', 'home/b33.png', 'home/b15.png', 'home/b43.png'], fx=['rain']),
    9: dict(style='energetic', theme='autumn', mode='drop', surface='journal', hook='ريح الخريف جابت شي! 🍂', sub='٤١ ستيكر خريفي فنتج', kw='خريف', st=['autumn/b38.png', 'autumn/b29.png', 'autumn/b26.png', 'autumn/b27.png', 'autumn/b42.png'], fx=['leaves'], hookSize=110),
    10: dict(style='calm', theme='cream', mode='drop', surface='windowsill', hook='كتاب، شاي، وخريف', sub='١١٦ ستيكر Cozy Autumn', kw='كتب', st=['cozy/c32.png', 'cozy/c138.png', 'cozy/c95.png', 'cozy/c101.png']),
    11: dict(style='calm', theme='dark', mode='versus', wilt=True, labels=['ورد طبيعي', 'ستيكر'], hook='ثلاث أيام… ويذبل', sub='٤٦ ستيكر نباتي فنتج', kw='نبات', st=['botan/b10.png']),
    12: dict(style='energetic', theme='dark', mode='spotlight', hook='النور فاصل!! 🔦', sub='١٤٩ ستيكر إفيميرا', kw='كنز', st=['eph/b25.png', 'eph/b94.png', 'eph/b9.png', 'eph/b18.png', 'eph/b20.png', 'eph/b141.png'], fx=['dust']),
    13: dict(style='energetic', theme='dark', mode='museum', plaque='قطعة رقم ٠٠٦', hook='تحفة متحف؟', sub='١٦ ستيكر مزهريات', kw='تحفة', st=['vase/b6.png'], hookSize=140),
    14: dict(style='energetic', theme='dark', mode='museum', empty=True, plaque='ساعة جيب', hook='انسرقت!! 🚨', sub='٦٢ ستيكر فنتج كلاسيكي', kw='كلاسيك', st=['classic/v12.png'], hookSize=150),
    15: dict(style='edu', theme='cream', mode='steps', hook='ورق ستيكر + طابعة البيت = خلاص', sub='ملف PDF يتطبع بالبيت', kw='طباعة', st=[], steps=[['file', 'تحميل الملف', 'botan/b10.png'], ['print', 'طباعة بالبيت', 'roses/r44.png'], ['cut', 'قص… وخلاص', 'tea/t24.png']], hookSize=84),
    16: dict(style='edu', theme='green', mode='cut', hook='تقص بدون آلة؟ ✂️', sub='المقص العادي يكفي', kw='قص', st=['botan/b19.png', 'botan/b17.png', 'botan/b14.png', 'botan/b31.png']),
    17: dict(style='edu', theme='kraft', mode='drop', surface='box', hook='طلبك يستاهل لمسة', sub='ستيكرات لتغليف الطلبات', kw='تغليف', st=['eph/b18.png', 'home/b9.png', 'journal/j26.png', 'eph/b107.png']),
    18: dict(style='energetic', theme='pink', mode='drop', surface='box', hook='هدية بدون ورق تغليف؟ 🎁', sub='علبة عادية + ستيكرين', kw='هدية', st=['botan/b38.png', 'roses/r28.png', 'botan/b10.png', 'eph/b20.png'], hookSize=104),
    19: dict(style='calm', theme='pink', mode='drop', surface='bags', hook='توزيعات المناسبة جاهزة', sub='تتطبع بالعدد اللي تحتاجونه', kw='توزيعات', st=['tea/t24.png', 'sweets/b60.png', 'botan/b17.png'], hookSize=110),
    20: dict(style='energetic', theme='cream', mode='beforeafter', hook='دفتر عادي… قبل وبعد', sub='الفرق ستيكرات بس', kw='دفتر', st=['journal/j11.png', 'journal/j56.png', 'journal/j46.png', 'journal/j26.png']),
    21: dict(style='calm', theme='pink', mode='drop', surface='mug', hook='كوبك ممل؟', sub='مزهريات فنتج للأكواب', kw='كوب', st=['vase/b8.png', 'vase/b14.png', 'vase/b12.png'], hookSize=140),
    22: dict(style='energetic', theme='orange', mode='steps', hook='٣٠ ثانية وتجهز! ⚡', sub='طباعة، قص، تلصيق', kw='سريع', st=[], steps=[['print', 'طباعة', 'sweets/b69.png'], ['cut', 'قص', 'coffee/p33.png'], ['peel', 'تقشير', 'roses/r44.png'], ['stick', 'تلصيق', 'eph/b25.png']]),
    23: dict(style='calm', theme='cream', mode='peel', slow=True, hook='صوت التقشير 🤍', sub='لمحبين الـASMR', kw='تقشير', st=['tea/t30.png', 'tea/t24.png', 'tea/t7.png', 'tea/t13.png']),
    24: dict(style='edu', theme='dark', mode='palette', hook='أي لون يشبهك؟', sub='١٤٩ ستيكر بخمس ألوان', kw='لون', st=[], cols=[['#7a1f2b', ['eph/b9.png', 'eph/b18.png', 'eph/b20.png', 'eph/b25.png']], ['#5a3a24', ['eph/b44.png', 'eph/b48.png', 'eph/b49.png', 'eph/b54.png']], ['#b5652b', ['eph/b85.png', 'eph/b87.png', 'eph/b94.png', 'eph/b80.png']], ['#6f8fb8', ['eph/b98.png', 'eph/b104.png', 'eph/b106.png', 'eph/b107.png']], ['#7b5aa6', ['eph/b135.png', 'eph/b141.png', 'eph/b143.png', 'eph/b149.png']]], hookSize=130),
    25: dict(style='calm', theme='burgundy', mode='drop', surface='letter', hook='رسالة بخط اليد ✉️', sub='الرسايل الورقية رجعت', kw='رسالة', st=['classic/v25.png', 'classic/v10.png', 'classic/v14.png', 'classic/v60.png'], fx=['sparkle']),
    26: dict(style='calm', theme='cream', mode='drop', surface='planner', hook='مكتبك يحتاج مزاج', sub='مزاج المكتب من ستيكر', kw='مكتب', st=['coffee/p26.png', 'home/b16.png', 'coffee/p36.png', 'home/b28.png']),
    27: dict(style='energetic', theme='cream', mode='versus', labels=['ورد', 'قهوة'], hook='ورد ولا قهوة؟ 🤔', sub='وش تختارون؟', kw='اختيار', st=['roses/r44.png', 'coffee/p26.png'], hookSize=140),
    28: dict(style='edu', theme='green', mode='stack', sheet='botan/sheet2.jpg', hook='ملف واحد… يتطبع كل ما خلص', sub='تشترونه مرة', kw='مرة', st=[], hookSize=92),
    29: dict(style='calm', theme='green', mode='drop', surface='album', hook='ألبوم الذكريات 📷', sub='ذكرياتكم بلمسة فنتج', kw='ذكريات', st=['journal/j11.png', 'botan/b19.png', 'home/b46.png', 'journal/j56.png']),
    30: dict(style='energetic', theme='dark', mode='carousel', hook='كل هذا… بمتجر واحد!', sub='ستيكرات فنتج PDF', kw='دُر', st=['roses/r44.png', 'stamps/s36.png', 'tea/t24.png', 'coffee/p26.png', 'autumn/b38.png', 'botan/b10.png'], labels=['ورد', 'طوابع', 'شاي', 'قهوة', 'خريف', 'نباتات'], hookSize=110),
}
DUR, END = 8.0, 6.3


def events(s):
    """Times of on-screen hits, matching r30_tpl.html."""
    m = s['mode']; ev = []
    if m == 'drop':
        step = 0.38 if s['style'] == 'energetic' else 0.55
        ev = [(1.9 + i * step + 0.35, 'land') for i in range(len(s['st']) - 1)]
    elif m in ('peel', 'cut'):
        slow = 1.6 if s.get('slow') else 1
        a = 3.6 if m == 'cut' else 2.0
        if m == 'cut':
            ev += [(1.8 + i * 0.28, 'snip') for i in range(6)]
        ev += [(a, 'peel')] + [(a + 1.3 * slow + i * 0.3, 'pop') for i in range(len(s['st']) - 1)]
    elif m == 'versus':
        ev = [(1.6, 'wilt'), (3.3, 'chime')] if s.get('wilt') else [(1.8, 'tap'), (2.6, 'tap'), (3.5, 'chime')]
    elif m == 'beforeafter':
        ev = [(2.4, 'whoosh'), (3.0, 'sparkle')]
    elif m == 'spotlight':
        ev = [(0.0, 'clack')] + [(x, 'swish') for x in (1.6, 2.3, 3.0, 3.7, 4.4, 5.1)] + [(5.4, 'clack')]
    elif m == 'museum':
        ev = [(3.0, 'chirp'), (3.2, 'whoosh')]
    elif m == 'steps':
        gap = 0.75 if len(s['steps']) > 3 else 1.0
        ev = [(1.9 + i * gap, 'tap') for i in range(len(s['steps']))]
    elif m == 'palette':
        ev = [(1.8 + c * 0.35, 'tap') for c in range(4)]
    elif m == 'stack':
        ev = [(1.9 + i * 0.75, 'land') for i in range(4)]
    elif m == 'carousel':
        per = 6.0 / len(s['st'])
        ev = [(i * per, 'whoosh') for i in range(1, len(s['st']))]
    return ev


def chirp(d=0.4):
    tt = np.arange(int(d * SR)) / SR
    f = 1400 * np.exp(-tt * 6) + 200
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 5)


def wilt(d=1.4):
    tt = np.arange(int(d * SR)) / SR
    f = 660 * np.exp(-tt * 0.9)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, tt * 20) * np.exp(-tt * 1.6) * 0.6


def soundtrack(s):
    style = s['style']
    if style == 'calm':
        bed = 0.35 * mix((0, pad((130.8, 196, 261.6, 329.6), DUR)), *[(0.4 + i * 0.6, 0.25 * piano([523, 659, 784, 659][i % 4])) for i in range(10)])
    elif style == 'energetic':
        bed = 0.5 * groove(DUR) if s['theme'] != 'orange' else 0.45 * jazz(DUR, bpm=118)
    else:
        bed = 0.3 * mix((0, pad((146.8, 220, 293.7), DUR)), *[(i * 0.5, 0.15 * tick()) for i in range(16)])
    hit = {'land': lambda: 0.45 * pop(), 'pop': lambda: 0.4 * pop(), 'peel': lambda: 0.6 * tear(), 'snip': lambda: 0.5 * snip(), 'wilt': lambda: 0.5 * wilt(),
           'whoosh': lambda: 0.4 * whoosh(0.4), 'chime': lambda: 0.4 * chime(0.8), 'sparkle': lambda: 0.4 * sparkle(0.6), 'clack': lambda: 0.7 * clack(),
           'swish': lambda: 0.3 * whoosh(0.3), 'chirp': lambda: 0.5 * chirp(), 'tap': lambda: 0.5 * tap(1318, 0.4)}
    parts = [(0, bed)] + [(t, hit[k]()) for t, k in events(s)]
    if s['mode'] == 'museum' and s.get('empty'):
        tt = np.arange(int(2.9 * SR)) / SR
        parts.append((0, 0.12 * np.sign(np.sin(2 * np.pi * np.cumsum(700 + 250 * np.sin(2 * np.pi * 2.2 * tt)) / SR))))
    parts += [(END - 0.2, 0.35 * whoosh(0.4)), (END + 0.5, 0.45 * chime(1.2)), (END + 0.5, 0.6 * clunk())]
    y = norm(mix(*parts)[:int(DUR * SR)], -1.5)
    t = np.arange(len(y)) / SR
    return y * np.minimum(1, (DUR - t) / 0.35)


def main(ids):
    tpl = open(os.path.join(SRC, 'r30_tpl.html'), encoding='utf8').read()
    os.makedirs(FR, exist_ok=True)
    for n in ids:
        s = SHOTS[n]
        open(os.path.join(SRC, f'r30_{n:02d}.html'), 'w', encoding='utf8').write(tpl.replace('/*SHOT*/{}', json.dumps(s, ensure_ascii=False)))
        y = soundtrack(s)
        with wave.open(os.path.join(FR, f'r30_{n:02d}.wav'), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes())
        print('built', n)


if __name__ == '__main__':
    main([int(a) for a in sys.argv[1:]] or sorted(SHOTS))
