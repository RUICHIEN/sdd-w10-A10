"""0C 負責：AI 解讀層（ai_parser.py）的測試。

這一層不呼叫真的 AI：直接把「AI 可能的回覆」交給 parse_reply()，檢查整理出來的欄位。
上面兩個是老師的範例；請在「第一輪」「第二輪」下面加上你的測試。
"""
import pytest

import ai_parser


# ---------------- 範例（老師提供）----------------
def test_parse_standard_reply():
    result = ai_parser.parse_reply("登記|雨傘|圖書館", "我在圖書館撿到一把傘")
    assert result["action"] == "登記"
    assert result["category"] == "雨傘"


@pytest.mark.parametrize("reply, user_text, field, expected", [
    ("", "隨便說說", "action", "未知"),          # AI 沒回覆
])
def test_parse_reply_fields(reply, user_text, field, expected):
    assert ai_parser.parse_reply(reply, user_text)[field] == expected


# ---------------- 第一輪：請從這裡開始加 ----------------
@pytest.mark.parametrize("reply, user_text, expected_action, expected_category, expected_location, expected_id", [
    # 1. AI 多了符號：回覆 【登記】|【雨傘】|「圖書館」。，動作仍是登記
    ("【登記】|【雨傘】|「圖書館」。", "我在圖書館撿到雨傘", "登記", "雨傘", "圖書館", None),
    # 2. 編號從原話抓：回覆 認領|未知|未知、原話「我要認領3號」，item_id 是 3
    ("認領|未知|未知", "我要認領3號", "認領", "未知", "未知", 3),
    # 3. 正常的類別：回覆 查詢|耳機|教室，類別是耳機
    ("查詢|耳機|教室", "有人撿到耳機嗎", "查詢", "耳機", "教室", None),
    # 4. 地點不在清單：回覆 查詢|耳機|月球，地點是未知
    ("查詢|耳機|月球", "有人在月球撿到耳機嗎", "查詢", "耳機", "未知", None),
])
def test_parse_reply_r1(reply, user_text, expected_action, expected_category, expected_location, expected_id):
    res = ai_parser.parse_reply(reply, user_text)
    assert res["action"] == expected_action
    assert res["category"] == expected_category
    assert res["location"] == expected_location
    assert res["item_id"] == expected_id

# ---------------- 第二輪：邊界與錯誤情況 ----------------
@pytest.mark.parametrize("reply, user_text, expected_action, expected_category, expected_location, expected_id", [
    # 1. 兩位數編號與國字編號（國字不支援應為 None）
    ("認領|雨傘|圖書館", "我要認領12號", "認領", "雨傘", "圖書館", 12),
    ("認領|雨傘|圖書館", "我要認領三號", "認領", "雨傘", "圖書館", None),
    # 2. 安全網：AI 回覆裡亂塞數字，原話沒數字時，item_id 必須是 None（不採信 AI 的數字）
    ("認領|雨傘|圖書館|99", "我要認領雨傘", "認領", "雨傘", "圖書館", None),
    # 3. AI 少回一欄（只回 查詢|耳機）時，地點應補成「未知」
    ("查詢|耳機", "有人撿到耳機嗎", "查詢", "耳機", "未知", None),
    # 4. 類別欄出現兩個類別（雨傘水壺），應取最早出現的「雨傘」
    ("查詢|雨傘水壺|教室", "找東西", "查詢", "雨傘", "教室", None),
])
def test_parse_reply_r2_edge_cases(reply, user_text, expected_action, expected_category, expected_location, expected_id):
    res = ai_parser.parse_reply(reply, user_text)
    assert res["action"] == expected_action
    assert res["category"] == expected_category
    assert res["location"] == expected_location
    assert res["item_id"] == expected_id


@pytest.mark.parametrize("user_text, expected_reply", [
    # 關鍵字順序檢查：「有人撿到」必須判為「查詢」，不能被「撿到」誤判成「登記」
    ("有人撿到學生證嗎", "查詢|學生證|未知"),
    ("我在操場撿到一個水壺", "登記|水壺|操場"),
    ("我要認領1號鑰匙", "認領|鑰匙|未知"),
    ("今天天氣真好", "未知|未知|未知"),
])
def test_make_keyword_ask_r2(user_text, expected_reply):
    ask = ai_parser.make_keyword_ask()
    assert ask(user_text) == expected_reply

# ---------------- W12 第⼀輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("我要認領３號", "我要認領3號"),
    ("認領１２號", "認領12號"),
    ("沒有數字", "沒有數字"),
])
def test_w12_to_halfwidth_digits(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected

# ---------------- W12 第⼆輪 ----------------
@pytest.mark.parametrize("text, expected", [
    ("０", "0"),
    ("２０２６年", "2026年"),
    ("abc", "abc"),
])
def test_w12_to_halfwidth_more(text, expected):
    assert ai_parser.to_halfwidth_digits(text) == expected