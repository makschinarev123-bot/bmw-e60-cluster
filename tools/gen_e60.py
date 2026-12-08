#!/usr/bin/env python3
"""Write the E60 cluster layouts into apps/cluster_themes/hud/layouts/, after the E60 M5's cluster: e60.json (the M5's
rev counter, numbers 0-7, red from 7000) and e60d.json (the same look for a diesel: numbers 0-6, yellow 4500-5000, red 5000-5500 in segments, then solid).

    python3 tools/gen_e60.py

Layers: the backdrop (shaders.js E60: rims, ticks, red zone, warm-up LEDs, the small gauges' scales, the M logo, the info
panel), the numbers and labels as text widgets over it, and one needle layer per dial (E60N) on top, moved by hud.js's
needle spring at about 60 steps a second. The bottom strip is covered black except BMW's gear letter (as Minimal)."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
LAY = os.path.join(HERE, '..', 'apps', 'cluster_themes', 'hud', 'layouts')
CELL = {'e_snum': 34, 'e_tnum': 44, 'e_unit': 31, 'e_info': 48, 'e_gear': 101, 'e_ru': 31}
R = 282
LC, RC = (515, 338), (1405, 338)
SPEED = [0, 20, 40, 60, 80, 100, 120, 150, 180, 210, 240, 270, 300, 330]


def polar(cx, cy, r, a):
    t = math.radians(a)
    return cx + r * math.sin(t), cy - r * math.cos(t)


def text(id, cx, cy, w, s, font, color='fg', align='center', **kw):
    h = CELL[font]
    h = kw.pop('h', h)
    d = {'id': id, 'type': 'text', 'z': 5, 'x': round(cx - w / 2), 'y': round(cy - h / 2), 'w': w, 'h': h,
         'text': s, 'font': font, 'color': color, 'align': align}
    d.update(kw)
    return d


def layout(title, labels, yellow, red, end, warm_from, red_to=None, red_seg=0):
    W = []
    tstep = 256.0 / labels
    L = {'cx': LC[0], 'cy': LC[1], 'r': R, 'a0': -130, 'step': 20, 'marks': SPEED}
    T = {'cx': RC[0], 'cy': RC[1], 'r': R, 'a0': -128, 'step': tstep, 'marks': [k * 1000 for k in range(labels + 2)],
         'n': labels, 'yellow': yellow, 'red': red, 'end': end, 'warmFrom': warm_from, 'coldAt': 40, 'warmAt': 85}
    if red_to:
        T.update(redTo=red_to, redSeg=red_seg)
    # the small gauges as on the M5: the pivot high, the scale an arc below it, the needle hanging down
    sub_r, half = round(R * 0.50), 51
    subL = {'px': LC[0], 'py': LC[1] + round(R * 0.47), 'r': sub_r, 'half': half}
    subR = {'px': RC[0], 'py': RC[1] + round(R * 0.47), 'r': sub_r, 'half': half}
    panel = [862, 150, 196, 452]
    seps = [268, 444, 504]
    W.append({'id': 'dash', 'type': 'e60', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': 1920, 'h': 660,
              'dialL': L, 'dialR': T, 'subL': subL, 'subR': subR, 'logo': [RC[0], RC[1] - round(R * 0.25), 33],
              'panel': panel, 'seps': seps, 'sepInset': 16})
    for i, v in enumerate(SPEED):
        x, y = polar(LC[0], LC[1], R - 62, L['a0'] + i * L['step'])
        W.append(text('spd_%d' % v, x, y, 70, str(v), 'e_snum'))
    for k in range(labels + 1):
        x, y = polar(RC[0], RC[1], R - 70, T['a0'] + k * tstep)
        W.append(text('rpm_%d' % k, x, y, 50, str(k), 'e_tnum'))
    W.append(text('spd_u', LC[0], LC[1] - round(R * 0.45), 100, 'km/h', 'e_unit'))
    W.append(text('rpm_u', RC[0], RC[1] - round(R * 0.45), 170, '1/min x1000', 'e_unit'))
    # the small gauges' numbers (b: degrees from straight down, positive to the left) and their symbols
    def sub_at(sub, b, rr):
        return polar(sub['px'], sub['py'], rr, 180 + b)
    for s_, b in (('0', half), ('1', -half)):
        x, y = sub_at(subL, b * 0.86, sub_r - 34)
        W.append(text('fuel_%s' % s_, x, y, 40, s_, 'e_unit'))
    x, y = sub_at(subL, 0, sub_r - 34)
    W.append(text('fuel_half', x, y, 50, '1/2', 'e_unit'))
    for s_, b in (('50', half), ('150', -half)):
        x, y = sub_at(subR, b * 0.9, sub_r - 36)
        W.append(text('oil_%s' % s_, x, y, 54, s_, 'e_unit'))
    x, y = sub_at(subR, 0, sub_r - 34)
    W.append(text('oil_100', x, y, 54, '100', 'e_unit'))
    W.append(text('oil_c', subR['px'] + 20, subR['py'] + 74, 40, '°C', 'e_unit'))
    icons = {'iconL': [subL['px'] - 2, subL['py'] + 70, 30], 'iconR': [subR['px'] - 18, subR['py'] + 74, 18]}
    W[0].update(icons)
    # the info panel
    cx = panel[0] + panel[2] / 2
    W.append(text('p_time', cx, 196, 170, '{{time}}', 'e_info'))
    W.append(text('p_out', cx, 240, 170, '{{ambientN}} {{u:temp}}', 'e_unit', color='dim'))
    W.append(text('p_gear', cx, 345, 180, '{{gear}}', 'e_gear', color='accent', hotWhen='now'))
    W.append(text('p_mode', cx, 418, 180, '{{mode}}', 'e_unit', color='dim', spacing=2))
    W.append(text('p_speed', cx, 474, 180, '{{speed}} км/ч', 'e_info'))
    # three rows: a label on the left, the value on the right
    lx, rx = panel[0] + 10, panel[0] + panel[2] - 10
    for i, (id, lab, val) in enumerate((('range', 'ЗАПАС', '{{range}} км'), ('oil', 'МАСЛО', '{{oil}} °C'),
                                         ('boost', 'НАДДУВ', '{{boost}} бар'))):
        y = 528 + i * 28
        # rows 28 apart: the boxes trimmed to 28 high and kept apart so the six share one image layer (cluster-render
        # draws at most 8 layers per connection; overlapping boxes would force extra sheets)
        W.append(text('p_%s_l' % id, lx + 43, y, 86, lab, 'e_ru', color='dim', align='left', h=28))
        W.append(text('p_%s_v' % id, rx - 44, y, 88, val, 'e_ru', align='right', h=28))
    # the needles, over the numbers
    for side, D, sub, sig, sweep, ss in (('l', L, subL, 'speed', 330, {'signal': 'fuel', 'min': 0, 'max': 1}),
                                         ('r', T, subR, 'rpm', end, {'signal': 'oil', 'min': 50, 'max': 150})):
        g = dict(D, signal=sig, len=round(R * 0.88), sweepTo=sweep)
        for k in ('r', 'n', 'yellow', 'red', 'redTo', 'redSeg', 'end', 'warmFrom', 'coldAt', 'warmAt'):
            g.pop(k, None)
        sg = dict(ss, px=sub['px'], py=sub['py'], len=sub['r'] + 4, half=half)
        W.append({'id': 'needle_' + side, 'type': 'e60n', 'class': 'content', 'z': 8,
                  'x': D['cx'] - R, 'y': D['cy'] - R, 'w': 2 * R, 'h': 2 * R, 'cap': round(R * 0.16),
                  'dial': side, 'gauge': g, 'sub': sg})
    mini = json.load(open(os.path.join(LAY, 'minimal.json')))
    W += [w for w in mini['widgets'] if w.get('stripRow') and w['type'] == 'fill']
    return {'schemaVersion': 2, 'name': title, 'packWaste': 6, 'theme': 'e60',
            '_about': 'Round dials after the E60 M5, generated by tools/gen_e60.py (edit that and regenerate): speed 0-330 '
                      'km/h with the fuel gauge, revs with the oil temperature, the M logo, the red zone and the amber '
                      'warm-up LEDs while the oil is cold, red needles that glide (hud.js needle spring) and sweep at the '
                      'start, a modern info panel between the dials (time, outside temperature, gear, drive mode, speed, '
                      'range, trip, average speed, in Russian). Bottom strip covered except BMW\'s gear letter.',
            'widgets': W}


for fn, title, labels, yel, red, end, wf, *more in (('e60', 'E60 M5', 7, 6500, 7000, 7600, 4500),
                                                  ('e60d', 'E60 diesel', 6, 4500, 5000, 6300, 3000, 5500, 3)):
    with open(os.path.join(LAY, fn + '.json'), 'w') as f:
        json.dump(layout(title, labels, yel, red, end, wf, *more), f, indent=2, ensure_ascii=False)
        f.write('\n')
    print('wrote', fn)
