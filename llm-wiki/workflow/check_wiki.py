"""Wiki 檢查（lint）：python workflow/check_wiki.py
W1 每個重點都有來源標註   W2 引用的 raw 存在     W3 數字對得上 raw
W4 連結都找得到           W5 每頁至少連到一頁   W6 目錄完整、每篇 raw 都有用到
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW, WIKI = ROOT / "raw", ROOT / "wiki"
CITE = re.compile(r"〔(raw:[^〕]+)〕")
CALC = re.compile(r"〔計算：[^〕]+〕")
NUM = re.compile(r"\d+(?:\.\d+)?")
LINK = re.compile(r"\]\(([^)]+\.md)\)")


def raw_text(rid):
    f = next(RAW.glob(f"{rid}_*.txt"), None)
    if not f:
        return None
    t = f.read_text(encoding="utf-8")
    title = t.splitlines()[0]
    body = t.split("【內容】", 1)[1].split("【檢索練習問題】", 1)[0]
    return (title + body).replace(",", "")


def cited_ids(line):
    ids = []
    for group in CITE.findall(line):
        ids += [x.strip().removeprefix("raw:") for x in group.split(",")]
    return ids


def check_numbers(page, line, ids, errors):
    content = re.sub(r"^\s*(- |\d+\. )", "", CITE.sub("", line))  # 第 1 輪修正：清單編號不算數字
    texts = [raw_text(i) or "" for i in ids]
    for n in NUM.findall(content):
        if not any(n in t for t in texts):
            errors["W3"].append(f"{page}: 數字 {n} 在 {', '.join('raw:' + i for i in ids)} 找不到 → 「{content.strip()[:40]}…」")


def main():
    errors = {k: [] for k in ["W1", "W2", "W3", "W4", "W5", "W6"]}
    pages = sorted(p for p in WIKI.glob("[0-9][0-9]_*.md"))
    used_raw, calc_lines = set(), []
    for p in pages:
        lines = p.read_text(encoding="utf-8").splitlines()
        section, table = None, []
        for line in lines:
            if line.startswith("## "):
                section = line[3:].strip()
            if section not in ("重點", "常見誤解"):
                continue
            s = line.strip()
            if s.startswith("|"):
                table.append(s)
                continue
            if table and CITE.search(s):           # 表格下一行的來源標註
                ids = cited_ids(s)
                used_raw.update(ids)
                for row in table[2:]:
                    check_numbers(p.name, row, ids, errors)
                table = []
                continue
            if table and s:
                errors["W1"].append(f"{p.name}: 表格下面沒有來源標註")
                table = []
            if not re.match(r"^(- |\d+\. )", s):
                continue
            if CALC.search(s):
                calc_lines.append(f"{p.name}: {s[:50]}…")
                continue
            ids = cited_ids(s)
            if not ids:
                errors["W1"].append(f"{p.name}: 沒有來源 → 「{s[:40]}…」")
                continue
            for i in ids:
                if raw_text(i) is None:
                    errors["W2"].append(f"{p.name}: raw:{i} 不存在")
            used_raw.update(ids)
            check_numbers(p.name, s, [i for i in ids if raw_text(i)], errors)
        text = "\n".join(lines)
        links = LINK.findall(text)
        for target in links:
            if not (p.parent / target).exists():
                errors["W4"].append(f"{p.name}: 連結 {target} 找不到")
        if not links:
            errors["W5"].append(f"{p.name}: 沒有連到其他頁面")

    index = (WIKI / "index.md").read_text(encoding="utf-8")
    for p in pages:
        if f"({p.name})" not in index:
            errors["W6"].append(f"index.md 沒有列出 {p.name}")
    for f in RAW.glob("*.txt"):
        if f.name[:2] not in used_raw:
            errors["W6"].append(f"raw:{f.name[:2]} 沒有被任何頁面引用")

    names = {"W1": "每個重點都有來源", "W2": "引用的 raw 存在", "W3": "數字對得上 raw",
             "W4": "連結都找得到", "W5": "每頁至少連到一頁", "W6": "目錄完整、raw 都有用到"}
    print(f"檢查 {len(pages)} 個主題頁、{len(list(RAW.glob('*.txt')))} 篇 raw")
    for k, v in errors.items():
        print(f"{'✅' if not v else '❌'} {k} {names[k]}" + ("" if not v else f"（{len(v)} 個問題）"))
        for e in v:
            print("   -", e)
    if calc_lines:
        print(f"ℹ️ 標成〔計算〕、需要人工確認算式的有 {len(calc_lines)} 行：")
        for c in calc_lines:
            print("   -", c)
    sys.exit(1 if any(errors.values()) else 0)


if __name__ == "__main__":
    main()
