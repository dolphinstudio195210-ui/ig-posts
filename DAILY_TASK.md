# 每日發文任務(雲端排程用)

帳號 dolphin_otis890520,生活日常風格。你在雲端沙箱裡執行,工作目錄是這個倉庫。

1. 先讀 `STYLE.md`(風格與每週主題),判斷今天是台北時間的星期幾與月份。
2. 讀 `data/posts_log.csv` 的最近 90 則,避免主題、句子和意思重複。檔案不存在就當作還沒發過。
3. 依 STYLE.md 寫今天的貼文:卡片文字與貼文說明(含 hashtag)。
4. 存檔:`work/card.txt`(卡片文字)、`work/caption.txt`(貼文說明),都用 UTF-8。
5. `pip install pillow` 後執行:
   `python scripts/make_card.py --text-file work/card.txt --out work/card.jpg`
6. 發布:
   `python scripts/post.py --image work/card.jpg --caption-file work/caption.txt`
   (圖片與 `data/posts_log.csv` 會由腳本自己 git push 回 main。)
7. 失敗時原樣回報錯誤,最多重試一次。

## 紀錄保存
- `data/posts_log.csv` 每發一篇就新增一列,**永遠不要刪除或改寫舊的列**,至少保留 90 天(實際上全部保留)。
- `img/` 內的圖片也不要刪除。

## 禁止
- 不得顯示、記錄或 commit 任何環境變數的值(token)。
- 不得追蹤、按讚、留言、傳私訊或做發文以外的任何互動。
- 不得修改 `scripts/` 的內容。
