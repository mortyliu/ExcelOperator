# -*- coding: utf-8 -*-

import json
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from pathlib import Path

import pandas as pd

from src.core.statistics import ConditionConfig, RuleConfig, compute_assessment_stats
from src.excel_opt.reader import get_column_names, get_sheet_names, read_assessment_data

STAT_TYPE_MAP = {"计数": "count", "条件计数": "conditional_count"}
STAT_TYPE_REVERSE = {v: k for k, v in STAT_TYPE_MAP.items()}

OPERATOR_OPTIONS = ["为空", "不为空", "等于", "不等于", "属于", "不属于"]

PREVIEW_HEAD_ROWS = 5
PREVIEW_TAIL_ROWS = 5


def _calc_column_width(col_name: str, series: pd.Series) -> int:
    """根据列名和列内容计算像素宽度。"""
    name_len = sum(2 if ord(c) > 127 else 1 for c in str(col_name))
    if len(series) == 0:
        content_len = 0
    else:
        max_str = series.astype(str).str.len().max()
        sample = series.astype(str).iloc[0] if len(series) > 0 else ""
        cjk_count = sum(1 for c in sample if ord(c) > 127)
        content_len = max_str + cjk_count
    char_width = max(name_len, content_len)
    return char_width * 8 + 24


class ConditionRow:
    """单条条件的UI行组件。"""

    def __init__(self, parent: tk.Frame, column_names: list[str], on_remove: "callable") -> None:
        self.column_combo = ttk.Combobox(parent, values=column_names, width=16, state="readonly")
        self.column_combo.pack(side="left", padx=(4, 2))
        self.operator_combo = ttk.Combobox(
            parent, values=OPERATOR_OPTIONS, width=10, state="readonly",
        )
        self.operator_combo.pack(side="left", padx=2)
        self.value_entry = tk.Entry(parent, width=18)
        self.value_entry.pack(side="left", padx=2)
        self.remove_button = tk.Button(parent, text="×", width=3, command=lambda: on_remove(self))
        self.remove_button.pack(side="left", padx=2)
        self._frame = parent

    def update_column_names(self, columns: list[str]) -> None:
        """更新源列名Combobox的可选值。"""
        self.column_combo["values"] = columns

    def get_config(self) -> ConditionConfig:
        """从UI控件收集条件配置。"""
        return ConditionConfig(
            column=self.column_combo.get(),
            operator=self.operator_combo.get(),
            value=self.value_entry.get(),
        )

    def set_config(self, config: ConditionConfig) -> None:
        """将条件配置填充到UI控件。"""
        if config.column:
            self.column_combo.set(config.column)
        if config.operator:
            self.operator_combo.set(config.operator)
        if config.value:
            self.value_entry.delete(0, tk.END)
            self.value_entry.insert(0, config.value)


