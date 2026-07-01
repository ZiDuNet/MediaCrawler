const platforms = [
  {
    value: "xhs",
    label: "小红书",
    hint: "笔记、评论、图片/视频、作者主页",
    logo: "/logos/xiaohongshu_logo.png",
    tag: "XHS",
    media: ["图片", "视频"],
    subComments: true,
    capabilities: ["笔记详情", "关键词笔记", "作者主页", "一级评论", "二级评论", "图片下载", "视频下载"],
  },
  {
    value: "dy",
    label: "抖音",
    hint: "视频、图集、评论、作者主页",
    logo: "/logos/douyin.png",
    tag: "DY",
    media: ["图片", "视频"],
    subComments: true,
    capabilities: ["视频详情", "关键词视频", "作者主页视频", "一级评论", "二级评论", "图片下载", "视频下载"],
  },
  {
    value: "ks",
    label: "快手",
    hint: "视频、评论、作者主页",
    tag: "KS",
    media: [],
    subComments: true,
    capabilities: ["视频详情", "关键词视频", "作者主页视频", "一级评论", "二级评论"],
  },
  {
    value: "bili",
    label: "B站",
    hint: "视频、评论、UP主资料、粉丝/关注/动态",
    logo: "/logos/bilibili_logo.png",
    tag: "BILI",
    media: ["视频"],
    subComments: true,
    capabilities: ["视频详情", "关键词视频", "UP 主视频", "UP 主资料", "粉丝/关注/动态", "一级评论", "二级评论", "视频下载"],
  },
  {
    value: "wb",
    label: "微博",
    hint: "博文、评论、图片、用户主页",
    tag: "WB",
    media: ["图片"],
    subComments: false,
    capabilities: ["微博详情", "关键词博文", "用户主页", "一级评论", "图片下载", "长文全文"],
  },
  {
    value: "tieba",
    label: "贴吧",
    hint: "帖子、回复、用户主页",
    tag: "TIE",
    media: [],
    subComments: true,
    capabilities: ["帖子详情", "按贴吧名称采帖子", "用户主页帖子", "楼层回复", "楼中楼"],
  },
  {
    value: "zhihu",
    label: "知乎",
    hint: "回答、文章、视频信息、评论、作者资料",
    tag: "ZHI",
    media: [],
    subComments: true,
    capabilities: ["回答", "文章", "视频信息", "作者资料", "一级评论", "二级评论"],
  },
];

const taskTemplates = {
  xhs: [
    { name: "小红书关键词笔记采集", mode: "search", comments: true, media: false, wordcloud: false, hint: "按关键词采笔记和主评论" },
    { name: "小红书评论采集", mode: "detail", comments: true, subComments: true, media: false, hint: "粘贴笔记链接或 ID，重点抓评论" },
    { name: "小红书图文/视频素材下载", mode: "detail", comments: false, media: true, hint: "粘贴笔记链接或 ID，下载图片/视频" },
    { name: "小红书作者主页采集", mode: "creator", comments: true, media: false, hint: "采作者主页内容和评论" },
  ],
  dy: [
    { name: "抖音关键词视频采集", mode: "search", comments: true, media: false, hint: "按关键词采视频、图集和主评论" },
    { name: "抖音评论采集", mode: "detail", comments: true, subComments: true, media: false, hint: "粘贴视频链接或 ID，抓主评论和回复" },
    { name: "抖音视频/图集下载", mode: "detail", comments: false, media: true, hint: "粘贴视频链接或 ID，下载媒体文件" },
    { name: "抖音作者主页视频采集", mode: "creator", comments: true, media: false, hint: "采指定作者主页视频" },
  ],
  ks: [
    { name: "快手关键词视频采集", mode: "search", comments: true, media: false, hint: "按关键词采视频和评论" },
    { name: "快手评论采集", mode: "detail", comments: true, subComments: true, media: false, hint: "粘贴视频链接或 ID，抓评论" },
    { name: "快手作者主页视频采集", mode: "creator", comments: true, media: false, hint: "采指定作者主页视频" },
  ],
  bili: [
    { name: "B站关键词视频采集", mode: "search", comments: true, media: false, hint: "按关键词采视频和评论" },
    { name: "B站评论采集", mode: "detail", comments: true, subComments: true, media: false, hint: "粘贴 BV 号或视频链接，抓评论" },
    { name: "B站视频下载", mode: "detail", comments: false, media: true, hint: "粘贴 BV 号或视频链接，下载视频文件" },
    { name: "B站 UP 主视频采集", mode: "creator", comments: true, media: false, creatorMode: true, hint: "采 UP 主主页视频" },
    { name: "B站 UP 主资料/粉丝/动态", mode: "creator", comments: false, media: false, creatorMode: false, hint: "采 UP 主资料、粉丝、关注和动态" },
  ],
  wb: [
    { name: "微博关键词博文采集", mode: "search", comments: true, media: false, hint: "按关键词采微博和评论" },
    { name: "微博评论采集", mode: "detail", comments: true, media: false, hint: "粘贴微博链接或 ID，抓评论" },
    { name: "微博图片下载", mode: "detail", comments: false, media: true, hint: "粘贴微博链接或 ID，下载图片" },
    { name: "微博用户主页采集", mode: "creator", comments: true, media: false, hint: "采指定用户主页微博" },
  ],
  tieba: [
    { name: "贴吧按名称采帖子", mode: "search", comments: true, subComments: true, media: false, hint: "填写贴吧名称，采帖子和回复" },
    { name: "贴吧帖子回复采集", mode: "detail", comments: true, subComments: true, media: false, hint: "粘贴帖子链接或 ID，抓楼层和楼中楼" },
    { name: "贴吧用户主页采集", mode: "creator", comments: false, media: false, hint: "采指定用户主页帖子" },
  ],
  zhihu: [
    { name: "知乎关键词内容采集", mode: "search", comments: true, media: false, hint: "采回答、文章、视频信息和评论" },
    { name: "知乎评论采集", mode: "detail", comments: true, subComments: true, media: false, hint: "粘贴回答/文章/视频链接，抓评论" },
    { name: "知乎作者资料采集", mode: "creator", comments: false, media: false, hint: "采作者资料和内容" },
  ],
};

const state = {
  platform: "xhs",
  selectedTemplateIndex: 0,
  selectedFile: "",
  selectedRunId: "",
  resultFiles: [],
  resultSet: { summary: {}, contents: [], comments: [], resources: [], files: [] },
  resultTab: "contents",
  activeDbTab: "mysql",
  editingTaskId: "",
  tasks: [],
  runs: [],
  toggles: {
    enableComments: true,
    enableSubComments: false,
    enableMedia: false,
    enableWordcloud: false,
    enableWeiboFullText: true,
    biliCreatorMode: true,
    enableCdpMode: true,
    cdpConnectExisting: true,
    saveLoginState: true,
    headless: false,
    enableIpProxy: false,
    xhsInternational: false,
    disableSslVerify: false,
  },
  toastTimer: 0,
};

const els = {
  navItems: document.querySelectorAll(".nav-item"),
  workspaces: document.querySelectorAll(".workspace"),
  platformGrid: document.querySelector("#platformGrid"),
  platformSelect: document.querySelector("#platformSelect"),
  templateSelect: document.querySelector("#templateSelect"),
  taskTemplates: document.querySelector("#taskTemplates"),
  capabilityList: document.querySelector("#capabilityList"),
  crawlerForm: document.querySelector("#crawlerForm"),
  taskName: document.querySelector("#taskName"),
  taskRemark: document.querySelector("#taskRemark"),
  crawlerType: document.querySelector("#crawlerType"),
  loginType: document.querySelector("#loginType"),
  keywordsField: document.querySelector("#keywordsField"),
  specifiedField: document.querySelector("#specifiedField"),
  creatorField: document.querySelector("#creatorField"),
  keywords: document.querySelector("#keywords"),
  specifiedIds: document.querySelector("#specifiedIds"),
  creatorIds: document.querySelector("#creatorIds"),
  maxNotes: document.querySelector("#maxNotes"),
  maxComments: document.querySelector("#maxComments"),
  startPage: document.querySelector("#startPage"),
  saveOption: document.querySelector("#saveOption"),
  taskStorageDetails: document.querySelector("#taskStorageDetails"),
  storageHint: document.querySelector("#storageHint"),
  sqliteStorageHint: document.querySelector("#sqliteStorageHint"),
  taskDbConfig: document.querySelector("#taskDbConfig"),
  cookies: document.querySelector("#cookies"),
  commandPreview: document.querySelector("#commandPreview"),
  startCurrentBtn: document.querySelector("#startCurrentBtn"),
  saveTaskBtn: document.querySelector("#saveTaskBtn"),
  envCheckBtn: document.querySelector("#envCheckBtn"),
  clearLogsBtn: document.querySelector("#clearLogsBtn"),
  showAllLogsBtn: document.querySelector("#showAllLogsBtn"),
  stopSelectedBtn: document.querySelector("#stopSelectedBtn"),
  logStream: document.querySelector("#logStream"),
  statusPill: document.querySelector("#statusPill"),
  statusRunningCount: document.querySelector("#statusRunningCount"),
  statusQueuedCount: document.querySelector("#statusQueuedCount"),
  statusCompletedCount: document.querySelector("#statusCompletedCount"),
  statusParallelCount: document.querySelector("#statusParallelCount"),
  runList: document.querySelector("#runList"),
  selectedRunTitle: document.querySelector("#selectedRunTitle"),
  selectedRunMeta: document.querySelector("#selectedRunMeta"),
  sideStatus: document.querySelector("#sideStatus"),
  sideMeta: document.querySelector("#sideMeta"),
  heroStatus: document.querySelector("#heroStatus"),
  heroRuntime: document.querySelector("#heroRuntime"),
  dataRootLabel: document.querySelector("#dataRootLabel"),
  dataRootPath: document.querySelector("#dataRootPath"),
  resultCountLabel: document.querySelector("#resultCountLabel"),
  resultKindLabel: document.querySelector("#resultKindLabel"),
  taskSearchFilter: document.querySelector("#taskSearchFilter"),
  taskPlatformFilter: document.querySelector("#taskPlatformFilter"),
  taskStatusFilter: document.querySelector("#taskStatusFilter"),
  refreshTasksBtn: document.querySelector("#refreshTasksBtn"),
  taskList: document.querySelector("#taskList"),
  refreshDataBtn: document.querySelector("#refreshDataBtn"),
  dataTaskFilter: document.querySelector("#dataTaskFilter"),
  resultTaskSelect: document.querySelector("#resultTaskSelect"),
  resultTaskSummary: document.querySelector("#resultTaskSummary"),
  dataPlatformFilter: document.querySelector("#dataPlatformFilter"),
  resultTaskSearch: document.querySelector("#resultTaskSearch"),
  resultTaskList: document.querySelector("#resultTaskList"),
  dataKindFilter: document.querySelector("#dataKindFilter"),
  dataTypeFilter: document.querySelector("#dataTypeFilter"),
  dataStats: document.querySelector("#dataStats"),
  resultHandoff: document.querySelector("#resultHandoff"),
  fileList: document.querySelector("#fileList"),
  contentList: document.querySelector("#contentList"),
  commentList: document.querySelector("#commentList"),
  resourceGrid: document.querySelector("#resourceGrid"),
  resultTitle: document.querySelector("#resultTitle"),
  previewTitle: document.querySelector("#previewTitle"),
  previewMeta: document.querySelector("#previewMeta"),
  previewTable: document.querySelector("#previewTable"),
  downloadLink: document.querySelector("#downloadLink"),
  xhsSortType: document.querySelector("#xhsSortType"),
  douyinPublishTime: document.querySelector("#douyinPublishTime"),
  weiboSearchType: document.querySelector("#weiboSearchType"),
  tiebaNames: document.querySelector("#tiebaNames"),
  biliSearchMode: document.querySelector("#biliSearchMode"),
  biliQn: document.querySelector("#biliQn"),
  biliStartDay: document.querySelector("#biliStartDay"),
  biliEndDay: document.querySelector("#biliEndDay"),
  biliMaxNotesPerDay: document.querySelector("#biliMaxNotesPerDay"),
  biliStartContactsPage: document.querySelector("#biliStartContactsPage"),
  biliMaxContactsCount: document.querySelector("#biliMaxContactsCount"),
  biliMaxDynamicsCount: document.querySelector("#biliMaxDynamicsCount"),
  proxyProvider: document.querySelector("#proxyProvider"),
  proxyPoolCount: document.querySelector("#proxyPoolCount"),
  staticProxyUrl: document.querySelector("#staticProxyUrl"),
  kdlSecretId: document.querySelector("#kdlSecretId"),
  kdlSignature: document.querySelector("#kdlSignature"),
  kdlUserName: document.querySelector("#kdlUserName"),
  kdlUserPwd: document.querySelector("#kdlUserPwd"),
  wandouAppKey: document.querySelector("#wandouAppKey"),
  browserMode: document.querySelector("#browserMode"),
  initDbBtn: document.querySelector("#initDbBtn"),
  mysqlHost: document.querySelector("#mysqlHost"),
  mysqlPort: document.querySelector("#mysqlPort"),
  mysqlUser: document.querySelector("#mysqlUser"),
  mysqlPassword: document.querySelector("#mysqlPassword"),
  mysqlDatabase: document.querySelector("#mysqlDatabase"),
  postgresHost: document.querySelector("#postgresHost"),
  postgresPort: document.querySelector("#postgresPort"),
  postgresUser: document.querySelector("#postgresUser"),
  postgresPassword: document.querySelector("#postgresPassword"),
  postgresDatabase: document.querySelector("#postgresDatabase"),
  mongodbHost: document.querySelector("#mongodbHost"),
  mongodbPort: document.querySelector("#mongodbPort"),
  mongodbUser: document.querySelector("#mongodbUser"),
  mongodbPassword: document.querySelector("#mongodbPassword"),
  mongodbDatabase: document.querySelector("#mongodbDatabase"),
  maxParallelTasks: document.querySelector("#maxParallelTasks"),
  maxConcurrency: document.querySelector("#maxConcurrency"),
  sleepSeconds: document.querySelector("#sleepSeconds"),
  saveDataPath: document.querySelector("#saveDataPath"),
  resultRunMode: document.querySelector("#resultRunMode"),
  toast: document.querySelector("#toast"),
};

