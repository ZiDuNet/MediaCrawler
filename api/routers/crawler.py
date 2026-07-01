# -*- coding: utf-8 -*-
# Copyright (c) 2025 relakkes@gmail.com
#
# This file is part of MediaCrawler project.
# Repository: https://github.com/NanmiCoder/MediaCrawler/blob/main/api/routers/crawler.py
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

import asyncio
import json
import os
import shutil
import subprocess
import sys
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, inspect
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import create_async_engine
from motor.motor_asyncio import AsyncIOMotorClient

from ..schemas import CrawlerStartRequest, CrawlerStatusResponse, DatabaseInitRequest
from ..services import crawler_manager
from database.models import Base

router = APIRouter(prefix="/crawler", tags=["crawler"])
PROJECT_ROOT = Path(__file__).parent.parent.parent
TASKS_FILE = PROJECT_ROOT / "runtime_logs" / "webui_tasks.json"
TASK_OUTPUT_ROOT = PROJECT_ROOT / "data" / "tasks"


class CrawlerSettingsRequest(BaseModel):
    max_parallel_tasks: int = Field(default=3, ge=1, le=20)


def _database_env(request: DatabaseInitRequest | CrawlerStartRequest) -> dict[str, str]:
    return {
        "MYSQL_DB_HOST": request.mysql_host,
        "MYSQL_DB_PORT": str(request.mysql_port),
        "MYSQL_DB_USER": request.mysql_user,
        "MYSQL_DB_PWD": request.mysql_password,
        "MYSQL_DB_NAME": request.mysql_database,
        "POSTGRES_DB_HOST": request.postgres_host,
        "POSTGRES_DB_PORT": str(request.postgres_port),
        "POSTGRES_DB_USER": request.postgres_user,
        "POSTGRES_DB_PWD": request.postgres_password,
        "POSTGRES_DB_NAME": request.postgres_database,
        "MONGODB_HOST": request.mongodb_host,
        "MONGODB_PORT": str(request.mongodb_port),
        "MONGODB_USER": request.mongodb_user,
        "MONGODB_PWD": request.mongodb_password,
        "MONGODB_DB_NAME": request.mongodb_database,
    }


def _load_tasks() -> list[dict]:
    if not TASKS_FILE.exists():
        return []
    try:
        return json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []


