"""0D（加分題 A）：整合測試。從「一句話」經過假 AI，一路測到資料庫。

上面是老師的範例；請加上你的測試。
"""
import service


# ---------------- 範例（老師提供）----------------
def test_register_by_sentence(db, fake_ai):
    ask = fake_ai({"我在餐廳撿到一張學生證": "登記|學生證|餐廳"})
    result = service.handle_message(db, "我在餐廳撿到一張學生證", "", ask)
    assert result["ok"] is True


# ---------------- 請從這裡開始加 ----------------
# 1. 一句話登記後，再用一句話查詢，找得到剛登記的東西
def test_register_then_search_by_sentence(db, fake_ai):
    ask = fake_ai({
        "我在圖書館撿到一把雨傘": "登記|雨傘|圖書館",
        "請問圖書館有雨傘嗎": "查詢|雨傘|圖書館",
    })
    res_reg = service.handle_message(db, "我在圖書館撿到一把雨傘", "", ask)
    assert res_reg["ok"] is True

    res_search = service.handle_message(db, "請問圖書館有雨傘嗎", "", ask)
    assert res_search["ok"] is True
    assert len(res_search["data"]["items"]) == 1
    assert res_search["data"]["items"][0]["category"] == "雨傘"


# 2. 用一句話認領 2 號成功；另一個人用同一句話認領就失敗
def test_claim_by_sentence_and_duplicate_fails(sample_db, fake_ai):
    ask = fake_ai({"我要認領 2 號": "認領|未知|未知"})
    res_first = service.handle_message(sample_db, "我要認領 2 號", "王小明", ask)
    assert res_first["ok"] is True

    res_second = service.handle_message(sample_db, "我要認領 2 號", "李小華", ask)
    assert res_second["ok"] is False


# 3. 與系統無關的話
def test_irrelevant_message(db, fake_ai):
    ask = fake_ai({"幫我推薦晚餐": "無關|未知|未知"})
    res = service.handle_message(db, "幫我推薦晚餐", "", ask)
    assert res["ok"] is False


# 4. AI 沒有回覆（假 AI 的表上沒有這句話）
def test_ai_no_reply(db, fake_ai):
    ask = fake_ai({})
    res = service.handle_message(db, "我在操場撿到耳機", "", ask)
    assert res["ok"] is False


# 5. 使用者什麼都沒打（只有空白）
def test_empty_or_whitespace_message(db, fake_ai):
    ask = fake_ai({})
    res = service.handle_message(db, "   ", "", ask)
    assert res["ok"] is False