function platformLabel(value) {
  return platforms.find((platform) => platform.value === value)?.label || value || "-";
}

function selectedPlatform() {
  return platforms.find((platform) => platform.value === state.platform) || platforms[0];
}

function clampNumber(value, fallback) {
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
}

function fmtBytes(bytes) {
  if (!bytes) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  let size = bytes;
  let index = 0;
  while (size >= 1024 && index < units.length - 1) {
    size /= 1024;
    index += 1;
  }
  return `${size.toFixed(size >= 10 || index === 0 ? 0 : 1)} ${units[index]}`;
}

function fmtTime(ts) {
  if (!ts) return "-";
  const date = new Date(typeof ts === "number" ? ts * 1000 : ts);
  if (Number.isNaN(date.getTime())) return "-";
  return date.toLocaleString("zh-CN", { hour12: false });
}

function fmtDuration(seconds) {
  if (seconds == null) return "-";
  const s = Math.max(0, Number(seconds) || 0);
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const rest = s % 60;
  if (h) return `${h}小时${m}分`;
  if (m) return `${m}分${rest}秒`;
  return `${rest}秒`;
}

function statusText(status) {
  return {
    idle: "准备就绪",
    queued: "排队中",
    running: "运行中",
    stopping: "停止中",
    stopped: "已停止",
    completed: "已完成",
    error: "失败",
    saved: "已保存",
  }[status] || status || "准备就绪";
}

function typeText(type) {
  return {
    search: "关键词采集",
    detail: "链接/ID 采集",
    creator: "作者主页采集",
  }[type] || type || "-";
}

function runModeText(mode) {
  return {
    incremental: "增量保留",
    overwrite: "覆盖上次",
  }[mode] || "增量保留";
}

function saveOptionText(option) {
  return {
    excel: "Excel 文件",
    csv: "CSV 文件",
    json: "JSON 文件",
    jsonl: "JSONL 源数据",
    sqlite: "SQLite 本地库",
    db: "MySQL 数据库",
    postgres: "PostgreSQL 数据库",
    mongodb: "MongoDB 数据库",
  }[option] || option || "JSONL 源数据";
}

function saveOptionShort(option) {
  return {
    excel: "Excel",
    csv: "CSV",
    json: "JSON",
    jsonl: "JSONL",
    sqlite: "SQLite",
    db: "MySQL",
    postgres: "PostgreSQL",
    mongodb: "MongoDB",
  }[option] || option || "JSONL";
}

function fileTypeText(type) {
  return {
    xlsx: "Excel",
    xls: "Excel",
    csv: "CSV",
    json: "JSON",
    jsonl: "JSONL",
    db: "SQLite",
    sqlite: "SQLite",
    sqlite3: "SQLite",
    mp4: "MP4",
    mov: "MOV",
    m4v: "M4V",
    webm: "WEBM",
    jpg: "JPG",
    jpeg: "JPG",
    png: "PNG",
    webp: "WEBP",
    gif: "GIF",
  }[String(type || "").toLowerCase()] || String(type || "文件").toUpperCase();
}

function isDatabaseSaveOption(option) {
  return ["db", "postgres", "mongodb"].includes(option);
}

function isDatabaseArtifactSaveOption(option) {
  return ["sqlite", "db", "postgres", "mongodb"].includes(option);
}

function isExportableSaveOption(option) {
  return ["excel", "csv", "json", "jsonl"].includes(option);
}

function platformSqlTables(platform) {
  return {
    xhs: ["xhs_note", "xhs_note_comment", "xhs_creator"],
    dy: ["douyin_aweme", "douyin_aweme_comment", "dy_creator"],
    ks: ["kuaishou_video", "kuaishou_video_comment"],
    bili: ["bilibili_video", "bilibili_video_comment", "bilibili_up_info", "bilibili_contact_info", "bilibili_up_dynamic"],
    wb: ["weibo_note", "weibo_note_comment", "weibo_creator"],
    tieba: ["tieba_note", "tieba_comment", "tieba_creator"],
    zhihu: ["zhihu_content", "zhihu_comment", "zhihu_creator"],
  }[platform] || [];
}

function platformMongoCollections(platform) {
  const prefix = {
    xhs: "xhs",
    dy: "douyin",
    ks: "kuaishou",
    bili: "bilibili",
    wb: "weibo",
    tieba: "tieba",
    zhihu: "zhihu",
  }[platform] || platform || "platform";
  return [`${prefix}_contents`, `${prefix}_comments`, `${prefix}_creators`];
}

function taskStorageInfo(task = selectedResultTask(), resultSet = state.resultSet || {}) {
  const payload = task?.payload || {};
  const manifestStorage = resultSet.manifest?.storage || {};
  const option = manifestStorage.output_format || payload.save_option || task?.summary?.save_option || "jsonl";
  const taskId = task?.id || resultSet.manifest?.task_id || "";
  const outputDir = manifestStorage.output_dir || payload.save_data_path || (taskId ? `data/tasks/${taskId}` : "data/tasks/任务ID");
  return {
    option,
    taskId,
    outputDir,
    runMode: manifestStorage.run_mode || payload.result_run_mode || task?.summary?.result_run_mode || "incremental",
    sqliteFile: manifestStorage.sqlite_file || (option === "sqlite" ? `${outputDir}/sqlite_tables.db` : ""),
    mysql: {
      host: payload.mysql_host || "localhost",
      port: payload.mysql_port || 3306,
      database: payload.mysql_database || "media_crawler",
    },
    postgres: {
      host: payload.postgres_host || "localhost",
      port: payload.postgres_port || 5432,
      database: payload.postgres_database || "media_crawler",
    },
    mongodb: {
      host: payload.mongodb_host || "localhost",
      port: payload.mongodb_port || 27017,
      database: payload.mongodb_database || "media_crawler",
    },
  };
}

function resultStorageLine(task, resultSet = state.resultSet || {}) {
  const storage = taskStorageInfo(task, resultSet);
  if (storage.option === "sqlite") return `保存位置：${storage.sqliteFile || storage.outputDir}`;
  if (storage.option === "db") return `保存位置：MySQL ${storage.mysql.host}:${storage.mysql.port}/${storage.mysql.database}`;
  if (storage.option === "postgres") return `保存位置：PostgreSQL ${storage.postgres.host}:${storage.postgres.port}/${storage.postgres.database}`;
  if (storage.option === "mongodb") return `保存位置：MongoDB ${storage.mongodb.host}:${storage.mongodb.port}/${storage.mongodb.database}`;
  return `保存位置：${storage.outputDir}`;
}

function resultEmptyHint(kind) {
  const task = selectedResultTask();
  const storage = taskStorageInfo(task);
  const status = task?.run_status || "saved";
  if (!task) return "先从左侧选择一个任务。";
  if (storage.option === "sqlite") {
    return "这个任务保存到 SQLite 本地库，请到“文件下载”里下载 sqlite_tables.db。";
  }
  if (isDatabaseSaveOption(storage.option)) {
    return `这个任务保存到 ${saveOptionText(storage.option)}，请按上方 task_id 到数据库读取。`;
  }
  if (status === "running" || status === "queued") return "任务还在运行，稍后刷新会看到结果。";
  if (kind === "comments") return "这个任务还没有评论结果。创建任务时打开“主评论”后，评论会按内容 ID 关联到内容下面。";
  if (kind === "resources") return "这个任务还没有图片或视频。创建任务时打开“下载图片/视频”后，资源会并排显示并可下载。";
  if (kind === "files") return "这个任务还没有可下载文件。任务完成后，文件会出现在这里。";
  return "这个任务还没有内容结果。任务完成后，视频、笔记、帖子或图集会按内容 ID 汇总在这里。";
}