def _save_tasks(tasks: list[dict]) -> None:
    TASKS_FILE.parent.mkdir(parents=True, exist_ok=True)
    TASKS_FILE.write_text(
        json.dumps(tasks, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def _task_payload(task: dict) -> CrawlerStartRequest:
    payload = task.get("payload") or task
    return CrawlerStartRequest(**payload)


def _current_task_status(task: dict) -> dict:
    status = crawler_manager.get_run_status(task.get("id", ""))
    if not status:
        return task

    merged = {**task}
    merged["run_status"] = status.get("status")
    merged["started_at"] = status.get("started_at")
    merged["finished_at"] = status.get("finished_at")
    merged["elapsed_seconds"] = status.get("elapsed_seconds")
    merged["last_log"] = status.get("last_log")
    merged["error_message"] = status.get("error_message")
    return merged


def _summarize_payload(payload: CrawlerStartRequest) -> dict:
    return {
        "comments": payload.enable_comments,
        "sub_comments": payload.enable_sub_comments,
        "media": payload.enable_media,
        "wordcloud": payload.enable_wordcloud,
        "save_option": payload.save_option.value,
        "result_run_mode": payload.result_run_mode.value,
        "proxy_enabled": payload.enable_ip_proxy,
        "proxy_provider": payload.ip_proxy_provider_name.value,
    }


def _platform_result_tables(platform: str, save_option: str) -> list[str]:
    if save_option == "mongodb":
        prefix = {
            "xhs": "xhs",
            "dy": "douyin",
            "ks": "kuaishou",
            "bili": "bilibili",
            "wb": "weibo",
            "tieba": "tieba",
            "zhihu": "zhihu",
        }.get(platform, platform)
        return [f"{prefix}_contents", f"{prefix}_comments", f"{prefix}_creators"]
    return {
        "xhs": ["xhs_note", "xhs_note_comment", "xhs_creator"],
        "dy": ["douyin_aweme", "douyin_aweme_comment", "dy_creator"],
        "ks": ["kuaishou_video", "kuaishou_video_comment"],
        "bili": [
            "bilibili_video",
            "bilibili_video_comment",
            "bilibili_up_info",
            "bilibili_contact_info",
            "bilibili_up_dynamic",
        ],
        "wb": ["weibo_note", "weibo_note_comment", "weibo_creator"],
        "tieba": ["tieba_note", "tieba_comment", "tieba_creator"],
        "zhihu": ["zhihu_content", "zhihu_comment", "zhihu_creator"],
    }.get(platform, [])


def _database_target(request: CrawlerStartRequest) -> dict:
    if request.save_option.value == "db":
        return {
            "type": "mysql",
            "host": request.mysql_host,
            "port": request.mysql_port,
            "database": request.mysql_database,
        }
    if request.save_option.value == "postgres":
        return {
            "type": "postgres",
            "host": request.postgres_host,
            "port": request.postgres_port,
            "database": request.postgres_database,
        }
    if request.save_option.value == "mongodb":
        return {
            "type": "mongodb",
            "host": request.mongodb_host,
            "port": request.mongodb_port,
            "database": request.mongodb_database,
        }
    return {}


def _with_task_output_path(request: CrawlerStartRequest, task_id: str) -> CrawlerStartRequest:
    output_root = Path(request.save_data_path) if request.save_data_path else TASK_OUTPUT_ROOT
    output_path = output_root if output_root.name == task_id else output_root / task_id
    return request.model_copy(update={"save_data_path": str(output_path)})


def _reset_task_output_if_needed(request: CrawlerStartRequest, task_id: str) -> None:
    if request.result_run_mode.value != "overwrite":
        return
    output_dir = Path(request.save_data_path) if request.save_data_path else TASK_OUTPUT_ROOT / task_id
    expected_root = Path(request.save_data_path).resolve() if request.save_data_path else (TASK_OUTPUT_ROOT / task_id).resolve()
    if output_dir.name != task_id:
        raise HTTPException(status_code=400, detail="覆盖模式只能清理任务专属目录")
    if output_dir.exists():
        resolved = output_dir.resolve()
        if resolved != expected_root or not output_dir.is_dir():
            raise HTTPException(status_code=400, detail="覆盖模式目录校验失败")
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)


def _sync_db_url(request: CrawlerStartRequest) -> URL:
    if request.save_option.value == "postgres":
        return URL.create(
            "postgresql+asyncpg",
            username=request.postgres_user,
            password=request.postgres_password,
            host=request.postgres_host,
            port=request.postgres_port,
            database=request.postgres_database,
        )
    return URL.create(
        "mysql+asyncmy",
        username=request.mysql_user,
        password=request.mysql_password,
        host=request.mysql_host,
        port=request.mysql_port,
        database=request.mysql_database,
    )


async def _delete_sql_task_rows(request: CrawlerStartRequest, task_id: str) -> None:
    engine = create_async_engine(_sync_db_url(request), pool_pre_ping=True)
    try:
        async with engine.begin() as conn:
            tables_with_task_id = await conn.run_sync(_existing_task_tables)
            for table in Base.metadata.sorted_tables:
                if table.name in tables_with_task_id:
                    await conn.execute(delete(table).where(table.c.task_id == task_id))
    finally:
        await engine.dispose()


def _existing_task_tables(sync_conn) -> set[str]:
    inspector = inspect(sync_conn)
    tables = set(inspector.get_table_names())
    result = set()
    for table in Base.metadata.sorted_tables:
        if table.name not in tables or "task_id" not in table.c:
            continue
        columns = {column["name"] for column in inspector.get_columns(table.name)}
        if "task_id" in columns:
            result.add(table.name)
    return result


async def _delete_mongo_task_rows(request: CrawlerStartRequest, task_id: str) -> None:
    auth = f"{request.mongodb_user}:{request.mongodb_password}@" if request.mongodb_user and request.mongodb_password else ""
    client = AsyncIOMotorClient(
        f"mongodb://{auth}{request.mongodb_host}:{request.mongodb_port}/",
        serverSelectionTimeoutMS=5000,
    )
    try:
        await client.server_info()
        db = client[request.mongodb_database]
        for collection_name in await db.list_collection_names():
            await db[collection_name].delete_many({"task_id": task_id})
    finally:
        client.close()


async def _reset_external_db_if_needed(request: CrawlerStartRequest, task_id: str) -> None:
    if request.result_run_mode.value != "overwrite":
        return
    try:
        if request.save_option.value in {"db", "postgres"}:
            await _delete_sql_task_rows(request, task_id)
        elif request.save_option.value == "mongodb":
            await _delete_mongo_task_rows(request, task_id)
    except Exception:
        # First-time database runs may not have a database or task_id columns yet.
        # main.py initializes the schema before crawling, so the run can continue.
        return


def _write_task_manifest(task_id: str, record: dict, request: CrawlerStartRequest) -> None:
    output_dir = Path(request.save_data_path) if request.save_data_path else TASK_OUTPUT_ROOT / task_id
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "schema": "mediacrawler.webui.task_result.v1",
        "task_id": task_id,
        "task_name": record.get("name"),
        "remark": record.get("remark"),
        "platform": record.get("platform"),
        "crawler_type": record.get("crawler_type"),
        "created_at": record.get("created_at"),
        "updated_at": datetime.now().isoformat(timespec="seconds"),
        "storage": {
            "output_format": request.save_option.value,
            "run_mode": request.result_run_mode.value,
            "output_dir": str(output_dir),
            "database_mode": request.save_option.value if request.save_option.value in {"db", "sqlite", "mongodb", "postgres"} else "",
            "sqlite_file": str(output_dir / "sqlite_tables.db") if request.save_option.value == "sqlite" else "",
            "database": _database_target(request),
            "tables": _platform_result_tables(request.platform.value, request.save_option.value),
            "task_filter": {"task_id": task_id},
        },
        "result_model": {
            "contents": "内容表按任务选择的格式产出；Excel 使用 Contents 工作表，JSON/CSV/JSONL 使用原项目文件命名",
            "comments": "评论表按内容 ID 关联；一级评论 parent_comment_id 通常为空或 0，二级评论 parent_comment_id 指向一级评论",
            "images": "images/<content_id>/*",
            "videos": "videos/<content_id>/*",
            "database": "选择数据库保存时使用本任务 payload 中的数据库连接配置",
        },
        "capture": _summarize_payload(request),
    }
    (output_dir / "task_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


@router.post("/start")
async def start_crawler(request: CrawlerStartRequest):
    """Start crawler task"""
    task_id = str(uuid.uuid4())
    request = _with_task_output_path(request, task_id)
    _reset_task_output_if_needed(request, task_id)
    await _reset_external_db_if_needed(request, task_id)
    now = datetime.now().isoformat(timespec="seconds")
    tasks = _load_tasks()
    task_record = {
        "id": task_id,
        "name": request.task_name or f"{request.platform.value} 临时采集任务",
        "remark": request.task_remark or "从工作台直接启动",
        "platform": request.platform.value,
        "crawler_type": request.crawler_type.value,
        "payload": request.model_dump(mode="json"),
        "summary": _summarize_payload(request),
        "run_status": "running",
        "created_at": now,
        "updated_at": now,
        "last_run_at": now,
    }
    _write_task_manifest(task_id, task_record, request)
    success = await crawler_manager.start(
        request,
        task_id=task_id,
        task_name=task_record["name"],
    )
    if not success:
        raise HTTPException(status_code=500, detail="Failed to start crawler")

    run_status = crawler_manager.get_run_status(task_id)
    if run_status:
        task_record["run_status"] = run_status.get("status", task_record["run_status"])
        task_record["started_at"] = run_status.get("started_at")
        task_record["finished_at"] = run_status.get("finished_at")
        task_record["elapsed_seconds"] = run_status.get("elapsed_seconds")
        task_record["last_log"] = run_status.get("last_log")

    tasks.insert(0, task_record)
    _save_tasks(tasks)
    return {"status": "ok", "message": "Crawler started successfully", "task": task_record}


@router.post("/tasks")
async def save_task(task: dict):
    """Save a reusable WebUI task."""
    payload = CrawlerStartRequest(**task.get("payload", {}))
    now = datetime.now().isoformat(timespec="seconds")
    tasks = _load_tasks()
    task_id = task.get("id") or str(uuid.uuid4())
    existing = next((item for item in tasks if item.get("id") == task_id), None)
    record = {
        "id": task_id,
        "name": task.get("name") or f"{payload.platform.value} 采集任务",
        "remark": task.get("remark", ""),
        "platform": payload.platform.value,
        "crawler_type": payload.crawler_type.value,
        "payload": payload.model_dump(mode="json"),
        "summary": _summarize_payload(payload),
        "run_status": existing.get("run_status", "saved") if existing else "saved",
        "created_at": existing.get("created_at") if existing else now,
        "updated_at": now,
        "last_run_at": existing.get("last_run_at") if existing else None,
        "started_at": existing.get("started_at") if existing else None,
        "finished_at": existing.get("finished_at") if existing else None,
        "elapsed_seconds": existing.get("elapsed_seconds") if existing else None,
        "last_log": existing.get("last_log") if existing else None,
        "error_message": existing.get("error_message") if existing else None,
    }
    if existing:
        tasks = [record if item.get("id") == task_id else item for item in tasks]
    else:
        tasks.insert(0, record)
    _save_tasks(tasks)
    return {"status": "ok", "task": record}


@router.get("/tasks")
async def list_tasks(platform: str | None = None):
    """List saved WebUI tasks."""
    stored_tasks = _load_tasks()
    tasks = [_current_task_status(task) for task in stored_tasks]
    if tasks != stored_tasks:
        _save_tasks(tasks)
    if platform:
        tasks = [task for task in tasks if task.get("platform") == platform]
    return {"tasks": tasks}


@router.get("/settings")
async def get_crawler_settings():
    """Get WebUI runner settings."""
    return {"max_parallel_tasks": crawler_manager.max_parallel_tasks}


@router.post("/settings")
async def save_crawler_settings(request: CrawlerSettingsRequest):
    """Update WebUI runner settings."""
    await crawler_manager.set_parallel_limit(request.max_parallel_tasks)
    return {"status": "ok", "max_parallel_tasks": crawler_manager.max_parallel_tasks}


@router.delete("/tasks/{task_id}")
async def delete_task(task_id: str):
    """Delete a saved WebUI task."""
    tasks = _load_tasks()
    next_tasks = [task for task in tasks if task.get("id") != task_id]
    if len(next_tasks) == len(tasks):
        raise HTTPException(status_code=404, detail="Task not found")
    _save_tasks(next_tasks)
    return {"status": "ok"}


@router.post("/tasks/{task_id}/run")
async def run_task(task_id: str):
    """Run a saved WebUI task."""
    tasks = _load_tasks()
    task = next((item for item in tasks if item.get("id") == task_id), None)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    request = _with_task_output_path(_task_payload(task), task_id)
    _reset_task_output_if_needed(request, task_id)
    await _reset_external_db_if_needed(request, task_id)
    _write_task_manifest(task_id, task, request)
    success = await crawler_manager.start(
        request,
        task_id=task_id,
        task_name=task.get("name", ""),
    )
    if not success:
        raise HTTPException(status_code=400, detail="Task is already queued or running")

    task["last_run_at"] = datetime.now().isoformat(timespec="seconds")
    run_status = crawler_manager.get_run_status(task_id) or {}
    task["run_status"] = run_status.get("status", "running")
    task["started_at"] = run_status.get("started_at") or task["last_run_at"]
    task["finished_at"] = run_status.get("finished_at")
    task["elapsed_seconds"] = run_status.get("elapsed_seconds")
    task["last_log"] = run_status.get("last_log") or "任务已开始"
    task["error_message"] = None
    _save_tasks(tasks)
    return {"status": "ok", "message": "Task started successfully"}


@router.post("/database/init")
async def init_database(request: DatabaseInitRequest):
    """Initialize database tables through the WebUI."""
    if request.db_type.value == "mongodb":
        return {
            "status": "ok",
            "message": "MongoDB 不需要预建表，采集时会自动创建集合。",
        }

    init_value = "mysql" if request.db_type.value == "mysql" else request.db_type.value
    cmd = ["uv", "run", "python", "main.py", "--init_db", init_value]
    env = {**os.environ, **_database_env(request), "PYTHONUNBUFFERED": "1"}

    try:
        if sys.platform == "win32":
            loop = asyncio.get_running_loop()
            process = await loop.run_in_executor(
                None,
                lambda: subprocess.run(
                    cmd,
                    capture_output=True,
                    timeout=60.0,
                    cwd=str(PROJECT_ROOT),
                    env=env,
                ),
            )
            stdout, stderr = process.stdout, process.stderr
        else:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=str(PROJECT_ROOT),
                env=env,
            )
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=60.0)
    except asyncio.TimeoutError:
        raise HTTPException(status_code=408, detail="初始化超时，请检查数据库连接")
    except FileNotFoundError:
        raise HTTPException(status_code=500, detail="未找到 uv 命令")

    output = (stdout or b"").decode("utf-8", errors="ignore")
    error = (stderr or b"").decode("utf-8", errors="ignore")
    if process.returncode != 0:
        raise HTTPException(status_code=500, detail=(error or output or "初始化失败")[:1000])

    return {
        "status": "ok",
        "message": "数据库和表已初始化完成",
        "output": output[:1000],
    }


@router.post("/stop")
async def stop_crawler(task_id: str | None = None):
    """Stop crawler task"""
    success = await crawler_manager.stop(task_id=task_id)
    if not success:
        raise HTTPException(status_code=400, detail="No crawler is running")

    return {"status": "ok", "message": "Crawler stopped successfully"}


@router.get("/status", response_model=CrawlerStatusResponse)
async def get_crawler_status():
    """Get crawler status"""
    return crawler_manager.get_status()


@router.get("/logs")
async def get_logs(limit: int = 100, task_id: str | None = None):
    """Get recent logs"""
    logs = crawler_manager.get_logs(task_id=task_id, limit=limit)
    return {"logs": [log.model_dump() for log in logs]}
