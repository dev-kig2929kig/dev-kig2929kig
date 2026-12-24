# 김부장 잔디 전광판 - 실제 GitHub 잔디를 배경으로 가져와 그 위로 문구가 흐른다
import datetime, json, os, re, urllib.request

ROWS = 7
COLS = 53
CELL = 10
GAP = 3
STEP = CELL + GAP
USERNAME = "dev-kig2929kig"

LEVEL_COLORS = ["#ebedf0", "#9be9a8", "#40c463", "#30a14e", "#216e39"]
TEXT_COLOR = "#0d4429"

FONT = {
    'A': ["01110","10001","10001","11111","10001","10001","10001"],
    'B': ["11110","10001","10001","11110","10001","10001","11110"],
    'C': ["01110","10001","10000","10000","10000","10001","01110"],
    'D': ["11100","10010","10001","10001","10001","10010","11100"],
    'E': ["11111","10000","10000","11110","10000","10000","11111"],
    'F': ["11111","10000","10000","11110","10000","10000","10000"],
    'G': ["01110","10001","10000","10111","10001","10001","01111"],
    'H': ["10001","10001","10001","11111","10001","10001","10001"],
    'I': ["01110","00100","00100","00100","00100","00100","01110"],
    'J': ["00111","00010","00010","00010","00010","10010","01100"],
    'K': ["10001","10010","10100","11000","10100","10010","10001"],
    'L': ["10000","10000","10000","10000","10000","10000","11111"],
    'M': ["10001","11011","10101","10101","10001","10001","10001"],
    'N': ["10001","11001","10101","10011","10001","10001","10001"],
    'O': ["01110","10001","10001","10001","10001","10001","01110"],
    'P': ["11110","10001","10001","11110","10000","10000","10000"],
    'Q': ["01110","10001","10001","10001","10101","10010","01101"],
    'R': ["11110","10001","10001","11110","10100","10010","10001"],
    'S': ["01111","10000","10000","01110","00001","00001","11110"],
    'T': ["11111","00100","00100","00100","00100","00100","00100"],
    'U': ["10001","10001","10001","10001","10001","10001","01110"],
    'V': ["10001","10001","10001","10001","10001","01010","00100"],
    'W': ["10001","10001","10001","10101","10101","11011","10001"],
    'X': ["10001","01010","00100","00100","00100","01010","10001"],
    'Y': ["10001","01010","00100","00100","00100","00100","00100"],
    'Z': ["11111","00001","00010","00100","01000","10000","11111"],
    '0': ["01110","10001","10011","10101","11001","10001","01110"],
    '1': ["00100","01100","00100","00100","00100","00100","01110"],
    '2': ["01110","10001","00001","00110","01000","10000","11111"],
    '3': ["11111","00010","00100","00010","00001","10001","01110"],
    '4': ["00010","00110","01010","10010","11111","00010","00010"],
    '5': ["11111","10000","11110","00001","00001","10001","01110"],
    '6': ["00110","01000","10000","11110","10001","10001","01110"],
    '7': ["11111","00001","00010","00100","01000","01000","01000"],
    '8': ["01110","10001","10001","01110","10001","10001","01110"],
    '9': ["01110","10001","10001","01111","00001","00010","01100"],
    ' ': ["00000"]*7,
    '!': ["00100","00100","00100","00100","00100","00000","00100"],
    '?': ["01110","10001","00001","00110","00100","00000","00100"],
    '.': ["00000","00000","00000","00000","00000","00000","00100"],
    ',': ["00000","00000","00000","00000","00100","00100","01000"],
    '-': ["00000","00000","00000","01110","00000","00000","00000"],
    "'": ["00100","00100","01000","00000","00000","00000","00000"],
    ':': ["00000","00100","00000","00000","00000","00100","00000"],
    '/': ["00001","00010","00010","00100","01000","01000","10000"],
    '(': ["00010","00100","01000","01000","01000","00100","00010"],
    ')': ["01000","00100","00010","00010","00010","00100","01000"],
    '%': ["11001","11010","00010","00100","00010","10011","10011"],
}

