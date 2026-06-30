# -*- coding: utf-8 -*-
# Copyright (c) 2025 relakkes@gmail.com
#
# This file is part of MediaCrawler project.
# Repository: https://github.com/NanmiCoder/MediaCrawler/blob/main/api/schemas/crawler.py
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

from enum import Enum
from typing import Optional, Literal
from pydantic import BaseModel, Field


MAX_API_LIMIT_COUNT = 10000


class PlatformEnum(str, Enum):
    """Supported media platforms"""
    XHS = "xhs"
    DOUYIN = "dy"
    KUAISHOU = "ks"
    BILIBILI = "bili"
    WEIBO = "wb"
    TIEBA = "tieba"
    ZHIHU = "zhihu"


class LoginTypeEnum(str, Enum):
    """Login method"""
    QRCODE = "qrcode"
    PHONE = "phone"
    COOKIE = "cookie"


class CrawlerTypeEnum(str, Enum):
    """Crawler type"""
    SEARCH = "search"
    DETAIL = "detail"
    CREATOR = "creator"


class SaveDataOptionEnum(str, Enum):
    """Data save option"""
    CSV = "csv"
    DB = "db"
    JSON = "json"
    JSONL = "jsonl"
    SQLITE = "sqlite"
    MONGODB = "mongodb"
    EXCEL = "excel"
    POSTGRES = "postgres"


class ResultRunModeEnum(str, Enum):
    """How to handle existing results when a saved task runs again"""
    INCREMENTAL = "incremental"
    OVERWRITE = "overwrite"


class DatabaseTypeEnum(str, Enum):
    """Database initialization option"""
    SQLITE = "sqlite"
    MYSQL = "mysql"
    POSTGRES = "postgres"
    MONGODB = "mongodb"


class ProxyProviderEnum(str, Enum):
    """Proxy provider"""
    KUAI_DAILI = "kuaidaili"
    WANDOU_HTTP = "wandouhttp"
    STATIC = "static"


class XhsSortTypeEnum(str, Enum):
    """Xiaohongshu search sort type"""
    GENERAL = "general"
    MOST_POPULAR = "popularity_descending"
    LATEST = "time_descending"


class DouyinPublishTimeEnum(int, Enum):
    """Douyin publish time filter"""
    UNLIMITED = 0
    ONE_DAY = 1
    ONE_WEEK = 7
    SIX_MONTH = 180


class WeiboSearchTypeEnum(str, Enum):
    """Weibo search type"""
    DEFAULT = "default"
    REAL_TIME = "real_time"
    POPULAR = "popular"
    VIDEO = "video"


class BiliSearchModeEnum(str, Enum):
    """Bilibili search mode"""
    NORMAL = "normal"
    ALL_IN_TIME_RANGE = "all_in_time_range"
    DAILY_LIMIT_IN_TIME_RANGE = "daily_limit_in_time_range"


