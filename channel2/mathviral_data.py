"""Brain Warp Lab long-form #2: "20 Math Problems That Split the Internet" — every question has two buttons:
the right answer and the TRAP answer (what you get by going strictly left to right, or by doing the 2(…) part first).
Answers come from the standard order of operations (mathtest_data.solve), checked against Python."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction
from mathtest_data import solve, check, words, num_txt

# (expression, trap answer, why-chip shown at the reveal)
QS = [
    ('2 + 2 × 2 − 2', 6, 'LEFT TO RIGHT IS THE TRAP: × COMES FIRST'),
    ('18 ÷ 3 × 2', 3, '× AND ÷ ARE EQUAL: GO LEFT TO RIGHT'),
    ('40 − 32 ÷ 2', 4, '÷ BEFORE −'),
    ('2 + 3 × 0 − 1', -1, '× BEFORE + AND −'),
    ('5 − 5 × 5 + 5', 5, '× BEFORE + AND −'),
    ('100 − 10 × 10', 900, '× BEFORE −'),
    ('3^2 − 3 × 2 + 1', 13, 'POWER, THEN ×, THEN + −'),
    ('10 − 10 × 10 + 10', 10, '× BEFORE + AND −'),
    ('7 + 7 ÷ 7 + 7 × 7 − 7', 56, '× ÷ FIRST, THEN + − LEFT TO RIGHT'),
    ('3 − 3 × 6 + 2', 2, '× BEFORE + AND −'),
    ('230 − 220 × ½', 5, '× BEFORE −'),
    ('50 + 50 − 25 × 0 + 2 + 2', 4, 'ANYTHING × 0 = 0, ONLY THAT PART'),
    ('1 + 1 + 1 + 1 + 1 + 1 + 1 × 0 + 1', 1, 'ONLY 1 × 0 BECOMES ZERO'),
    ('12 ÷ 3(1 + 1)', 2, '3(…) MEANS 3 × (…), THEN LEFT TO RIGHT'),
    ('9 − 3 ÷ ⅓ + 1', 3, '÷ ⅓ IS THE SAME AS × 3'),
    ('2^3 ÷ 2^2 × 2', 1, 'POWERS FIRST, THEN LEFT TO RIGHT'),
    ('6^2 ÷ 2(3) + 4', 10, '2(3) MEANS 2 × 3, THEN LEFT TO RIGHT'),
    ('48 ÷ 2(9 + 3)', 2, '2(…) MEANS 2 × (…), THEN LEFT TO RIGHT'),
    ('8 ÷ 2(2 + 2)', 1, '2(…) MEANS 2 × (…), THEN LEFT TO RIGHT'),
    ('6 ÷ 2(1 + 2)', 1, '2(…) MEANS 2 × (…), THEN LEFT TO RIGHT'),
]
QUESTIONS = []
def compact(st):
    """Long + − tails become one step (keeps the solution readable on screen)."""
    if len(st) <= 5: return st
    for i, (before, _, _) in enumerate(st):
        if all(k in ('n', '+', '−') for k, _ in before):
            return st[:i] + [(before, (0, len(before)), st[-1][2])]
    return st

for n, (e, trap, why) in enumerate(QS, 1):
    st = compact(solve(e)); ans = st[-1][2][0][1]
    assert ans == check(e), (e, ans, check(e)); assert ans != trap, e
    right_first = (n * 7) % 3 == 0          # which button holds the right answer (mixed, fixed per question)
    QUESTIONS.append(dict(n=n, e=e, steps=st, ans=ans, trap=Fraction(trap), why=why,
                          opts=(ans, Fraction(trap)) if right_first else (Fraction(trap), ans)))

INTRO = ['These twenty math problems split the internet. Every one has two answers people fight about.',
         'Pick A or B before the timer runs out, and keep score. The last ones are the hardest.']
HALF = 'Halfway! Still with me? The next ten are much harder.'
OUTRO = 'So, how many did you get? Comment your score, and tell me which one got you.'
def qline(n): return f'Number {words(n)}. A or B?' if n < 20 else 'The final one. The most famous math fight on the internet. A or B?'
def trapline(v): return f'If you said {words(v)}, you fell for the trap.'
def aline(v): return f'The right answer is {words(v)}.'
DEBATE = 'Some calculators still say one. Which answer did you get?'

def all_lines():
    out = INTRO + [HALF, OUTRO, DEBATE] + [qline(q['n']) for q in QUESTIONS]
    for q in QUESTIONS: out += [trapline(q['trap']), aline(q['ans'])]
    seen, res = set(), []
    for l in out:
        if l not in seen: seen.add(l); res.append(l)
    return res

if __name__ == '__main__':
    for q in QUESTIONS:
        print(f"{q['n']:2d} {q['e']:34s} = {num_txt(q['ans']):>4s}   trap {num_txt(q['trap']):>4s}  A={num_txt(q['opts'][0])} B={num_txt(q['opts'][1])}  ({len(q['steps'])} steps)")
    L = all_lines(); print(len(L), 'lines', sum(len(l) for l in L), 'chars')