function toast(message) {
  window.clearTimeout(state.toastTimer);
  els.toast.textContent = message;
  els.toast.classList.add("is-visible");
  state.toastTimer = window.setTimeout(() => {
    els.toast.classList.remove("is-visible");
  }, 2600);
}

function updateExportButtons(task = selectedResultTask(), resultSet = state.resultSet || {}) {
  const storage = taskStorageInfo(task, resultSet);
  const disabled = !task || !isExportableSaveOption(storage.option);
  document.querySelectorAll("[data-export-format]").forEach((button) => {
    button.disabled = disabled;
    button.title = disabled
      ? (task ? "数据库类任务请在文件下载或数据库中查看结果" : "先选择一个任务")
      : "导出当前任务结果";
  });
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function api(path, options = {}) {
  return fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  }).then(async (response) => {
    const contentType = response.headers.get("content-type") || "";
    const body = contentType.includes("application/json") ? await response.json() : await response.text();
    if (!response.ok) {
      const detail = typeof body === "object" ? body.detail || JSON.stringify(body) : body;
      throw new Error(detail || `HTTP ${response.status}`);
    }
    return body;
  });
}

function setBusy(button, busy) {
  if (!button) return;
  button.disabled = busy;
  button.style.opacity = busy ? "0.66" : "";
}

function databaseTypeForSaveOption(option = els.saveOption?.value) {
  return {
    db: "mysql",
    postgres: "postgres",
    mongodb: "mongodb",
  }[option] || state.activeDbTab || "mysql";
}

function syncDatabaseTabs(type = state.activeDbTab) {
  state.activeDbTab = type || "mysql";
  document.querySelectorAll(".database-tab").forEach((tab) => {
    tab.classList.toggle("is-active", tab.dataset.dbTab === state.activeDbTab);
  });
  document.querySelectorAll(".db-panel").forEach((panel) => {
    panel.classList.toggle("is-active", panel.dataset.dbPanel === state.activeDbTab);
  });
}

function updateStorageFields() {
  const option = els.saveOption?.value || "jsonl";
  const isDatabase = ["db", "postgres", "mongodb"].includes(option);
  const isSqlite = option === "sqlite";
  const descriptions = {
    excel: "跑完会在任务目录生成 Excel，结果页也可以再导出 CSV 或源数据。",
    csv: "跑完会在任务目录生成 CSV，结果页也可以再导出 Excel 或源数据。",
    jsonl: "跑完会保存源数据，适合后续做词云、二次清洗和批量导出。",
    json: "跑完会保存 JSON 源数据，适合预览和二次处理。",
  };

  if (els.storageHint) {
    els.storageHint.classList.toggle("is-hidden", isSqlite);
    els.storageHint.textContent = isDatabase
      ? "当前任务会直接写入你下面填写的数据库。任务仍会保留清单，结果页可按任务查看和下载可用文件。"
      : descriptions[option] || "跑完后在“结果”页选择任务，可预览内容、图片/视频，并按需要导出。";
  }
  if (els.sqliteStorageHint) {
    els.sqliteStorageHint.classList.toggle("is-hidden", !isSqlite);
  }
  if (els.taskDbConfig) {
    els.taskDbConfig.classList.toggle("is-hidden", !isDatabase);
  }
  if (isDatabase) syncDatabaseTabs(databaseTypeForSaveOption(option));
}

function renderPlatforms() {
  const platformOptions = [`<option value="">全部平台</option>`]
    .concat(platforms.map((platform) => `<option value="${platform.value}">${platform.label}</option>`))
    .join("");
  els.dataPlatformFilter.innerHTML = [`<option value="">按平台筛选任务</option>`]
    .concat(platforms.map((platform) => `<option value="${platform.value}">${platform.label}</option>`))
    .join("");
  els.taskPlatformFilter.innerHTML = platformOptions;
  els.platformSelect.innerHTML = platforms
    .map((platform) => `<option value="${platform.value}">${platform.label}</option>`)
    .join("");
  els.platformSelect.value = state.platform;

  els.platformGrid.innerHTML = platforms
    .map((platform) => {
      const logo = platform.logo
        ? `<img src="${platform.logo}" alt="">`
        : `<span class="platform-fallback">${platform.tag}</span>`;
      return `
        <button class="platform-card ${platform.value === state.platform ? "is-active" : ""}" type="button" data-platform="${platform.value}">
          ${logo}
          <span>
            <strong>${platform.label}</strong>
            <small>${platform.hint}</small>
          </span>
        </button>
      `;
    })
    .join("");
}

function renderTaskTemplates() {
  const templates = taskTemplates[state.platform] || [];
  els.templateSelect.innerHTML = templates
    .map((template, index) => `<option value="${index}">${template.name}</option>`)
    .join("");
  const selectedIndex = Math.min(state.selectedTemplateIndex, Math.max(templates.length - 1, 0));
  els.templateSelect.value = String(selectedIndex);
  els.taskTemplates.innerHTML = templates
    .map((template, index) => `
      <button class="template-card ${selectedIndex === index ? "is-active" : ""}" type="button" data-template-index="${index}">
        <strong>${template.name}</strong>
        <span>${template.hint}</span>
      </button>
    `)
    .join("");
}

function renderCapabilities() {
  const platform = selectedPlatform();
  els.capabilityList.innerHTML = (platform.capabilities || [])
    .map((item) => `<span>${escapeHtml(item)}</span>`)
    .join("");
}

function renderPlatformOptions() {
  document.querySelectorAll("[data-platform-option]").forEach((panel) => {
    panel.classList.toggle("is-active", panel.dataset.platformOption === state.platform);
  });

  const platform = selectedPlatform();
  if (!platform.subComments) state.toggles.enableSubComments = false;
  if (!platform.media.length) state.toggles.enableMedia = false;
  updateToggleButtons();
}

function updateToggleButtons() {
  Object.entries(state.toggles).forEach(([key, value]) => {
    const button = document.querySelector(`[data-toggle="${key}"]`);
    if (button) button.classList.toggle("is-on", Boolean(value));
    const checkbox = document.querySelector(`[data-check-toggle="${key}"]`);
    if (checkbox) checkbox.checked = Boolean(value);
  });

  const platform = selectedPlatform();
  const subBtn = document.querySelector('[data-check-toggle="enableSubComments"], [data-toggle="enableSubComments"]');
  const mediaBtn = document.querySelector('[data-check-toggle="enableMedia"], [data-toggle="enableMedia"]');
  if (subBtn) {
    subBtn.disabled = !platform.subComments;
    subBtn.classList.toggle("is-disabled", !platform.subComments);
  }
  if (mediaBtn) {
    mediaBtn.disabled = !platform.media.length;
    mediaBtn.classList.toggle("is-disabled", !platform.media.length);
  }
  updateProxyFields();
}

function updateModeFields() {
  const mode = els.crawlerType.value;
  els.keywordsField.classList.toggle("is-hidden", mode !== "search");
  els.specifiedField.classList.toggle("is-hidden", mode !== "detail");
  els.creatorField.classList.toggle("is-hidden", mode !== "creator");
}

function applyTemplate(index) {
  const template = (taskTemplates[state.platform] || [])[index];
  if (!template) return;
  state.editingTaskId = "";
  state.selectedTemplateIndex = index;
  els.templateSelect.value = String(index);
  els.taskName.value = template.name;
  els.crawlerType.value = template.mode;
  state.toggles.enableComments = Boolean(template.comments);
  state.toggles.enableSubComments = Boolean(template.subComments);
  state.toggles.enableMedia = Boolean(template.media);
  state.toggles.enableWordcloud = Boolean(template.wordcloud);
  if (typeof template.creatorMode === "boolean") {
    state.toggles.biliCreatorMode = template.creatorMode;
  }
  updateModeFields();
  renderPlatformOptions();
  renderTaskTemplates();
  renderSummary();
}

function setPlatform(platform) {
  state.platform = platform;
  state.selectedTemplateIndex = 0;
  const template = (taskTemplates[platform] || [])[0];
  renderPlatforms();
  renderTaskTemplates();
  renderCapabilities();
  renderPlatformOptions();
  if (template) applyTemplate(0);
}

function buildDatabasePayload() {
  return {
    mysql_host: els.mysqlHost.value.trim() || "localhost",
    mysql_port: clampNumber(els.mysqlPort.value, 3306),
    mysql_user: els.mysqlUser.value.trim() || "root",
    mysql_password: els.mysqlPassword.value,
    mysql_database: els.mysqlDatabase.value.trim() || "media_crawler",
    postgres_host: els.postgresHost.value.trim() || "localhost",
    postgres_port: clampNumber(els.postgresPort.value, 5432),
    postgres_user: els.postgresUser.value.trim() || "postgres",
    postgres_password: els.postgresPassword.value,
    postgres_database: els.postgresDatabase.value.trim() || "media_crawler",
    mongodb_host: els.mongodbHost.value.trim() || "localhost",
    mongodb_port: clampNumber(els.mongodbPort.value, 27017),
    mongodb_user: els.mongodbUser.value.trim(),
    mongodb_password: els.mongodbPassword.value,
    mongodb_database: els.mongodbDatabase.value.trim() || "media_crawler",
  };
}

function applyBrowserMode() {
  const mode = els.browserMode.value;
  state.toggles.enableCdpMode = mode === "local";
  state.toggles.cdpConnectExisting = mode === "local";
  state.toggles.headless = mode === "headless";
  updateToggleButtons();
}

function setBrowserModeFromPayload(payload) {
  if (payload.headless) {
    els.browserMode.value = "headless";
  } else if (payload.enable_cdp_mode || payload.cdp_connect_existing) {
    els.browserMode.value = "local";
  } else {
    els.browserMode.value = "new";
  }
  applyBrowserMode();
}

function updateProxyFields() {
  document.querySelectorAll("[data-proxy-fields]").forEach((panel) => {
    panel.classList.toggle("is-active", panel.dataset.proxyFields === els.proxyProvider.value && state.toggles.enableIpProxy);
  });
  els.proxyProvider.disabled = !state.toggles.enableIpProxy;
  els.proxyPoolCount.disabled = !state.toggles.enableIpProxy;
}

async function loadRunnerSettings() {
  try {
    const settings = await api("/api/crawler/settings");
    els.maxParallelTasks.value = settings.max_parallel_tasks || 3;
  } catch {
    els.maxParallelTasks.value = 3;
  }
}

