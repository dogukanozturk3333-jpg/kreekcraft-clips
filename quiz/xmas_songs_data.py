"""Box Pop Quiz long-form: "Guess the Christmas Song by Emoji" — 40 songs in 3 levels. Clues are explicit emoji lists
(no keycaps / flags: the PIL renderer cannot join those). Titles are the songs' common English titles."""
LEVELS = [
    ('EASY', (88, 220, 130), [
        (['🔔', '🔔'], 'Jingle Bells'),
        (['⚪', '🎄'], 'White Christmas'),
        (['🤫', '🌙'], 'Silent Night'),
        (['❄️', '⛄', '🎩'], 'Frosty the Snowman'),
        (['🔴', '👃', '🦌'], 'Rudolph the Red-Nosed Reindeer'),
        (['🎅', '👶'], 'Santa Baby'),
        (['🔔', '🔔', '🪨'], 'Jingle Bell Rock'),
        (['🎅', '➡️', '🏙️'], 'Santa Claus Is Coming to Town'),
        (['🙏', '😃', '🎄'], 'We Wish You a Merry Christmas'),
        (['😊', '🌍'], 'Joy to the World'),
        (['🔵', '🎄'], 'Blue Christmas'),
        (['🥈', '🔔'], 'Silver Bells'),
    ]),
    ('MEDIUM', (255, 190, 50), [
        (['🔚', '🎄'], 'Last Christmas'),
        (['🙏', '🎄', '🫵'], 'All I Want for Christmas Is You'),
        (['🎸', '🔄', '🎄'], "Rockin' Around the Christmas Tree"),
        (['🤏', '🥁', '👦'], 'Little Drummer Boy'),
        (['⭕', '🎄'], 'O Christmas Tree'),
        (['🛷', '🎢'], 'Sleigh Ride'),
        (['🎄', '💡'], 'Christmas Lights'),
        (['🌿', '💋'], 'Mistletoe'),
        (['🏃', '🦌', '🏃'], 'Run Rudolph Run'),
        (['✅', '❄️'], 'Let It Snow'),
        (['⬆️', '🏠'], 'Up on the Housetop'),
        (['🕛', '📅', '🎄'], 'The Twelve Days of Christmas'),
        (['🚗', '🏠', '🎄'], 'Driving Home for Christmas'),
        (['❄️', '🤩', '🏞️'], 'Winter Wonderland'),
    ]),
    ('HARD', (255, 80, 100), [
        (['👶', '🥶', '🏠'], "Baby, It's Cold Outside"),
        (['👵', '💥', '🦌'], 'Grandma Got Run Over by a Reindeer'),
        (['👂', '👼', '🎤'], 'Hark! The Herald Angels Sing'),
        (['🤩', '🎄', '⏰'], 'Wonderful Christmastime'),
        (['👣', '➡️', '🎄'], 'Step Into Christmas'),
        (['⬇️', '🎄'], 'Underneath the Tree'),
        (['🎄', '🚜'], 'Christmas Tree Farm'),
        (['🃏', '🏛️'], 'Deck the Halls'),
        (['⭕', '😇', '🌙'], 'O Holy Night'),
        (['🌺', '🎄'], 'Mele Kalikimaka'),
        (['👀', '👩', '💋', '🎅'], 'I Saw Mommy Kissing Santa Claus'),
        (['🎅', '🗣️'], 'Santa Tell Me'),
        (['🧚', '📖', '🗽'], 'Fairytale of New York'),
        (['👀', '🎄', '🎄', '🎄'], "It's Beginning to Look a Lot Like Christmas"),
    ]),
]
SONGS = [(lv, col, clue, title) for lv, col, items in LEVELS for clue, title in items]
INTRO = 'Ho ho ho! Can you guess the Christmas song from the emojis? Forty songs, from easy to hard. Keep score!'
LEVEL_LINES = ['Level one. Easy!', 'Level two. Medium!', 'Level three. Hard! Only true Christmas fans get these.']
OUTRO = 'Ho ho ho! How many did you get? Comment your score, and merry Christmas!'
def say_title(t): return t.rstrip('!') + '!'
def all_lines():
    return [INTRO] + LEVEL_LINES + [say_title(t) for *_, t in SONGS] + [OUTRO]
if __name__ == '__main__':
    L = all_lines(); print(len(SONGS), 'songs', len(L), 'lines', sum(map(len, L)), 'chars')
    assert len({t for *_, t in SONGS}) == len(SONGS)
    print(' ... '.join(L))
