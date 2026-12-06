"""Every line the long-form math test says (Ethan voice), in take order."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathtest_data import QUESTIONS, LEVELS, solve, words
INTRO = ['Can you pass this math test? Thirty questions, from easy to genius. You get seven seconds for each one.',
         'Remember the order. Brackets first, then powers, then multiply and divide, then add and subtract. Same level? Go left to right.',
         "Keep score, and let's go!"]
LEVEL = ['Level one. Easy.', 'Level two. Medium.', 'Level three. Hard.', 'Level four. Brackets.', 'Level five. Genius.']
HALF = 'Halfway there! Fifteen or more so far? You are doing great.'
FINAL = 'Final question. This one broke the internet.'
DEBATE = 'Some calculators say one. Which answer did you get? Tell me in the comments.'
OUTRO = 'How many did you get right? Comment your score below, and subscribe for more brain tests.'
def qline(n): return FINAL if n == 30 else f'Question {words(n)}.'
def aline(v): return f'The answer is {words(v)}.'
def all_lines():
    out = INTRO + LEVEL + [HALF, FINAL, DEBATE, OUTRO] + [qline(n) for n in range(1, 30)]
    for _, _, e, say in QUESTIONS:
        out += [say, aline(solve(e)[-1][2][0][1])]
    seen, res = set(), []
    for l in out:
        if l not in seen: seen.add(l); res.append(l)
    return res
if __name__ == '__main__':
    L = all_lines(); print(len(L), 'lines', sum(len(l) for l in L), 'chars')
    import json; print(json.dumps(' ... '.join(L)))
