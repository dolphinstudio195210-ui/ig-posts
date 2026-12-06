# 測試模式(一次性)

這次只是測試輪播流程:**今天一律當作星期一**,寫一篇 4 張的輪播(依 STYLE.md 的週一規則),並且**發布步驟必須加上 --no-publish**(只建立容器、不要真的發布),也不要寫入 data/posts_log.csv。回報時說明每個步驟是否成功,以及 post.py 最後輸出的訊息。

---

# 每日發文任務(雲端排程用)

帳號 dolphin_otis890520,生活日常風格。你在雲端沙箱裡執行,工作目錄是這個倉庫。

1. 先讀 `STYLE.md`(風格、每週主題與形式),判斷今天是台北時間的星期幾。
2. 讀 `data/posts_log.csv` 的最近 90 則,避免主題、句子、清單項目和意思重複。檔案不存在就當作還沒發過。
3. 依 STYLE.md 寫今天的貼文:卡片文字(輪播用單獨一行 `---` 分隔每張)與貼文說明(含 hashtag)。
4. 存檔:`work/card.txt`、`work/caption.txt`,都用 UTF-8。
5. `pip install pillow` 後執行:
   `python scripts/make_card.py --text-file work/card.txt --out work/card.jpg`
   單張會產生 `work/card.jpg`;輪播會產生 `work/card-1.jpg`、`work/card-2.jpg`……
6. 發布(圖片依序列出;單張就一個):
   `python scripts/post.py --image work/card.jpg --caption-file work/caption.txt`
   輪播:`python scripts/post.py --image work/card-1.jpg work/card-2.jpg work/card-3.jpg work/card-4.jpg --caption-file work/caption.txt`
   (圖片與 `data/posts_log.csv` 會由腳本自己 git push 回 main。)
7. 失敗時原樣回報錯誤,最多重試一次。

## 紀錄保存
- `data/posts_log.csv` 每發一篇就新增一列,**永遠不要刪除或改寫舊的列**,至少保留 90 天(實際上全部保留)。
- `img/` 內的圖片也不要刪除。

## 禁止
- 不得顯示、記錄或 commit 任何環境變數的值(token)。
- 不得追蹤、按讚、留言、傳私訊或做發文以外的任何互動。
- 不得修改 `scripts/` 的內容。