QUOTES = [
    ("명언", "퇴근은 내일의 나에게 맡긴다. 오늘의 나는 이미 반쯤 빠졌다.", "LEAVE WORK TO TOMORROW. I AM HALF GONE TODAY."),
    ("아재개그", "개발자가 수염을 기르는 이유는? 면도할 시간에 커밋하려고.", "WHY BEARD? SHAVING TIME IS COMMIT TIME."),
    ("명언", "버그를 고치면 새 버그가 태어난다. 그래도 고친다. 그게 개발자다.", "FIX A BUG, A NEW BUG IS BORN. FIX IT ANYWAY."),
    ("아재개그", "김부장이 가장 좋아하는 요일은? 퇴근하는 요일.", "BEST DAY? THE DAY I GO HOME."),
    ("명언", "커피 한 잔의 여유가 코드 한 줄의 실수를 막는다.", "COFFEE FIRST. CODE LATER."),
    ("아재개그", "혼이가 졸고 있는 이유는? 영혼이 반쯤 빠져서.", "HONNY IS SLEEPY. HALF SOUL, HALF DREAM."),
    ("명언", "오늘도 버텼다. 그것으로 충분하다.", "I SURVIVED TODAY. THAT IS ENOUGH."),
]

def fetch_contributions():
    token = os.environ.get("GITHUB_TOKEN", "")
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            weeks {
              contributionDays { date contributionCount contributionLevel }
            }
          }
        }
      }
    }"""
    level_map = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
                 "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
    try:
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": query, "variables": {"login": USERNAME}}).encode(),
            headers={"Authorization": f"Bearer {token}",
                     "Content-Type": "application/json",
                     "User-Agent": "kimbujang-signboard"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read())
        weeks = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        grid = []
        for week in weeks:
            col = [0]*ROWS
            for day in week["contributionDays"]:
                weekday = datetime.date.fromisoformat(day["date"]).weekday()
                row = (weekday + 1) % 7
                col[row] = level_map.get(day["contributionLevel"], 0)
            grid.append(col)
        return grid
    except Exception as e:
        print("잔디 가져오기 실패, 빈 격자로 대체:", e)
        return [[0]*ROWS for _ in range(COLS)]

def text_columns(text):
    cols = []
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[' '])
        for x in range(5):
            col = 0
            for y in range(7):
                if glyph[y][x] == '1':
                    col |= (1 << y)
            cols.append(col)
        cols.append(0)
    return cols

def make_svg(text, grid, duration=20):
    cols_count = max(len(grid), 1)
    width = cols_count * STEP - GAP
    height = ROWS * STEP - GAP
    bg = []
    for cx, col in enumerate(grid):
        for cy in range(ROWS):
            color = LEVEL_COLORS[col[cy]]
            bg.append(f'<rect x="{cx*STEP}" y="{cy*STEP}" width="{CELL}" height="{CELL}" rx="2" fill="{color}"/>')
    text_cols = [0]*cols_count + text_columns(text) + [0]*cols_count
    total = len(text_cols)
    dots = []
    for i, col in enumerate(text_cols):
        if col == 0:
            continue
        for cy in range(ROWS):
            if col & (1 << cy):
                x_start = i * STEP
                x_end = x_start - total * STEP
                dots.append(
                    f'<rect x="{x_start}" y="{cy*STEP}" width="{CELL}" height="{CELL}" rx="2" fill="{TEXT_COLOR}">'
                    f'<animate attributeName="x" from="{x_start}" to="{x_end}" dur="{duration}s" repeatCount="indefinite"/>'
                    f'</rect>'
                )
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">'
            f'<defs><clipPath id="board"><rect width="{width}" height="{height}"/></clipPath></defs>'
            f'<g clip-path="url(#board)">{"".join(bg)}{"".join(dots)}</g></svg>')

def main():
    day = datetime.date.today().toordinal() % len(QUOTES)
    kind, korean, english = QUOTES[day]
    grid = fetch_contributions()
    with open("signboard.svg", "w", encoding="utf-8") as f:
        f.write(make_svg(english, grid))
    block = (f"<!-- QUOTE:START -->\n"
             f"> **오늘의 김부장 {kind}**\n"
             f"> \"{korean}\"\n"
             f"<!-- QUOTE:END -->")
    with open("README.md", encoding="utf-8") as f:
        content = f.read()
    content = re.sub(r"<!-- QUOTE:START -->.*?<!-- QUOTE:END -->", block, content, flags=re.S)
    with open("README.md", "w", encoding="utf-8") as f:
        f.write(content)
    print(kind, korean, english, "weeks:", len(grid))

if __name__ == "__main__":
    main()