async function saveRunnerSettings() {
  try {
    const result = await api("/api/crawler/settings", {
      method: "POST",
      body: JSON.stringify({ max_parallel_tasks: clampNumber(els.maxParallelTasks.value, 3) }),
    });
    els.maxParallelTasks.value = result.max_parallel_tasks || els.maxParallelTasks.value;
    toast("并发任务数已更新");
    await refreshStatus();
  } catch (error) {
    toast(`并发设置保存失败：${error.message}`);
  }
}

function buildPayload() {
  applyBrowserMode();
  const payload = {
    platform: state.platform,
    task_name: els.taskName.value.trim(),
    task_remark: els.taskRemark.value.trim(),
    login_type: els.loginType.value,
    crawler_type: els.crawlerType.value,
    keywords: els.keywords.value.trim(),
    specified_ids: els.specifiedIds.value.trim(),
    creator_ids: els.creatorIds.value.trim(),
    start_page: clampNumber(els.startPage.value, 1),
    enable_comments: state.toggles.enableComments,
    enable_sub_comments: state.toggles.enableSubComments,
    enable_media: state.toggles.enableMedia,
    enable_wordcloud: state.toggles.enableWordcloud,
    save_option: els.saveOption.value,
    save_data_path: els.saveDataPath.value.trim(),
    result_run_mode: els.resultRunMode.value,
    cookies: els.cookies.value.trim(),
    headless: state.toggles.headless,
    enable_cdp_mode: state.toggles.enableCdpMode,
    cdp_connect_existing: state.toggles.cdpConnectExisting,
    save_login_state: state.toggles.saveLoginState,
    xhs_international: state.toggles.xhsInternational,
    disable_ssl_verify: state.toggles.disableSslVerify,
    enable_ip_proxy: state.toggles.enableIpProxy,
    ip_proxy_pool_count: clampNumber(els.proxyPoolCount.value, 2),
    ip_proxy_provider_name: els.proxyProvider.value,
    static_proxy_url: els.staticProxyUrl.value.trim(),
    kdl_secret_id: els.kdlSecretId.value.trim(),
    kdl_signature: els.kdlSignature.value.trim(),
    kdl_user_name: els.kdlUserName.value.trim(),
    kdl_user_pwd: els.kdlUserPwd.value,
    wandou_app_key: els.wandouAppKey.value.trim(),
    max_concurrency_num: clampNumber(els.maxConcurrency.value, 1),
    sleep_seconds: clampNumber(els.sleepSeconds.value, 2),
    xhs_sort_type: els.xhsSortType.value,
    douyin_publish_time: clampNumber(els.douyinPublishTime.value, 0),
    weibo_search_type: els.weiboSearchType.value,
    enable_weibo_full_text: state.toggles.enableWeiboFullText,
    tieba_names: els.tiebaNames.value.trim(),
    bili_search_mode: els.biliSearchMode.value,
    bili_start_day: els.biliStartDay.value || "2024-01-01",
    bili_end_day: els.biliEndDay.value || "2024-01-01",
    bili_max_notes_per_day: clampNumber(els.biliMaxNotesPerDay.value, 1),
    bili_qn: clampNumber(els.biliQn.value, 80),
    bili_creator_mode: state.toggles.biliCreatorMode,
    bili_start_contacts_page: clampNumber(els.biliStartContactsPage.value, 1),
    bili_max_contacts_count: clampNumber(els.biliMaxContactsCount.value, 100),
    bili_max_dynamics_count: clampNumber(els.biliMaxDynamicsCount.value, 50),
    ...buildDatabasePayload(),
  };

  payload.max_notes_count = els.maxNotes.value.trim() ? clampNumber(els.maxNotes.value, 20) : null;
  payload.max_comments_count = els.maxComments.value.trim() ? clampNumber(els.maxComments.value, 10) : null;
  return payload;
}

function validatePayload(payload) {
  if (payload.crawler_type === "search" && !payload.keywords && payload.platform !== "tieba") {
    return "请填写搜索词";
  }
  if (payload.crawler_type === "search" && payload.platform === "tieba" && !payload.tieba_names && !payload.keywords) {
    return "贴吧任务请填写贴吧名称或搜索词";
  }
  if (payload.crawler_type === "detail" && !payload.specified_ids) {
    return "请填写内容链接或 ID";
  }
  if (payload.crawler_type === "creator" && !payload.creator_ids) {
    return "请填写作者主页链接或 ID";
  }
  if (payload.login_type === "cookie" && !payload.cookies) {
    return "选择 Cookie 登录时，需要粘贴 Cookie";
  }
  if (payload.enable_wordcloud && !["json", "jsonl"].includes(payload.save_option)) {
    return "评论词云需要保存为 JSON 或 JSONL";
  }
  if (payload.enable_media && !selectedPlatform().media.length) {
    return `${selectedPlatform().label} 当前没有本地媒体下载实现`;
  }
  if (payload.enable_ip_proxy && payload.ip_proxy_provider_name === "static" && !payload.static_proxy_url) {
    return "启用静态代理时，请填写代理地址";
  }
  if (payload.enable_ip_proxy && payload.ip_proxy_provider_name === "kuaidaili") {
    if (!payload.kdl_secret_id || !payload.kdl_signature || !payload.kdl_user_name || !payload.kdl_user_pwd) {
      return "快代理需要填写 Secret ID、Signature、用户名和密码";
    }
  }
  if (payload.enable_ip_proxy && payload.ip_proxy_provider_name === "wandouhttp" && !payload.wandou_app_key) {
    return "豌豆 HTTP 需要填写 App Key";
  }
  if (payload.platform === "bili" && payload.bili_start_day > payload.bili_end_day) {
    return "B站开始日期不能晚于结束日期";
  }
  return "";
}

function buildTaskRecord() {
  const payload = buildPayload();
  return {
    id: state.editingTaskId || undefined,
    name: els.taskName.value.trim() || `${selectedPlatform().label}采集任务`,
    remark: els.taskRemark.value.trim(),
    payload,
  };
}

function buildCommandPreview(payload) {
  const parts = [
    platformLabel(payload.platform),
    typeText(payload.crawler_type),
    payload.enable_comments ? "采主评论" : "不采评论",
    payload.enable_sub_comments ? "采二级评论" : "",
    payload.enable_media ? `下载${selectedPlatform().media.join("/")}` : "",
    `保存到 ${saveOptionText(payload.save_option)}`,
    runModeText(payload.result_run_mode),
    payload.enable_ip_proxy ? `代理：${payload.ip_proxy_provider_name}` : "",
  ].filter(Boolean);
  return parts.join(" · ");
}

function renderSummary() {
  const payload = buildPayload();
  els.commandPreview.textContent = buildCommandPreview(payload);
}

