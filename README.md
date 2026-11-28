# Document Search Tool

基于 Python、SQLite FTS5 和 FastAPI 的本地文档检索工具。支持递归读取 TXT 和可提取文本的 PDF，保存文件路径、页码及行号，并通过命令行或网页查询匹配内容。

这是一个持续开发的个人学习项目，当前已实现文档读取、数据库存储、全文索引、HTTP API 和基础 Web 搜索界面。语义搜索和 RAG 属于后续计划。

## 已实现功能

- 递归读取 TXT、PDF，检查文件夹路径，并处理常见的编码、文件读取和 PDF 解析错误。
- 直接搜索文件：忽略大小写，按子字符串匹配，显示统计信息，并可导出 JSON。
- 使用 SQLite 保存文档内容及来源位置：文件路径、PDF 页码、行号和正文。
- 支持 SQL `LIKE` 查询和 SQLite FTS5 `MATCH` 全文检索。
- 重新导入时替换同一路径文件的旧记录，并重建全文索引。
- 检查所选文件夹下已删除的文件，经用户确认后清理普通表和全文索引中的对应记录。
- 数据库写入、索引重建和记录清理使用事务，发生数据库错误时回滚相应操作。
- 使用 FastAPI 提供 JSON 搜索接口和网页首页。
- 网页支持查询方式切换、在当前页面展示完整结果、加载状态、失败提示和重复提交保护。

## 运行环境与依赖

- Python **3.12 或以上**；当前开发与验证环境为 Python 3.12。代码使用了 Python 3.12 支持的 f-string 语法。
- Python 自带的 SQLite 需要支持 **FTS5**。
- Windows PowerShell；下面的启动命令以此环境为例。

核心运行依赖：

| 依赖 | 当前版本 | 用途 |
| --- | --- | --- |
| `pypdf` | 6.21.4 | 提取 PDF 文本 |
| `fastapi` | 0.163.0 | 提供 HTTP API 和网页入口 |
| `uvicorn` | 0.54.0 | 运行 FastAPI 服务 |

`sqlite3`、`pathlib` 和 `json` 属于 Python 标准库，无需单独安装。`requirements.txt` 当前保存完整环境依赖，包含间接依赖及 CLI 工具。

## 快速开始

### 1. 创建环境并安装依赖

在项目根目录，也就是 `README.md` 所在目录，打开 PowerShell。先确认 Python 版本：

```powershell
py -3 --version
```

确认版本至少为 3.12 后，首次运行时创建虚拟环境并安装依赖：

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

下面的命令直接使用项目虚拟环境中的解释器，无需先激活环境。

### 2. 准备文档并导入数据库

准备一个包含 TXT 或 PDF 的文件夹。例如，在项目目录下创建 `demo_docs`，放入一个 UTF-8 编码的 `notes.txt`：

```text
I am learning Python.
SQLite supports full-text search.
```

启动命令行菜单：

```powershell
.\.venv\Scripts\python.exe app.py
```

选择 `1`（导入或更新文档），输入文件夹路径，例如 `demo_docs`。相对路径以终端当前工作目录为基准；交互输入的路径包含空格时，不需要加外层引号。

首次使用请至少成功导入一个可读取的文档，以创建搜索需要的数据表和索引。导入完成后，选择 `0` 退出菜单。

数据库默认保存在项目根目录的 `practice.db`，由 `config.py` 中的 `DB_PATH` 指定。TXT 和 PDF 共用同一个数据库，网页查询会搜索其中所有已导入的文档。

### 3. 启动网页搜索

仍在项目根目录执行：

```powershell
.\.venv\Scripts\python.exe -m uvicorn web_api:app --reload
```

保持这个终端运行，在浏览器打开：

- 搜索首页：<http://127.0.0.1:8000/>
- 交互式 API 文档：<http://127.0.0.1:8000/docs>

输入关键词，选择 `LIKE` 或 `MATCH`，点击搜索。结果会显示在当前页面，包括匹配数量、文件路径、位置和正文。

请通过上面的 HTTP 地址打开页面。直接双击 `web/index.html` 得到的 `file:///...` 地址，无法让当前的相对请求 `/search` 正确访问 FastAPI。

在运行服务的终端按 `Ctrl+C` 可以停止服务。修改或新增文档后，需要重新导入，网页才会查询到更新后的数据库内容；可以在另一个终端运行 `app.py` 完成导入。

## 命令行功能

统一入口为：

```powershell
.\.venv\Scripts\python.exe app.py
```

| 菜单选项 | 功能 |
| --- | --- |
| `1` | 递归导入或更新 TXT/PDF，重建全文索引，按需清理已删除文件的记录 |
| `2` | 查询数据库，选择 LIKE 或 MATCH，并按需打印详细结果 |
| `3` | 直接读取文件进行搜索，不依赖已建立的数据库，可导出 JSON |
| `0` | 退出 |

直接搜索结束后，输入 `y` 可以导出 `search_results.json`。导出位置为终端当前工作目录，程序会显示完整路径。

