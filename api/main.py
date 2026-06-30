# -*- coding: utf-8 -*-
# Copyright (c) 2025 relakkes@gmail.com
#
# This file is part of MediaCrawler project.
# Repository: https://github.com/NanmiCoder/MediaCrawler/blob/main/api/main.py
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

"""
MediaCrawler WebUI API Server
Start command: uvicorn api.main:app --port 8080 --reload
Or: python -m api.main
"""
import asyncio
import os
import sys
import subprocess
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from .routers import crawler_router, data_router, websocket_router

app = FastAPI(
    title="MediaCrawler WebUI API",
    description="API for controlling MediaCrawler from WebUI",
    version="1.0.0"
)

# Get webui static files directory
WEBUI_DIR = os.path.join(os.path.dirname(__file__), "webui")

# CORS configuration - allow frontend dev server access
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite dev server
        "http://localhost:3000",  # Backup port
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(crawler_router, prefix="/api")
app.include_router(data_router, prefix="/api")
app.include_router(websocket_router, prefix="/api")


@app.get("/")
async def serve_frontend():
    """Return frontend page"""
    index_path = os.path.join(WEBUI_DIR, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "message": "MediaCrawler WebUI API",
        "version": "1.0.0",
        "docs": "/docs",
        "note": "WebUI not found, please build it first: cd webui && npm run build"
    }


@app.get("/api/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/env/check")
async def check_environment():
    """Check if MediaCrawler environment is configured correctly"""
    try:
        # Run the same Python entrypoint used by the WebUI task runner.
        if sys.platform == "win32":
            loop = asyncio.get_running_loop()
            process = await loop.run_in_executor(
                None,
                lambda: subprocess.run(
                    ["uv", "run", "python", "main.py", "--help"],
                    capture_output=True,
                    timeout=30.0,
                    cwd="."
                )
            )
            stdout, stderr = process.stdout, process.stderr  # bytes
        else:
            process = await asyncio.create_subprocess_exec(
                "uv", "run", "python", "main.py", "--help",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd="."  # Project root directory
            )
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=30.0  # 30 seconds timeout
            )
        if process.returncode == 0:
            return {
                "success": True,
                "message": "MediaCrawler environment configured correctly",
                "output": stdout.decode("utf-8", errors="ignore")[:500]  # Truncate to first 500 characters
            }
        else:
            error_msg = stderr.decode("utf-8", errors="ignore") or stdout.decode("utf-8", errors="ignore")
            return {
                "success": False,
                "message": "Environment check failed",
                "error": error_msg[:500]
            }
    except asyncio.TimeoutError:
        return {
            "success": False,
            "message": "Environment check timeout",
            "error": "Command execution exceeded 30 seconds"
        }
    except FileNotFoundError:
        return {
            "success": False,
            "message": "uv command not found",
            "error": "Please ensure uv is installed and configured in system PATH"
        }
    except Exception as e:
        return {
            "success": False,
            "message": "Environment check error",
            "error": f"{type(e).__name__}: {str(e) or 'Unknown'}"
        }


@app.get("/api/config/platforms")
async def get_platforms():
    """Get list of supported platforms"""
    return {
        "platforms": [
            {"value": "xhs", "label": "Xiaohongshu", "icon": "book-open"},
            {"value": "dy", "label": "Douyin", "icon": "music"},
            {"value": "ks", "label": "Kuaishou", "icon": "video"},
            {"value": "bili", "label": "Bilibili", "icon": "tv"},
            {"value": "wb", "label": "Weibo", "icon": "message-circle"},
            {"value": "tieba", "label": "Baidu Tieba", "icon": "messages-square"},
            {"value": "zhihu", "label": "Zhihu", "icon": "help-circle"},
        ]
    }