class RuleRowFrame(tk.Frame):
    """单条统计规则的UI行组件。"""

    def __init__(self, parent: tk.Frame, column_names: list[str], on_remove: "callable") -> None:
        super().__init__(parent, bd=1, relief="groove", padx=6, pady=4)
        self._column_names = column_names
        self._on_remove = on_remove
        self.condition_rows: list[ConditionRow] = []

        top_row = tk.Frame(self)
        top_row.pack(fill="x")

        tk.Label(top_row, text="输出列名：").pack(side="left")
        self.output_name_entry = tk.Entry(top_row, width=14)
        self.output_name_entry.pack(side="left", padx=(0, 12))

        tk.Label(top_row, text="统计类型：").pack(side="left")
        self.stat_type_combo = ttk.Combobox(
            top_row, values=list(STAT_TYPE_MAP.keys()), width=10, state="readonly",
        )
        self.stat_type_combo.set("条件计数")
        self.stat_type_combo.pack(side="left", padx=(0, 12))
        self.stat_type_combo.bind("<<ComboboxSelected>>", self._on_stat_type_changed)

        self.remove_rule_button = tk.Button(top_row, text="删除规则", command=self._remove_self)
        self.remove_rule_button.pack(side="right")

        self.conditions_frame = tk.Frame(self)
        self.conditions_frame.pack(fill="x", pady=(4, 0))

        cond_header = tk.Frame(self.conditions_frame)
        cond_header.pack(fill="x")
        tk.Label(cond_header, text="条件配置", font=("", 9, "bold")).pack(side="left", padx=4)
        self.add_condition_button = tk.Button(
            cond_header, text="+ 添加条件", command=self.add_condition,
        )
        self.add_condition_button.pack(side="left", padx=4)

        self._cond_header = cond_header
        self.add_condition()

    def _on_stat_type_changed(self, event: tk.Event = None) -> None:
        """统计类型切换时控制条件区的显示/隐藏。"""
        if self.stat_type_combo.get() == "计数":
            self.conditions_frame.pack_forget()
        else:
            self.conditions_frame.pack(fill="x", pady=(4, 0))

    def _remove_self(self) -> None:
        """删除本规则行。"""
        self._on_remove(self)

    def add_condition(self) -> None:
        """在条件区新增一行条件。"""
        row_frame = tk.Frame(self.conditions_frame)
        row_frame.pack(fill="x", pady=1)
        cond_row = ConditionRow(row_frame, self._column_names, self.remove_condition)
        self.condition_rows.append(cond_row)

    def remove_condition(self, row: ConditionRow) -> None:
        """删除指定条件行。"""
        if row in self.condition_rows:
            self.condition_rows.remove(row)
            row._frame.destroy()

    def get_config(self) -> RuleConfig:
        """从UI控件收集规则配置。"""
        conditions = [cr.get_config() for cr in self.condition_rows]
        stat_type_key = self.stat_type_combo.get()
        stat_type = STAT_TYPE_MAP.get(stat_type_key, "conditional_count")
        return RuleConfig(
            output_name=self.output_name_entry.get(),
            stat_type=stat_type,
            conditions=conditions,
        )

    def set_config(self, config: RuleConfig) -> None:
        """将规则配置填充到UI控件。"""
        if config.output_name:
            self.output_name_entry.delete(0, tk.END)
            self.output_name_entry.insert(0, config.output_name)
        stat_type_display = STAT_TYPE_REVERSE.get(config.stat_type, "条件计数")
        self.stat_type_combo.set(stat_type_display)
        self._on_stat_type_changed()
        for cr in self.condition_rows:
            cr._frame.destroy()
        self.condition_rows.clear()
        for cond in config.conditions:
            self.add_condition()
            self.condition_rows[-1].set_config(cond)

    def update_column_names(self, columns: list[str]) -> None:
        """更新所有条件行中源列名Combobox的可选值。"""
        self._column_names = columns
        for cr in self.condition_rows:
            cr.update_column_names(columns)


