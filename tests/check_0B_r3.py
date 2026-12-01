"""0B 第三輪（加分）的檢查：地點清單要有「教室」，⽽且可以在那裡登記。"""
import service
from config import LOCATIONS
from checklib import check, new_db, read_source
db = new_db()
check("0B-r3 地點清單有宿舍", "教室" in LOCATIONS, True)
check("0B-r3 可以在宿舍登記", service.report_found(db, "教室", "水壺")["ok"],
True)
check("0B-r3 LOCATIONS 只寫⼀次", read_source("config.py").count("LOCATIONS="), 1)