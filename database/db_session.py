# -*- coding: utf-8 -*-
# Copyright (c) 2025 relakkes@gmail.com
#
# This file is part of MediaCrawler project.
# Repository: https://github.com/NanmiCoder/MediaCrawler/blob/main/database/db_session.py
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

import os

from sqlalchemy import inspect, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import Session, sessionmaker, with_loader_criteria
from sqlalchemy import event
from contextlib import asynccontextmanager
from .models import Base, TaskScopedMixin
import config
from config.db_config import mysql_db_config, sqlite_db_config, postgres_db_config

# Keep a cache of engines
_engines = {}


@event.listens_for(Session, "before_flush")
def _attach_task_id(session, flush_context, instances):
    task_id = os.getenv("MEDIACRAWLER_TASK_ID", "")
    if not task_id:
        return
    for obj in list(session.new) + list(session.dirty):
        if hasattr(obj, "task_id"):
            setattr(obj, "task_id", task_id)


@event.listens_for(Session, "do_orm_execute")
def _scope_task_id_statements(execute_state):
    task_id = os.getenv("MEDIACRAWLER_TASK_ID", "")
    if not task_id:
        return
    statement = execute_state.statement
    if execute_state.is_select:
        for mapper in Base.registry.mappers:
            model = mapper.class_
            if issubclass(model, TaskScopedMixin):
                statement = statement.options(
                    with_loader_criteria(
                        model,
                        lambda cls: cls.task_id == task_id,
                        include_aliases=True,
                    )
                )
        execute_state.statement = statement
        return
    if execute_state.is_update or execute_state.is_delete:
        table = getattr(statement, "table", None)
        if table is not None and "task_id" in table.c:
            statement = statement.where(table.c.task_id == task_id)
            if execute_state.is_update:
                statement = statement.values(task_id=task_id)
            execute_state.statement = statement


async def create_database_if_not_exists(db_type: str):
    if db_type == "mysql" or db_type == "db":
        # Connect to the server without a database
        server_url = f"mysql+asyncmy://{mysql_db_config['user']}:{mysql_db_config['password']}@{mysql_db_config['host']}:{mysql_db_config['port']}"
        engine = create_async_engine(server_url, echo=False)
        async with engine.connect() as conn:
            await conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {mysql_db_config['db_name']}"))
        await engine.dispose()
    elif db_type == "postgres":
        # Connect to the default 'postgres' database
        server_url = f"postgresql+asyncpg://{postgres_db_config['user']}:{postgres_db_config['password']}@{postgres_db_config['host']}:{postgres_db_config['port']}/postgres"
        print(f"[init_db] Connecting to Postgres: host={postgres_db_config['host']}, port={postgres_db_config['port']}, user={postgres_db_config['user']}, dbname=postgres")
        # Isolation level AUTOCOMMIT is required for CREATE DATABASE
        engine = create_async_engine(server_url, echo=False, isolation_level="AUTOCOMMIT")
        async with engine.connect() as conn:
            # Check if database exists
            result = await conn.execute(text(f"SELECT 1 FROM pg_database WHERE datname = '{postgres_db_config['db_name']}'"))
            if not result.scalar():
                await conn.execute(text(f"CREATE DATABASE {postgres_db_config['db_name']}"))
        await engine.dispose()


def get_async_engine(db_type: str = None):
    if db_type is None:
        db_type = config.SAVE_DATA_OPTION

    if db_type in _engines:
        return _engines[db_type]

    if db_type in ["json", "jsonl", "csv"]:
        return None

    if db_type == "sqlite":
        db_url = f"sqlite+aiosqlite:///{sqlite_db_config['db_path']}"
    elif db_type == "mysql" or db_type == "db":
        db_url = f"mysql+asyncmy://{mysql_db_config['user']}:{mysql_db_config['password']}@{mysql_db_config['host']}:{mysql_db_config['port']}/{mysql_db_config['db_name']}"
    elif db_type == "postgres":
        db_url = f"postgresql+asyncpg://{postgres_db_config['user']}:{postgres_db_config['password']}@{postgres_db_config['host']}:{postgres_db_config['port']}/{postgres_db_config['db_name']}"
    else:
        raise ValueError(f"Unsupported database type: {db_type}")

    engine = create_async_engine(db_url, echo=False)
    _engines[db_type] = engine
    return engine


async def create_tables(db_type: str = None):
    if db_type is None:
        db_type = config.SAVE_DATA_OPTION
    await create_database_if_not_exists(db_type)
    engine = get_async_engine(db_type)
    if engine:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            await conn.run_sync(_ensure_task_id_columns)


def _quoted_identifier(name: str, dialect_name: str) -> str:
    safe = name.replace('"', '""').replace("`", "``")
    if dialect_name == "mysql":
        return f"`{safe}`"
    return f'"{safe}"'


def _ensure_task_id_columns(sync_conn) -> None:
    inspector = inspect(sync_conn)
    dialect_name = sync_conn.dialect.name
    for table in Base.metadata.sorted_tables:
        if "task_id" not in table.c:
            continue
        if not inspector.has_table(table.name):
            continue
        existing_columns = {column["name"] for column in inspector.get_columns(table.name)}
        if "task_id" in existing_columns:
            continue
        table_name = _quoted_identifier(table.name, dialect_name)
        sync_conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN task_id VARCHAR(64) DEFAULT ''"))


@asynccontextmanager
async def get_session() -> AsyncSession:
    engine = get_async_engine(config.SAVE_DATA_OPTION)
    if not engine:
        yield None
        return
    AsyncSessionFactory = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    session = AsyncSessionFactory()
    try:
        yield session
        await session.commit()
    except Exception as e:
        await session.rollback()
        raise e
    finally:
        await session.close()
