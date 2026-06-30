# -*- coding: utf-8 -*-
import pytest
import config
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
from cmd_arg import parse_cmd
from api.schemas import CrawlerStartRequest, PlatformEnum, LoginTypeEnum, CrawlerTypeEnum
from api.services.crawler_manager import CrawlerManager
from api.main import app

@pytest.mark.asyncio
async def test_cmd_arg_crawler_max_notes_count():
    # Store original values
    orig_notes = config.CRAWLER_MAX_NOTES_COUNT
    orig_comments = config.CRAWLER_MAX_COMMENTS_COUNT_SINGLENOTES

    try:
        await parse_cmd([
            "--platform", "xhs",
            "--crawler_max_notes_count", "42",
            "--max_comments_count_singlenotes", "24"
        ])
        assert config.CRAWLER_MAX_NOTES_COUNT == 42
        assert config.CRAWLER_MAX_COMMENTS_COUNT_SINGLENOTES == 24
    finally:
        config.CRAWLER_MAX_NOTES_COUNT = orig_notes
        config.CRAWLER_MAX_COMMENTS_COUNT_SINGLENOTES = orig_comments

def test_crawler_manager_build_command():
    cm = CrawlerManager()

    # 1. No max limits passed in API request
    req1 = CrawlerStartRequest(
        platform=PlatformEnum.XHS,
        login_type=LoginTypeEnum.QRCODE,
        crawler_type=CrawlerTypeEnum.SEARCH,
        keywords="test",
        max_notes_count=None,
        max_comments_count=None
    )
    cmd1 = cm._build_command(req1)
    # Check that the custom arguments are NOT present
    assert "--crawler_max_notes_count" not in cmd1
    assert "--max_comments_count_singlenotes" not in cmd1

    # 2. Both limits passed in API request
    req2 = CrawlerStartRequest(
        platform=PlatformEnum.XHS,
        login_type=LoginTypeEnum.QRCODE,
        crawler_type=CrawlerTypeEnum.SEARCH,
        keywords="test",
        max_notes_count=50,
        max_comments_count=5
    )
    cmd2 = cm._build_command(req2)
    # Check that they are correctly added
    assert "--crawler_max_notes_count" in cmd2
    idx_notes = cmd2.index("--crawler_max_notes_count")
    assert cmd2[idx_notes + 1] == "50"

    assert "--max_comments_count_singlenotes" in cmd2
    idx_comments = cmd2.index("--max_comments_count_singlenotes")
    assert cmd2[idx_comments + 1] == "5"


def test_crawler_manager_build_command_with_platform_options():
    cm = CrawlerManager()

    req = CrawlerStartRequest(
        platform=PlatformEnum.BILIBILI,
        login_type=LoginTypeEnum.QRCODE,
        crawler_type=CrawlerTypeEnum.SEARCH,
        keywords="python",
        enable_media=True,
        bili_search_mode="daily_limit_in_time_range",
        bili_start_day="2024-02-01",
        bili_end_day="2024-02-03",
        bili_max_notes_per_day=3,
        bili_qn=80,
        max_concurrency_num=2,
        sleep_seconds=1,
    )
    cmd = cm._build_command(req)

    assert cmd[cmd.index("--enable_media") + 1] == "true"
    assert cmd[cmd.index("--bili_search_mode") + 1] == "daily_limit_in_time_range"
    assert cmd[cmd.index("--bili_start_day") + 1] == "2024-02-01"
    assert cmd[cmd.index("--bili_end_day") + 1] == "2024-02-03"
    assert cmd[cmd.index("--bili_max_notes_per_day") + 1] == "3"
    assert cmd[cmd.index("--bili_qn") + 1] == "80"
    assert cmd[cmd.index("--max_concurrency_num") + 1] == "2"
    assert cmd[cmd.index("--sleep_seconds") + 1] == "1"


@pytest.mark.asyncio
async def test_cmd_arg_platform_options():
    orig_sort = config.SORT_TYPE
    orig_publish_time = config.PUBLISH_TIME_TYPE
    orig_weibo_search_type = config.WEIBO_SEARCH_TYPE
    orig_bili_search_mode = config.BILI_SEARCH_MODE
    orig_tieba_names = list(config.TIEBA_NAME_LIST)

    try:
        await parse_cmd([
            "--platform", "xhs",
            "--xhs_sort_type", "time_descending",
            "--douyin_publish_time", "7",
            "--weibo_search_type", "video",
            "--tieba_names", "python吧,ai吧",
            "--bili_search_mode", "all_in_time_range",
        ])

        assert config.SORT_TYPE == "time_descending"
        assert config.PUBLISH_TIME_TYPE == 7
        assert config.WEIBO_SEARCH_TYPE == "video"
        assert config.TIEBA_NAME_LIST == ["python吧", "ai吧"]
        assert config.BILI_SEARCH_MODE == "all_in_time_range"
    finally:
        config.SORT_TYPE = orig_sort
        config.PUBLISH_TIME_TYPE = orig_publish_time
        config.WEIBO_SEARCH_TYPE = orig_weibo_search_type
        config.BILI_SEARCH_MODE = orig_bili_search_mode
        config.TIEBA_NAME_LIST = orig_tieba_names

def test_api_start_crawler_with_limits():
    client = TestClient(app)

    with patch("api.routers.crawler.crawler_manager.start", new_callable=AsyncMock) as mock_start:
        mock_start.return_value = True

        # Test case 1: with limits
        response = client.post("/api/crawler/start", json={
            "platform": "xhs",
            "login_type": "qrcode",
            "crawler_type": "search",
            "keywords": "test",
            "max_notes_count": 50,
            "max_comments_count": 5
        })

        assert response.status_code == 200
        assert response.json()["status"] == "ok"
        assert response.json()["task"]["platform"] == "xhs"

        mock_start.assert_called_once()
        called_request = mock_start.call_args[0][0]
        assert called_request.platform == PlatformEnum.XHS
        assert called_request.max_notes_count == 50
        assert called_request.max_comments_count == 5

def test_api_start_crawler_without_limits():
    client = TestClient(app)

    with patch("api.routers.crawler.crawler_manager.start", new_callable=AsyncMock) as mock_start:
        mock_start.return_value = True

        # Test case 2: without limits
        response = client.post("/api/crawler/start", json={
            "platform": "xhs",
            "login_type": "qrcode",
            "crawler_type": "search",
            "keywords": "test"
        })

        assert response.status_code == 200
        mock_start.assert_called_once()
        called_request = mock_start.call_args[0][0]
        assert called_request.platform == PlatformEnum.XHS
        assert called_request.max_notes_count is None
        assert called_request.max_comments_count is None


@pytest.mark.parametrize(
    ("field_name", "value"),
    [
        ("max_notes_count", 0),
        ("max_notes_count", -1),
        ("max_notes_count", 10001),
        ("max_comments_count", 0),
        ("max_comments_count", -1),
        ("max_comments_count", 10001),
    ],
)
def test_api_rejects_invalid_limits(field_name, value):
    client = TestClient(app)
    payload = {
        "platform": "xhs",
        "login_type": "qrcode",
        "crawler_type": "search",
        "keywords": "test",
        field_name: value,
    }

    with patch("api.routers.crawler.crawler_manager.start", new_callable=AsyncMock) as mock_start:
        response = client.post("/api/crawler/start", json=payload)

    assert response.status_code == 422
    mock_start.assert_not_called()
