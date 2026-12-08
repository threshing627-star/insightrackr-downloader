#!/usr/bin/env python3
"""
综合工具服务：生成器 + 下载器（Render 部署版）
"""

from flask import Flask, send_from_directory, request, jsonify
from flask_cors import CORS
import os
import re
import json
import requests
import urllib3
import threading
from pathlib import Path
from datetime import datetime

urllib3.disable_warnings()

app = Flask(__name__, static_folder='/Users/fy/Desktop/html', static_url_path='')
CORS(app)
app.config['JSON_AS_ASCII'] = False

# 配置
TOKEN = "QmVhcmVyIGV5SmhiR2NpT2lKSVV6VXhNaUo5LmV5SjFjMlZ5U1dRaU9qTXdNVEU0T0RRc0luUnZhMlZ1SWpvaVlqUXpPVFZoWkdRdE1EZ3haQzAwWkRJMExXSTJObVl0WW1abU16WXdOVGRsTnpjMkluMC5GWklpNlJZc2tFZkFCVG1IemdXTVBYQnBMSnRiV1lGbmQtYmczcV9rOWhyMlZQTGNjbnBSRkprdnJwam9qaUpZWkI3RFFYaEd1ekJaQm92NUgyY0hNUQ=="
API_URL = "https://data.insightrackr.com/cas/api/creative/search"

HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "Authorization": TOKEN,
    "Content-Type": "application/json;charset=UTF-8",
    "Language": "cn",
    "Origin": "https://data.insightrackr.com",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
}

COOKIES = {
    "_ga": "GA1.1.105672628.1764676881",
    "_ss_s_uid": "23b86684c6b3212eec492527108b5fb3",
}

download_jobs = {}


class DownloadTask:
    def __init__(self, task_id):
        self.id = task_id
        self.status = "starting"
        self.message = ""
        self.progress = 0
        self.total = 0
        self.success = 0
        self.fail = 0
        self.output_dir = ""
        self.save_path = ""


def app_id_to_folder_name(app_id: str) -> str:
    parts = app_id.split('.')
    if len(parts) >= 2:
        return f"{parts[-2]}_{parts[-1]}"
    return app_id.replace('.', '_')


def build_payload(page: int = 1, page_size: int = 60, start_time: str = "", end_time: str = "") -> dict:
    return {
        "keyWord": "",
        "keyWordType": "0,1,2,3,4,6,7,8",
        "keyWordList": [],
        "keyWordListType": True,
        "isNew": False,
        "creativeList": [],
        "appealTypeList": [],
        "interactionList": [],
        "languages": [],
        "productIds": [""],
        "productOption": {
            "productType": [],
            "selling": [],
            "monetization": [],
            "payType": [],
            "companyLocation": [],
            "campaignList": [],
        },
        "baseOption": {
            "permission": False,
            "putOverseaInland": None,
            "tradeLevel1": [],
            "tradeLevel2": [],
            "tradeLevel3": [],
            "subjectType": [],
            "countryLevel2": [],
            "adfactionIds": [],
            "mediaIds": [],
            "device": [],
            "topicType": [],
            "productModel": [],
            "dayMode": "ALL",
            "startTime": start_time,
            "endTime": end_time,
            "compareEndDate": "",
            "compareStartDate": "",
            "pageIndex": page,
            "pageSize": page_size,
            "sortField": "3",
            "sortRule": "desc",
            "gptSearch": False,
            "materialTopLimit": "",
            "szfxList": [],
        },
        "materialType": "",
        "classIds": [],
        "seelTargets": [],
        "webTools": [],
        "demoadFormats": [],
        "adMediaType": [],
        "materialTag": [],
        "creativeTeam": [],
        "szfxList": [],
        "materialRemovalRepeat": False,
    }


def fetch_page(app_id: str, page: int, start_time: str = "", end_time: str = "") -> dict:
    try:
        payload = build_payload(page, start_time=start_time, end_time=end_time)
        payload["productIds"] = [app_id]

        h = HEADERS.copy()
        h["Referer"] = f"https://data.insightrackr.com/app/detail/{app_id}/creative?type=1"

        resp = requests.post(API_URL, headers=h, cookies=COOKIES, json=payload, verify=False, timeout=30)
        resp.raise_for_status()
        return resp.json()
    except Exception:
        return {}


def sanitize_filename(name, max_len: int = 100) -> str:
    if not isinstance(name, str):
        name = str(name) if name else "untitled"
    name = re.sub(r'<[^>]+>', '', name)
    name = re.sub(r'[\\/:*?"<>|\n\r\t]', '_', name)
    name = name.strip()
    if len(name) > max_len:
        name = name[:max_len]
    return name or "untitled"


