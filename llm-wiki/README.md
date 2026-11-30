# 戒酒入門 LLM Wiki ＋ 教學 HTML 簡報

生成式 AI 課第 10 週作業。先用「先討論、後生成」建立一個戒酒入門的 LLM Wiki，再讓 AI 只根據這個 Wiki 製作教學簡報。

| 想看什麼 | 檔案 |
|---|---|
| Wiki 目錄 | [wiki/index.md](wiki/index.md) |
| 教學簡報 | [slides/index.html](slides/index.html) |
| 流程圖與反思 | [workflow/workflow.md](workflow/workflow.md) |
| 實際執行與檢查紀錄 | [workflow/run_log.md](workflow/run_log.md) |
| 建 Wiki 前的討論 | [discussion.md](discussion.md) |
| AI 的工作規範 | [agent.md](agent.md) |

## 資料夾
```
raw/        原始資料 17 篇（官方衛教摘要，附來源網址）
wiki/       9 個主題頁＋目錄＋操作紀錄
slides/     教學 HTML 簡報（單一檔案，可直接用瀏覽器開）
workflow/   大綱、檢查程式、流程說明、執行紀錄
```

## 重跑檢查
```
python workflow/check_wiki.py
python workflow/check_slides.py
```

內容為課堂作業，不是醫療建議。有戒斷症狀或身心不適，請就醫。
