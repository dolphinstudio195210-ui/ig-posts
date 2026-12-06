# 每日發文任務(雲端排程用)

帳號 dolphin_otis890520,生活日常風格。你在雲端沙箱裡執行,工作目錄是這個倉庫。

1. 讀 `data/posts_log.csv` 最近 14 則,避免主題和句子重複。檔案不存在就當作還沒發過。
2. 用繁體中文寫今天的貼文:
   - 卡片文字 2~4 行短句,每行不超過 14 字,溫和、日常、不說教。
   - 貼文說明 1~3 句延伸,結尾 3~5 個 hashtag。
   - 只寫泛生活感想,不編造具體的人、地點、商品、新聞,不給醫療或理財建議。
3. 存檔:`work/card.txt`(卡片文字)、`work/caption.txt`(貼文說明),都用 UTF-8。
4. `pip install pillow` 後執行:
   `python scripts/make_card.py --text-file work/card.txt --out work/card.jpg`
5. 發布:
   `python scripts/post.py --image work/card.jpg --caption-file work/caption.txt`
6. 把 `data/posts_log.csv` 的更新 commit 並 push 回 main。
7. 失敗時原樣回報錯誤,最多重試一次。

## 禁止
- 不得顯示、記錄或 commit 任何環境變數的值(token)。
- 不得追蹤、按讚、留言、傳私訊或做發文以外的任何互動。
- 不得修改 `scripts/` 的內容。
