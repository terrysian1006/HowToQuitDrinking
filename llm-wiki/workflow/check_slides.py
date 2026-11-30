"""簡報檢查：python workflow/check_slides.py
S1 每張都標了 Wiki 來源，而且頁面存在   S2 數字對得上它引用的 Wiki 頁
S3 每張字數不超過上限（初學者讀得完）   S4 教學結構完整（目標、測驗、回顧、安全）
S5 每個 Wiki 主題頁都有被用到          S6 提到「停酒」的投影片必須引用安全停酒頁
S7 簡報和大綱（outline.md）的 Wiki 對應一致（第 2 版新增：把對應檢查往前移到大綱）
"""
import re, sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
MAX_CHARS = 200
NUM = re.compile(r"\d+(?:\.\d+)?")
# 第 3 版：數字連同單位一起比對（例如「4萬」），避免「5 萬元」因為頁面別處有 5 就通過
NUM_UNIT = re.compile(r"\d+(?:\.\d+)?(?:[%萬元公毫分小天家點年月篇單杯個次週])?")


class Slides(HTMLParser):
    def __init__(self):
        super().__init__()
        self.slides, self.cur, self.skip = [], None, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "section" and "slide" in a.get("class", ""):
            self.cur = {"wiki": a.get("data-wiki", ""), "role": a.get("data-role", ""), "text": ""}
            self.slides.append(self.cur)
        if tag in ("script", "style"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        if tag == "section":
            self.cur = None

    def handle_data(self, data):
        if self.cur is not None and not self.skip:
            self.cur["text"] += data


def wiki_file(pid):
    if pid == "index":
        return WIKI / "index.md"
    return next(WIKI.glob(f"{pid}_*.md"), None)


def main():
    parser = Slides()
    parser.feed((ROOT / "slides" / "index.html").read_text(encoding="utf-8"))
    errors = {k: [] for k in ["S1", "S2", "S3", "S4", "S5", "S6", "S7"]}
    used = set()
    for n, s in enumerate(parser.slides, 1):
        text = re.sub(r"\s+", "", s["text"])
        title = text[:18]
        ids = [x.strip() for x in s["wiki"].split(",") if x.strip()]
        files = [wiki_file(i) for i in ids]
        if not ids or None in files:
            errors["S1"].append(f"第 {n} 張「{title}」沒有標 Wiki 來源，或頁面不存在：{s['wiki']!r}")
            continue
        used.update(ids)
        wiki_text = re.sub(r"\s+", "", "".join(f.read_text(encoding="utf-8") for f in files).replace(",", ""))
        for num in NUM_UNIT.findall(text.replace(",", "")):
            if num not in wiki_text:
                errors["S2"].append(f"第 {n} 張「{title}」：數字 {num} 在 Wiki {', '.join(ids)} 找不到")
        if len(text) > MAX_CHARS:
            errors["S3"].append(f"第 {n} 張「{title}」有 {len(text)} 字，超過 {MAX_CHARS} 字")
        if "停酒" in text and "05" not in ids:
            errors["S6"].append(f"第 {n} 張「{title}」提到停酒，但沒有引用安全停酒頁（05）")
    outline = {}
    for line in (ROOT / "workflow" / "outline.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|[^|]*\|[^|]*\|([^|]*)\|", line)
        if m:
            outline[int(m.group(1))] = {x.strip() for x in m.group(2).split("、") if x.strip()}
    for n, s in enumerate(parser.slides, 1):
        ids = {x.strip() for x in s["wiki"].split(",") if x.strip()}
        if outline.get(n) != ids:
            errors["S7"].append(f"第 {n} 張：大綱寫 {sorted(outline.get(n, []))}，簡報標 {sorted(ids)}")
    roles = {s["role"] for s in parser.slides}
    for need, label in [("goal", "學習目標"), ("quiz", "小測驗"), ("summary", "重點回顧"), ("safety", "安全提醒")]:
        if need not in roles:
            errors["S4"].append(f"缺少「{label}」投影片")
    for f in WIKI.glob("[0-9][0-9]_*.md"):
        if f.name[:2] not in used:
            errors["S5"].append(f"Wiki 頁 {f.name} 沒有被任何投影片用到")

    names = {"S1": "每張都標了 Wiki 來源", "S2": "數字對得上 Wiki", "S3": f"每張不超過 {MAX_CHARS} 字",
             "S4": "教學結構完整", "S5": "Wiki 主題頁都有用到", "S6": "停酒內容有引用安全頁", "S7": "簡報與大綱的 Wiki 對應一致"}
    print(f"檢查 {len(parser.slides)} 張投影片")
    for k, v in errors.items():
        print(f"{'✅' if not v else '❌'} {k} {names[k]}" + ("" if not v else f"（{len(v)} 個問題）"))
        for e in v:
            print("   -", e)
    sys.exit(1 if any(errors.values()) else 0)


if __name__ == "__main__":
    main()
