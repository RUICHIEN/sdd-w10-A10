"""0B 負責：商業規則層（service.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：service 的每個函式都回傳 {"ok": ..., "message": ..., "data": ...}，大多只要檢查 ["ok"]。
"""
import pytest

import service


# ---------------- 範例（老師提供）----------------
def test_report_found_normal(db):
    assert service.report_found(db, "雨傘", "圖書館")["ok"] is True


@pytest.mark.parametrize("item_id, claimer, expected_ok", [
    (1, "王小明", True),      # 正常：認領 1 號
    (99, "王小明", False),    # 錯誤：沒有 99 號
])
def test_claim(sample_db, item_id, claimer, expected_ok):
    assert service.claim(sample_db, item_id, claimer)["ok"] is expected_ok


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("category, location, expected_ok", [
    ("雨傘", "圖書館", True),    # 正常登記成功
    ("飛機", "圖書館", False),   # 類別不在清單內失敗
    ("雨傘", None, False),      # 沒有地點（None）失敗
    ("雨傘", "月球", False),      # 地點不在清單內失敗
])
def test_report_found_cases(db, category, location, expected_ok):
    assert service.report_found(db, category, location)["ok"] is expected_ok


def test_claim_missing_item_id(sample_db):
    result = service.claim(sample_db, None, "王小明")
    assert result["ok"] is False


def test_search_umbrella_in_sample_db(sample_db):
    result = service.search(sample_db, "雨傘", None)
    assert result["ok"] is True
    assert len(result["data"]["items"]) == 2


# 查詢沒有登記過的物品
def test_search_no_matching_items(sample_db):
    result = service.search(sample_db, "耳機", None)
    assert result["ok"] is True
    assert result["data"]["items"] == []


# 依地點查詢物品
def test_search_by_location(sample_db):
    result = service.search(sample_db, None, "餐廳")
    assert result["ok"] is True
    assert [it["id"] for it in result["data"]["items"]] == [2]


# 已認領的物品不能再次認領
def test_claim_already_claimed_item(sample_db):
    assert service.claim(sample_db, 1, "王小明")["ok"] is True
    assert service.claim(sample_db, 1, "李小華")["ok"] is False

# ---------------- 第二輪：邊界與錯誤情況 ----------------
@pytest.mark.parametrize("length, expected_ok", [
    (50, True),
    (51, False),
    (100, False),
])
def test_report_found_description_length(db, length, expected_ok):
    description = "藍" * length
    result = service.report_found(db, "雨傘", "圖書館", description)
    assert result["ok"] is expected_ok


def test_claim_third_item_fails(db):
    id1 = service.report_found(db, "雨傘", "圖書館")["data"]["id"]
    id2 = service.report_found(db, "水壺", "餐廳")["data"]["id"]
    id3 = service.report_found(db, "鑰匙", "教室")["data"]["id"]
    assert service.claim(db, id1, "王小明")["ok"] is True
    assert service.claim(db, id2, "王小明")["ok"] is True
    assert service.claim(db, id3, "王小明")["ok"] is False

    
@pytest.mark.parametrize("claimer", ["", "   "])
def test_claim_blank_claimer_fails(sample_db, claimer):
    assert service.claim(sample_db, 1, claimer)["ok"] is False


def test_claim_none_claimer_fails(sample_db):
    assert service.claim(sample_db, 1, None)["ok"] is False

def test_search_no_conditions_fails(sample_db):
    result = service.search(sample_db, None, None)
    assert result["ok"] is False

def test_handle_message_search_by_location_finds_item_2(sample_db, fake_ai):
    ask = fake_ai({"有人在餐廳撿到東西嗎": "查詢|未知|餐廳"})
    result = service.handle_message(sample_db, "有人在餐廳撿到東西嗎", "", ask)
    assert result["ok"] is True
    assert any(item["id"] == 2 for item in result["data"]["items"])

# ---------------- W12 第⼀輪 ----------------
def test_w12_count_waiting(sample_db):
    assert service.count_waiting(sample_db) == 3

# ---------------- W12 第⼆輪 ----------------
@pytest.mark.parametrize("claim_ids, expected", [
([], 3),
([1], 6),
([1, 2], 5),
])
def test_w12_count_waiting_after_claims(sample_db, claim_ids, expected):
    for item_id in claim_ids:
        service.claim(sample_db, item_id, "⼩明")
        assert service.count_waiting(sample_db) == expected