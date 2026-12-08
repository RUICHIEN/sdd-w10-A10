"""0A 負責：資料存取層（repository.py）的測試。

上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
提示：sample_db 裡有 1 號雨傘（圖書館）、2 號水壺（餐廳）、3 號雨傘（教室）。
"""
import pytest

import repository


# ---------------- 範例（老師提供）----------------
def test_add_item_returns_new_id(db):
    assert repository.add_item(db, "雨傘", "圖書館", "黑傘") == 1


def test_get_item_not_found_returns_none(db):
    assert repository.get_item(db, 99) is None


# ---------------- 第一輪：請從這裡開始加 ----------------


# 測試查詢指定編號的物品
def test_get_item_details(sample_db):
    item = repository.get_item(sample_db, 2)
    assert item["category"] == "水壺"
    assert item["location"] == "餐廳"
    assert item["status"] == "待認領"
    assert item["claimer"] is None


# 測試依照類別查詢
def test_find_items_by_category(sample_db):
    items = repository.find_items(sample_db, category="雨傘")
    assert [it["id"] for it in items] == [1, 3]


# 測試認領物品後的狀態
def test_mark_claimed(sample_db):
    assert repository.mark_claimed(sample_db, 1, "王小明") is True
    item = repository.get_item(sample_db, 1)
    assert item["status"] == "已認領"


# 測試同時依類別和地點查詢
@pytest.mark.parametrize("category, location, expected_ids", [
    ("雨傘", "教室", [3]),
    ("水壺", "圖書館", []),
])
def test_find_items_by_category_and_location(
    sample_db, category, location, expected_ids
):
    items = repository.find_items(
        sample_db, category=category, location=location
    )
    assert [it["id"] for it in items] == expected_ids


# ---------------- 第二輪：邊界與錯誤情況 ----------------


# P-R1：沒有物品的類別仍須出現在統計表
def test_stats_includes_empty_category(sample_db):
    rows = {
        r["類別"]: r
        for r in repository.category_stats(sample_db)
    }
    assert "鑰匙" in rows
    assert rows["鑰匙"]["總件數"] == 0
    assert rows["鑰匙"]["待認領"] == 0
    assert rows["鑰匙"]["已認領"] == 0


# P-R2：查詢時應排除已認領的物品
def test_find_items_excludes_claimed(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    items = repository.find_items(sample_db, category="雨傘")
    assert [it["id"] for it in items] == [3]


# P-R3：同一件物品不能被認領兩次
def test_mark_claimed_twice_fails(sample_db):
    assert repository.mark_claimed(
        sample_db, 1, "王小明"
    ) is True
    assert repository.mark_claimed(
        sample_db, 1, "李小華"
    ) is False
    assert repository.get_item(sample_db, 1)["claimer"] == "王小明"


# 額外測試：計算不同使用者的認領數量
def test_count_claimed_by_person(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    assert repository.count_claimed_by(sample_db, "王小明") == 1
    assert repository.count_claimed_by(sample_db, "李小華") == 0


# 額外測試：統計雨傘的總件數與認領狀態
def test_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "王小明")
    rows = {
        r["類別"]: r
        for r in repository.category_stats(sample_db)
    }
    assert rows["雨傘"]["總件數"] == 2
    assert rows["雨傘"]["待認領"] == 1
    assert rows["雨傘"]["已認領"] == 1



# ---------------- W12 第一輪 ----------------
def test_w12_category_stats_after_claim(sample_db):
    repository.mark_claimed(sample_db, 1, "小明")
    stats = {s["類別"]: s for s in repository.category_stats(sample_db)}
    assert stats["雨傘"]["總件數"] == 2
    assert stats["雨傘"]["已認領"] == 1
    assert stats["雨傘"]["待認領"] == 1

# ---------------- W12 第二輪 ----------------
@pytest.mark.parametrize("location, expected_ids", [
    ("圖書館", [1]),
    ("教室", [3]),
    ("操場", []),
])
def test_w12_find_items_by_location(sample_db, location, expected_ids):
    items = repository.find_items(sample_db, None, location)
    assert [it["id"] for it in items] == expected_ids
