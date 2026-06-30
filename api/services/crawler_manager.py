# -*- coding: utf-8 -*-
# Copyright (c) 2025 relakkes@gmail.com
#
# This file is part of MediaCrawler project.
# Repository: https://github.com/NanmiCoder/MediaCrawler/blob/main/api/services/crawler_manager.py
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
import os
import signal
import subprocess
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from ..schemas import CrawlerStartRequest, LogEntry


@dataclass
class CrawlerRun:
    """One WebUI task execution."""

    task_id: str
    config: CrawlerStartRequest
    task_name: str = ""
    status: str = "queued"
    process: Optional[subprocess.Popen] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    logs: List[LogEntry] = field(default_factory=list)
    read_task: Optional[asyncio.Task] = None
    created_at: datetime = field(default_factory=datetime.now)


class CrawlerManager:
    """Crawler process manager with multi-task support."""

    def __init__(self):
        self._lock = asyncio.Lock()
        self._runs: dict[str, CrawlerRun] = {}
        self._latest_task_id: Optional[str] = None
        self._global_log_id = 0
        self._global_logs: List[LogEntry] = []
        self._project_root = Path(__file__).parent.parent.parent
        self._log_queue: Optional[asyncio.Queue] = None
        self.max_parallel_tasks = self._read_parallel_limit()

        # Backward-compatible fields used by older callers/tests.
        self.process: Optional[subprocess.Popen] = None
        self.status = "idle"
        self.started_at: Optional[datetime] = None
        self.finished_at: Optional[datetime] = None
        self.active_task_id: Optional[str] = None
        self.current_config: Optional[CrawlerStartRequest] = None

    @property
    def logs(self) -> List[LogEntry]:
        return self._global_logs

    def get_log_queue(self) -> asyncio.Queue:
        """Get or create log queue."""
        if self._log_queue is None:
            self._log_queue = asyncio.Queue()
        return self._log_queue

    def _read_parallel_limit(self) -> int:
        try:
            return max(1, int(os.getenv("WEBUI_MAX_PARALLEL_TASKS", "3")))
        except ValueError:
            return 3

    def _running_count(self) -> int:
        return sum(1 for run in self._runs.values() if run.status == "running")

    def _parse_log_level(self, line: str) -> str:
        """Parse log level."""
        line_upper = line.upper()
        if "ERROR" in line_upper or "FAILED" in line_upper:
            return "error"
        if "WARNING" in line_upper or "WARN" in line_upper:
            return "warning"
        if "SUCCESS" in line_upper or "完成" in line or "成功" in line:
            return "success"
        if "DEBUG" in line_upper:
            return "debug"
        return "info"

    def _create_log_entry(self, run: CrawlerRun, message: str, level: str = "info") -> LogEntry:
        """Create and store a log entry for one run and the global log stream."""
        self._global_log_id += 1
        entry = LogEntry(
            id=self._global_log_id,
            timestamp=datetime.now().strftime("%H:%M:%S"),
            level=level,
            message=message,
            task_id=run.task_id,
            task_name=run.task_name,
            platform=run.config.platform.value,
        )
        run.logs.append(entry)
        self._global_logs.append(entry)

        if len(run.logs) > 500:
            run.logs = run.logs[-500:]
        if len(self._global_logs) > 1200:
            self._global_logs = self._global_logs[-1200:]
        return entry

    async def _push_log(self, entry: LogEntry):
        """Push log to WebSocket queue."""
        if self._log_queue is not None:
            try:
                self._log_queue.put_nowait(entry)
            except asyncio.QueueFull:
                pass

    async def start(
        self,
        config: CrawlerStartRequest,
        task_id: Optional[str] = None,
        task_name: str = "",
    ) -> bool:
        """Accept a crawler task. It starts immediately or waits in the queue."""
        async with self._lock:
            task_id = task_id or f"manual-{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
            existing = self._runs.get(task_id)
            if existing and existing.status in {"queued", "running", "stopping"}:
                return False

            run = CrawlerRun(task_id=task_id, config=config, task_name=task_name)
            self._runs[task_id] = run
            self._latest_task_id = task_id

            if self._running_count() >= self.max_parallel_tasks:
                entry = self._create_log_entry(
                    run,
                    f"任务已排队，等待空闲运行位。当前最多同时运行 {self.max_parallel_tasks} 个任务。",
                    "warning",
                )
                await self._push_log(entry)
                self._sync_legacy_fields()
                return True

            started = await self._launch_run_unlocked(run)
            self._sync_legacy_fields()
            return started

    async def stop(self, task_id: Optional[str] = None) -> bool:
        """Stop one task or all active tasks."""
        async with self._lock:
            if task_id:
                targets = [self._runs[task_id]] if task_id in self._runs else []
            else:
                targets = [
                    run
                    for run in self._runs.values()
                    if run.status in {"queued", "running", "stopping"}
                ]

        if not targets:
            return False

        stopped_any = False
        for run in targets:
            if run.status == "queued":
                run.status = "stopped"
                run.finished_at = datetime.now()
                entry = self._create_log_entry(run, "排队任务已取消", "warning")
                await self._push_log(entry)
                stopped_any = True
            elif run.status in {"running", "stopping"}:
                stopped_any = await self._terminate_run(run) or stopped_any

        await self._start_queued_runs()
        self._sync_legacy_fields()
        return stopped_any

    def get_status(self) -> dict:
        """Get aggregate status for the WebUI."""
        runs = [self._run_status(run) for run in self._ordered_runs()]
        running = [run for run in self._runs.values() if run.status == "running"]
        stopping = [run for run in self._runs.values() if run.status == "stopping"]
        queued = [run for run in self._runs.values() if run.status == "queued"]
        latest = self._pick_primary_run()

        if running:
            status = "running"
        elif stopping:
            status = "stopping"
        elif queued:
            status = "queued"
        elif latest:
            status = latest.status
        else:
            status = "idle"

        primary = self._run_status(latest) if latest else {}
        counts = {
            "total_tasks": len(self._runs),
            "running_tasks": len(running),
            "queued_tasks": len(queued),
            "completed_tasks": sum(1 for run in self._runs.values() if run.status == "completed"),
            "error_tasks": sum(1 for run in self._runs.values() if run.status == "error"),
            "stopped_tasks": sum(1 for run in self._runs.values() if run.status == "stopped"),
        }
        return {
            "status": status,
            "task_id": primary.get("task_id"),
            "task_name": primary.get("task_name"),
            "platform": primary.get("platform"),
            "crawler_type": primary.get("crawler_type"),
            "started_at": primary.get("started_at"),
            "finished_at": primary.get("finished_at"),
            "error_message": primary.get("error_message"),
            "elapsed_seconds": primary.get("elapsed_seconds"),
            "last_log": primary.get("last_log"),
            "log_count": len(self._global_logs),
            "max_parallel_tasks": self.max_parallel_tasks,
            "runs": runs,
            **counts,
        }

    def get_run_status(self, task_id: str) -> Optional[dict]:
        run = self._runs.get(task_id)
        if not run:
            return None
        return self._run_status(run)

    def list_runs(self) -> list[dict]:
        return [self._run_status(run) for run in self._ordered_runs()]

    def get_logs(self, task_id: Optional[str] = None, limit: int = 100) -> list[LogEntry]:
        if task_id and task_id in self._runs:
            logs = self._runs[task_id].logs
        else:
            logs = self._global_logs
        return logs[-limit:] if limit > 0 else logs

    def _ordered_runs(self) -> list[CrawlerRun]:
        return sorted(self._runs.values(), key=lambda run: run.created_at, reverse=True)

    def _pick_primary_run(self) -> Optional[CrawlerRun]:
        for status in ("running", "stopping", "queued"):
            candidates = [run for run in self._runs.values() if run.status == status]
            if candidates:
                return max(candidates, key=lambda run: run.started_at or run.created_at)
        if self._latest_task_id:
            return self._runs.get(self._latest_task_id)
        if not self._runs:
            return None
        return max(self._runs.values(), key=lambda run: run.created_at)

    def _run_status(self, run: Optional[CrawlerRun]) -> dict:
        if not run:
            return {}
        elapsed_seconds = None
        if run.started_at and run.status in {"running", "stopping"}:
            elapsed_seconds = int((datetime.now() - run.started_at).total_seconds())
        elif run.started_at and run.finished_at:
            elapsed_seconds = int((run.finished_at - run.started_at).total_seconds())

        return {
            "status": run.status,
            "task_id": run.task_id,
            "task_name": run.task_name,
            "platform": run.config.platform.value,
            "crawler_type": run.config.crawler_type.value,
            "started_at": run.started_at.isoformat() if run.started_at else None,
            "finished_at": run.finished_at.isoformat() if run.finished_at else None,
            "error_message": run.logs[-1].message if run.status == "error" and run.logs else None,
            "elapsed_seconds": elapsed_seconds,
            "last_log": run.logs[-1].message if run.logs else None,
            "log_count": len(run.logs),
        }

    def _sync_legacy_fields(self) -> None:
        primary = self._pick_primary_run()
        if not primary:
            self.process = None
            self.status = "idle"
            self.started_at = None
            self.finished_at = None
            self.active_task_id = None
            self.current_config = None
            return

        self.process = primary.process
        self.status = primary.status
        self.started_at = primary.started_at
        self.finished_at = primary.finished_at
        self.active_task_id = primary.task_id
        self.current_config = primary.config

    async def _launch_run_unlocked(self, run: CrawlerRun) -> bool:
        """Launch one queued run as a subprocess."""
        cmd = self._build_command(run.config)
        entry = self._create_log_entry(run, f"Starting crawler: {' '.join(cmd)}", "info")
        await self._push_log(entry)

        try:
            run.started_at = datetime.now()
            run.finished_at = None
            run.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                bufsize=1,
                cwd=str(self._project_root),
                env={
                    **os.environ,
                    **self._build_database_env(run.config),
                    "MEDIACRAWLER_TASK_ID": run.task_id,
                    "PYTHONUNBUFFERED": "1",
                },
            )
            run.status = "running"
            entry = self._create_log_entry(
                run,
                f"Crawler started on platform: {run.config.platform.value}, type: {run.config.crawler_type.value}",
                "success",
            )
            await self._push_log(entry)
            run.read_task = asyncio.create_task(self._read_output(run.task_id))
            return True
        except Exception as exc:
            run.status = "error"
            run.finished_at = datetime.now()
            entry = self._create_log_entry(run, f"Failed to start crawler: {exc}", "error")
            await self._push_log(entry)
            return False

    async def _terminate_run(self, run: CrawlerRun) -> bool:
        if not run.process or run.process.poll() is not None:
            run.status = "stopped"
            run.finished_at = datetime.now()
            return True

        run.status = "stopping"
        entry = self._create_log_entry(run, "Sending SIGTERM to crawler process...", "warning")
        await self._push_log(entry)

        try:
            run.process.send_signal(signal.SIGTERM)
            for _ in range(30):
                if run.process.poll() is not None:
                    break
                await asyncio.sleep(0.5)

            if run.process.poll() is None:
                entry = self._create_log_entry(run, "Process not responding, sending SIGKILL...", "warning")
                await self._push_log(entry)
                run.process.kill()

            entry = self._create_log_entry(run, "Crawler process terminated", "info")
            await self._push_log(entry)
        except Exception as exc:
            entry = self._create_log_entry(run, f"Error stopping crawler: {exc}", "error")
            await self._push_log(entry)

        run.status = "stopped"
        run.finished_at = datetime.now()
        if run.read_task:
            run.read_task.cancel()
            run.read_task = None
        return True

    async def _start_queued_runs(self) -> None:
        async with self._lock:
            await self._start_queued_runs_unlocked()

    async def set_parallel_limit(self, value: int) -> None:
        """Update the WebUI task concurrency limit and start queued work if possible."""
        async with self._lock:
            self.max_parallel_tasks = max(1, min(20, int(value)))
            await self._start_queued_runs_unlocked()

    async def _start_queued_runs_unlocked(self) -> None:
        while self._running_count() < self.max_parallel_tasks:
            next_run = next((run for run in self._ordered_runs()[::-1] if run.status == "queued"), None)
            if not next_run:
                break
            await self._launch_run_unlocked(next_run)
        self._sync_legacy_fields()

    def _build_database_env(self, config: CrawlerStartRequest) -> dict[str, str]:
        """Build database and proxy environment variables for the crawler process."""
        sqlite_path = ""
        if config.save_option.value == "sqlite":
            sqlite_root = Path(config.save_data_path) if config.save_data_path else self._project_root / "data"
            sqlite_root.mkdir(parents=True, exist_ok=True)
            sqlite_path = str(sqlite_root / "sqlite_tables.db")
        return {
            "MYSQL_DB_HOST": config.mysql_host,
            "MYSQL_DB_PORT": str(config.mysql_port),
            "MYSQL_DB_USER": config.mysql_user,
            "MYSQL_DB_PWD": config.mysql_password,
            "MYSQL_DB_NAME": config.mysql_database,
            "SQLITE_DB_PATH": sqlite_path,
            "POSTGRES_DB_HOST": config.postgres_host,
            "POSTGRES_DB_PORT": str(config.postgres_port),
            "POSTGRES_DB_USER": config.postgres_user,
            "POSTGRES_DB_PWD": config.postgres_password,
            "POSTGRES_DB_NAME": config.postgres_database,
            "MONGODB_HOST": config.mongodb_host,
            "MONGODB_PORT": str(config.mongodb_port),
            "MONGODB_USER": config.mongodb_user,
            "MONGODB_PWD": config.mongodb_password,
            "MONGODB_DB_NAME": config.mongodb_database,
            "KDL_SECERT_ID": config.kdl_secret_id,
            "KDL_SIGNATURE": config.kdl_signature,
            "KDL_USER_NAME": config.kdl_user_name,
            "KDL_USER_PWD": config.kdl_user_pwd,
            "WANDOU_APP_KEY": config.wandou_app_key,
        }

    def _build_command(self, config: CrawlerStartRequest) -> list:
        """Build main.py command line arguments."""
        cmd = ["uv", "run", "python", "main.py"]

        cmd.extend(["--platform", config.platform.value])
        cmd.extend(["--lt", config.login_type.value])
        cmd.extend(["--type", config.crawler_type.value])
        cmd.extend(["--save_data_option", config.save_option.value])

        if config.crawler_type.value == "search" and config.keywords:
            cmd.extend(["--keywords", config.keywords])
        elif config.crawler_type.value == "detail" and config.specified_ids:
            cmd.extend(["--specified_id", config.specified_ids])
        elif config.crawler_type.value == "creator" and config.creator_ids:
            cmd.extend(["--creator_id", config.creator_ids])

        if config.start_page != 1:
            cmd.extend(["--start", str(config.start_page)])

        cmd.extend(["--get_comment", "true" if config.enable_comments else "false"])
        cmd.extend(["--get_sub_comment", "true" if config.enable_sub_comments else "false"])
        cmd.extend(["--enable_media", "true" if config.enable_media else "false"])
        cmd.extend(["--enable_wordcloud", "true" if config.enable_wordcloud else "false"])

        if config.max_notes_count is not None:
            cmd.extend(["--crawler_max_notes_count", str(config.max_notes_count)])

        if config.max_comments_count is not None:
            cmd.extend(["--max_comments_count_singlenotes", str(config.max_comments_count)])

        cmd.extend(["--max_concurrency_num", str(config.max_concurrency_num)])
        cmd.extend(["--sleep_seconds", str(config.sleep_seconds)])

        if config.save_data_path:
            cmd.extend(["--save_data_path", config.save_data_path])

        if config.cookies:
            cmd.extend(["--cookies", config.cookies])

        cmd.extend(["--headless", "true" if config.headless else "false"])
        cmd.extend(["--enable_cdp_mode", "true" if config.enable_cdp_mode else "false"])
        cmd.extend(["--cdp_connect_existing", "true" if config.cdp_connect_existing else "false"])
        cmd.extend(["--save_login_state", "true" if config.save_login_state else "false"])
        cmd.extend(["--xhs_international", "true" if config.xhs_international else "false"])
        cmd.extend(["--disable_ssl_verify", "true" if config.disable_ssl_verify else "false"])
        cmd.extend(["--enable_ip_proxy", "true" if config.enable_ip_proxy else "false"])
        cmd.extend(["--ip_proxy_pool_count", str(config.ip_proxy_pool_count)])
        cmd.extend(["--ip_proxy_provider_name", config.ip_proxy_provider_name.value])

        if config.static_proxy_url:
            cmd.extend(["--static_proxy_url", config.static_proxy_url])

        cmd.extend(["--xhs_sort_type", config.xhs_sort_type.value])
        cmd.extend(["--douyin_publish_time", str(config.douyin_publish_time.value)])
        cmd.extend(["--weibo_search_type", config.weibo_search_type.value])
        cmd.extend(["--enable_weibo_full_text", "true" if config.enable_weibo_full_text else "false"])

        if config.tieba_names:
            cmd.extend(["--tieba_names", config.tieba_names])

        cmd.extend(["--bili_search_mode", config.bili_search_mode.value])
        cmd.extend(["--bili_start_day", config.bili_start_day])
        cmd.extend(["--bili_end_day", config.bili_end_day])
        cmd.extend(["--bili_max_notes_per_day", str(config.bili_max_notes_per_day)])
        cmd.extend(["--bili_qn", str(config.bili_qn)])
        cmd.extend(["--bili_creator_mode", "true" if config.bili_creator_mode else "false"])
        cmd.extend(["--bili_start_contacts_page", str(config.bili_start_contacts_page)])
        cmd.extend(["--bili_max_contacts_count", str(config.bili_max_contacts_count)])
        cmd.extend(["--bili_max_dynamics_count", str(config.bili_max_dynamics_count)])

        return cmd

    async def _read_output(self, task_id: str):
        """Asynchronously read process output for one run."""
        run = self._runs.get(task_id)
        if not run or not run.process:
            return

        loop = asyncio.get_event_loop()
        try:
            while run.process and run.process.poll() is None:
                line = await loop.run_in_executor(None, run.process.stdout.readline)
                if line:
                    line = line.strip()
                    if line:
                        level = self._parse_log_level(line)
                        entry = self._create_log_entry(run, line, level)
                        await self._push_log(entry)

            if run.process and run.process.stdout:
                remaining = await loop.run_in_executor(None, run.process.stdout.read)
                if remaining:
                    for line in remaining.strip().split("\n"):
                        if line.strip():
                            level = self._parse_log_level(line)
                            entry = self._create_log_entry(run, line.strip(), level)
                            await self._push_log(entry)

            if run.status == "running":
                exit_code = run.process.returncode if run.process else -1
                if exit_code == 0:
                    entry = self._create_log_entry(run, "Crawler completed successfully", "success")
                    run.status = "completed"
                else:
                    entry = self._create_log_entry(run, f"Crawler exited with code: {exit_code}", "warning")
                    run.status = "error"
                await self._push_log(entry)
                run.finished_at = datetime.now()
        except asyncio.CancelledError:
            pass
        except Exception as exc:
            entry = self._create_log_entry(run, f"Error reading output: {exc}", "error")
            await self._push_log(entry)
            run.status = "error"
            run.finished_at = datetime.now()
        finally:
            await self._start_queued_runs()


# Global singleton
crawler_manager = CrawlerManager()
