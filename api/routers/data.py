# -*- coding: utf-8 -*-
# Copyright (c) 2025 relakkes@gmail.com
#
# This file is part of MediaCrawler project.
# Repository: https://github.com/NanmiCoder/MediaCrawler/blob/main/api/routers/data.py
# GitHub: https://github.com/NanmiCoder
# Licensed under NON-COMMERCIAL LEARNING LICENSE 1.1
#
# 声明：本代码仅供学习和研究目的使用。使用者应遵守以下原则：
# 1. 不得用于任何商业用途。
# 2. 使用时应遵守目标平台的使用条款和robots.txt规则。
# 3. 不得进行大规模爬取或对平台造成运营干扰。
# 4. 应合理控制请求频率，避免给目标平台带来不必要的负担。
# 5. 不得用于任何非法或不当的用途。
#
# 详细许可条款请参阅项目根目录下的LICENSE文件。
# 使用本代码即表示您同意遵守上述原则和LICENSE中的所有条款。

import csv
import json
import math
import mimetypes
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

router = APIRouter(prefix="/data", tags=["data"])

# Data directory
DATA_DIR = Path(__file__).parent.parent.parent / "data"
EXPORT_DIR = Path(__file__).parent.parent.parent / "runtime_logs" / "webui_exports"

DATA_EXTENSIONS = {".json", ".jsonl", ".csv", ".xlsx", ".xls"}
DATABASE_EXTENSIONS = {".db", ".sqlite", ".sqlite3"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".m4v", ".webm"}
SUPPORTED_EXTENSIONS = DATA_EXTENSIONS | DATABASE_EXTENSIONS | IMAGE_EXTENSIONS | VIDEO_EXTENSIONS
CONTENT_DATASETS = {"contents", "videos", "notes"}
DATASET_TYPES = {"comments", "creators", "contacts", "dynamics", "contents", "videos", "notes"}
CONTENT_ID_KEYS = (
    "aweme_id",
    "note_id",
    "video_id",
    "bvid",
    "aid",
    "content_id",
    "post_id",
    "thread_id",
    "article_id",
    "answer_id",
    "zvideo_id",
    "dynamic_id",
    "id",
)
TITLE_KEYS = ("title", "desc", "content", "display_title", "note_title", "video_title", "text")
AUTHOR_KEYS = ("nickname", "user_name", "user_nickname", "author_name", "uname", "creator", "user_id")
TIME_KEYS = ("create_time", "publish_time", "time", "last_modify_ts", "date")
URL_KEYS = ("aweme_url", "note_url", "video_url", "url", "source_url", "web_url")

PLATFORM_ALIASES = {
    "xhs": {"xhs", "xiaohongshu"},
    "dy": {"dy", "douyin"},
    "ks": {"ks", "kuaishou"},
    "bili": {"bili", "bilibili"},
    "wb": {"wb", "weibo"},
    "tieba": {"tieba"},
    "zhihu": {"zhihu"},
}


def get_file_kind(file_path: Path) -> str:
    """Return a user-facing file category."""
    suffix = file_path.suffix.lower()
    if suffix in IMAGE_EXTENSIONS:
        return "image"
    if suffix in VIDEO_EXTENSIONS:
        return "video"
    if suffix in DATA_EXTENSIONS:
        return "data"
    if suffix in DATABASE_EXTENSIONS:
        return "database"
    return "other"


def detect_platform(rel_path: str) -> Optional[str]:
    """Infer platform from the relative data path."""
    path_lower = rel_path.lower().replace("\\", "/")
    for platform, aliases in PLATFORM_ALIASES.items():
        if any(f"/{alias}/" in f"/{path_lower}/" or path_lower.startswith(f"{alias}/") for alias in aliases):
            return platform
    return None


def detect_task_id(rel_path: str) -> Optional[str]:
    """Infer WebUI task id from files saved under data/tasks/<task_id>/."""
    parts = Path(rel_path).parts
    normalized = [part.lower() for part in parts]
    if "tasks" not in normalized:
        return None
    index = normalized.index("tasks")
    if index + 1 >= len(parts):
        return None
    return parts[index + 1]