async function startCrawler() {
  const payload = buildPayload();
  const error = validatePayload(payload);
  if (error) {
    toast(error);
    return;
  }
  try {
    setBusy(els.startCurrentBtn, true);
    const result = await api("/api/crawler/start", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    toast("任务已开始，结果区会自动刷新");
    if (result.task) state.tasks.unshift(result.task);
    await Promise.all([refreshStatus(), refreshTasks(), refreshData()]);
    activateSection("progress");
  } catch (error) {
    toast(`启动失败：${error.message}`);
  } finally {
    setBusy(els.startCurrentBtn, false);
  }
}

async function saveTask() {
  const record = buildTaskRecord();
  const error = validatePayload(record.payload);
  if (error) {
    toast(error);
    return;
  }
  try {
    setBusy(els.saveTaskBtn, true);
    const result = await api("/api/crawler/tasks", {
      method: "POST",
      body: JSON.stringify(record),
    });
    state.editingTaskId = result.task?.id || state.editingTaskId;
    toast("已保存到任务列表");
    await refreshTasks();
  } catch (error) {
    toast(`保存失败：${error.message}`);
  } finally {
    setBusy(els.saveTaskBtn, false);
  }
}

async function runSavedTask(taskId) {
  try {
    await api(`/api/crawler/tasks/${taskId}/run`, { method: "POST" });
    toast("任务已开始");
    await Promise.all([refreshStatus(), refreshTasks()]);
    activateSection("progress");
  } catch (error) {
    toast(`运行失败：${error.message}`);
  }
}

async function deleteTask(taskId) {
  try {
    await api(`/api/crawler/tasks/${taskId}`, { method: "DELETE" });
    toast("任务已删除");
    await refreshTasks();
  } catch (error) {
    toast(`删除失败：${error.message}`);
  }
}

async function stopCrawler(taskId = "") {
  if (typeof taskId !== "string") taskId = "";
  if (taskId === "__selected__") {
    taskId = state.selectedRunId;
    if (!taskId) {
      toast("先在左侧选择一个任务");
      return;
    }
  }
  try {
    if (taskId) setBusy(els.stopSelectedBtn, true);
    const url = taskId ? `/api/crawler/stop?task_id=${encodeURIComponent(taskId)}` : "/api/crawler/stop";
    await api(url, { method: "POST" });
    toast(taskId ? "正在停止选中任务" : "正在停止全部任务");
    await Promise.all([refreshStatus(), refreshTasks(), refreshData()]);
  } catch (error) {
    toast(`停止失败：${error.message}`);
  } finally {
    if (taskId) setBusy(els.stopSelectedBtn, false);
  }
}

async function checkEnv() {
  try {
    setBusy(els.envCheckBtn, true);
    const result = await api("/api/env/check");
    toast(result.success ? "环境检查通过" : `环境检查失败：${result.message}`);
    appendLog({
      level: result.success ? "success" : "warning",
      message: result.message,
      timestamp: new Date().toLocaleTimeString("zh-CN", { hour12: false }),
    });
  } catch (error) {
    toast(`环境检查失败：${error.message}`);
  } finally {
    setBusy(els.envCheckBtn, false);
  }
}

async function initDatabase() {
  const payload = { db_type: state.activeDbTab, ...buildDatabasePayload() };
  try {
    setBusy(els.initDbBtn, true);
    const result = await api("/api/crawler/database/init", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    toast(result.message || "数据库已初始化");
  } catch (error) {
    toast(`初始化失败：${error.message}`);
  } finally {
    setBusy(els.initDbBtn, false);
  }
}

async function refreshTasks() {
  const params = new URLSearchParams();
  const selectedResultTask = els.dataTaskFilter?.value || "";
  try {
    const result = await api(`/api/crawler/tasks?${params.toString()}`);
    state.tasks = result.tasks || [];
    renderTasks();
    renderResultTaskFilter(selectedResultTask);
  } catch (error) {
    els.taskList.innerHTML = `<div class="empty">任务加载失败：${escapeHtml(error.message)}</div>`;
  }
}

function renderResultTaskFilter(selectedId = "") {
  const platformFilter = els.dataPlatformFilter?.value || "";
  const visibleTasks = state.tasks.filter((task) => !platformFilter || task.platform === platformFilter);
  const nextSelectedId = selectedId && visibleTasks.some((task) => task.id === selectedId)
    ? selectedId
    : (visibleTasks[0]?.id || "");
  const options = [`<option value="">请选择任务</option>`].concat(
    visibleTasks.map((task) => {
      const label = `${task.name || "未命名任务"} · ${platformLabel(task.platform)} · ${statusText(task.run_status || "saved")}`;
      return `<option value="${escapeHtml(task.id)}">${escapeHtml(label)}</option>`;
    }),
  );
  els.dataTaskFilter.innerHTML = options.join("");
  if (els.resultTaskSelect) {
    els.resultTaskSelect.innerHTML = options.join("");
  }
  els.dataTaskFilter.value = nextSelectedId;
  if (els.resultTaskSelect) els.resultTaskSelect.value = nextSelectedId;
}

function renderTasks() {
  const keyword = els.taskSearchFilter.value.trim().toLowerCase();
  const platformFilter = els.taskPlatformFilter.value;
  const statusFilter = els.taskStatusFilter.value;
  const tasks = state.tasks.filter((task) => {
    const status = task.run_status || "saved";
    const text = `${task.name || ""} ${task.remark || ""}`.toLowerCase();
    return (!platformFilter || task.platform === platformFilter)
      && (!statusFilter || status === statusFilter)
      && (!keyword || text.includes(keyword));
  });

  if (!tasks.length) {
    els.taskList.innerHTML = `<div class="empty">还没有保存任务。先选一个平台和快捷任务，再点“保存到任务列表”。</div>`;
    return;
  }

  els.taskList.innerHTML = tasks
    .map((task) => {
      const summary = task.summary || {};
      const status = task.run_status || "saved";
      const flags = [
        summary.comments ? "主评论" : "",
        summary.sub_comments ? "二级评论" : "",
        summary.media ? "媒体下载" : "",
        summary.wordcloud ? "词云" : "",
        summary.proxy_enabled ? `代理:${summary.proxy_provider}` : "",
        summary.save_option ? saveOptionShort(summary.save_option) : "",
      ].filter(Boolean);

      return `
        <article class="task-card" data-task-id="${task.id}">
          <div>
            <span class="task-platform">${platformLabel(task.platform)} · ${typeText(task.crawler_type)}</span>
            <strong>${escapeHtml(task.name)}</strong>
            <small>${escapeHtml(task.remark || "没有备注")}</small>
          </div>
          <div class="task-meta">
            <span class="status-pill ${status}">${statusText(status)}</span>
            <span>最近运行：${fmtTime(task.last_run_at)}</span>
            <span>${flags.join(" / ") || "默认设置"}</span>
            ${task.last_log ? `<span>${escapeHtml(task.last_log)}</span>` : ""}
          </div>
          <div class="task-card-actions">
            <button class="button button-primary" type="button" data-run-task="${task.id}">运行</button>
            <button class="button button-secondary" type="button" data-load-task="${task.id}">编辑</button>
            <button class="button button-secondary" type="button" data-result-task="${task.id}" data-result-platform="${task.platform}">看结果</button>
            <button class="icon-button" type="button" title="删除" data-delete-task="${task.id}">
              <span data-icon="trash"></span>
            </button>
          </div>
        </article>
      `;
    })
    .join("");
}

function loadTask(taskId) {
  const task = state.tasks.find((item) => item.id === taskId);
  if (!task?.payload) return;
  const payload = task.payload;
  state.editingTaskId = taskId;
  state.platform = payload.platform;
  els.taskName.value = task.name || `${platformLabel(payload.platform)}采集任务`;
  els.taskRemark.value = task.remark || "";
  els.crawlerType.value = payload.crawler_type || "search";
  els.loginType.value = payload.login_type || "qrcode";
  els.keywords.value = payload.keywords || "";
  els.specifiedIds.value = payload.specified_ids || "";
  els.creatorIds.value = payload.creator_ids || "";
  els.maxNotes.value = payload.max_notes_count || 20;
  els.maxComments.value = payload.max_comments_count || 10;
  els.startPage.value = payload.start_page || 1;
  els.saveOption.value = payload.save_option || "jsonl";
  els.resultRunMode.value = payload.result_run_mode || "incremental";
  els.cookies.value = payload.cookies || "";
  Object.keys(state.toggles).forEach((key) => {
    const snake = key.replace(/[A-Z]/g, (letter) => `_${letter.toLowerCase()}`);
    if (snake in payload) state.toggles[key] = Boolean(payload[snake]);
  });
  els.proxyProvider.value = payload.ip_proxy_provider_name || "static";
  els.proxyPoolCount.value = payload.ip_proxy_pool_count || 2;
  els.staticProxyUrl.value = payload.static_proxy_url || "";
  els.kdlSecretId.value = payload.kdl_secret_id || "";
  els.kdlSignature.value = payload.kdl_signature || "";
  els.kdlUserName.value = payload.kdl_user_name || "";
  els.kdlUserPwd.value = payload.kdl_user_pwd || "";
  els.wandouAppKey.value = payload.wandou_app_key || "";
  setBrowserModeFromPayload(payload);
  els.saveDataPath.value = payload.save_data_path || "";
  els.maxConcurrency.value = payload.max_concurrency_num || 1;
  els.sleepSeconds.value = payload.sleep_seconds || 2;
  els.xhsSortType.value = payload.xhs_sort_type || "popularity_descending";
  els.douyinPublishTime.value = String(payload.douyin_publish_time ?? 0);
  els.weiboSearchType.value = payload.weibo_search_type || "default";
  els.tiebaNames.value = payload.tieba_names || "";
  els.biliSearchMode.value = payload.bili_search_mode || "normal";
  els.biliQn.value = String(payload.bili_qn || 80);
  els.biliStartDay.value = payload.bili_start_day || "2024-01-01";
  els.biliEndDay.value = payload.bili_end_day || "2024-01-01";
  els.biliMaxNotesPerDay.value = payload.bili_max_notes_per_day || 1;
  els.biliStartContactsPage.value = payload.bili_start_contacts_page || 1;
  els.biliMaxContactsCount.value = payload.bili_max_contacts_count || 100;
  els.biliMaxDynamicsCount.value = payload.bili_max_dynamics_count || 50;
  setDatabaseFields(payload);
  updateStorageFields();
  renderPlatforms();
  renderTaskTemplates();
  renderPlatformOptions();
  updateModeFields();
  renderSummary();
  toast("任务已载入，可调整后运行或保存");
  activateSection("tasks");
}

function setDatabaseFields(payload) {
  els.mysqlHost.value = payload.mysql_host || "localhost";
  els.mysqlPort.value = payload.mysql_port || 3306;
  els.mysqlUser.value = payload.mysql_user || "root";
  els.mysqlPassword.value = payload.mysql_password || "123456";
  els.mysqlDatabase.value = payload.mysql_database || "media_crawler";
  els.postgresHost.value = payload.postgres_host || "localhost";
  els.postgresPort.value = payload.postgres_port || 5432;
  els.postgresUser.value = payload.postgres_user || "postgres";
  els.postgresPassword.value = payload.postgres_password || "123456";
  els.postgresDatabase.value = payload.postgres_database || "media_crawler";
  els.mongodbHost.value = payload.mongodb_host || "localhost";
  els.mongodbPort.value = payload.mongodb_port || 27017;
  els.mongodbUser.value = payload.mongodb_user || "";
  els.mongodbPassword.value = payload.mongodb_password || "";
  els.mongodbDatabase.value = payload.mongodb_database || "media_crawler";
}

function updateStatusUI(status) {
  const value = status.status || "idle";
  const text = statusText(value);
  els.statusPill.textContent = text;
  els.statusPill.className = `status-pill ${value}`;
  state.runs = status.runs || [];
  els.statusRunningCount.textContent = status.running_tasks || 0;
  els.statusQueuedCount.textContent = status.queued_tasks || 0;
  els.statusCompletedCount.textContent = status.completed_tasks || 0;
  els.statusParallelCount.textContent = status.max_parallel_tasks || els.maxParallelTasks.value || 3;
  els.maxParallelTasks.value = status.max_parallel_tasks || els.maxParallelTasks.value || 3;
  els.sideStatus.textContent = text;
  els.heroStatus.textContent = text;
  els.sideMeta.textContent = `${status.running_tasks || 0} 个运行中，${status.queued_tasks || 0} 个排队中`;
  els.heroRuntime.textContent = status.total_tasks
    ? `并发上限 ${status.max_parallel_tasks || 3}，最近任务 ${fmtDuration(status.elapsed_seconds)}`
    : "还没有开始任务";
  renderRuns();
}

async function refreshStatus() {
  try {
    const status = await api("/api/crawler/status");
    updateStatusUI(status);
  } catch (error) {
    els.sideStatus.textContent = "离线";
    els.sideMeta.textContent = error.message;
  }
}

function appendLog(entry) {
  if (state.selectedRunId && entry.task_id && entry.task_id !== state.selectedRunId) return;
  const line = document.createElement("div");
  line.className = `log-line ${entry.level || "info"}`;
  line.innerHTML = `
    <span>${entry.timestamp || new Date().toLocaleTimeString("zh-CN", { hour12: false })}</span>
    <span>${entry.level || "info"}</span>
    <strong>${escapeHtml(entry.message || "")}</strong>
  `;
  els.logStream.appendChild(line);
  els.logStream.scrollTop = els.logStream.scrollHeight;
}

async function loadInitialLogs() {
  try {
    const params = new URLSearchParams({ limit: "160" });
    if (state.selectedRunId) params.set("task_id", state.selectedRunId);
    const { logs } = await api(`/api/crawler/logs?${params.toString()}`);
    els.logStream.innerHTML = "";
    if (!logs.length) {
      appendLog({ level: "info", message: "等待任务日志...", timestamp: "--:--:--" });
      return;
    }
    logs.forEach(appendLog);
  } catch (error) {
    appendLog({ level: "error", message: `日志加载失败：${error.message}` });
  }
}

function renderRuns() {
  if (!els.runList) return;
  if (!state.runs.length) {
    els.runList.innerHTML = `<div class="empty">还没有运行记录。任务启动后会按任务分别显示进度。</div>`;
    els.selectedRunTitle.textContent = "实时日志";
    els.selectedRunMeta.textContent = "选择左侧任务后查看单任务日志；不选择时显示全部日志。";
    return;
  }

  if (state.selectedRunId && !state.runs.some((run) => run.task_id === state.selectedRunId)) {
    state.selectedRunId = "";
  }
  const selected = state.runs.find((run) => run.task_id === state.selectedRunId);

  els.runList.innerHTML = state.runs
    .map((run) => {
      const active = run.task_id === state.selectedRunId ? "is-active" : "";
      return `
        <button class="run-item ${active}" type="button" data-run-id="${escapeHtml(run.task_id)}">
          <span class="status-pill ${run.status}">${statusText(run.status)}</span>
          <strong>${escapeHtml(run.task_name || `${platformLabel(run.platform)}任务`)}</strong>
          <small>${platformLabel(run.platform)} · ${typeText(run.crawler_type)} · ${fmtDuration(run.elapsed_seconds)}</small>
          <small>${escapeHtml(run.last_log || "等待日志")}</small>
        </button>
      `;
    })
    .join("");

  els.selectedRunTitle.textContent = selected?.task_name || "实时日志";
  els.selectedRunMeta.textContent = selected
    ? `${platformLabel(selected.platform)} · ${typeText(selected.crawler_type)} · ${statusText(selected.status)} · ${fmtDuration(selected.elapsed_seconds)}`
    : "选择左侧任务后查看单任务日志；不选择时显示全部日志。";
}

function connectLogs() {
  const protocol = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${protocol}://${location.host}/api/ws/logs`);

  ws.addEventListener("message", (event) => {
    if (event.data === "ping") {
      ws.send("pong");
      return;
    }
    try {
      appendLog(JSON.parse(event.data));
    } catch {
      appendLog({ level: "info", message: event.data });
    }
  });

  ws.addEventListener("close", () => {
    window.setTimeout(connectLogs, 2200);
  });
}

async function refreshData() {
  const params = new URLSearchParams();
  if (els.dataTaskFilter.value) params.set("task_id", els.dataTaskFilter.value);
  if (els.dataPlatformFilter.value) params.set("platform", els.dataPlatformFilter.value);
  params.set("limit", "1000");

  try {
    const stats = await api("/api/data/stats");
    let resultSet;
    try {
      resultSet = await api(`/api/data/result-set?${params.toString()}`);
    } catch (error) {
      if (!/not found|404/i.test(error.message)) throw error;
      const filesResult = await api(`/api/data/files?${params.toString()}`);
      resultSet = {
        summary: { contents: 0, comments: 0, resources: 0, files: filesResult.files?.length || 0 },
        contents: [],
        comments: [],
        resources: (filesResult.files || []).filter((file) => ["image", "video"].includes(file.kind)),
        files: filesResult.files || [],
        manifest: {},
        legacy_files_only: true,
      };
    }
    state.resultSet = resultSet || { summary: {}, contents: [], comments: [], resources: [], files: [] };
    state.resultFiles = state.resultSet.files || [];
    renderDataStats(stats, state.resultSet);
    renderResultHandoff(state.resultSet);
    updateExportButtons(selectedResultTask(), state.resultSet);
    renderResultTitle();
    renderResultTasks();
    renderResultPanes(state.resultSet);
  } catch (error) {
    state.resultSet = { summary: {}, contents: [], comments: [], resources: [], files: [] };
    state.resultFiles = [];
    renderDataStats({}, state.resultSet);
    renderResultHandoff(state.resultSet, error);
    updateExportButtons(selectedResultTask(), state.resultSet);
    renderResultTitle();
    renderResultTasks();
    const message = resultLoadErrorMessage(error);
    els.contentList.innerHTML = `<div class="empty">${message}</div>`;
    els.commentList.innerHTML = `<div class="empty">${message}</div>`;
    els.fileList.innerHTML = `<div class="empty">${message}</div>`;
    els.resourceGrid.innerHTML = `<div class="empty">${message}</div>`;
  }
}

function resultLoadErrorMessage(error) {
  if (/not found|404/i.test(error?.message || "")) {
    return "结果接口还没加载到最新版，请重启 WebUI 服务后刷新。文件下载接口可用时会自动兜底显示。";
  }
  return `结果加载失败：${escapeHtml(error?.message || "未知错误")}`;
}

function renderDataStats(stats, resultSet = {}) {
  const files = resultSet.files || [];
  const summary = resultSet.summary || {};
  const totals = files.reduce(
    (acc, file) => {
      acc.total += 1;
      acc.size += file.size || 0;
      acc[file.kind] = (acc[file.kind] || 0) + 1;
      return acc;
    },
    { total: 0, size: 0, data: 0, image: 0, video: 0, database: 0 },
  );
  els.dataRootPath.textContent = stats.data_root || "项目 data 目录";
  els.dataRootLabel.textContent = "项目 data 目录";
  els.resultCountLabel.textContent = `${totals.total} 个结果`;
  els.resultKindLabel.textContent = `内容 ${summary.contents || 0} / 评论 ${summary.comments || 0} / 媒体 ${summary.resources || 0}`;
  els.dataStats.innerHTML = `
    <div><span>内容</span><strong>${summary.contents || 0}</strong></div>
    <div><span>评论</span><strong>${summary.comments || 0}</strong></div>
    <div><span>图片/视频</span><strong>${summary.resources || 0}</strong></div>
    <div><span>源文件</span><strong>${totals.total}</strong></div>
  `;
}

function renderResultHandoff(resultSet = state.resultSet || {}, error = null) {
  if (!els.resultHandoff) return;
  const task = selectedResultTask();
  if (error) {
    els.resultHandoff.innerHTML = `
      <div class="handoff-main">
        <strong>结果暂时没连上</strong>
        <span>${resultLoadErrorMessage(error)}</span>
      </div>
    `;
    return;
  }
  if (!task) {
    els.resultHandoff.innerHTML = `
      <div class="handoff-main">
        <strong>先选一个任务</strong>
        <span>结果中心按任务聚合展示。选中任务后，可以看内容、评论、图片/视频和文件下载。</span>
      </div>
    `;
    return;
  }

  const storage = taskStorageInfo(task, resultSet);
  const tableNames = storage.option === "mongodb"
    ? platformMongoCollections(task.platform)
    : platformSqlTables(task.platform);
  const legacyText = resultSet.legacy_files_only
    ? `<span class="handoff-warning">当前服务还没有加载聚合接口，只展示文件下载；重启 WebUI 服务后可看内容和评论预览。</span>`
    : "";
  const dbTarget = storage.option === "db"
    ? `${storage.mysql.host}:${storage.mysql.port}/${storage.mysql.database}`
    : storage.option === "postgres"
      ? `${storage.postgres.host}:${storage.postgres.port}/${storage.postgres.database}`
      : storage.option === "mongodb"
        ? `${storage.mongodb.host}:${storage.mongodb.port}/${storage.mongodb.database}`
        : "";

  if (isDatabaseSaveOption(storage.option)) {
    els.resultHandoff.innerHTML = `
      <div class="handoff-main">
        <strong>${saveOptionText(storage.option)}</strong>
        <span>${escapeHtml(dbTarget)}，按 <code>task_id = ${escapeHtml(storage.taskId || "-")}</code> 查看当前任务数据。</span>
        ${legacyText}
      </div>
      <div class="handoff-tags">
        ${tableNames.map((name) => `<span>${escapeHtml(name)}</span>`).join("")}
      </div>
    `;
    return;
  }

  els.resultHandoff.innerHTML = `
    <div class="handoff-main">
      <strong>${saveOptionText(storage.option)}</strong>
      <span>${escapeHtml(resultStorageLine(task, resultSet))}；右上角可把当前任务结果转成 Excel、CSV 或 JSONL。</span>
      ${storage.option === "sqlite" ? `<span>SQLite 文件：${escapeHtml(storage.sqliteFile || "任务目录/sqlite_tables.db")}</span>` : ""}
      ${legacyText}
    </div>
    <div class="handoff-tags">
      <span>${runModeText(storage.runMode)}</span>
      <span>任务 ID：${escapeHtml(storage.taskId || "-")}</span>
      <span>${platformLabel(task.platform)}</span>
    </div>
  `;
}

function kindText(kind) {
  return { data: "数据表", image: "图片", video: "视频", database: "数据库" }[kind] || "文件";
}

function resultTaskName(taskId) {
  if (!taskId) return "未归属任务";
  return state.tasks.find((task) => task.id === taskId)?.name || taskId;
}

function fileTaskName(file) {
  return file.task_name || resultTaskName(file.task_id);
}

function selectedResultTask() {
  const taskId = els.dataTaskFilter?.value || "";
  return state.tasks.find((item) => item.id === taskId) || null;
}

function downloadUrl(path) {
  return `/api/data/download/${encodeURIComponentPath(path)}`;
}

function isExcelFile(file) {
  return ["xlsx", "xls"].includes(String(file.type || "").toLowerCase());
}

function isDownloadOnlyFile(file) {
  return isExcelFile(file) || file?.kind === "database" || ["db", "sqlite", "sqlite3"].includes(String(file?.type || "").toLowerCase());
}

function renderResultTitle() {
  const task = selectedResultTask();
  if (task) {
    els.resultTitle.textContent = task.name || "任务结果";
    return;
  }
  els.resultTitle.textContent = "请选择一个任务";
}

function renderResultTasks() {
  if (!els.resultTaskList) return;
  const keyword = (els.resultTaskSearch?.value || "").trim().toLowerCase();
  const platformFilter = els.dataPlatformFilter.value;
  const selectedId = els.dataTaskFilter.value;
  const tasks = state.tasks.filter((task) => {
    const text = `${task.name || ""} ${task.remark || ""}`.toLowerCase();
    return (!platformFilter || task.platform === platformFilter) && (!keyword || text.includes(keyword));
  });
  const selectedTask = selectedResultTask();
  const selectedSummary = state.resultSet?.summary || {};
  if (els.resultTaskSummary) {
    els.resultTaskSummary.innerHTML = selectedTask
      ? `
        <strong>${escapeHtml(selectedTask.name || "未命名任务")}</strong>
        <span>${platformLabel(selectedTask.platform)} · ${typeText(selectedTask.crawler_type)} · ${statusText(selectedTask.run_status || "saved")}</span>
        <span>${runModeText(selectedTask.payload?.result_run_mode || selectedTask.summary?.result_run_mode)} · ${saveOptionText(selectedTask.summary?.save_option || selectedTask.payload?.save_option || "jsonl")} · 内容 ${selectedSummary.contents || 0} / 评论 ${selectedSummary.comments || 0} / 媒体 ${selectedSummary.resources || 0}</span>
        <span>${escapeHtml(resultStorageLine(selectedTask, state.resultSet || {}))}</span>
      `
      : "先从任务列表选择一个任务，再查看它采到的内容、评论、媒体和源文件。";
  }
  updateExportButtons(selectedTask, state.resultSet || {});

  const taskItems = tasks.map((task) => {
    const summary = task.summary || {};
    const active = task.id === selectedId ? "is-active" : "";
    const flags = [
      summary.save_option ? saveOptionShort(summary.save_option) : "",
      runModeText(task.payload?.result_run_mode || summary.result_run_mode),
      summary.comments ? "主评论" : "",
      summary.sub_comments ? "二级评论" : "",
      summary.media ? "媒体" : "",
    ].filter(Boolean);
    return `
      <button class="result-task-item ${active}" type="button" data-select-result-task="${escapeHtml(task.id)}" data-select-result-platform="${escapeHtml(task.platform || "")}">
        <strong>${escapeHtml(task.name || "未命名任务")}</strong>
        <span>${platformLabel(task.platform)} · ${statusText(task.run_status || "saved")} · 最近运行 ${fmtTime(task.last_run_at)}</span>
        <small>${escapeHtml(flags.join(" / ") || task.remark || "暂无产物说明")}</small>
      </button>
    `;
  }).join("");

  els.resultTaskList.innerHTML = taskItems
    ? taskItems
    : `<div class="empty">没有可选任务。可以先去“创建任务”保存并运行一个任务。</div>`;
}

function selectResultTask(taskId, platform = "") {
  const task = state.tasks.find((item) => item.id === taskId);
  if (platform || task?.platform) {
    els.dataPlatformFilter.value = platform || task.platform;
  }
  renderResultTaskFilter(taskId);
  refreshData();
}

function switchResultTab(tab) {
  state.resultTab = tab || "contents";
  document.querySelectorAll("[data-result-tab]").forEach((button) => {
    button.classList.toggle("is-active", button.dataset.resultTab === state.resultTab);
  });
  const panes = {
    contents: els.contentList,
    comments: els.commentList,
    resources: els.resourceGrid,
    files: els.fileList,
  };
  Object.entries(panes).forEach(([key, pane]) => {
    if (pane) pane.classList.toggle("is-active", key === state.resultTab);
  });
}

function renderResultPanes(resultSet) {
  renderContents(resultSet.contents || []);
  renderComments(resultSet.comments || []);
  renderResourceGrid(resultSet.resources || []);
  renderFiles(resultSet.files || []);
  const allowedTabs = ["contents", "comments", "resources", "files"];
  if (!allowedTabs.includes(state.resultTab)) state.resultTab = "contents";
  switchResultTab(state.resultTab);
}

function contentTitle(content) {
  return content.title || content.id || "未命名内容";
}

function renderInlineResources(resources = []) {
  if (!resources.length) return "";
  return `
    <div class="inline-resource-strip">
      ${resources.slice(0, 8).map((file) => {
        const url = downloadUrl(file.path);
        const media = file.kind === "image"
          ? `<img src="${url}" alt="${escapeHtml(file.name)}" loading="lazy">`
          : `<video src="${url}" preload="metadata" muted></video>`;
        return `
          <button type="button" class="inline-resource" data-preview-file="${escapeHtml(file.path)}" data-kind="${escapeHtml(file.kind)}">
            ${media}
          </button>
        `;
      }).join("")}
    </div>
  `;
}

function renderInlineComments(comments = []) {
  if (!comments.length) return "";
  return `
    <div class="inline-comment-list">
      ${comments.slice(0, 4).map((comment) => `
        <div>
          <strong>${escapeHtml(comment.author || "匿名用户")}</strong>
          <span>${escapeHtml(comment.text || "无评论内容")}</span>
        </div>
      `).join("")}
    </div>
  `;
}

function renderContents(contents) {
  if (!contents.length) {
    els.contentList.innerHTML = `<div class="empty">${resultEmptyHint("contents")}</div>`;
    return;
  }
  els.contentList.innerHTML = contents.map((content, index) => `
    <article class="content-item">
      <div class="content-main">
        <div>
          <span class="task-platform">${platformLabel(content.platform)} · 内容 ID：${escapeHtml(content.id || "-")}</span>
          <strong>${escapeHtml(contentTitle(content))}</strong>
          <small>${escapeHtml(content.author || "未知作者")} · ${escapeHtml(content.created_at || "未知时间")}</small>
        </div>
        <div class="content-counts">
          <span>${content.comment_count_actual || 0} 条评论</span>
          <span>${content.image_count || 0} 张图</span>
          <span>${content.video_count || 0} 个视频</span>
        </div>
      </div>
      ${renderInlineResources(content.resources || [])}
      ${renderInlineComments(content.comments || [])}
      <div class="content-actions">
        <button class="button button-secondary" type="button" data-preview-content="${index}">查看字段</button>
        ${content.source_file ? `<button class="button button-secondary" type="button" data-preview-file="${escapeHtml(content.source_file)}" data-kind="data">源文件</button>` : ""}
        ${content.url ? `<a class="button button-secondary" href="${escapeHtml(content.url)}" target="_blank" rel="noreferrer">打开链接</a>` : ""}
      </div>
    </article>
  `).join("");
}

function renderComments(comments) {
  if (!comments.length) {
    els.commentList.innerHTML = `<div class="empty">${resultEmptyHint("comments")}</div>`;
    return;
  }
  els.commentList.innerHTML = comments.map((comment, index) => {
    const isReply = comment.parent_comment_id && comment.parent_comment_id !== "0";
    return `
      <article class="comment-item">
        <div>
          <span class="task-platform">${platformLabel(comment.platform)} · ${isReply ? "二级评论" : "一级评论"}</span>
          <strong>${escapeHtml(comment.text || "无评论内容")}</strong>
          <small>${escapeHtml(comment.author || "匿名用户")} · 内容 ID：${escapeHtml(comment.content_id || "-")} · 父评论：${escapeHtml(comment.parent_comment_id || "无")}</small>
        </div>
        <div class="content-actions">
          <button class="button button-secondary" type="button" data-preview-comment="${index}">查看字段</button>
          ${comment.source_file ? `<button class="button button-secondary" type="button" data-preview-file="${escapeHtml(comment.source_file)}" data-kind="data">源文件</button>` : ""}
        </div>
      </article>
    `;
  }).join("");
}

function renderFiles(files) {
  if (!files.length) {
    els.fileList.innerHTML = `<div class="empty">${resultEmptyHint("files")}</div>`;
  } else {
    els.fileList.innerHTML = files
      .map((file) => {
        const active = file.path === state.selectedFile ? "is-active" : "";
        const canPreview = !isDownloadOnlyFile(file) && file.kind === "data";
        return `
          <article class="file-item ${active}">
            <button class="file-main" type="button" data-preview-file="${escapeHtml(file.path)}" data-kind="${escapeHtml(file.kind)}">
              <span class="file-name">${escapeHtml(file.name)}</span>
              <span>${platformLabel(file.platform)} · ${escapeHtml(fileTypeText(file.type))} · ${fmtBytes(file.size)}</span>
              <span>${escapeHtml(fileTaskName(file))}${file.record_count != null ? ` · ${file.record_count} 条` : ""}</span>
            </button>
            <div class="file-actions">
              <span>${canPreview ? "可预览" : "下载后打开"}</span>
              <button class="button button-secondary" type="button" data-preview-file="${escapeHtml(file.path)}" data-kind="${escapeHtml(file.kind)}">${canPreview ? "预览" : "详情"}</button>
              <a class="button button-secondary" href="${downloadUrl(file.path)}" target="_blank" rel="noreferrer">下载</a>
            </div>
          </article>
        `;
      })
      .join("");
  }

  if (state.selectedFile && !files.some((file) => file.path === state.selectedFile)) {
    state.selectedFile = "";
    resetPreview();
  }
}

function renderResourceGrid(files) {
  if (!files.length) {
    els.resourceGrid.innerHTML = `<div class="empty">${resultEmptyHint("resources")}</div>`;
    return;
  }
  els.resourceGrid.innerHTML = files
    .map((file) => {
      const url = downloadUrl(file.path);
      const media = file.kind === "image"
        ? `<img src="${url}" alt="${escapeHtml(file.name)}" loading="lazy">`
        : `<video src="${url}" preload="metadata" muted></video>`;
      return `
        <article class="resource-item">
          <button class="resource-preview" type="button" data-preview-file="${escapeHtml(file.path)}" data-kind="${escapeHtml(file.kind)}">
            ${media}
            <span>${kindText(file.kind)}</span>
          </button>
          <div class="resource-info">
            <strong>${escapeHtml(file.name)}</strong>
            <small>${platformLabel(file.platform)} · ${fmtBytes(file.size)}</small>
            <small>${escapeHtml(fileTaskName(file))} · 内容 ID：${escapeHtml(file.content_id || file.resource_group || "-")}</small>
            <div class="resource-actions">
              <button class="button button-secondary" type="button" data-preview-file="${escapeHtml(file.path)}" data-kind="${escapeHtml(file.kind)}">预览</button>
              <a class="button button-secondary" href="${url}" target="_blank" rel="noreferrer">下载</a>
            </div>
          </div>
        </article>
      `;
    })
    .join("");
}

function resetPreview() {
  els.previewTitle.textContent = "选择一个结果";
  els.previewMeta.textContent = "选择数据文件、图片或视频后，可在这里查看详情并下载。";
  els.previewTable.innerHTML = "";
  els.downloadLink.href = "#";
  els.downloadLink.classList.add("is-disabled");
}

function previewRecord(title, meta, row, sourceFile = "") {
  els.previewTitle.textContent = title || "字段详情";
  els.previewMeta.textContent = meta || "展示原始字段，便于核对不同平台的数据结构。";
  els.previewTable.innerHTML = "";
  if (sourceFile) {
    els.downloadLink.href = downloadUrl(sourceFile);
    els.downloadLink.classList.remove("is-disabled");
  } else {
    els.downloadLink.href = "#";
    els.downloadLink.classList.add("is-disabled");
  }
  renderPreviewTable([row || {}]);
}

function previewContent(index) {
  const content = state.resultSet.contents?.[Number(index)];
  if (!content) return;
  previewRecord(
    contentTitle(content),
    `${platformLabel(content.platform)} · 内容 ID：${content.id || "-"} · 评论 ${content.comment_count_actual || 0} 条 · 资源 ${content.resource_count || 0} 个`,
    content.raw || content,
    content.source_file,
  );
}

function previewComment(index) {
  const comment = state.resultSet.comments?.[Number(index)];
  if (!comment) return;
  previewRecord(
    comment.text || "评论详情",
    `${platformLabel(comment.platform)} · 内容 ID：${comment.content_id || "-"} · 父评论：${comment.parent_comment_id || "无"}`,
    comment.raw || comment,
    comment.source_file,
  );
}

async function previewFile(path, kind) {
  state.selectedFile = path;
  const fileName = path.split(/[\\/]/).pop() || "结果预览";
  els.previewTitle.textContent = fileName;
  els.previewMeta.textContent = "正在读取预览...";
  els.previewTable.innerHTML = "";
  els.downloadLink.href = downloadUrl(path);
  els.downloadLink.classList.remove("is-disabled");
  const file = state.resultFiles.find((item) => item.path === path);

  if (kind === "image") {
    els.previewMeta.textContent = "图片可预览，也可以点击右上角下载。";
    els.previewTable.innerHTML = `<div class="media-preview"><img src="${els.downloadLink.href}" alt="${escapeHtml(fileName)}"></div>`;
    return;
  }
  if (kind === "video") {
    els.previewMeta.textContent = "视频可播放，也可以点击右上角下载。";
    els.previewTable.innerHTML = `<div class="media-preview"><video src="${els.downloadLink.href}" controls preload="metadata"></video></div>`;
    return;
  }

  if (file && isDownloadOnlyFile(file)) {
    els.previewMeta.textContent = `${kindText(file.kind)}是交付文件，请点击下载后打开。`;
    els.previewTable.innerHTML = `
      <div class="download-only">
        <strong>${escapeHtml(file.name)}</strong>
        <span>${platformLabel(file.platform)} · ${escapeHtml(fileTypeText(file.type))} · ${fmtBytes(file.size)} · ${escapeHtml(fileTaskName(file))}</span>
        <a class="button button-primary" href="${els.downloadLink.href}" target="_blank" rel="noreferrer">
          <span data-icon="download"></span>
          下载文件
        </a>
      </div>
    `;
    return;
  }

  try {
    const result = await api(`/api/data/files/${encodeURIComponentPath(path)}?preview=true&limit=100`);
    const rows = Array.isArray(result.data) ? result.data : [result.data];
    els.previewMeta.textContent = `共 ${result.total ?? rows.length} 条，当前展示 ${rows.length} 条`;
    renderPreviewTable(rows, result.columns || null);
  } catch (error) {
    els.previewMeta.textContent = `预览失败：${error.message}`;
    els.previewTable.innerHTML = `<div class="empty">无法预览这个文件，但仍可以下载。</div>`;
  }
}

async function exportResults(format) {
  const params = new URLSearchParams({ export_format: format });
  if (els.dataTaskFilter.value) params.set("task_id", els.dataTaskFilter.value);
  if (els.dataPlatformFilter.value) params.set("platform", els.dataPlatformFilter.value);
  try {
    const response = await fetch(`/api/data/export?${params.toString()}`);
    if (!response.ok) {
      const contentType = response.headers.get("content-type") || "";
      const body = contentType.includes("application/json") ? await response.json() : await response.text();
      const detail = typeof body === "object" ? body.detail || JSON.stringify(body) : body;
      throw new Error(detail || `HTTP ${response.status}`);
    }
    const blob = await response.blob();
    const disposition = response.headers.get("content-disposition") || "";
    const filenameMatch = disposition.match(/filename\*=UTF-8''([^;]+)|filename="?([^"]+)"?/i);
    const filename = decodeURIComponent(filenameMatch?.[1] || filenameMatch?.[2] || `mediacrawler_export.${format}`);
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(url);
    toast("导出文件已开始下载");
  } catch (error) {
    toast(/not found|404/i.test(error.message) ? "导出接口还没加载到最新版，请重启 WebUI 服务" : `导出失败：${error.message}`);
  }
}

function encodeURIComponentPath(path) {
  return path.split(/[\\/]/).map(encodeURIComponent).join("/");
}

function renderPreviewTable(rows, preferredColumns) {
  if (!rows.length) {
    els.previewTable.innerHTML = `<div class="empty">文件为空</div>`;
    return;
  }
  const columns = preferredColumns && preferredColumns.length
    ? preferredColumns
    : Array.from(
        rows.reduce((set, row) => {
          Object.keys(row || {}).forEach((key) => set.add(key));
          return set;
        }, new Set()),
      ).slice(0, 18);

  els.previewTable.innerHTML = `
    <table>
      <thead><tr>${columns.map((column) => `<th>${escapeHtml(column)}</th>`).join("")}</tr></thead>
      <tbody>
        ${rows.map((row) => `<tr>${columns.map((column) => {
          const value = row?.[column];
          const text = typeof value === "object" && value !== null ? JSON.stringify(value) : value ?? "";
          return `<td title="${escapeHtml(text)}">${escapeHtml(text)}</td>`;
        }).join("")}</tr>`).join("")}
      </tbody>
    </table>
  `;
}

function activateSection(section) {
  els.navItems.forEach((item) => item.classList.toggle("is-active", item.dataset.section === section));
  els.workspaces.forEach((workspace) => workspace.classList.toggle("is-active", workspace.id === section));
}

function bindEvents() {
  els.navItems.forEach((item) => item.addEventListener("click", () => activateSection(item.dataset.section)));

  els.platformSelect.addEventListener("change", () => setPlatform(els.platformSelect.value));
  els.templateSelect.addEventListener("change", () => applyTemplate(Number(els.templateSelect.value)));
  els.browserMode.addEventListener("change", () => {
    applyBrowserMode();
    renderSummary();
  });
  els.proxyProvider.addEventListener("change", () => {
    updateProxyFields();
    renderSummary();
  });
  els.maxParallelTasks.addEventListener("change", saveRunnerSettings);

  els.platformGrid.addEventListener("click", (event) => {
    const card = event.target.closest(".platform-card");
    if (!card) return;
    setPlatform(card.dataset.platform);
  });

  els.taskTemplates.addEventListener("click", (event) => {
    const card = event.target.closest("[data-template-index]");
    if (!card) return;
    applyTemplate(Number(card.dataset.templateIndex));
  });

  document.addEventListener("click", (event) => {
    const toggle = event.target.closest("[data-toggle]");
    if (toggle && !toggle.disabled) {
      const key = toggle.dataset.toggle;
      state.toggles[key] = !state.toggles[key];
      renderPlatformOptions();
      renderSummary();
      return;
    }

    const runItem = event.target.closest("[data-run-id]");
    if (runItem) {
      state.selectedRunId = runItem.dataset.runId;
      renderRuns();
      loadInitialLogs();
      return;
    }

    const runTask = event.target.closest("[data-run-task]");
    if (runTask) runSavedTask(runTask.dataset.runTask);

    const deleteButton = event.target.closest("[data-delete-task]");
    if (deleteButton) deleteTask(deleteButton.dataset.deleteTask);

    const loadButton = event.target.closest("[data-load-task]");
    if (loadButton) loadTask(loadButton.dataset.loadTask);

    const resultButton = event.target.closest("[data-result-task]");
    if (resultButton) {
      selectResultTask(resultButton.dataset.resultTask || "", resultButton.dataset.resultPlatform || "");
      activateSection("results");
      return;
    }

    const resultTaskButton = event.target.closest("[data-select-result-task]");
    if (resultTaskButton) {
      selectResultTask(resultTaskButton.dataset.selectResultTask || "", resultTaskButton.dataset.selectResultPlatform || "");
      return;
    }

    const resultTab = event.target.closest("[data-result-tab]");
    if (resultTab) {
      switchResultTab(resultTab.dataset.resultTab);
      return;
    }

    const previewContentButton = event.target.closest("[data-preview-content]");
    if (previewContentButton) {
      previewContent(previewContentButton.dataset.previewContent);
      return;
    }

    const previewCommentButton = event.target.closest("[data-preview-comment]");
    if (previewCommentButton) {
      previewComment(previewCommentButton.dataset.previewComment);
      return;
    }

    const previewButton = event.target.closest("[data-preview-file]");
    if (previewButton) {
      previewFile(previewButton.dataset.previewFile, previewButton.dataset.kind);
      return;
    }

    const exportButton = event.target.closest("[data-export-format]");
    if (exportButton) {
      exportResults(exportButton.dataset.exportFormat);
    }
  });

  document.addEventListener("input", (event) => {
    const checkToggle = event.target.closest("[data-check-toggle]");
    if (checkToggle) {
      state.toggles[checkToggle.dataset.checkToggle] = checkToggle.checked;
      if (checkToggle.dataset.checkToggle === "enableIpProxy") updateProxyFields();
      renderPlatformOptions();
      renderSummary();
      return;
    }

    if (event.target.closest("form") || event.target.closest("#settings") || event.target.closest("#platformOptions") || event.target.closest("#taskStorageDetails")) {
      updateModeFields();
      updateStorageFields();
      renderSummary();
    }
  });

  document.addEventListener("change", (event) => {
    if (event.target.closest("form") || event.target.closest("#settings") || event.target.closest("#platformOptions") || event.target.closest("#taskStorageDetails")) {
      updateModeFields();
      updateStorageFields();
      renderSummary();
    }
  });

  document.querySelectorAll(".database-tab").forEach((tab) => {
    tab.addEventListener("click", () => {
      syncDatabaseTabs(tab.dataset.dbTab);
    });
  });

  els.startCurrentBtn.addEventListener("click", startCrawler);
  els.saveTaskBtn.addEventListener("click", saveTask);
  els.stopSelectedBtn.addEventListener("click", () => stopCrawler("__selected__"));
  els.showAllLogsBtn.addEventListener("click", () => {
    state.selectedRunId = "";
    renderRuns();
    loadInitialLogs();
  });
  els.envCheckBtn.addEventListener("click", checkEnv);
  els.initDbBtn.addEventListener("click", initDatabase);
  els.clearLogsBtn.addEventListener("click", () => {
    els.logStream.innerHTML = "";
    appendLog({ level: "info", message: "日志视图已清空", timestamp: new Date().toLocaleTimeString("zh-CN", { hour12: false }) });
  });

  els.taskPlatformFilter.addEventListener("change", refreshTasks);
  els.taskSearchFilter.addEventListener("input", renderTasks);
  els.taskStatusFilter.addEventListener("change", renderTasks);
  els.refreshTasksBtn.addEventListener("click", refreshTasks);
  els.refreshDataBtn.addEventListener("click", refreshData);
  els.resultTaskSearch?.addEventListener("input", renderResultTasks);
  els.resultTaskSelect?.addEventListener("change", () => {
    selectResultTask(els.resultTaskSelect.value || "");
  });
  els.dataPlatformFilter.addEventListener("change", () => {
    renderResultTaskFilter("");
    refreshData();
  });
  els.dataTaskFilter.addEventListener("change", () => selectResultTask(els.dataTaskFilter.value || ""));
  els.dataKindFilter.addEventListener("change", refreshData);
  els.dataTypeFilter.addEventListener("change", refreshData);
}

async function init() {
  renderPlatforms();
  renderTaskTemplates();
  renderCapabilities();
  bindEvents();
  updateModeFields();
  renderPlatformOptions();
  applyBrowserMode();
  updateProxyFields();
  updateStorageFields();
  renderSummary();
  await Promise.all([loadRunnerSettings(), refreshStatus(), refreshTasks(), loadInitialLogs(), refreshData()]);
  connectLogs();
  window.setInterval(async () => {
    await refreshStatus();
    await refreshTasks();
    await refreshData();
  }, 2500);
}

init();
