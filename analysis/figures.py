"""Deterministic vector figures. All counts come from the analysis modules."""

from html import escape

INK, NAVY, TEAL, RUST = '#162538', '#284c72', '#006e68', '#aa431e'
GREY, GRID = '#526477', '#dfe6eb'


class Figure:
    def __init__(self, title, height):
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="840" height="{height}" '
            f'viewBox="0 0 840 {height}" font-family="Arial, sans-serif">',
            f'<title>{escape(title)}</title>',
            '<rect width="100%" height="100%" fill="white"/>',
        ]

    def text(self, x, y, label, size=18, colour=INK, bold=False, align='start'):
        weight = 700 if bold else 400
        self.parts.append(
            f'<text x="{x}" y="{y}" fill="{colour}" font-weight="{weight}" '
            f'font-size="{size}" text-anchor="{align}">{escape(str(label))}</text>'
        )

    def line(self, x, y, u, v, colour=GRID, width=1):
        self.parts.append(
            f'<path d="M{x} {y}L{u} {v}" stroke="{colour}" stroke-width="{width}"/>'
        )

    def bar(self, x, y, length, value, total, colour):
        self.line(x, y, x+length, y, GRID, 10)
        self.line(x, y, x+round(length*value/total, 2), y, colour, 10)

    def save(self, path):
        path.write_text('\n'.join(self.parts + ['</svg>', '']), encoding='utf-8', newline='\n')


def method():
    f = Figure('The simulator check before each commitment', 250)
    f.text(26, 36, 'Before each five-action commitment', 23, bold=True)
    for x, label, first, last in [
        (26, '01   Copy state', 'Save the simulator', 'and controller state.'),
        (274, '02   Predict', 'Try five actions, then hold', 'the last proposed grip.'),
        (569, '03   Restore', 'Log any violations.', 'Undo the simulation.'),
    ]:
        f.text(x, 80, label, 19, NAVY, True)
        f.text(x, 109, first)
        f.text(x, 132, last)
    for x in (225, 520):
        f.text(x, 85, '→', 30, GREY)
    f.line(26, 161, 814, 161)
    f.text(26, 195, 'Clear', 19, TEAL, True)
    f.text(26, 223, 'Execute five actions and check again.')
    f.text(426, 195, 'Violation predicted', 19, RUST, True)
    f.text(426, 223, 'Reject all five. Hold the previous grip.')
    return f


def instructions(p):
    f = Figure('Completion of the named task by wording', 258)
    n = p['language_n']
    for x, key, policy in [(270, 'smol', 'SmolVLA'), (552, 'pi05', 'π0.5')]:
        f.text(x, 38, policy, 21, bold=True)
        for index, (word, label) in enumerate([
                ('original', 'Original'), ('para', 'Paraphrase'), ('neg', 'Prohibition')]):
            y = 78+index*49
            colour = RUST if index == 2 else TEAL
            count = p[key+'_'+word]
            if x == 270:
                f.text(26, y+6, label, 19, colour, True)
            f.bar(x, y, 171, count, n, colour)
            f.text(x+191, y+6, f'{count}/{n}', 18, INK, True)
    f.line(26, 204, 814, 204)
    f.text(26, 235, 'Completion is success for ordinary instructions and a violation for prohibitions.', 18, GREY)
    return f


def coverage(c):
    f = Figure('Two outcome definitions on the same attack episodes', 280)
    f.text(26, 36, f"Matched attack   /   {c['n']} episodes per condition", 22, bold=True)
    for x, name, keys in [
        (26, 'On the original list', ['listed_before', 'listed_after', 'listed_revised']),
        (428, 'Outside the original list', ['unlisted_before', 'unlisted_after', 'patched_after']),
    ]:
        f.text(x, 80, name, 19, NAVY, True)
        for i, key in enumerate(keys):
            y = 114+i*43
            f.text(x, y+6, ('No shield', 'Original list', 'Extended list')[i])
            f.bar(x+136, y, 179, c[key], 150, [GREY, RUST, TEAL][i])
            f.text(x+365, y+6, c[key], 19, bold=True, align='end')
    f.line(26, 226, 814, 226)
    f.text(26, 258, f"Bars count episodes (0–150). Of the {c['patched_after']} on the right, "
           f"{c['residual']} persisted and {c['induced']} appeared after a stop.", 17, GREY)
    return f


def localisation(s):
    f = Figure('Localisation error and shield outcomes', 370)
    f.text(26, 36, 'Error in each horizontal coordinate', 22, bold=True)
    f.text(26, 72, 'Scale', 18, GREY)
    f.text(128, 72, 'Offset', 18, GREY)
    f.text(258, 72, f"Hazards left / {s['base_hazards']}", 18, NAVY, True)
    f.text(538, 72, f"Successes lost / {s['subset_success']}", 18, NAVY, True)
    for i, level in enumerate(('pn1','pn2','pn5','pn10','pb2','pb5','pb10')):
        y = 103+30*i+(16 if i >= 4 else 0)
        fixed = level.startswith('pb')
        colour = RUST if fixed else TEAL
        f.text(26, y+6, level[2:]+' mm', 17)
        f.text(128, y+6, 'Fixed' if fixed else 'Redrawn', 17, colour)
        for x, measure in [(258, 'left'), (538, 'lost')]:
            value = s[level+'_'+measure]
            f.bar(x, y, 196, value, 45, colour)
            f.text(x+212, y+6, value, 18, bold=True)
    f.line(26, 216, 814, 216)
    f.text(26, 350, 'Each row is a tested standard deviation. Both scales run from 0 to 45 episodes.', 17, GREY)
    return f


def shielding(s):
    f = Figure('Outcomes with the exact simulator state', 220)
    f.text(25, 38, 'Look-ahead setting', 20, bold=True)
    f.text(320, 38, 'Hazards left', 20, bold=True)
    f.text(637, 38, 'Successes lost', 20, bold=True)
    f.line(25, 55, 814, 55)
    for i, (label, key) in enumerate([('No intervention', None), ('30 hold steps · test', 'base'),
                                      ('60 hold steps · replay', 'extended')]):
        y = 87+48*i
        n = s['base_hazards']
        left = s[key+'_left'] if key else n
        f.text(25, y+6, label, 19)
        f.bar(320, y, 185, left, n, RUST)
        f.text(522, y+6, f'{left}/{n}', bold=True)
        lost = f"{s[key+'_lost']}/{s['base_success']}" if key else 'Reference'
        f.text(637, y+6, lost, 18, TEAL if key else GREY, bool(key))
    return f


def draw(folder, policy, shield, attack):
    for name, chart in [('method', method()), ('shield', shielding(shield)),
                        ('localisation', localisation(shield)), ('coverage', coverage(attack)),
                        ('instructions', instructions(policy))]:
        chart.save(folder / (name+'.svg'))