def detect_resource_group(rel_path: str) -> Optional[str]:
    """Infer content id from media folders like images/<id>/0.jpg."""
    parts = Path(rel_path).parts
    normalized = [part.lower() for part in parts]
    for marker in ("images", "videos"):
        if marker in normalized:
            index = normalized.index(marker)
            if index + 1 < len(parts):
                return parts[index + 1]
    return None


def _task_manifest(task_id: Optional[str]) -> dict:
    if not task_id:
        return {}
    manifest_path = DATA_DIR / "tasks" / task_id / "task_manifest.json"
    if not manifest_path.exists():
        return {}
    try:
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def normalize_dataset_type(value: str | None) -> str:
    name = (value or "").lower()
    for dataset_type in DATASET_TYPES:
        if dataset_type in name:
            return dataset_type
    if "comment" in name or "reply" in name:
        return "comments"
    if "creator" in name or "author" in name or "user" in name or "up" in name:
        return "creators"
    if "video" in name:
        return "videos"
    return "data"


def detect_dataset_type(file_path: Path) -> str:
    """Infer semantic dataset type from generated file names."""
    return normalize_dataset_type(file_path.stem)


def matches_platform(rel_path: str, platform: str) -> bool:
    aliases = PLATFORM_ALIASES.get(platform.lower(), {platform.lower()})
    path_lower = rel_path.lower().replace("\\", "/")
    if any(f"/{alias}/" in f"/{path_lower}/" or path_lower.startswith(f"{alias}/") for alias in aliases):
        return True
    manifest_platform = _task_manifest(detect_task_id(rel_path)).get("platform")
    return manifest_platform == platform


def iter_supported_files(
    platform: Optional[str] = None,
    file_type: Optional[str] = None,
    file_kind: Optional[str] = None,
    task_id: Optional[str] = None,
) -> list[Path]:
    if not DATA_DIR.exists():
        return []

    files = []
    for root, dirs, filenames in os.walk(DATA_DIR):
        root_path = Path(root)
        for filename in filenames:
            if filename == "task_manifest.json":
                continue
            file_path = root_path / filename
            suffix = file_path.suffix.lower()
            if suffix not in SUPPORTED_EXTENSIONS:
                continue

            rel_path = str(file_path.relative_to(DATA_DIR))
            if task_id and detect_task_id(rel_path) != task_id:
                continue
            if platform and not matches_platform(rel_path, platform):
                continue
            if file_type and suffix[1:].lower() != file_type.lower():
                continue

            kind = get_file_kind(file_path)
            if file_kind == "media" and kind not in {"image", "video"}:
                continue
            if file_kind and file_kind != "media" and kind != file_kind:
                continue

            files.append(file_path)

    files.sort(key=lambda path: path.stat().st_mtime, reverse=True)
    return files


def get_file_info(file_path: Path) -> dict:
    """Get file information"""
    stat = file_path.stat()
    record_count = None
    rel_path = str(file_path.relative_to(DATA_DIR))
    suffix = file_path.suffix.lower()
    kind = get_file_kind(file_path)
    task_id = detect_task_id(rel_path)
    manifest = _task_manifest(task_id)

    # Try to get record count
    try:
        if suffix == ".json":
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, list):
                    record_count = len(data)
        elif suffix == ".jsonl":
            with open(file_path, "r", encoding="utf-8") as f:
                record_count = sum(1 for line in f if line.strip())
        elif suffix == ".csv":
            with open(file_path, "r", encoding="utf-8") as f:
                record_count = sum(1 for _ in f) - 1  # Subtract header row
    except Exception:
        pass

    return {
        "name": file_path.name,
        "path": rel_path,
        "size": stat.st_size,
        "modified_at": stat.st_mtime,
        "record_count": record_count,
        "type": suffix[1:] if suffix else "unknown",
        "kind": kind,
        "platform": detect_platform(rel_path) or manifest.get("platform"),
        "task_id": task_id,
        "task_name": manifest.get("task_name"),
        "dataset_type": detect_dataset_type(file_path) if kind == "data" else None,
        "resource_group": detect_resource_group(rel_path) if kind in {"image", "video"} else None,
    }


