# Tasks

- [x] Task 1: 创建项目目录结构与依赖配置
  - [x] SubTask 1.1: 创建 `src/__init__.py`、`src/excel_opt/__init__.py`、`src/core/__init__.py`、`src/common/__init__.py`
  - [x] SubTask 1.2: 创建 `data/input/`、`data/output/` 目录
  - [x] SubTask 1.3: 创建 `requirements.txt`，写入 pandas、openpyxl 依赖

- [x] Task 2: 实现Excel读取模块 `src/excel_opt/reader.py`
  - [x] SubTask 2.1: 实现 `read_assessment_data(file_path: str) -> pd.DataFrame` 函数，读取指定Excel文件的"考核数据详情"工作表
  - [x] SubTask 2.2: 添加文件不存在、工作表缺失的异常捕获与中文提示

- [x] Task 3: 实现考核统计计算模块 `src/core/statistics.py`
  - [x] SubTask 3.1: 实现 `compute_assessment_stats(df: pd.DataFrame) -> pd.DataFrame` 函数，按"区办理单位"分组计算7项指标
  - [x] SubTask 3.2: 确保"是否回访"为NaN计入回访总数，"是否重办"为NaN视为"否"

- [x] Task 4: 实现Excel写入模块 `src/excel_opt/writer.py`
  - [x] SubTask 4.1: 实现 `write_stats_to_excel(df: pd.DataFrame, output_dir: str) -> str` 函数，输出带时间戳的Excel文件
  - [x] SubTask 4.2: 自动创建输出目录（如不存在）

- [x] Task 5: 实现程序入口 `main.py`
  - [x] SubTask 5.1: 串联读取→统计→输出流程
  - [x] SubTask 5.2: 添加异常捕获与日志输出

# Task Dependencies
- [Task 2] depends on [Task 1]
- [Task 3] depends on [Task 1]
- [Task 4] depends on [Task 1]
- [Task 5] depends on [Task 2, Task 3, Task 4]