导入时路径留空使用当前工作目录。建议选择专门存放文档的文件夹，避免把虚拟环境或其他无关目录也导入。

## LIKE 与 MATCH

| 方式 | 查询含义 | 适用场景 |
| --- | --- | --- |
| `LIKE` | 按 SQL LIKE 规则查询子字符串；例如 `python` 可以匹配 `python123` | 查找词语的一部分或包含符号的文本 |
| `MATCH` | 使用 FTS5 的分词规则及查询语法搜索全文索引 | 基于词项的全文检索 |

`LIKE` 中的 `%` 和 `_` 仍具有 SQL 通配符含义。`MATCH` 并不等同于子字符串搜索，特殊符号可能参与查询语法；例如直接搜索 `C++` 会触发当前可识别的 FTS5 语法错误，查找这类文字可选择 LIKE。

目前索引由 FTS5 构建；每轮导入后会从普通数据表完整重建索引，尚未实现只更新变化文件的增量索引。

## HTTP API

### 搜索

```text
GET /search?q=python&mode=like
```

| 参数 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `q` | 是 | 无 | 搜索关键词；会去掉首尾空白并转为小写 |
| `mode` | 否 | `match` | `like` 或 `match`；会去掉首尾空白并转为小写 |

Windows PowerShell 中可以使用：

```powershell
curl.exe "http://127.0.0.1:8000/search?q=python&mode=like"
```

下面是示例响应，实际数量和路径取决于已导入的数据：

```json
{
  "q": "python",
  "mode": "like",
  "total": 1,
  "results": [
    {
      "file_path": "D:\\Documents\\search_demo\\notes.txt",
      "page_number": null,
      "line_number": 1,
      "content": "I am learning Python."
    }
  ]
}
```

`total` 是匹配记录数，每条记录对应一行文本。TXT 的 `page_number` 为 `null`；PDF 的页码和所有行号均从 1 开始。PDF 行号以提取出的页内文本为准，不一定对应阅读器中的视觉行号。

主要响应状态：

| 状态码 | 当前处理场景 |
| --- | --- |
| `200` | 查询成功，包括零匹配 |
| `400` | 空白关键词、无效查询方式、当前可识别的 FTS5 语法错误 |
| `422` | 缺少 FastAPI 要求的查询参数，例如没有提供 `q` |
| `500` | 数据库查询失败或其他未归类的数据库错误 |

接口返回的 JSON 错误包含 `detail` 字段；网页会显示错误提示。网络请求失败或响应无法解析时，网页也会恢复按钮并允许重新搜索。

## 文件职责

| 文件 | 职责 |
| --- | --- |
| `app.py` | 命令行主菜单，连接导入、数据库搜索和直接搜索 |
| `web_api.py` | FastAPI 应用、首页路由、搜索接口和 HTTP 错误处理 |
| `web/index.html` | 搜索表单、请求接口、结果展示和网页状态处理 |
| `sql_insert.py` | 文档导入、记录更新、FTS5 索引重建和已删除文件记录清理 |
| `sql_search.py` | LIKE/MATCH 查询，返回结构化匹配记录，提供命令行查询入口 |
| `path_search.py` | 直接遍历并搜索 TXT/PDF，显示统计并导出 JSON |
| `file_reader.py` | 按 UTF-8 读取 TXT，返回逐行文本 |
| `pdf_reader.py` | 使用 pypdf 提取 PDF 各页文本 |
| `search_lines.py` | 忽略大小写的逐行子字符串匹配 |
| `config.py` | 定义公共数据库路径 `DB_PATH` |
| `requirements.txt` | 项目环境依赖及版本 |

`practice.db` 是运行时创建的数据库文件，不是 Python 源码。网页导入功能尚未实现，当前通过命令行菜单导入文档。

## 当前限制

- TXT 统一使用 UTF-8，不会自动尝试 GBK 等其他编码。
- PDF 必须能提取文本；尚未实现 OCR、密码输入或版面还原。扫描件、密码保护或损坏的 PDF 可能无法处理。
- 首次需要成功导入文档才能初始化完整的搜索表结构；空文件夹不会完成这一初始化。
- 文档修改后需要手动重新导入；当前会重读文档并完整重建全文索引。
- 文件读取、导入和查询结果会占用内存，尚未针对大型文档库优化。
- 数据库记录包含绝对文件路径，移动文档或项目后需要重新检查导入记录。
- MATCH 依赖 FTS5 的分词及表达式规则，错误分类尚未覆盖所有表达式问题。
- 搜索结果按文件路径、页码和行号排序，尚未提供相关性排序或分页。
- 暂未实现 DOCX、模糊搜索、语义搜索和文档问答。

## 后续方向

当前功能覆盖基础文档搜索、数据库全文索引和 Web 查询。后续计划逐步加入文本分块、Embedding、语义检索、RAG 来源引用，以及更完整的自动化测试和部署支持。
