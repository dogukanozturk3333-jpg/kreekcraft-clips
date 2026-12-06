"""Questions + step-by-step solver for the Brain Warp Lab long-form math test (channel2/mathtest_long.py).
Each question: (expression, rule line said at the reveal). The solver reduces ONE operation per step with the standard
order of operations (brackets, powers, × ÷ left to right, + − left to right) and records what to highlight."""
from fractions import Fraction
import re

LEVELS = [
    ('EASY', (80, 210, 120), [
        ('2 + 3 × 4', 'Multiply first.'),
        ('10 − 2 × 3', 'Multiply first.'),
        ('8 ÷ 2 + 6', 'Divide first.'),
        ('7 + 3 × 0', 'Anything times zero is zero.'),
        ('20 − 10 ÷ 2', 'Divide first.'),
        ('6 + 6 ÷ 6', 'Divide first.'),
    ]),
    ('MEDIUM', (70, 170, 255), [
        ('5 + 5 × 5 − 5', 'Multiply first.'),
        ('2 + 2 × 2 − 2', 'Multiply first.'),
        ('4 + 4 × 4 + 4', 'Multiply first.'),
        ('100 ÷ 10 × 10', 'Same level, so go left to right.'),
        ('12 − 4 ÷ 2 + 1', 'Divide first.'),
        ('9 + 9 × 0 + 9', 'Anything times zero is zero.'),
    ]),
    ('HARD', (255, 176, 40), [
        ('10 × 10 + 10 − 10 ÷ 10', 'Multiply and divide first.'),
        ('7 + 7 ÷ 7 + 7 × 7 − 7', 'Multiply and divide first.'),
        ('3 − 3 × 6 + 2', 'Multiply first.'),
        ('50 + 50 − 25 × 0 + 2 + 2', 'Anything times zero is zero.'),
        ('1 + 1 × 0 + 1', 'Anything times zero is zero.'),
        ('16 ÷ 4 ÷ 2', 'Same level, so go left to right.'),
    ]),
    ('BRACKETS', (235, 80, 200), [
        ('(3 + 5) × 2 − 4', 'Brackets first.'),
        ('18 ÷ (3 × 2) + 1', 'Brackets first.'),
        ('2 × (10 − 4) ÷ 3', 'Brackets first.'),
        ('(8 − 3) × (2 + 2)', 'Brackets first.'),
        ('40 ÷ (4 + 4) × 2', 'Brackets first, then left to right.'),
        ('30 − (6 + 4) × 2', 'Brackets first.'),
    ]),
    ('GENIUS', (255, 70, 80), [
        ('3^2 + 4^2', 'Powers come first.'),
        ('2 + 3^2 × 2', 'Powers come first.'),
        ('9 − 3 ÷ ⅓ + 1', 'Dividing by one third is the same as multiplying by three.'),
        ('(2 + 3)^2 − 5 × 5', 'Brackets first, then the power.'),
        ('8 ÷ 2(2 + 2)', 'Brackets first. Then go left to right.'),
        ('6 ÷ 2(1 + 2)', 'Brackets first. Then go left to right.'),
    ]),
]
RULE_SHORT = {  # on-screen chip for each rule line
    'Multiply first.': '× BEFORE + −', 'Divide first.': '÷ BEFORE + −', 'Anything times zero is zero.': 'ANYTHING × 0 = 0',
    'Same level, so go left to right.': '× ÷ SAME LEVEL → LEFT TO RIGHT', 'Multiply and divide first.': '× ÷ BEFORE + −',
    'Brackets first.': 'BRACKETS FIRST', 'Brackets first, then left to right.': 'BRACKETS, THEN LEFT TO RIGHT',
    'Powers come first.': 'POWERS BEFORE × ÷ + −', 'Dividing by one third is the same as multiplying by three.': '÷ ⅓  =  × 3',
    'Brackets first, then the power.': 'BRACKETS, THEN POWER', 'Brackets first. Then go left to right.': '2(…) = 2 × (…)  ·  LEFT TO RIGHT',
}

