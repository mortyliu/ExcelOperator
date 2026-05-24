"""Excel写入模块，负责将统计结果DataFrame写入Excel文件。"""

from datetime import datetime
from pathlib import Path

import pandas as pd


def write_stats_to_excel(df: pd.DataFrame, output_dir: str) -> str:
    """将统计结果DataFrame写入指定目录下的Excel文件。

    Args:
        df: 统计结果DataFrame。
        output_dir: 输出目录路径。

    Returns:
        输出文件的完整路径。

    Raises:
        RuntimeError: 写入Excel文件失败时抛出。
    """
    try:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = f"考核统计结果_{timestamp}.xlsx"
        file_path = output_path / file_name

        df.to_excel(str(file_path), index=False, engine="openpyxl")

        return str(file_path.resolve())
    except Exception as e:
        raise RuntimeError(f"写入Excel文件失败，原因：{e}")