class ExcelStatsApp:
    """Excel统计工具GUI主应用。"""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Excel考核统计工具")
        self.root.geometry("960x780")
        self.root.minsize(800, 600)

        self.file_path: str = ""
        self.result_df: pd.DataFrame | None = None
        self.rule_rows: list[RuleRowFrame] = []

        self._build_file_frame()
        self._build_sheet_frame()
        self._build_rules_frame()
        self._build_action_frame()
        self._build_result_frame()

    def _build_file_frame(self) -> None:
        """构建文件选择区。"""
        file_frame = tk.LabelFrame(self.root, text="文件选择", padx=8, pady=6)
        file_frame.pack(fill="x", padx=10, pady=(10, 4))

        row1 = tk.Frame(file_frame)
        row1.pack(fill="x")

        tk.Label(row1, text="源文件：").pack(side="left")
        self.file_path_label = tk.Label(row1, text="未选择文件", anchor="w", fg="gray")
        self.file_path_label.pack(side="left", padx=5, fill="x", expand=True)
        tk.Button(row1, text="选择文件", command=self._on_select_file, width=10).pack(side="right")

        row2 = tk.Frame(file_frame)
        row2.pack(fill="x", pady=(6, 0))

        tk.Label(row2, text="工作表：").pack(side="left")
        self.sheet_combo = ttk.Combobox(row2, state="readonly", width=20)
        self.sheet_combo.pack(side="left", padx=5)
        self.sheet_combo.bind("<<ComboboxSelected>>", self._on_sheet_selected)

        tk.Label(row2, text="分组列：").pack(side="left", padx=(20, 0))
        self.group_combo = ttk.Combobox(row2, state="readonly", width=20)
        self.group_combo.pack(side="left", padx=5)

    def _build_sheet_frame(self) -> None:
        """Sheet和分组列选择区已合并到文件选择区。"""
        pass

    def _build_group_frame(self) -> None:
        """分组列选择区已合并到文件选择区。"""
        pass

    def _build_rules_frame(self) -> None:
        """构建统计规则配置区。"""
        rules_label_frame = tk.LabelFrame(self.root, text="统计规则配置", padx=8, pady=6)
        rules_label_frame.pack(fill="both", expand=False, padx=10, pady=4)

        btn_row = tk.Frame(rules_label_frame)
        btn_row.pack(fill="x", pady=(0, 4))
        tk.Button(btn_row, text="+ 添加规则", command=self._add_rule_row, width=10).pack(side="left")
        tk.Button(btn_row, text="保存配置", command=self._on_save_config, width=10).pack(side="left", padx=(6, 0))
        tk.Button(btn_row, text="读取配置", command=self._on_load_config, width=10).pack(side="left", padx=(6, 0))

        canvas = tk.Canvas(rules_label_frame, height=220, highlightthickness=0)
        scrollbar = ttk.Scrollbar(rules_label_frame, orient="vertical", command=canvas.yview)
        self.rules_inner_frame = tk.Frame(canvas)

        self.rules_inner_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.create_window((0, 0), window=self.rules_inner_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._rules_canvas = canvas

        def _on_mousewheel(event: tk.Event) -> None:
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<MouseWheel>", _on_mousewheel)
        self.rules_inner_frame.bind("<MouseWheel>", _on_mousewheel)

        self._add_rule_row()

    def _build_action_frame(self) -> None:
        """构建操作区。"""
        action_frame = tk.Frame(self.root)
        action_frame.pack(fill="x", padx=10, pady=4)

        self.run_button = tk.Button(action_frame, text="▶ 运行统计", command=self._on_run_stats, width=12)
        self.run_button.pack(side="left", padx=(0, 8))
        self.export_button = tk.Button(action_frame, text="导出结果", command=self._on_export, width=12)
        self.export_button.pack(side="left", padx=(0, 8))
        self.status_label = tk.Label(action_frame, text="", fg="green")
        self.status_label.pack(side="left", padx=10)

    def _build_result_frame(self) -> None:
        """构建结果预览区。"""
        result_label_frame = tk.LabelFrame(self.root, text="统计结果", padx=8, pady=6)
        result_label_frame.pack(fill="both", expand=True, padx=10, pady=(4, 10))

        tree_frame = tk.Frame(result_label_frame)
        tree_frame.pack(fill="both", expand=True)

        y_scroll = ttk.Scrollbar(tree_frame, orient="vertical")
        x_scroll = ttk.Scrollbar(tree_frame, orient="horizontal")
        self.treeview = ttk.Treeview(
            tree_frame, yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set,
        )
        y_scroll.config(command=self.treeview.yview)
        x_scroll.config(command=self.treeview.xview)

        self.treeview.pack(side="top", fill="both", expand=True)
        x_scroll.pack(side="bottom", fill="x")
        y_scroll.pack(side="right", fill="y")

    def _add_rule_row(self) -> None:
        """在规则列表末尾新增一行。"""
        column_names = list(self.group_combo["values"]) if self.group_combo["values"] else []
        rule_row = RuleRowFrame(
            self.rules_inner_frame, column_names, self._remove_rule_row,
        )
        rule_row.pack(fill="x", pady=3)
        self.rule_rows.append(rule_row)

    def _remove_rule_row(self, row: RuleRowFrame) -> None:
        """删除指定规则行。"""
        if row in self.rule_rows:
            self.rule_rows.remove(row)
            row.destroy()

    def _on_select_file(self) -> None:
        """选择源Excel文件并加载Sheet列表。"""
        try:
            file_path = filedialog.askopenfilename(
                filetypes=[("Excel文件", "*.xlsx *.xls")],
            )
            if not file_path:
                return
            self.file_path = file_path
            self.file_path_label.config(text=file_path, fg="black")
            sheet_names = get_sheet_names(file_path)
            self.sheet_combo["values"] = sheet_names
            if sheet_names:
                self.sheet_combo.current(0)
                self._on_sheet_selected()
        except Exception as e:
            messagebox.showerror("错误", f"选择文件失败：{e}")

    def _on_sheet_selected(self, event: tk.Event = None) -> None:
        """Sheet选择变更时更新列名列表。"""
        try:
            sheet_name = self.sheet_combo.get()
            if not sheet_name or not self.file_path:
                return
            column_names = get_column_names(self.file_path, sheet_name)
            self.group_combo["values"] = column_names
            for rule_row in self.rule_rows:
                rule_row.update_column_names(column_names)
        except Exception as e:
            messagebox.showerror("错误", f"获取列名失败：{e}")

    def _on_run_stats(self) -> None:
        """运行统计计算。"""
        if not self.file_path:
            messagebox.showwarning("提示", "请先选择源文件")
            return
        sheet_name = self.sheet_combo.get()
        if not sheet_name:
            messagebox.showwarning("提示", "请先选择工作表")
            return
        group_column = self.group_combo.get()
        if not group_column:
            messagebox.showwarning("提示", "请先选择分组列")
            return

        rules: list[RuleConfig] = []
        for rule_row in self.rule_rows:
            config = rule_row.get_config()
            if not config.output_name:
                messagebox.showwarning("提示", "请填写所有规则的输出列名")
                return
            if config.stat_type == "conditional_count" and not config.conditions:
                messagebox.showwarning("提示", f"规则'{config.output_name}'为条件计数类型，至少需要1条条件")
                return
            rules.append(config)

        if not rules:
            messagebox.showwarning("提示", "请至少添加一条统计规则")
            return

        self.run_button.config(state="disabled")
        self.export_button.config(state="disabled")
        self.status_label.config(text="正在计算...", fg="orange")
        self.root.update_idletasks()
        try:
            df = read_assessment_data(self.file_path, sheet_name)
            self.result_df = compute_assessment_stats(df, group_column, rules)
            self._update_treeview(self.result_df)
        except Exception as e:
            messagebox.showerror("错误", f"统计计算失败：{e}")
            self.status_label.config(text="统计失败", fg="red")
        finally:
            self.run_button.config(state="normal")
            self.export_button.config(state="normal")

    def _on_export(self) -> None:
        """导出统计结果到Excel文件。"""
        if self.result_df is None:
            messagebox.showinfo("提示", "请先运行统计")
            return
        try:
            save_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel文件", "*.xlsx")],
            )
            if not save_path:
                return
            self.result_df.to_excel(save_path, index=False, engine="openpyxl")
            messagebox.showinfo("成功", f"结果已保存至：{save_path}")
        except Exception as e:
            messagebox.showerror("错误", f"导出失败：{e}")

    def _on_save_config(self) -> None:
        """保存当前规则配置到JSON文件。"""
        try:
            save_path = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON配置文件", "*.json")],
            )
            if not save_path:
                return
            rules = [rule_row.get_config() for rule_row in self.rule_rows]
            config_data = {
                "group_column": self.group_combo.get(),
                "sheet_name": self.sheet_combo.get(),
                "rules": [
                    {
                        "output_name": r.output_name,
                        "stat_type": r.stat_type,
                        "conditions": [
                            {"column": c.column, "operator": c.operator, "value": c.value}
                            for c in r.conditions
                        ],
                    }
                    for r in rules
                ],
            }
            Path(save_path).write_text(json.dumps(config_data, ensure_ascii=False, indent=2), encoding="utf-8")
            messagebox.showinfo("成功", f"配置已保存至：{save_path}")
        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败：{e}")

    def _on_load_config(self) -> None:
        """从JSON文件读取规则配置。"""
        try:
            load_path = filedialog.askopenfilename(
                filetypes=[("JSON配置文件", "*.json")],
            )
            if not load_path:
                return
            config_data = json.loads(Path(load_path).read_text(encoding="utf-8"))
            if "sheet_name" in config_data and config_data["sheet_name"]:
                self.sheet_combo.set(config_data["sheet_name"])
            if "group_column" in config_data and config_data["group_column"]:
                self.group_combo.set(config_data["group_column"])
            for rule_row in self.rule_rows:
                rule_row.destroy()
            self.rule_rows.clear()
            for rule_data in config_data.get("rules", []):
                conditions = [
                    ConditionConfig(c["column"], c["operator"], c.get("value", ""))
                    for c in rule_data.get("conditions", [])
                ]
                rule_config = RuleConfig(
                    output_name=rule_data.get("output_name", ""),
                    stat_type=rule_data.get("stat_type", "conditional_count"),
                    conditions=conditions,
                )
                self._add_rule_row()
                self.rule_rows[-1].set_config(rule_config)
            messagebox.showinfo("成功", f"配置已从 {load_path} 加载")
        except Exception as e:
            messagebox.showerror("错误", f"读取配置失败：{e}")

    def _update_treeview(self, df: pd.DataFrame) -> None:
        """更新Treeview展示统计结果。"""
        self.treeview.delete(*self.treeview.get_children())
        self.treeview["columns"] = []
        columns = df.columns.tolist()
        self.treeview["columns"] = columns

        for col in columns:
            self.treeview.heading(col, text=col)
            col_width = _calc_column_width(col, df[col])
            self.treeview.column(col, width=col_width, minwidth=col_width, anchor="center", stretch=False)

        total_rows = len(df)
        if total_rows <= PREVIEW_HEAD_ROWS + PREVIEW_TAIL_ROWS + 2:
            for _, row in df.iterrows():
                values = [str(v) for v in row]
                self.treeview.insert("", "end", values=values)
        else:
            for i in range(PREVIEW_HEAD_ROWS):
                values = [str(v) for v in df.iloc[i]]
                self.treeview.insert("", "end", values=values)
            omitted = total_rows - PREVIEW_HEAD_ROWS - PREVIEW_TAIL_ROWS
            ellipsis_values = ["..." for _ in columns]
            self.treeview.insert("", "end", values=ellipsis_values, tags=("ellipsis",))
            for i in range(total_rows - PREVIEW_TAIL_ROWS, total_rows):
                values = [str(v) for v in df.iloc[i]]
                self.treeview.insert("", "end", values=values)
            self.treeview.tag_configure("ellipsis", foreground="gray")

        self.status_label.config(
            text=f"统计完成，共 {total_rows} 条记录" + (f"（预览前{PREVIEW_HEAD_ROWS}行+后{PREVIEW_TAIL_ROWS}行，省略{omitted}行）" if total_rows > PREVIEW_HEAD_ROWS + PREVIEW_TAIL_ROWS + 2 else ""),
            fg="green",
        )


def launch_gui() -> None:
    """启动GUI应用。"""
    root = tk.Tk()
    app = ExcelStatsApp(root)
    root.mainloop()
