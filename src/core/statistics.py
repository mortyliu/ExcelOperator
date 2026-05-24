"""考核统计计算模块，规则驱动的按组统计计算。"""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd


@dataclass
class ConditionConfig:
    """条件配置。"""
    column: str
    operator: str
    value: str = ""


@dataclass
class RuleConfig:
    """统计规则配置。"""
    output_name: str
    stat_type: str
    conditions: list[ConditionConfig] = field(default_factory=list)


def _evaluate_condition(series: pd.Series, condition: ConditionConfig) -> pd.Series[bool]:
    """根据条件配置对列进行布尔求值。"""
    if condition.operator == "为空":
        return series.isna()
    if condition.operator == "不为空":
        return series.notna()
    if condition.operator == "等于":
        return series == condition.value
    if condition.operator == "不等于":
        return series != condition.value
    if condition.operator == "属于":
        return series.isin(condition.value.split("，"))
    if condition.operator == "不属于":
        return ~series.isin(condition.value.split("，"))
    raise ValueError(f"不支持的操作符: {condition.operator}")


def _evaluate_conditions(df: pd.DataFrame, conditions: list[ConditionConfig]) -> pd.Series[bool]:
    """对多条条件进行 AND 组合求值。"""
    if not conditions:
        return pd.Series(True, index=df.index)
    mask = _evaluate_condition(df[conditions[0].column], conditions[0])
    for condition in conditions[1:]:
        mask = mask & _evaluate_condition(df[condition.column], condition)
    return mask


def compute_assessment_stats(df: pd.DataFrame, group_column: str, rules: list[RuleConfig]) -> pd.DataFrame:
    """按指定列分组，根据规则列表计算统计指标。

    Args:
        df: 原始数据DataFrame。
        group_column: 分组列名。
        rules: 统计规则配置列表。

    Returns:
        按分组列统计后的DataFrame，列顺序为分组列 + 各规则output_name，
        结果按分组列排序。
    """
    temp_cols: list[str] = []
    for i, rule in enumerate(rules):
        col_name = f"_temp_rule_{i}"
        temp_cols.append(col_name)
        if rule.stat_type == "count":
            df[col_name] = 1
        elif rule.stat_type == "conditional_count":
            mask = _evaluate_conditions(df, rule.conditions)
            df[col_name] = mask.astype(int)
        else:
            raise ValueError(f"不支持的统计类型: {rule.stat_type}")

    result = df.groupby(group_column)[temp_cols].sum()
    rename_map = {temp_cols[i]: rules[i].output_name for i in range(len(rules))}
    result = result.rename(columns=rename_map).reset_index()

    column_order = [group_column] + [rule.output_name for rule in rules]
    result = result[column_order]
    result = result.sort_values(group_column).reset_index(drop=True)

    df.drop(columns=temp_cols, inplace=True)
    return result
