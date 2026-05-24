# -*- coding: utf-8 -*-

import argparse
import logging
import sys
from pathlib import Path

from src.core.statistics import ConditionConfig, RuleConfig, compute_assessment_stats
from src.excel_opt.reader import read_assessment_data
from src.excel_opt.writer import write_stats_to_excel

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


def run_cli(args: argparse.Namespace) -> None:
    """命令行模式：读取考核数据→统计计算→输出结果。"""
    project_root = Path(__file__).resolve().parent
    source_file = args.file or str(project_root / "20260417-1季度江汉考核数据 - 改.xlsx")
    sheet_name = args.sheet or "考核数据详情"
    output_dir = str(project_root / "data" / "output")

    logger.info("开始读取考核数据，源文件：%s，工作表：%s", source_file, sheet_name)
    try:
        df = read_assessment_data(source_file, sheet_name)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        logger.error("读取数据失败：%s", e)
        sys.exit(1)
    logger.info("成功读取 %d 条记录", len(df))

    group_column = args.group or "区办理单位"
    rules = [
        RuleConfig("受理总数", "count"),
        RuleConfig("回访总数", "conditional_count", [ConditionConfig("是否回访", "为空")]),
        RuleConfig("一次满意", "conditional_count", [
            ConditionConfig("是否重办", "为空"),
            ConditionConfig("群众满意度", "属于", "满意，比较满意"),
        ]),
        RuleConfig("二次满意", "conditional_count", [
            ConditionConfig("是否重办", "等于", "是"),
            ConditionConfig("群众满意度", "属于", "满意，比较满意"),
        ]),
        RuleConfig("三方修正", "conditional_count", [ConditionConfig("三方评价满意度", "属于", "满意，比较满意")]),
        RuleConfig("集中评价", "conditional_count", [ConditionConfig("三方评价满意度", "等于", "（集中评价直通）")]),
        RuleConfig("满意数", "conditional_count", [ConditionConfig("最终满意度", "属于", "满意，比较满意")]),
    ]

    logger.info("开始统计考核指标...")
    result = compute_assessment_stats(df, group_column, rules)
    logger.info("统计完成，共 %d 个%s", len(result), group_column)

    logger.info("开始输出结果到：%s", output_dir)
    try:
        output_path = write_stats_to_excel(result, output_dir)
    except RuntimeError as e:
        logger.error("输出结果失败：%s", e)
        sys.exit(1)
    logger.info("结果已输出至：%s", output_path)


def main() -> None:
    """程序入口：默认启动GUI模式，--cli 参数切换命令行模式。"""
    parser = argparse.ArgumentParser(description="Excel考核统计工具")
    parser.add_argument("--cli", action="store_true", help="使用命令行模式")
    parser.add_argument("--file", type=str, help="源Excel文件路径（命令行模式）")
    parser.add_argument("--sheet", type=str, help="工作表名称（命令行模式）")
    parser.add_argument("--group", type=str, help="分组列名（命令行模式）")
    args = parser.parse_args()

    if args.cli:
        run_cli(args)
    else:
        from src.ui.app import launch_gui
        launch_gui()


if __name__ == "__main__":
    main()
