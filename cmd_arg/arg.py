# -*- coding: utf-8 -*-
# Copyright (c) 2025 relakkes@gmail.com
#
# This file is part of MediaCrawler project.
# Repository: https://github.com/NanmiCoder/MediaCrawler/blob/main/cmd_arg/arg.py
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


from __future__ import annotations


import sys
import re
from enum import Enum
from types import SimpleNamespace
from typing import Iterable, Optional, Sequence, Type, TypeVar

import typer
from typing_extensions import Annotated

import config
from tools.utils import str2bool


EnumT = TypeVar("EnumT", bound=Enum)


class PlatformEnum(str, Enum):
    """Supported media platform enumeration"""

    XHS = "xhs"
    DOUYIN = "dy"
    KUAISHOU = "ks"
    BILIBILI = "bili"
    WEIBO = "wb"
    TIEBA = "tieba"
    ZHIHU = "zhihu"


class LoginTypeEnum(str, Enum):
    """Login type enumeration"""

    QRCODE = "qrcode"
    PHONE = "phone"
    COOKIE = "cookie"


class CrawlerTypeEnum(str, Enum):
    """Crawler type enumeration"""

    SEARCH = "search"
    DETAIL = "detail"
    CREATOR = "creator"


class SaveDataOptionEnum(str, Enum):
    """Data save option enumeration"""

    CSV = "csv"
    DB = "db"
    JSON = "json"
    JSONL = "jsonl"
    SQLITE = "sqlite"
    MONGODB = "mongodb"
    EXCEL = "excel"
    POSTGRES = "postgres"


class InitDbOptionEnum(str, Enum):
    """Database initialization option"""

    SQLITE = "sqlite"
    MYSQL = "mysql"
    POSTGRES = "postgres"


def _to_bool(value: bool | str) -> bool:
    if isinstance(value, bool):
        return value
    return str2bool(value)


def _coerce_enum(
    enum_cls: Type[EnumT],
    value: EnumT | str,
    default: EnumT,
) -> EnumT:
    """Safely convert a raw config value to an enum member."""

    if isinstance(value, enum_cls):
        return value

    try:
        return enum_cls(value)
    except ValueError:
        typer.secho(
            f"⚠️ Config value '{value}' is not within the supported range of {enum_cls.__name__}, falling back to default value '{default.value}'.",
            fg=typer.colors.YELLOW,
        )
        return default


def _normalize_argv(argv: Optional[Sequence[str]]) -> Iterable[str]:
    if argv is None:
        return list(sys.argv[1:])
    return list(argv)


def _inject_init_db_default(args: Sequence[str]) -> list[str]:
    """Ensure bare --init_db defaults to sqlite for backward compatibility."""

    normalized: list[str] = []
    i = 0
    while i < len(args):
        arg = args[i]
        normalized.append(arg)

        if arg == "--init_db":
            next_arg = args[i + 1] if i + 1 < len(args) else None
            if not next_arg or next_arg.startswith("-"):
                normalized.append(InitDbOptionEnum.SQLITE.value)
        i += 1

    return normalized


def _normalize_tieba_note_id(value: str) -> str:
    """Accept a raw Tieba thread id or a /p/<id> URL."""
    value = value.strip()
    match = re.search(r"/p/(\d+)", value)
    return match.group(1) if match else value


def _normalize_tieba_creator_url(value: str) -> str:
    """Accept a Tieba creator homepage URL or a portrait id."""
    value = value.strip()
    if value.startswith("http://") or value.startswith("https://"):
        return value
    return f"https://tieba.baidu.com/home/main?id={value}"


