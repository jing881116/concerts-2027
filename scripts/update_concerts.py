import json
import os
from datetime import datetime, timezone

DATA_FILE = "data/concerts-2027.json"
ALLOWED_CITIES = {"東京", "大阪", "名古屋"}

def load_existing_data():
    if not os.path.exists(DATA_FILE):
        return {"updatedAt": None, "concerts": []}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def should_run_update(last_updated_str):
    # 手動觸發 (workflow_dispatch) 或尚未有更新紀錄時直接執行
    if os.getenv("GITHUB_EVENT_NAME") == "workflow_dispatch" or not last_updated_str:
        return True
    last_dt = datetime.fromisoformat(last_updated_str.replace("Z", "+00:00"))
    now_dt = datetime.now(timezone.utc)
    # 判斷是否已間隔約 2 天（留 1 小時緩衝避免 GitHub 排程延遲導致跳過）
    return (now_dt - last_dt).total_seconds() >= 47 * 3600

def fetch_latest_concerts():
    """
    TODO: 在此處串接您要抓取的公開 API、RSS 或網頁爬蟲 (requests + BeautifulSoup)
    以下回傳範例結構，請依實際資料來源替換。
    """
    scraped_items = [
        # {
        #     "id": "osaka-2027-002",
        #     "artist": "新公布藝人 B",
        #     "title": "2027 Osaka Live",
        #     "city": "大阪",
        #     "venue": "大阪城音樂廳",
        #     "date": "2027-03-20",
        #     "genre": "Rock",
        #     "ticketUrl": "https://example.com/osaka"
        # }
    ]
    # 過濾僅保留 2027 年且位於東京、大阪、名古屋的場次
    return [
        item for item in scraped_items
        if item.get("date", "").startswith("2027") and item.get("city") in ALLOWED_CITIES
    ]

def main():
    data = load_existing_data()
    if not should_run_update(data.get("updatedAt")):
        print("距離上次更新未滿兩天，略過本次更新。")
        return

    new_concerts = fetch_latest_concerts()

    # 以 id 去重合併，有新資料就更新，保留原有資料
    concert_map = {item["id"]: item for item in data.get("concerts", [])}
    for item in new_concerts:
        concert_map[item["id"]] = item

    # 依日期排序
    merged_list = sorted(concert_map.values(), key=lambda x: x.get("date", ""))

    data["updatedAt"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    data["concerts"] = merged_list

    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"更新完成，共 {len(merged_list)} 筆 2027 演唱會資料。")

if __name__ == "__main__":
    main()
