* [x] reader.py 的 read\_assessment\_data 函数支持 sheet\_name 参数传入

* [x] statistics.py 定义了 RuleConfig 和 ConditionConfig 数据结构

* [x] statistics.py 的 compute\_assessment\_stats 函数支持 group\_column 和 rules 参数

* [x] 统计计算支持"计数"和"条件计数"两种统计类型

* [x] 条件解析支持6种运算符：为空、不为空、等于、不等于、属于、不属于

* [x] GUI界面包含文件选择区，可选择 .xlsx/.xls 文件

* [x] 选择文件后自动填充 sheet 下拉框

* [x] 选择 sheet 后自动填充分组列和规则配置区的列名下拉框

* [x] 规则配置区支持动态添加/删除规则行

* [x] 每条规则可配置：输出列名、统计类型、条件列表

* [x] 条件配置支持：源列名选择、运算符选择、条件值输入

* [x] "属于"/"不属于"运算符的条件值支持中文逗号分隔多值

* [x] 点击"运行统计"后正确执行统计并展示结果

* [x] 配置不完整时弹出提示对话框

* [x] 点击"导出结果"可保存统计结果为Excel文件

* [x] 无数据时点击导出弹出提示

* [x] main.py 默认启动 GUI 模式

* [x] 代码遵循项目规范：snake\_case命名、双引号字符串、类型注解、文档注释、4空格缩进