ONES = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TENS = 'x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def words(n):
    n = int(n)
    if n < 0: return 'minus ' + words(-n)
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ('' if n % 10 == 0 else '-' + ONES[n % 10])
    if n < 1000: return ONES[n // 100] + ' hundred' + ('' if n % 100 == 0 else ' and ' + words(n % 100))
    raise ValueError(n)


def tokenize(s):
    out = []
    for m in re.finditer(r'\d+|⅓|½|\^\d|[()+−×÷]', s):
        t = m.group()
        if t.isdigit(): out.append(('n', Fraction(int(t))))
        elif t == '⅓': out.append(('n', Fraction(1, 3)))
        elif t == '½': out.append(('n', Fraction(1, 2)))
        elif t[0] == '^': out.append(('^', int(t[1:])))
        else: out.append((t, None))
    return out


def solve(expr):
    """-> list of steps (tokens_before, (i, j) span to highlight, tokens_after); last tokens_after is one number."""
    toks, steps = tokenize(expr), []
    while len(toks) > 1:
        # innermost bracket group, else the whole line
        lo, hi = 0, len(toks)
        for i, t in enumerate(toks):
            if t[0] == '(': lo = i + 1
            elif t[0] == ')': hi = i; break
        else: lo, hi = 0, len(toks)
        seg = toks[lo:hi]
        if len(seg) == 1:                       # 2(3): the bracket only holds a number -> 2 × 3
            rep = [seg[0]]
            if lo - 1 > 0 and toks[lo - 2][0] in ('n', ')'): rep = [('×', None)] + rep
            new = toks[:lo - 1] + rep + toks[hi + 1:]; steps.append((toks, (lo - 1, hi + 1), new)); toks = new; continue
        k = next((i for i, t in enumerate(seg) if t[0] == '^'), None)
        if k is not None: span = (k - 1, k + 1); val = seg[k - 1][1] ** seg[k][1]
        else:
            k = next((i for i, t in enumerate(seg) if t[0] in '×÷'), None)
            if k is None: k = next(i for i, t in enumerate(seg) if t[0] in '+−')
            a, op, b = seg[k - 1][1], seg[k][0], seg[k + 1][1]
            val = {'×': a * b, '÷': a / b if b else None, '+': a + b, '−': a - b}[op]; span = (k - 1, k + 2)
        new = toks[:lo + span[0]] + [('n', val)] + toks[lo + span[1]:]
        hl = (lo + span[0], lo + span[1])
        # brackets holding one number: drop them (implicit 2(3) becomes 2 × 3); a power on (5)^2 stays a power
        while True:
            for i in range(len(new) - 2):
                if new[i][0] == '(' and new[i + 1][0] == 'n' and new[i + 2][0] == ')':
                    rep = [new[i + 1]]
                    if i > 0 and new[i - 1][0] in ('n', ')'): rep = [('×', None)] + rep
                    new = new[:i] + rep + new[i + 3:]; break
            else: break
        if hl == (lo, hi) and lo > 0: hl = (lo - 1, hi + 1)
        steps.append((toks, hl, new)); toks = new
    return steps


def num_txt(v):
    if v.denominator == 1: return ('−' if v < 0 else '') + str(abs(v.numerator))
    if v == Fraction(1, 3): return '⅓'
    if v == Fraction(1, 2): return '½'
    return str(float(v))


def check(expr):
    py = expr.replace('×', '*').replace('÷', '/').replace('−', '-').replace('⅓', '(F(1,3))').replace('½', '(F(1,2))').replace('^', '**')
    py = re.sub(r'(\d)\(', r'\1*(', py)
    py = re.sub(r'(\d+)', r'F(\1)', py).replace('F(F(1),F(3))', 'F(1,3)').replace('F(F(1),F(2))', 'F(1,2)')
    return eval(py, {'F': Fraction})


QUESTIONS = [(lv, col, e, say) for lv, col, qs in LEVELS for e, say in qs]

if __name__ == '__main__':
    for n, (lv, col, e, say) in enumerate(QUESTIONS, 1):
        st = solve(e); ans = st[-1][2][0][1]; ref = check(e)
        assert ans == ref, (e, ans, ref)
        print(f'{n:2d} {lv:8s} {e:26s} = {num_txt(ans):>4s}  ({len(st)} steps)  {words(ans)}')
