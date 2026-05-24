# 添加GUI界面 Spec

## Why
当前程序仅支持命令行运行，sheet名称和统计规则均硬编码，缺乏灵活性。需要添加图形界面，让用户可以交互式选择文件、sheet页签，并自定义每列的统计规则，提升工具的通用性和易用性。

## What Changes
- 新增 `src/ui/` 目录下的GUI应用模块，基于 tkinter 构建
- **BREAKING** 重构 `src/excel_opt/reader.py`：`read_assessment_data` 函数的 sheet_name 参数从硬编码改为可传入
- **BREAKING** 重构 `src/core/statistics.py`：`compute_assessment_stats` 函数从硬编码7项指标改为接收动态规则配置
- 修改 `main.py`：默认启动GUI模式

## Impact
- Affected specs: compute-assessment-stats（统计计算逻辑从硬编码改为规则驱动，但输出结果一致）
- Affected code: `src/excel_opt/reader.py`、`src/core/statistics.py`、`main.py`

## ADDED Requirements

### Requirement: GUI主界面
系统 SHALL 提供基于 tkinter 的图形界面，包含以下区域：
1. 文件选择区：选择Excel源文件
2. Sheet选择区：从所选文件的工作表列表中选择一个sheet
3. 分组列选择区：选择用于分组的列（如"区办理单位"）
4. 统计规则配置区：动态添加/删除/编辑每列的统计规则
5. 操作区：运行统计、导出结果按钮
6. 结果预览区：以表格形式展示统计结果

#### Scenario: 启动界面
- **WHEN** 用户运行程序
- **THEN** 显示GUI主窗口，文件选择区、sheet选择区、分组列选择区、规则配置区、操作区、结果预览区均可见

### Requirement: 文件选择功能
系统 SHALL 提供"选择文件"按钮，点击后弹出文件选择对话框，仅允许选择 `.xlsx` 和 `.xls` 文件。选择成功后显示文件路径，并自动加载该文件的所有sheet名称到sheet选择下拉框。

#### Scenario: 选择文件成功
- **WHEN** 用户点击"选择文件"并选择一个有效的Excel文件
- **THEN** 界面显示文件路径，sheet下拉框填充该文件的所有工作表名称，默认选中第一个

#### Scenario: 选择文件取消
- **WHEN** 用户点击"选择文件"后取消对话框
- **THEN** 界面状态不变

### Requirement: Sheet页签选择功能
系统 SHALL 提供sheet选择下拉框，用户选择sheet后，自动加载该sheet的列名到分组列选择区和规则配置区的列名下拉框。

#### Scenario: 切换sheet
- **WHEN** 用户在sheet下拉框中选择一个工作表
- **THEN** 分组列下拉框和规则配置区的列名下拉框更新为该sheet的所有列名

### Requirement: 自定义统计规则配置
系统 SHALL 允许用户动态配置导出表的每一列统计规则。每条规则包含：
- 输出列名：用户自定义的导出列标题
- 统计类型：计数（count）、条件计数（conditional_count）
- 条件列表（仅条件计数需要）：每条条件包含 源列名、运算符、条件值
  - 运算符选项：为空、不为空、等于、不等于、属于、不属于
  - "属于"/"不属于"的条件值用中文逗号分隔多个值（如"满意,比较满意"）
- 多条条件之间为 AND 关系

#### Scenario: 添加规则
- **WHEN** 用户点击"添加规则"按钮
- **THEN** 在规则列表末尾新增一行空白规则配置

#### Scenario: 删除规则
- **WHEN** 用户点击某条规则行的"删除"按钮
- **THEN** 该条规则从列表中移除

#### Scenario: 计数类型规则
- **WHEN** 用户选择统计类型为"计数"
- **THEN** 该规则统计分组内的行数，无需配置条件

#### Scenario: 条件计数规则
- **WHEN** 用户选择统计类型为"条件计数"
- **THEN** 该规则需配置至少一条条件，统计分组内满足所有条件的行数

#### Scenario: 属于运算符
- **WHEN** 运算符选择"属于"且条件值为"满意,比较满意"
- **THEN** 匹配源列值等于"满意"或"比较满意"的行

### Requirement: 运行统计与结果预览
系统 SHALL 提供"运行统计"按钮，点击后根据当前配置执行统计计算，结果展示在预览表格中。运行过程中按钮禁用，完成后恢复。

#### Scenario: 运行成功
- **WHEN** 用户点击"运行统计"且配置有效
- **THEN** 结果预览区显示统计结果表格

#### Scenario: 配置不完整
- **WHEN** 用户点击"运行统计"但未选择文件、sheet或未配置分组列
- **THEN** 弹出提示对话框，说明缺失的配置项

### Requirement: 导出结果
系统 SHALL 提供"导出结果"按钮，点击后将预览区的统计结果导出为Excel文件。

#### Scenario: 导出成功
- **WHEN** 用户点击"导出结果"且预览区有数据
- **THEN** 弹出文件保存对话框，用户选择路径后保存Excel文件

#### Scenario: 无数据导出
- **WHEN** 用户点击"导出结果"但预览区无数据
- **THEN** 弹出提示"请先运行统计"

## MODIFIED Requirements

### Requirement: 读取Excel工作表（原：读取考核数据详情）
系统 SHALL 从源Excel文件读取指定工作表的全部数据行。`read_assessment_data` 函数新增 `sheet_name` 参数，支持传入任意工作表名称。

#### Scenario: 指定sheet读取
- **WHEN** 调用 `read_assessment_data(file_path, sheet_name="自定义sheet")`
- **THEN** 系统读取该指定工作表的数据

#### Scenario: 工作表不存在
- **WHEN** 指定的sheet_name不存在于文件中
- **THEN** 抛出 ValueError，中文提示包含文件路径与缺失的工作表名

### Requirement: 动态规则统计计算（原：按区办理单位分组统计考核指标）
系统 SHALL 根据用户配置的规则列表进行分组统计。`compute_assessment_stats` 函数签名改为接收 DataFrame、分组列名、规则列表三个参数，规则驱动计算替代硬编码指标。

#### Scenario: 规则驱动统计
- **WHEN** 传入分组列名和规则列表
- **THEN** 系统按分组列分组，逐条规则计算统计值，输出包含分组列+各规则输出列名的DataFrame