async def parse_cmd(argv: Optional[Sequence[str]] = None):
    """Parse command line arguments using Typer."""

    app = typer.Typer(add_completion=False)

    @app.callback(invoke_without_command=True)
    def main(
        platform: Annotated[
            PlatformEnum,
            typer.Option(
                "--platform",
                help="Media platform selection (xhs=XiaoHongShu | dy=Douyin | ks=Kuaishou | bili=Bilibili | wb=Weibo | tieba=Baidu Tieba | zhihu=Zhihu)",
                rich_help_panel="Basic Configuration",
            ),
        ] = _coerce_enum(PlatformEnum, config.PLATFORM, PlatformEnum.XHS),
        lt: Annotated[
            LoginTypeEnum,
            typer.Option(
                "--lt",
                help="Login type (qrcode=QR Code | phone=Phone | cookie=Cookie)",
                rich_help_panel="Account Configuration",
            ),
        ] = _coerce_enum(LoginTypeEnum, config.LOGIN_TYPE, LoginTypeEnum.QRCODE),
        crawler_type: Annotated[
            CrawlerTypeEnum,
            typer.Option(
                "--type",
                help="Crawler type (search=Search | detail=Detail | creator=Creator)",
                rich_help_panel="Basic Configuration",
            ),
        ] = _coerce_enum(CrawlerTypeEnum, config.CRAWLER_TYPE, CrawlerTypeEnum.SEARCH),
        start: Annotated[
            int,
            typer.Option(
                "--start",
                help="Starting page number",
                rich_help_panel="Basic Configuration",
            ),
        ] = config.START_PAGE,
        keywords: Annotated[
            str,
            typer.Option(
                "--keywords",
                help="Enter keywords, multiple keywords separated by commas",
                rich_help_panel="Basic Configuration",
            ),
        ] = config.KEYWORDS,
        get_comment: Annotated[
            str,
            typer.Option(
                "--get_comment",
                help="Whether to crawl first-level comments, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Comment Configuration",
                show_default=True,
            ),
        ] = str(config.ENABLE_GET_COMMENTS),
        get_sub_comment: Annotated[
            str,
            typer.Option(
                "--get_sub_comment",
                help="Whether to crawl second-level comments, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Comment Configuration",
                show_default=True,
            ),
        ] = str(config.ENABLE_GET_SUB_COMMENTS),
        enable_media: Annotated[
            str,
            typer.Option(
                "--enable_media",
                help="Whether to crawl image/video resources, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Media Configuration",
                show_default=True,
            ),
        ] = str(config.ENABLE_GET_MEIDAS),
        enable_wordcloud: Annotated[
            str,
            typer.Option(
                "--enable_wordcloud",
                help="Whether to generate comment word clouds after crawling, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Media Configuration",
                show_default=True,
            ),
        ] = str(config.ENABLE_GET_WORDCLOUD),
        headless: Annotated[
            str,
            typer.Option(
                "--headless",
                help="Whether to enable headless mode (applies to both Playwright and CDP), supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Runtime Configuration",
                show_default=True,
            ),
        ] = str(config.HEADLESS),
        enable_cdp_mode: Annotated[
            str,
            typer.Option(
                "--enable_cdp_mode",
                help="Whether to control a local Chrome/Edge browser through CDP, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Runtime Configuration",
                show_default=True,
            ),
        ] = str(config.ENABLE_CDP_MODE),
        cdp_connect_existing: Annotated[
            str,
            typer.Option(
                "--cdp_connect_existing",
                help="Whether to connect to an existing remote-debugging browser instance, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Runtime Configuration",
                show_default=True,
            ),
        ] = str(config.CDP_CONNECT_EXISTING),
        save_login_state: Annotated[
            str,
            typer.Option(
                "--save_login_state",
                help="Whether to save browser login state, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Runtime Configuration",
                show_default=True,
            ),
        ] = str(config.SAVE_LOGIN_STATE),
        xhs_international: Annotated[
            str,
            typer.Option(
                "--xhs_international",
                help="Whether to use RedNote international endpoints for Xiaohongshu, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Runtime Configuration",
                show_default=True,
            ),
        ] = str(config.XHS_INTERNATIONAL),
        disable_ssl_verify: Annotated[
            str,
            typer.Option(
                "--disable_ssl_verify",
                help="Whether to disable SSL certificate verification, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Runtime Configuration",
                show_default=True,
            ),
        ] = str(config.DISABLE_SSL_VERIFY),
        save_data_option: Annotated[
            SaveDataOptionEnum,
            typer.Option(
                "--save_data_option",
                help="Data save option (csv=CSV file | db=MySQL database | json=JSON file | jsonl=JSONL file | sqlite=SQLite database | mongodb=MongoDB database | excel=Excel file | postgres=PostgreSQL database)",
                rich_help_panel="Storage Configuration",
            ),
        ] = _coerce_enum(
            SaveDataOptionEnum, config.SAVE_DATA_OPTION, SaveDataOptionEnum.JSONL
        ),
        init_db: Annotated[
            Optional[InitDbOptionEnum],
            typer.Option(
                "--init_db",
                help="Initialize database table structure (sqlite | mysql | postgres)",
                rich_help_panel="Storage Configuration",
            ),
        ] = None,
        cookies: Annotated[
            str,
            typer.Option(
                "--cookies",
                help="Cookie value used for Cookie login method",
                rich_help_panel="Account Configuration",
            ),
        ] = config.COOKIES,
        specified_id: Annotated[
            str,
            typer.Option(
                "--specified_id",
                help="Post/video ID list in detail mode, multiple IDs separated by commas (supports full URL or ID)",
                rich_help_panel="Basic Configuration",
            ),
        ] = "",
        creator_id: Annotated[
            str,
            typer.Option(
                "--creator_id",
                help="Creator ID list in creator mode, multiple IDs separated by commas (supports full URL or ID)",
                rich_help_panel="Basic Configuration",
            ),
        ] = "",
        max_comments_count_singlenotes: Annotated[
            int,
            typer.Option(
                "--max_comments_count_singlenotes",
                help="Maximum number of first-level comments to crawl per post/video",
                rich_help_panel="Comment Configuration",
            ),
        ] = config.CRAWLER_MAX_COMMENTS_COUNT_SINGLENOTES,
        crawler_max_notes_count: Annotated[
            int,
            typer.Option(
                "--crawler_max_notes_count",
                help="Maximum number of videos/posts to crawl",
                rich_help_panel="Basic Configuration",
            ),
        ] = config.CRAWLER_MAX_NOTES_COUNT,
        max_concurrency_num: Annotated[
            int,
            typer.Option(
                "--max_concurrency_num",
                help="Maximum number of concurrent crawlers",
                rich_help_panel="Performance Configuration",
            ),
        ] = config.MAX_CONCURRENCY_NUM,
        sleep_seconds: Annotated[
            int,
            typer.Option(
                "--sleep_seconds",
                help="Fixed crawl interval in seconds",
                rich_help_panel="Performance Configuration",
            ),
        ] = config.CRAWLER_MAX_SLEEP_SEC,
        save_data_path: Annotated[
            str,
            typer.Option(
                "--save_data_path",
                help="Data save path, default is empty and will save to data folder",
                rich_help_panel="Storage Configuration",
            ),
        ] = config.SAVE_DATA_PATH,
        enable_ip_proxy: Annotated[
            str,
            typer.Option(
                "--enable_ip_proxy",
                help="Whether to enable IP proxy, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Proxy Configuration",
                show_default=True,
            ),
        ] = str(config.ENABLE_IP_PROXY),
        ip_proxy_pool_count: Annotated[
            int,
            typer.Option(
                "--ip_proxy_pool_count",
                help="IP proxy pool count",
                rich_help_panel="Proxy Configuration",
            ),
        ] = config.IP_PROXY_POOL_COUNT,
        ip_proxy_provider_name: Annotated[
            str,
            typer.Option(
                "--ip_proxy_provider_name",
                help="IP proxy provider name (kuaidaili | wandouhttp | static)",
                rich_help_panel="Proxy Configuration",
            ),
        ] = config.IP_PROXY_PROVIDER_NAME,
        static_proxy_url: Annotated[
            str,
            typer.Option(
                "--static_proxy_url",
                help="Static proxy URL, for example http://user:password@host:port",
                rich_help_panel="Proxy Configuration",
            ),
        ] = config.STATIC_PROXY_URL,
        xhs_sort_type: Annotated[
            str,
            typer.Option(
                "--xhs_sort_type",
                help="Xiaohongshu search sort type (general | popularity_descending | time_descending)",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.SORT_TYPE,
        douyin_publish_time: Annotated[
            int,
            typer.Option(
                "--douyin_publish_time",
                help="Douyin publish time filter (0=unlimited | 1=one day | 7=one week | 180=six months)",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.PUBLISH_TIME_TYPE,
        weibo_search_type: Annotated[
            str,
            typer.Option(
                "--weibo_search_type",
                help="Weibo search type (default | real_time | popular | video)",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.WEIBO_SEARCH_TYPE,
        enable_weibo_full_text: Annotated[
            str,
            typer.Option(
                "--enable_weibo_full_text",
                help="Whether to fetch full Weibo text when the post is truncated, supports yes/true/t/y/1 or no/false/f/n/0",
                rich_help_panel="Platform Configuration",
                show_default=True,
            ),
        ] = str(config.ENABLE_WEIBO_FULL_TEXT),
        tieba_names: Annotated[
            str,
            typer.Option(
                "--tieba_names",
                help="Tieba forum names to crawl in search mode, separated by commas",
                rich_help_panel="Platform Configuration",
            ),
        ] = "",
        bili_search_mode: Annotated[
            str,
            typer.Option(
                "--bili_search_mode",
                help="Bilibili search mode (normal | all_in_time_range | daily_limit_in_time_range)",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.BILI_SEARCH_MODE,
        bili_start_day: Annotated[
            str,
            typer.Option(
                "--bili_start_day",
                help="Bilibili search start day in YYYY-MM-DD format",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.START_DAY,
        bili_end_day: Annotated[
            str,
            typer.Option(
                "--bili_end_day",
                help="Bilibili search end day in YYYY-MM-DD format",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.END_DAY,
        bili_max_notes_per_day: Annotated[
            int,
            typer.Option(
                "--bili_max_notes_per_day",
                help="Maximum Bilibili videos/posts to crawl per day in time-range mode",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.MAX_NOTES_PER_DAY,
        bili_qn: Annotated[
            int,
            typer.Option(
                "--bili_qn",
                help="Bilibili video quality qn (16/32/64/80/112/116/120)",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.BILI_QN,
        bili_creator_mode: Annotated[
            str,
            typer.Option(
                "--bili_creator_mode",
                help="Whether creator mode crawls creator videos; false crawls profile/fans/followings/dynamics details",
                rich_help_panel="Platform Configuration",
                show_default=True,
            ),
        ] = str(config.CREATOR_MODE),
        bili_start_contacts_page: Annotated[
            int,
            typer.Option(
                "--bili_start_contacts_page",
                help="Bilibili creator contacts start page",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.START_CONTACTS_PAGE,
        bili_max_contacts_count: Annotated[
            int,
            typer.Option(
                "--bili_max_contacts_count",
                help="Maximum Bilibili creator fans/followings count",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.CRAWLER_MAX_CONTACTS_COUNT_SINGLENOTES,
        bili_max_dynamics_count: Annotated[
            int,
            typer.Option(
                "--bili_max_dynamics_count",
                help="Maximum Bilibili creator dynamics count",
                rich_help_panel="Platform Configuration",
            ),
        ] = config.CRAWLER_MAX_DYNAMICS_COUNT_SINGLENOTES,
    ) -> SimpleNamespace:
        """MediaCrawler 命令行入口"""

        enable_comment = _to_bool(get_comment)
        enable_sub_comment = _to_bool(get_sub_comment)
        enable_media_value = _to_bool(enable_media)
        enable_wordcloud_value = _to_bool(enable_wordcloud)
        enable_headless = _to_bool(headless)
        enable_cdp_mode_value = _to_bool(enable_cdp_mode)
        cdp_connect_existing_value = _to_bool(cdp_connect_existing)
        save_login_state_value = _to_bool(save_login_state)
        xhs_international_value = _to_bool(xhs_international)
        disable_ssl_verify_value = _to_bool(disable_ssl_verify)
        enable_weibo_full_text_value = _to_bool(enable_weibo_full_text)
        bili_creator_mode_value = _to_bool(bili_creator_mode)
        enable_ip_proxy_value = _to_bool(enable_ip_proxy)
        init_db_value = init_db.value if init_db else None

        # Parse specified_id and creator_id into lists
        specified_id_list = [id.strip() for id in specified_id.split(",") if id.strip()] if specified_id else []
        creator_id_list = [id.strip() for id in creator_id.split(",") if id.strip()] if creator_id else []

        # override global config
        config.PLATFORM = platform.value
        config.LOGIN_TYPE = lt.value
        config.CRAWLER_TYPE = crawler_type.value
        config.START_PAGE = start
        config.KEYWORDS = keywords
        config.ENABLE_GET_COMMENTS = enable_comment
        config.ENABLE_GET_SUB_COMMENTS = enable_sub_comment
        config.ENABLE_GET_MEIDAS = enable_media_value
        config.ENABLE_GET_WORDCLOUD = enable_wordcloud_value
        config.HEADLESS = enable_headless
        config.CDP_HEADLESS = enable_headless
        config.ENABLE_CDP_MODE = enable_cdp_mode_value
        config.CDP_CONNECT_EXISTING = cdp_connect_existing_value
        config.SAVE_LOGIN_STATE = save_login_state_value
        config.XHS_INTERNATIONAL = xhs_international_value
        config.DISABLE_SSL_VERIFY = disable_ssl_verify_value
        config.SAVE_DATA_OPTION = save_data_option.value
        config.COOKIES = cookies
        config.CRAWLER_MAX_COMMENTS_COUNT_SINGLENOTES = max_comments_count_singlenotes
        config.CRAWLER_MAX_NOTES_COUNT = crawler_max_notes_count
        config.MAX_CONCURRENCY_NUM = max_concurrency_num
        config.CRAWLER_MAX_SLEEP_SEC = sleep_seconds
        config.SAVE_DATA_PATH = save_data_path
        config.ENABLE_IP_PROXY = enable_ip_proxy_value
        config.IP_PROXY_POOL_COUNT = ip_proxy_pool_count
        config.IP_PROXY_PROVIDER_NAME = ip_proxy_provider_name
        config.STATIC_PROXY_URL = static_proxy_url
        config.SORT_TYPE = xhs_sort_type
        config.PUBLISH_TIME_TYPE = douyin_publish_time
        config.WEIBO_SEARCH_TYPE = weibo_search_type
        config.ENABLE_WEIBO_FULL_TEXT = enable_weibo_full_text_value
        if tieba_names:
            config.TIEBA_NAME_LIST = [
                name.strip() for name in tieba_names.split(",") if name.strip()
            ]
        config.BILI_SEARCH_MODE = bili_search_mode
        config.START_DAY = bili_start_day
        config.END_DAY = bili_end_day
        config.MAX_NOTES_PER_DAY = bili_max_notes_per_day
        config.BILI_QN = bili_qn
        config.CREATOR_MODE = bili_creator_mode_value
        config.START_CONTACTS_PAGE = bili_start_contacts_page
        config.CRAWLER_MAX_CONTACTS_COUNT_SINGLENOTES = bili_max_contacts_count
        config.CRAWLER_MAX_DYNAMICS_COUNT_SINGLENOTES = bili_max_dynamics_count

        # Set platform-specific ID lists for detail/creator mode
        if specified_id_list:
            if platform == PlatformEnum.XHS:
                config.XHS_SPECIFIED_NOTE_URL_LIST = specified_id_list
            elif platform == PlatformEnum.BILIBILI:
                config.BILI_SPECIFIED_ID_LIST = specified_id_list
            elif platform == PlatformEnum.DOUYIN:
                config.DY_SPECIFIED_ID_LIST = specified_id_list
            elif platform == PlatformEnum.WEIBO:
                config.WEIBO_SPECIFIED_ID_LIST = specified_id_list
            elif platform == PlatformEnum.KUAISHOU:
                config.KS_SPECIFIED_ID_LIST = specified_id_list
            elif platform == PlatformEnum.TIEBA:
                config.TIEBA_SPECIFIED_ID_LIST = [
                    _normalize_tieba_note_id(item) for item in specified_id_list
                ]
            elif platform == PlatformEnum.ZHIHU:
                config.ZHIHU_SPECIFIED_ID_LIST = specified_id_list

        if creator_id_list:
            if platform == PlatformEnum.XHS:
                config.XHS_CREATOR_ID_LIST = creator_id_list
            elif platform == PlatformEnum.BILIBILI:
                config.BILI_CREATOR_ID_LIST = creator_id_list
            elif platform == PlatformEnum.DOUYIN:
                config.DY_CREATOR_ID_LIST = creator_id_list
            elif platform == PlatformEnum.WEIBO:
                config.WEIBO_CREATOR_ID_LIST = creator_id_list
            elif platform == PlatformEnum.KUAISHOU:
                config.KS_CREATOR_ID_LIST = creator_id_list
            elif platform == PlatformEnum.TIEBA:
                config.TIEBA_CREATOR_URL_LIST = [
                    _normalize_tieba_creator_url(item) for item in creator_id_list
                ]

        return SimpleNamespace(
            platform=config.PLATFORM,
            lt=config.LOGIN_TYPE,
            type=config.CRAWLER_TYPE,
            start=config.START_PAGE,
            keywords=config.KEYWORDS,
            get_comment=config.ENABLE_GET_COMMENTS,
            get_sub_comment=config.ENABLE_GET_SUB_COMMENTS,
            enable_media=config.ENABLE_GET_MEIDAS,
            enable_wordcloud=config.ENABLE_GET_WORDCLOUD,
            headless=config.HEADLESS,
            enable_cdp_mode=config.ENABLE_CDP_MODE,
            cdp_connect_existing=config.CDP_CONNECT_EXISTING,
            save_login_state=config.SAVE_LOGIN_STATE,
            xhs_international=config.XHS_INTERNATIONAL,
            disable_ssl_verify=config.DISABLE_SSL_VERIFY,
            save_data_option=config.SAVE_DATA_OPTION,
            init_db=init_db_value,
            cookies=config.COOKIES,
            specified_id=specified_id,
            creator_id=creator_id,
            xhs_sort_type=config.SORT_TYPE,
            douyin_publish_time=config.PUBLISH_TIME_TYPE,
            weibo_search_type=config.WEIBO_SEARCH_TYPE,
            enable_weibo_full_text=config.ENABLE_WEIBO_FULL_TEXT,
            tieba_names=tieba_names,
            bili_search_mode=config.BILI_SEARCH_MODE,
            bili_start_day=config.START_DAY,
            bili_end_day=config.END_DAY,
            bili_max_notes_per_day=config.MAX_NOTES_PER_DAY,
            bili_qn=config.BILI_QN,
            bili_creator_mode=config.CREATOR_MODE,
            bili_start_contacts_page=config.START_CONTACTS_PAGE,
            bili_max_contacts_count=config.CRAWLER_MAX_CONTACTS_COUNT_SINGLENOTES,
            bili_max_dynamics_count=config.CRAWLER_MAX_DYNAMICS_COUNT_SINGLENOTES,
        )

    command = typer.main.get_command(app)

    cli_args = _normalize_argv(argv)
    cli_args = _inject_init_db_default(cli_args)

    try:
        result = command.main(args=cli_args, standalone_mode=False)
        if isinstance(result, int):  # help/options handled by Typer; propagate exit code
            raise SystemExit(result)
        return result
    except typer.Exit as exc:  # pragma: no cover - CLI exit paths
        raise SystemExit(exc.exit_code) from exc