class CrawlerStartRequest(BaseModel):
    """Crawler start request"""
    platform: PlatformEnum
    task_name: str = ""
    task_remark: str = ""
    login_type: LoginTypeEnum = LoginTypeEnum.QRCODE
    crawler_type: CrawlerTypeEnum = CrawlerTypeEnum.SEARCH
    keywords: str = ""  # Keywords for search mode
    specified_ids: str = ""  # Post/video ID list for detail mode, comma-separated
    creator_ids: str = ""  # Creator ID list for creator mode, comma-separated
    start_page: int = 1
    enable_comments: bool = True
    enable_sub_comments: bool = False
    enable_media: bool = False
    enable_wordcloud: bool = False
    save_option: SaveDataOptionEnum = SaveDataOptionEnum.JSONL
    save_data_path: str = ""
    result_run_mode: ResultRunModeEnum = ResultRunModeEnum.INCREMENTAL
    cookies: str = ""
    headless: bool = False
    enable_cdp_mode: bool = True
    cdp_connect_existing: bool = True
    save_login_state: bool = True
    xhs_international: bool = False
    disable_ssl_verify: bool = False
    enable_ip_proxy: bool = False
    ip_proxy_pool_count: int = Field(default=2, ge=1, le=100)
    ip_proxy_provider_name: ProxyProviderEnum = ProxyProviderEnum.KUAI_DAILI
    static_proxy_url: str = ""
    kdl_secret_id: str = ""
    kdl_signature: str = ""
    kdl_user_name: str = ""
    kdl_user_pwd: str = ""
    wandou_app_key: str = ""
    max_notes_count: Optional[int] = Field(default=None, ge=1, le=MAX_API_LIMIT_COUNT)
    max_comments_count: Optional[int] = Field(default=None, ge=1, le=MAX_API_LIMIT_COUNT)
    max_concurrency_num: int = Field(default=1, ge=1, le=100)
    sleep_seconds: int = Field(default=2, ge=0, le=3600)
    xhs_sort_type: XhsSortTypeEnum = XhsSortTypeEnum.MOST_POPULAR
    douyin_publish_time: DouyinPublishTimeEnum = DouyinPublishTimeEnum.UNLIMITED
    weibo_search_type: WeiboSearchTypeEnum = WeiboSearchTypeEnum.DEFAULT
    enable_weibo_full_text: bool = True
    tieba_names: str = ""
    bili_search_mode: BiliSearchModeEnum = BiliSearchModeEnum.NORMAL
    bili_start_day: str = Field(default="2024-01-01", pattern=r"^\d{4}-\d{2}-\d{2}$")
    bili_end_day: str = Field(default="2024-01-01", pattern=r"^\d{4}-\d{2}-\d{2}$")
    bili_max_notes_per_day: int = Field(default=1, ge=1, le=MAX_API_LIMIT_COUNT)
    bili_qn: int = Field(default=80, ge=16, le=120)
    bili_creator_mode: bool = True
    bili_start_contacts_page: int = Field(default=1, ge=1, le=MAX_API_LIMIT_COUNT)
    bili_max_contacts_count: int = Field(default=100, ge=1, le=MAX_API_LIMIT_COUNT)
    bili_max_dynamics_count: int = Field(default=50, ge=1, le=MAX_API_LIMIT_COUNT)
    mysql_host: str = "localhost"
    mysql_port: int = Field(default=3306, ge=1, le=65535)
    mysql_user: str = "root"
    mysql_password: str = "123456"
    mysql_database: str = "media_crawler"
    postgres_host: str = "localhost"
    postgres_port: int = Field(default=5432, ge=1, le=65535)
    postgres_user: str = "postgres"
    postgres_password: str = "123456"
    postgres_database: str = "media_crawler"
    mongodb_host: str = "localhost"
    mongodb_port: int = Field(default=27017, ge=1, le=65535)
    mongodb_user: str = ""
    mongodb_password: str = ""
    mongodb_database: str = "media_crawler"


class DatabaseInitRequest(BaseModel):
    """Database initialization request"""
    db_type: DatabaseTypeEnum
    mysql_host: str = "localhost"
    mysql_port: int = Field(default=3306, ge=1, le=65535)
    mysql_user: str = "root"
    mysql_password: str = "123456"
    mysql_database: str = "media_crawler"
    postgres_host: str = "localhost"
    postgres_port: int = Field(default=5432, ge=1, le=65535)
    postgres_user: str = "postgres"
    postgres_password: str = "123456"
    postgres_database: str = "media_crawler"
    mongodb_host: str = "localhost"
    mongodb_port: int = Field(default=27017, ge=1, le=65535)
    mongodb_user: str = ""
    mongodb_password: str = ""
    mongodb_database: str = "media_crawler"


class CrawlerStatusResponse(BaseModel):
    """Crawler status response"""
    status: Literal["idle", "queued", "running", "stopping", "completed", "stopped", "error"]
    task_id: Optional[str] = None
    task_name: Optional[str] = None
    platform: Optional[str] = None
    crawler_type: Optional[str] = None
    started_at: Optional[str] = None
    finished_at: Optional[str] = None
    error_message: Optional[str] = None
    elapsed_seconds: Optional[int] = None
    last_log: Optional[str] = None
    log_count: int = 0
    max_parallel_tasks: int = 1
    total_tasks: int = 0
    running_tasks: int = 0
    queued_tasks: int = 0
    completed_tasks: int = 0
    error_tasks: int = 0
    stopped_tasks: int = 0
    runs: list[dict] = Field(default_factory=list)


class LogEntry(BaseModel):
    """Log entry"""
    id: int
    timestamp: str
    level: Literal["info", "warning", "error", "success", "debug"]
    message: str
    task_id: Optional[str] = None
    task_name: str = ""
    platform: Optional[str] = None


class DataFileInfo(BaseModel):
    """Data file information"""
    name: str
    path: str
    size: int
    modified_at: str
    record_count: Optional[int] = None
