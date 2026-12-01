"""0B 第二輪的檢查:類別清單要有「水壺」,而且可以登記。"""
import service
from config import CATEGORIES
from checklib import check, new_db

db = new_db()
check("0B-r2 類別清單有外套", "水壺" in CATEGORIES, True)
check("0B-r2 可以登記外套", service.report_found(db, "水壺", "教室")["ok"], True)
check("0B-r2 「其他」仍然是最後一個類別", CATEGORIES[-1], "其他")