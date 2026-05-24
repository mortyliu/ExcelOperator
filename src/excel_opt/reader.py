# -*- coding: utf-8 -*-

import os

import pandas as pd


def read_assessment_data(file_path: str, sheet_name: str = "考核数据详情") -> pd.DataFrame:
    """读取指定Excel文件的工作表，返回DataFrame。

    Args:
        file_path: Excel文件的绝对路径或相对路径。
        sheet_name: 要读取的工作表名称，默认为"考核数据详情"。

    Returns:
        包含指定工作表数据的DataFrame。

    Raises:
        FileNotFoundError: 文件不存在时抛出。
        ValueError: 指定工作表不存在时抛出。
        RuntimeError: 其他读取异常时抛出。
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}，请检查文件路径")
    try:
        xls = pd.ExcelFile(file_path)
    except Exception as e:
        raise RuntimeError(f"读取Excel文件失败：{file_path}，原因：{e}")
    if sheet_name not in xls.sheet_names:
        raise ValueError(f"工作表'{sheet_name}'不存在于文件：{file_path}")
    try:
        df = pd.read_excel(xls, sheet_name=sheet_name)
    except Exception as e:
        raise RuntimeError(f"读取Excel文件失败：{file_path}，原因：{e}")
    return df


def get_sheet_names(file_path: str) -> list[str]:
    """获取Excel文件中所有工作表名称。

    Args:
        file_path: Excel文件的绝对路径或相对路径。

    Returns:
        工作表名称列表。

    Raises:
        FileNotFoundError: 文件不存在时抛出。
        RuntimeError: 其他读取异常时抛出。
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}，请检查文件路径")
    try:
        xls = pd.ExcelFile(file_path)
    except Exception as e:
        raise RuntimeError(f"读取Excel文件失败：{file_path}，原因：{e}")
    return xls.sheet_names


def get_column_names(file_path: str, sheet_name: str) -> list[str]:
    """获取指定工作表的所有列名。

    Args:
        file_path: Excel文件的绝对路径或相对路径。
        sheet_name: 工作表名称。

    Returns:
        列名列表。

    Raises:
        FileNotFoundError: 文件不存在时抛出。
        ValueError: 指定工作表不存在时抛出。
        RuntimeError: 其他读取异常时抛出。
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}，请检查文件路径")
    try:
        xls = pd.ExcelFile(file_path)
    except Exception as e:
        raise RuntimeError(f"读取Excel文件失败：{file_path}，原因：{e}")
    if sheet_name not in xls.sheet_names:
        raise ValueError(f"工作表'{sheet_name}'不存在于文件：{file_path}")
    try:
        df = pd.read_excel(xls, sheet_name=sheet_name, nrows=0)
    except Exception as e:
        raise RuntimeError(f"读取Excel文件失败：{file_path}，原因：{e}")
    return df.columns.tolist()