def download_video(url: str, dest: Path) -> bool:
    try:
        with requests.get(url, stream=True, verify=False, timeout=120, headers={"User-Agent": HEADERS["User-Agent"]}) as r:
            r.raise_for_status()
            with open(dest, "wb") as f:
                for chunk in r.iter_content(chunk_size=1024 * 1024):
                    if chunk:
                        f.write(chunk)
        return True
    except Exception:
        if dest.exists():
            dest.unlink()
        return False


def run_download(task_id: str, app_id: str, region: str, limit: int, start_date: str, end_date: str, save_path: str = ""):
    task = download_jobs[task_id]

    try:
        task.status = "fetching"
        task.message = "正在拉取创意列表..."

        if save_path and Path(save_path).exists():
            base_dir = Path(save_path)
        else:
            base_dir = Path.home() / "Desktop"

        folder_name = app_id_to_folder_name(app_id)
        today = datetime.now().strftime("%m%d")
        output_dir = base_dir / folder_name / f"{today}_{region}"
        output_dir.mkdir(parents=True, exist_ok=True)
        task.output_dir = str(output_dir)
        task.save_path = str(base_dir)

        all_items = []
        page = 1
        max_pages = 50

        while page <= max_pages:
            data = fetch_page(app_id, page, start_date, end_date)
            if not data:
                break

            d = data.get("data", {})
            records = d.get("list", [])
            if not records:
                break

            all_items.extend(records)

            if limit and len(all_items) >= limit:
                all_items = all_items[:limit]
                break

            page += 1

        task.message = f"已获取 {len(all_items)} 条记录，筛选有视频的..."
        task.status = "downloading"

        items_with_video = []
        for item in all_items:
            video_urls = item.get("videoUrl", [])
            if isinstance(video_urls, list) and video_urls:
                items_with_video.append(item)
            elif isinstance(video_urls, str) and video_urls:
                items_with_video.append(item)

        task.total = len(items_with_video)
        task.message = f"已获取 {task.total} 条有视频的记录，开始下载..."

        for idx, item in enumerate(items_with_video, 1):
            title = item.get("title", f"video_{idx}")
            title_clean = sanitize_filename(title, 80)

            video_urls = item.get("videoUrl", [])
            if not video_urls:
                continue

            video_url = video_urls[0] if isinstance(video_urls, list) else video_urls

            ext = "mp4"
            if ".mov" in video_url.lower():
                ext = "mov"
            elif ".webm" in video_url.lower():
                ext = "webm"

            dest = output_dir / f"{idx:03d}_{title_clean}.{ext}"

            if dest.exists():
                task.progress = idx
                continue

            if download_video(video_url, dest):
                task.success += 1
            else:
                task.fail += 1

            task.progress = idx
            task.message = f"下载中... {idx}/{len(items_with_video)}"

        task.progress = task.total
        task.status = "completed"
        task.message = f"完成! 成功: {task.success}, 失败: {task.fail}"

        raw_file = output_dir / f"metadata_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        raw_file.write_text(json.dumps(all_items, ensure_ascii=False, indent=2), encoding="utf-8")

    except Exception as e:
        task.status = "error"
        task.message = f"错误: {str(e)}"


@app.route('/')
def index():
    return send_from_directory('/Users/fy/Desktop/html', 'text_index.html')


@app.route('/<path:filename>')
def static_files(filename):
    return send_from_directory('/Users/fy/Desktop/html', filename)


@app.route('/api/download', methods=['POST'])
def start_download():
    data = request.json
    app_id = data.get('app_id', '').strip()
    region = data.get('region', 'id').lower()
    limit = data.get('limit', 50)
    start_date = data.get('start_date', '')
    end_date = data.get('end_date', '')
    save_path = data.get('save_path', '').strip()

    if not app_id:
        return jsonify({"error": "APP_ID 不能为空"}), 400

    task_id = str(datetime.now().timestamp()).replace('.', '')
    task = DownloadTask(task_id)
    download_jobs[task_id] = task

    thread = threading.Thread(target=run_download, args=(task_id, app_id, region, limit, start_date, end_date, save_path))
    thread.daemon = True
    thread.start()

    return jsonify({"task_id": task_id})


@app.route('/api/status/<task_id>')
def get_status(task_id):
    if task_id not in download_jobs:
        return jsonify({"error": "任务不存在"}), 404

    task = download_jobs[task_id]
    return jsonify({
        "status": task.status,
        "message": task.message,
        "progress": task.progress,
        "total": task.total,
        "success": task.success,
        "fail": task.fail,
        "output_dir": task.output_dir,
    })


@app.route('/api/default-path')
def get_default_path():
    return jsonify({
        "default": str(Path.home() / "Desktop"),
        "home": str(Path.home())
    })


@app.route('/api/system-paths')
def get_system_paths():
    home = Path.home()
    paths = {
        "desktop": str(home / "Desktop"),
        "documents": str(home / "Documents"),
        "downloads": str(home / "Downloads"),
        "home": str(home)
    }
    return jsonify(paths)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