@app.get("/api/config/options")
async def get_config_options():
    """Get all configuration options"""
    return {
        "login_types": [
            {"value": "qrcode", "label": "QR Code Login"},
            {"value": "cookie", "label": "Cookie Login"},
            {"value": "phone", "label": "Phone Login"},
        ],
        "crawler_types": [
            {"value": "search", "label": "Search Mode"},
            {"value": "detail", "label": "Detail Mode"},
            {"value": "creator", "label": "Creator Mode"},
        ],
        "save_options": [
            {"value": "jsonl", "label": "JSONL File"},
            {"value": "json", "label": "JSON File"},
            {"value": "csv", "label": "CSV File"},
            {"value": "excel", "label": "Excel File"},
            {"value": "sqlite", "label": "SQLite Database"},
            {"value": "db", "label": "MySQL Database"},
            {"value": "mongodb", "label": "MongoDB Database"},
            {"value": "postgres", "label": "PostgreSQL Database"},
        ],
        "proxy_providers": [
            {"value": "kuaidaili", "label": "KuaiDaili"},
            {"value": "wandouhttp", "label": "Wandou HTTP"},
            {"value": "static", "label": "Static Proxy"},
        ],
        "platform_capabilities": {
            "xhs": {
                "content": ["笔记详情", "图文笔记", "视频笔记", "创作者主页"],
                "comments": True,
                "sub_comments": True,
                "media_download": ["图片", "视频"],
                "special_options": ["搜索排序", "国际版 RedNote"],
            },
            "dy": {
                "content": ["视频", "图集", "创作者主页视频"],
                "comments": True,
                "sub_comments": True,
                "media_download": ["图片", "视频"],
                "special_options": ["发布时间筛选"],
            },
            "ks": {
                "content": ["视频", "创作者主页视频"],
                "comments": True,
                "sub_comments": True,
                "media_download": [],
                "special_options": [],
            },
            "bili": {
                "content": ["视频", "UP 主视频", "UP 主资料", "粉丝/关注/动态"],
                "comments": True,
                "sub_comments": True,
                "media_download": ["视频"],
                "special_options": ["搜索时间范围", "每日上限", "视频清晰度", "UP 主资料模式"],
            },
            "wb": {
                "content": ["微博", "视频类搜索结果", "用户主页"],
                "comments": True,
                "sub_comments": False,
                "media_download": ["图片"],
                "special_options": ["搜索类型", "长文全文"],
            },
            "tieba": {
                "content": ["帖子", "指定贴吧帖子", "用户主页帖子"],
                "comments": True,
                "sub_comments": True,
                "media_download": [],
                "special_options": ["贴吧名称"],
            },
            "zhihu": {
                "content": ["回答", "文章", "视频信息", "创作者资料"],
                "comments": True,
                "sub_comments": True,
                "media_download": [],
                "special_options": [],
            },
        },
        "xhs_sort_types": [
            {"value": "general", "label": "综合排序"},
            {"value": "popularity_descending", "label": "最热优先"},
            {"value": "time_descending", "label": "最新发布"},
        ],
        "douyin_publish_times": [
            {"value": 0, "label": "不限时间"},
            {"value": 1, "label": "一天内"},
            {"value": 7, "label": "一周内"},
            {"value": 180, "label": "半年内"},
        ],
        "weibo_search_types": [
            {"value": "default", "label": "综合"},
            {"value": "real_time", "label": "实时"},
            {"value": "popular", "label": "热门"},
            {"value": "video", "label": "视频"},
        ],
        "bili_search_modes": [
            {"value": "normal", "label": "普通搜索"},
            {"value": "all_in_time_range", "label": "时间范围搜索"},
            {"value": "daily_limit_in_time_range", "label": "按日限额搜索"},
        ],
        "bili_quality_options": [
            {"value": 16, "label": "360p"},
            {"value": 32, "label": "480p"},
            {"value": 64, "label": "720p"},
            {"value": 80, "label": "1080p"},
            {"value": 112, "label": "1080p 高码率"},
            {"value": 116, "label": "1080p60"},
            {"value": 120, "label": "4K"},
        ],
    }


# Mount static resources - must be placed after all routes
if os.path.exists(WEBUI_DIR):
    assets_dir = os.path.join(WEBUI_DIR, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
    # Mount logos directory
    logos_dir = os.path.join(WEBUI_DIR, "logos")
    if os.path.exists(logos_dir):
        app.mount("/logos", StaticFiles(directory=logos_dir), name="logos")
    # Mount other static files (e.g., vite.svg)
    app.mount("/static", StaticFiles(directory=WEBUI_DIR), name="webui-static")


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