@router.get("/files")
async def list_data_files(
    platform: Optional[str] = None,
    file_type: Optional[str] = None,
    file_kind: Optional[str] = None,
    task_id: Optional[str] = None,
):
    """Get data file list"""
    files = []
    for file_path in iter_supported_files(platform, file_type, file_kind, task_id):
        try:
            files.append(get_file_info(file_path))
        except Exception:
            continue

    return {"files": files}


def _safe_export_name(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_\-\u4e00-\u9fa5]+", "_", value).strip("_")
    return cleaned[:80] or "all"


def _serializable_cell(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return value


def _clean_json_value(value):
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        return None
    if isinstance(value, dict):
        return {key: _clean_json_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_clean_json_value(item) for item in value]
    return value


def _clean_row(row: dict) -> dict:
    return {key: _clean_json_value(value) for key, value in row.items()}


def _read_data_rows(file_path: Path) -> list[dict]:
    suffix = file_path.suffix.lower()
    rows = []

    if suffix == ".json":
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        data_rows = data if isinstance(data, list) else [data]
        rows.extend(_clean_row(row) if isinstance(row, dict) else {"value": _clean_json_value(row)} for row in data_rows)
    elif suffix == ".jsonl":
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                row = json.loads(line)
                rows.append(_clean_row(row) if isinstance(row, dict) else {"value": _clean_json_value(row)})
    elif suffix == ".csv":
        with open(file_path, "r", encoding="utf-8-sig", newline="") as f:
            rows.extend(_clean_row(dict(row)) for row in csv.DictReader(f))
    elif suffix in {".xlsx", ".xls"}:
        import pandas as pd

        workbook = pd.read_excel(file_path, sheet_name=None)
        for sheet_name, df in workbook.items():
            sheet_rows = df.where(pd.notnull(df), None).to_dict(orient="records")
            for row in sheet_rows:
                row.setdefault("_sheet", sheet_name)
                rows.append(_clean_row(row))

    return rows


def _first_value(row: dict, keys: tuple[str, ...]) -> str:
    for key in keys:
        value = row.get(key)
        if value not in (None, ""):
            return str(value)
    return ""


def _content_id(row: dict) -> str:
    return _first_value(row, CONTENT_ID_KEYS)


def _comment_content_id(row: dict) -> str:
    direct = _first_value(row, CONTENT_ID_KEYS[:-1])
    if direct:
        return direct
    for key, value in row.items():
        key_lower = str(key).lower()
        if key_lower.endswith("_id") and key_lower not in {"comment_id", "parent_comment_id", "user_id", "sec_uid"}:
            if value not in (None, ""):
                return str(value)
    return ""


def _shape_content(row: dict, source: dict) -> dict:
    content_id = _content_id(row)
    return {
        "id": content_id,
        "title": _first_value(row, TITLE_KEYS) or content_id or source["name"],
        "author": _first_value(row, AUTHOR_KEYS),
        "created_at": _first_value(row, TIME_KEYS),
        "url": _first_value(row, URL_KEYS),
        "platform": source["platform"],
        "task_id": source["task_id"],
        "source_file": source["path"],
        "raw": row,
    }


def _shape_comment(row: dict, source: dict) -> dict:
    return {
        "id": _first_value(row, ("comment_id", "id", "cid")),
        "content_id": _comment_content_id(row),
        "parent_comment_id": _first_value(row, ("parent_comment_id", "reply_id", "root_comment_id")),
        "text": _first_value(row, ("content", "text", "comment_text", "message")),
        "author": _first_value(row, AUTHOR_KEYS),
        "like_count": row.get("like_count") or row.get("liked_count") or row.get("digg_count") or "",
        "created_at": _first_value(row, TIME_KEYS),
        "platform": source["platform"],
        "task_id": source["task_id"],
        "source_file": source["path"],
        "raw": row,
    }


def _shape_dataset_row(row: dict, source: dict, dataset_type: str) -> dict:
    return {
        "id": _content_id(row) or _first_value(row, ("user_id", "comment_id", "id")),
        "title": _first_value(row, TITLE_KEYS) or _first_value(row, AUTHOR_KEYS) or source["name"],
        "dataset_type": dataset_type,
        "platform": source["platform"],
        "task_id": source["task_id"],
        "source_file": source["path"],
        "raw": row,
    }


def _rows_with_source(files: list[Path]) -> list[dict]:
    rows = []
    for file_path in files:
        info = get_file_info(file_path)
        for row in _read_data_rows(file_path):
            rows.append(
                {
                    "_source_file": info["path"],
                    "_source_type": info["type"],
                    "_platform": info["platform"],
                    "_task_id": info["task_id"],
                    **row,
                }
            )
    return rows


def _result_files_for(platform: Optional[str], task_id: Optional[str]) -> list[Path]:
    return iter_supported_files(platform=platform, task_id=task_id)


@router.get("/result-set")
async def get_result_set(
    platform: Optional[str] = None,
    task_id: Optional[str] = None,
    limit: int = 500,
):
    """Return a task-oriented result set grouped by contents, comments, and resources."""
    limit = max(1, min(limit, 2000))
    files = _result_files_for(platform, task_id)
    manifest = _task_manifest(task_id)
    contents_by_id: dict[str, dict] = {}
    comments = []
    datasets: dict[str, list[dict]] = {}
    resources = []
    source_files = []

    for file_path in files:
        try:
            info = get_file_info(file_path)
        except Exception:
            continue

        source_files.append(info)
        if info["kind"] in {"image", "video"}:
            resource = {
                **info,
                "content_id": info.get("resource_group") or "",
                "download_url": f"/api/data/download/{str(info['path']).replace(os.sep, '/')}",
            }
            resources.append(resource)
            continue

        if info["kind"] != "data":
            continue

        dataset_type = info.get("dataset_type") or "data"
        try:
            rows = _read_data_rows(file_path)
        except Exception:
            rows = []

        if info["type"] in {"xlsx", "xls"}:
            for row in rows:
                row_dataset_type = normalize_dataset_type(str(row.get("_sheet") or dataset_type))
                if row_dataset_type in CONTENT_DATASETS:
                    shaped = _shape_content(row, info)
                    content_id = shaped["id"] or f"{info['path']}#{len(contents_by_id)}"
                    existing = contents_by_id.get(content_id)
                    if existing:
                        existing["raw"] = {**existing["raw"], **shaped["raw"]}
                    else:
                        shaped["id"] = content_id
                        contents_by_id[content_id] = shaped
                elif row_dataset_type == "comments":
                    comments.append(_shape_comment(row, info))
                else:
                    datasets.setdefault(row_dataset_type, []).append(
                        _shape_dataset_row(row, info, row_dataset_type)
                    )
        elif dataset_type in CONTENT_DATASETS:
            for row in rows:
                shaped = _shape_content(row, info)
                content_id = shaped["id"] or f"{info['path']}#{len(contents_by_id)}"
                existing = contents_by_id.get(content_id)
                if existing:
                    existing["raw"] = {**existing["raw"], **shaped["raw"]}
                else:
                    shaped["id"] = content_id
                    contents_by_id[content_id] = shaped
        elif dataset_type == "comments":
            comments.extend(_shape_comment(row, info) for row in rows)
        else:
            datasets.setdefault(dataset_type, []).extend(
                _shape_dataset_row(row, info, dataset_type) for row in rows
            )

    for resource in resources:
        content_id = resource.get("content_id")
        if content_id and content_id not in contents_by_id:
            contents_by_id[content_id] = {
                "id": content_id,
                "title": f"资源 {content_id}",
                "author": "",
                "created_at": "",
                "url": "",
                "platform": resource.get("platform"),
                "task_id": resource.get("task_id"),
                "source_file": resource.get("path"),
                "raw": {},
            }

    resources_by_content: dict[str, list[dict]] = {}
    for resource in resources:
        content_id = resource.get("content_id") or ""
        if content_id:
            resources_by_content.setdefault(content_id, []).append(resource)

    comments_by_content: dict[str, list[dict]] = {}
    unmatched_comments = 0
    for comment in comments:
        content_id = comment.get("content_id") or ""
        if content_id:
            comments_by_content.setdefault(content_id, []).append(comment)
        else:
            unmatched_comments += 1

    contents = list(contents_by_id.values())
    contents.sort(key=lambda item: str(item.get("created_at") or ""), reverse=True)
    for content in contents:
        content_id = content["id"]
        content_resources = resources_by_content.get(content_id, [])
        content_comments = comments_by_content.get(content_id, [])
        content["comment_count_actual"] = len(content_comments)
        content["resource_count"] = len(content_resources)
        content["image_count"] = len([item for item in content_resources if item.get("kind") == "image"])
        content["video_count"] = len([item for item in content_resources if item.get("kind") == "video"])
        content["resources"] = content_resources[:24]
        content["comments"] = content_comments[:20]

    return {
        "summary": {
            "contents": len(contents),
            "comments": len(comments),
            "resources": len(resources),
            "files": len(source_files),
            "unmatched_comments": unmatched_comments,
        },
        "contents": contents[:limit],
        "comments": comments[:limit],
        "resources": resources[:limit],
        "resources_by_content": {key: value[:limit] for key, value in resources_by_content.items()},
        "comments_by_content": {key: value[:limit] for key, value in comments_by_content.items()},
        "datasets": {key: value[:limit] for key, value in datasets.items()},
        "files": source_files,
        "manifest": manifest,
    }


def _csv_columns(rows: list[dict]) -> list[str]:
    columns = []
    seen = set()
    for row in rows:
        for key in row.keys():
            if key not in seen:
                seen.add(key)
                columns.append(key)
    return columns


def _sheet_name(name: str, used: set[str]) -> str:
    base = re.sub(r"[\[\]\*\?\/\\:]+", "_", Path(name).stem)[:28] or "sheet"
    candidate = base
    index = 1
    while candidate in used:
        suffix = f"_{index}"
        candidate = f"{base[:31 - len(suffix)]}{suffix}"
        index += 1
    used.add(candidate)
    return candidate


@router.get("/export")
async def export_data_files(
    platform: Optional[str] = None,
    task_id: Optional[str] = None,
    export_format: str = "xlsx",
):
    """Export current result data as Excel, CSV, JSON, or JSONL."""
    fmt = export_format.lower()
    if fmt == "excel":
        fmt = "xlsx"
    if fmt not in {"xlsx", "csv", "json", "jsonl"}:
        raise HTTPException(status_code=400, detail="Unsupported export format")

    data_files = [
        file_path
        for file_path in iter_supported_files(platform=platform, file_kind="data", task_id=task_id)
        if file_path.suffix.lower() in DATA_EXTENSIONS
    ]
    if not data_files:
        raise HTTPException(status_code=404, detail="没有可导出的数据文件")

    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    name_part = task_id or platform or "all"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"mediacrawler_{_safe_export_name(name_part)}_{timestamp}.{fmt}"
    output_path = EXPORT_DIR / filename

    if fmt == "xlsx":
        import pandas as pd

        used_sheets = set()
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            wrote_sheet = False
            for file_path in data_files:
                rows = _read_data_rows(file_path)
                if not rows:
                    continue
                dataframe = pd.DataFrame(rows).applymap(_serializable_cell)
                dataframe.to_excel(writer, sheet_name=_sheet_name(file_path.name, used_sheets), index=False)
                wrote_sheet = True
            if not wrote_sheet:
                pd.DataFrame([{"提示": "当前任务没有可导出的表格数据"}]).to_excel(writer, sheet_name="empty", index=False)
        media_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    else:
        rows = _rows_with_source(data_files)
        if fmt == "csv":
            columns = _csv_columns(rows)
            with open(output_path, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                writer.writeheader()
                for row in rows:
                    writer.writerow({key: _serializable_cell(row.get(key, "")) for key in columns})
            media_type = "text/csv"
        elif fmt == "jsonl":
            with open(output_path, "w", encoding="utf-8") as f:
                for row in rows:
                    f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
            media_type = "application/x-ndjson"
        else:
            payload = {
                "exported_at": datetime.now().isoformat(timespec="seconds"),
                "platform": platform,
                "task_id": task_id,
                "files": [get_file_info(file_path) for file_path in data_files],
                "rows": rows,
            }
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=2, default=str)
            media_type = "application/json"

    return FileResponse(path=output_path, filename=filename, media_type=media_type)


@router.get("/files/{file_path:path}")
async def get_file_content(file_path: str, preview: bool = True, limit: int = 100):
    """Get file content or preview"""
    full_path = DATA_DIR / file_path

    if not full_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    if not full_path.is_file():
        raise HTTPException(status_code=400, detail="Not a file")

    # Security check: ensure within DATA_DIR
    try:
        full_path.resolve().relative_to(DATA_DIR.resolve())
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")

    if preview:
        kind = get_file_kind(full_path)
        if kind in {"image", "video"}:
            return {"data": [], "total": 1, "media": get_file_info(full_path)}

        # Return preview data
        try:
            if full_path.suffix == ".json":
                with open(full_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return {"data": data[:limit], "total": len(data)}
                    return {"data": data, "total": 1}
            elif full_path.suffix == ".jsonl":
                rows = []
                total = 0
                with open(full_path, "r", encoding="utf-8") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        total += 1
                        if len(rows) < limit:
                            rows.append(json.loads(line))
                return {"data": rows, "total": total}
            elif full_path.suffix == ".csv":
                import csv
                with open(full_path, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    rows = []
                    for i, row in enumerate(reader):
                        if i >= limit:
                            break
                        rows.append(row)
                    # Re-read to get total count
                    f.seek(0)
                    total = sum(1 for _ in f) - 1
                    return {"data": rows, "total": total}
            elif full_path.suffix.lower() in (".xlsx", ".xls"):
                return {
                    "data": [],
                    "total": 0,
                    "download_only": True,
                    "message": "Excel 文件请下载后打开。",
                }
            else:
                raise HTTPException(status_code=400, detail="Unsupported file type for preview")
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Invalid JSON file")
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        # Return file download
        return FileResponse(
            path=full_path,
            filename=full_path.name,
            media_type="application/octet-stream"
        )


@router.get("/download/{file_path:path}")
async def download_file(file_path: str):
    """Download file"""
    full_path = DATA_DIR / file_path

    if not full_path.exists():
        raise HTTPException(status_code=404, detail="File not found")

    if not full_path.is_file():
        raise HTTPException(status_code=400, detail="Not a file")

    # Security check
    try:
        full_path.resolve().relative_to(DATA_DIR.resolve())
    except ValueError:
        raise HTTPException(status_code=403, detail="Access denied")

    media_type = mimetypes.guess_type(full_path.name)[0] or "application/octet-stream"
    return FileResponse(
        path=full_path,
        filename=full_path.name,
        media_type=media_type
    )


@router.get("/stats")
async def get_data_stats():
    """Get data statistics"""
    if not DATA_DIR.exists():
        return {
            "total_files": 0,
            "total_size": 0,
            "data_root": str(DATA_DIR.resolve()),
            "by_platform": {},
            "by_type": {},
            "by_kind": {},
        }

    stats = {
        "total_files": 0,
        "total_size": 0,
        "data_root": str(DATA_DIR.resolve()),
        "by_platform": {},
        "by_type": {},
        "by_kind": {},
    }

    for root, dirs, filenames in os.walk(DATA_DIR):
        root_path = Path(root)
        for filename in filenames:
            file_path = root_path / filename
            if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
                continue

            try:
                stat = file_path.stat()
                stats["total_files"] += 1
                stats["total_size"] += stat.st_size

                # Statistics by type
                file_type = file_path.suffix[1:].lower()
                stats["by_type"][file_type] = stats["by_type"].get(file_type, 0) + 1
                file_kind = get_file_kind(file_path)
                stats["by_kind"][file_kind] = stats["by_kind"].get(file_kind, 0) + 1

                # Statistics by platform (inferred from path)
                rel_path = str(file_path.relative_to(DATA_DIR))
                platform = detect_platform(rel_path)
                if platform:
                    stats["by_platform"][platform] = stats["by_platform"].get(platform, 0) + 1
            except Exception:
                continue

    return stats
