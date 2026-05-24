# Tasks

- [x] Task 1: 重构 `src/excel_opt/reader.py`，sheet_name 参数化
  - [x] SubTask 1.1: 修改 `read_assessment_data` 函数签名，新增 `sheet_name: str` 参数，默认值 `"考核数据详情"`
  - [x] SubTask 1.2: 将函数内部硬编码的 sheet_name 替换为参数

- [x] Task 2: 重构 `src/core/statistics.py`，规则驱动统计
  - [x] SubTask 2.1: 定义规则数据结构（RuleConfig 类或 TypedDict），包含：输出列名、统计类型、条件列表
  - [x] SubTask 2.2: 定义条件数据结构（ConditionConfig），包含：源列名、运算符、条件值
  - [x] SubTask 2.3: 修改 `compute_assessment_stats` 函数签名，接收 `group_column: str` 和 `rules: list[RuleConfig]` 参数
  - [x] SubTask 2.4: 实现规则驱动的统计计算逻辑，支持"计数"和"条件计数"两种统计类型
  - [x] SubTask 2.5: 实现条件解析：为空、不为空、等于、不等于、属于、不属于

- [x] Task 3: 创建 GUI 主界面 `src/ui/app.py`
  - [x] SubTask 3.1: 创建 `ExcelStatsApp` 类，基于 tkinter 构建，包含主窗口布局
  - [x] SubTask 3.2: 实现文件选择区（选择文件按钮 + 路径显示标签）
  - [x] SubTask 3.3: 实现 Sheet 选择区（Combobox，文件选择后自动填充）
  - [x] SubTask 3.4: 实现分组列选择区（Combobox，sheet选择后自动填充列名）
  - [x] SubTask 3.5: 实现统计规则配置区（可滚动的规则列表，每行包含：输出列名、统计类型、条件配置、添加/删除按钮）
  - [x] SubTask 3.6: 实现条件配置子组件（源列名Combobox + 运算符Combobox + 条件值Entry）
  - [x] SubTask 3.7: 实现操作区（运行统计按钮 + 导出结果按钮）
  - [x] SubTask 3.8: 实现结果预览区（Treeview 表格展示统计结果）
  - [x] SubTask 3.9: 实现"运行统计"逻辑：收集规则配置→调用统计模块→展示结果
  - [x] SubTask 3.10: 实现"导出结果"逻辑：弹出保存对话框→调用写入模块

- [x] Task 4: 修改 `main.py` 启动 GUI
  - [x] SubTask 4.1: 修改 main 函数，默认启动 GUI 模式
  - [x] SubTask 4.2: 保留命令行模式作为可选（通过命令行参数切换）

- [x] Task 5: 更新 `requirements.txt`
  - [x] SubTask 5.1: 确认 tkinter 为 Python 内置无需添加，检查是否需要其他新增依赖

# Task Dependencies
- [Task 2] depends on [Task 1]
- [Task 3] depends on [Task 1, Task 2]
- [Task 4] depends on [Task 3]
- [Task 5] depends on [Task 3]
