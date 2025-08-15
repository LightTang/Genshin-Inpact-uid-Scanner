import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import time
import requests
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
import queue
import os
import sys

# 角色映射表（角色名: avatarId）
CHARACTER_MAP = {
	"刻晴": 10000042,
    "神里绫华": 10000002,
    "琴": 10000003,
    "空": 10000005,
    "丽莎": 10000006,
    "荧": 10000007,
    "芭芭拉": 10000014,
    "凯亚": 10000015,
    "迪卢克": 10000016,
    "雷泽": 10000020,
    "安柏": 10000021,
    "温迪": 10000022,
    "香菱": 10000023,
    "北斗": 10000024,
    "行秋": 10000025,
    "魈": 10000026,
    "凝光": 10000027,
    "可莉": 10000029,
    "钟离": 10000030,
    "菲谢尔": 10000031,
    "班尼特": 10000032,
    "达达利亚": 10000033,
    "诺艾尔": 10000034,
    "七七": 10000035,
    "重云": 10000036,
    "甘雨": 10000037,
    "阿贝多": 10000038,
    "迪奥娜": 10000039,
    "莫娜": 10000041,
    "砂糖": 10000043,
    "辛焱": 10000044,
    "罗莎莉亚": 10000045,
    "胡桃": 10000046,
    "枫原万叶": 10000047,
    "烟绯": 10000048,
    "宵宫": 10000049,
    "托马": 10000050,
    "优菈": 10000051,
    "雷电将军": 10000052,
    "早柚": 10000053,
    "珊瑚宫心海": 10000054,
    "五郎": 10000055,
    "九条裟罗": 10000056,
    "荒泷一斗": 10000057,
    "八重神子": 10000058,
    "鹿野院平藏": 10000059,
    "夜兰": 10000060,
    "绮良良": 10000061,
    "埃洛伊": 10000062,
    "申鹤": 10000063,
    "云堇": 10000064,
    "久岐忍": 10000065,
    "神里绫人": 10000066,
    "柯莱": 10000067,
    "多莉": 10000068,
    "提纳里": 10000069,
    "妮露": 10000070,
    "赛诺": 10000071,
    "坎蒂丝": 10000072,
    "纳西妲": 10000073,
    "莱依拉": 10000074,
    "流浪者": 10000075,
    "珐露珊": 10000076,
    "瑶瑶": 10000077,
    "艾尔海森": 10000078,
    "迪希雅": 10000079,
    "米卡": 10000080,
    "卡维": 10000081,
    "白术": 10000082,
    "琳妮特": 10000083,
    "林尼": 10000084,
    "菲米尼": 10000085,
    "莱欧斯利": 10000086,
    "那维莱特": 10000087,
    "夏洛蒂": 10000088,
    "芙宁娜": 10000089,
    "夏沃蕾": 10000090,
    "娜维娅": 10000091,
    "嘉明": 10000092,
    "闲云": 10000093,
    "千织": 10000094,
    "希格雯": 10000095,
    "阿蕾奇诺": 10000096,
    "赛索斯": 10000097,
    "克洛琳德": 10000098,
    "艾梅莉埃": 10000099,
    "卡奇娜": 10000100,
    "基尼奇": 10000101,
    "玛拉妮": 10000102,
    "希洛宁": 10000103,
    "恰斯卡": 10000104,
    "欧洛伦": 10000105,
    "玛薇卡": 10000106,
    "茜特拉莉": 10000107,
    "蓝砚": 10000108,
    "梦见月瑞希": 10000109,
    "伊安珊": 10000110,
    "瓦蕾莎": 10000111,
    "爱可菲": 10000112,
    "伊法": 10000113,
    "丝柯克": 10000114,
    "塔利雅": 10000115,
    "伊涅芙": 10000116
}

class UIDScannerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("UID扫描工具   By@Light_Tang")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        # 设置应用图标（如果存在）
        self.set_window_icon()

        # 创建停止扫描的事件
        self.stop_event = threading.Event()

        # 创建队列用于线程间通信
        self.log_queue = queue.Queue()
        self.progress_queue = queue.Queue()
        self.result_queue = queue.Queue()

        self.create_widgets()
        self.set_default_values()
        self.update_ui()

    def set_window_icon(self):
        """设置应用图标"""
        try:
            # 检测是否是打包环境
            bundle_dir = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__)))
            icon_path = os.path.join(bundle_dir, 'app_icon.ico')

            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass  # 忽略图标加载错误

    def create_widgets(self):
        # 创建标签页
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # 配置标签页
        config_frame = ttk.Frame(self.notebook)
        self.notebook.add(config_frame, text="配置")

        # 使用网格布局管理器使界面更灵活
        config_frame.columnconfigure(0, weight=1)

        # UID模式配置
        uid_frame = ttk.LabelFrame(config_frame, text="UID模式配置")
        uid_frame.grid(row=0, column=0, padx=10, pady=5, sticky="ew")
        uid_frame.columnconfigure(1, weight=1)
        uid_frame.columnconfigure(3, weight=1)
        uid_frame.columnconfigure(5, weight=1)

        ttk.Label(uid_frame, text="前缀:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.prefix_entry = ttk.Entry(uid_frame)
        self.prefix_entry.grid(row=0, column=1, padx=5, pady=5, sticky="we")

        ttk.Label(uid_frame, text="后缀:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.suffix_entry = ttk.Entry(uid_frame)
        self.suffix_entry.grid(row=0, column=3, padx=5, pady=5, sticky="we")

        ttk.Label(uid_frame, text="中间位数:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.digits_spin = ttk.Spinbox(uid_frame, from_=1, to=10, width=5)
        self.digits_spin.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        ttk.Label(uid_frame, text="起始数字:").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.start_spin = ttk.Spinbox(uid_frame, from_=0, to=99999, width=8)
        self.start_spin.grid(row=1, column=3, padx=5, pady=5, sticky="w")

        ttk.Label(uid_frame, text="结束数字:").grid(row=1, column=4, padx=5, pady=5, sticky="e")
        self.end_spin = ttk.Spinbox(uid_frame, from_=0, to=99999, width=8)
        self.end_spin.grid(row=1, column=5, padx=5, pady=5, sticky="w")

        # API配置
        api_frame = ttk.LabelFrame(config_frame, text="API配置")
        api_frame.grid(row=1, column=0, padx=10, pady=5, sticky="ew")
        api_frame.columnconfigure(1, weight=1)

        ttk.Label(api_frame, text="API基础地址:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.api_entry = ttk.Entry(api_frame)
        self.api_entry.grid(row=0, column=1, padx=5, pady=5, sticky="we", columnspan=3)

        ttk.Label(api_frame, text="并发线程数:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.workers_spin = ttk.Spinbox(api_frame, from_=1, to=50, width=5)
        self.workers_spin.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        ttk.Label(api_frame, text="请求间隔(秒):").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.delay_entry = ttk.Entry(api_frame, width=8)
        self.delay_entry.grid(row=1, column=3, padx=5, pady=5, sticky="w")

        # 文件配置
        file_frame = ttk.LabelFrame(config_frame, text="文件配置")
        file_frame.grid(row=2, column=0, padx=10, pady=5, sticky="ew")
        file_frame.columnconfigure(1, weight=1)

        ttk.Label(file_frame, text="输出文件:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.output_entry = ttk.Entry(file_frame)
        self.output_entry.grid(row=0, column=1, padx=5, pady=5, sticky="we")
        ttk.Button(file_frame, text="浏览...", width=10, command=self.browse_output_file).grid(row=0, column=2, padx=5,
                                                                                               pady=5)

        ttk.Label(file_frame, text="日志文件:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.log_entry = ttk.Entry(file_frame)
        self.log_entry.grid(row=1, column=1, padx=5, pady=5, sticky="we")
        ttk.Button(file_frame, text="浏览...", width=10, command=self.browse_log_file).grid(row=1, column=2, padx=5,
                                                                                            pady=5)

        # 条件配置
        condition_frame = ttk.LabelFrame(config_frame, text="扫描条件")
        condition_frame.grid(row=3, column=0, padx=10, pady=5, sticky="ew")
        condition_frame.columnconfigure(1, weight=1)
        condition_frame.columnconfigure(3, weight=1)
        condition_frame.columnconfigure(5, weight=1)

        # 条件1：玩家等级
        ttk.Label(condition_frame, text="玩家等级:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.expected_value_entry = ttk.Entry(condition_frame, width=10)
        self.expected_value_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # 条件2：角色和等级
        ttk.Label(condition_frame, text="角色:").grid(row=0, column=2, padx=5, pady=5, sticky="e")

        # 角色下拉框
        self.character_combo = ttk.Combobox(condition_frame, width=15, state="readonly")
        self.character_combo.grid(row=0, column=3, padx=5, pady=5, sticky="we")

        # 等级输入
        ttk.Label(condition_frame, text="角色等级:").grid(row=0, column=4, padx=5, pady=5, sticky="e")
        self.level_spin = ttk.Spinbox(condition_frame, from_=1, to=90, width=5)
        self.level_spin.grid(row=0, column=5, padx=5, pady=5, sticky="w")

        # 控制按钮
        button_frame = ttk.Frame(config_frame)
        button_frame.grid(row=4, column=0, padx=10, pady=10, sticky="e")

        self.start_button = ttk.Button(button_frame, text="开始扫描", command=self.start_scan)
        self.start_button.pack(side="left", padx=5)

        self.stop_button = ttk.Button(button_frame, text="停止扫描", command=self.stop_scan, state="disabled")
        self.stop_button.pack(side="left", padx=5)

        # 进度标签页（修改位置：放在日志标签页之前）
        progress_frame = ttk.Frame(self.notebook)
        self.notebook.add(progress_frame, text="进度")

        # 进度信息
        info_frame = ttk.Frame(progress_frame)
        info_frame.pack(fill="x", padx=10, pady=10)

        self.progress_label = ttk.Label(info_frame, text="准备就绪")
        self.progress_label.pack(anchor="w")

        self.stats_label = ttk.Label(info_frame, text="")
        self.stats_label.pack(anchor="w")

        self.time_label = ttk.Label(info_frame, text="")
        self.time_label.pack(anchor="w")

        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", padx=10, pady=5)

        # 结果列表
        result_frame = ttk.LabelFrame(progress_frame, text="匹配结果")
        result_frame.pack(fill="both", expand=True, padx=10, pady=10)

        columns = ("uid", "status")
        self.result_tree = ttk.Treeview(result_frame, columns=columns, show="headings", height=10)
        self.result_tree.heading("uid", text="UID")
        self.result_tree.heading("status", text="状态")
        self.result_tree.column("uid", width=150)
        self.result_tree.column("status", width=600)

        vsb = ttk.Scrollbar(result_frame, orient="vertical", command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=vsb.set)

        self.result_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        # 添加右键菜单
        self.setup_context_menu()

        # 日志标签页（修改位置：放在进度标签页之后）
        log_frame = ttk.Frame(self.notebook)
        self.notebook.add(log_frame, text="日志")

        self.log_text = scrolledtext.ScrolledText(log_frame, wrap="word", height=20)
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)
        self.log_text.config(state="disabled")

        # 状态栏
        self.status_var = tk.StringVar()
        self.status_var.set("就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w")
        status_bar.pack(side="bottom", fill="x")

    def browse_output_file(self):
        """浏览并选择输出文件"""
        initial_dir = os.path.dirname(self.output_entry.get()) if self.output_entry.get() else os.getcwd()
        filename = filedialog.asksaveasfilename(
            initialdir=initial_dir,
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, filename)

    def browse_log_file(self):
        """浏览并选择日志文件"""
        initial_dir = os.path.dirname(self.log_entry.get()) if self.log_entry.get() else os.getcwd()
        filename = filedialog.asksaveasfilename(
            initialdir=initial_dir,
            defaultextension=".log",
            filetypes=[("Log files", "*.log"), ("All files", "*.*")]
        )
        if filename:
            self.log_entry.delete(0, tk.END)
            self.log_entry.insert(0, filename)

    def setup_context_menu(self):
        """为结果树设置右键菜单"""
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="复制UID", command=self.copy_selected_uid)
        self.context_menu.add_command(label="清除结果", command=self.clear_results)

        self.result_tree.bind("<Button-3>", self.show_context_menu)

    def show_context_menu(self, event):
        """显示右键菜单"""
        item = self.result_tree.identify_row(event.y)
        if item:
            self.result_tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def copy_selected_uid(self):
        """复制选中的UID到剪贴板"""
        selected_items = self.result_tree.selection()
        if selected_items:
            uid = self.result_tree.item(selected_items[0], "values")[0]
            self.root.clipboard_clear()
            self.root.clipboard_append(uid)
            self.status_var.set(f"已复制UID: {uid}")

    def clear_results(self):
        """清除所有结果"""
        self.result_tree.delete(*self.result_tree.get_children())
        self.status_var.set("结果已清除")

    def set_default_values(self):
        # 设置默认值
        self.prefix_entry.insert(0, "10000")
        self.suffix_entry.insert(0, "0")
        self.digits_spin.set(3)
        self.start_spin.set(0)
        self.end_spin.set(999)

        self.api_entry.insert(0, "https://profile.microgg.cn/api/uid/")
        self.workers_spin.set(8)
        self.delay_entry.insert(0, "0.05")

        # 在打包环境中使用相对路径
        if hasattr(sys, '_MEIPASS'):
            output_path = "matched_uids.json"
            log_path = "scan_progress.log"
        else:
            output_path = os.path.join(os.getcwd(), "matched_uids.json")
            log_path = os.path.join(os.getcwd(), "scan_progress.log")

        self.output_entry.insert(0, output_path)
        self.log_entry.insert(0, log_path)

        # 条件配置默认值
        self.expected_value_entry.insert(0, "60")

        # 填充角色下拉框
        self.character_combo['values'] = list(CHARACTER_MAP.keys())
        if self.character_combo['values']:
            self.character_combo.current(0)  # 默认选择第一个角色
        self.level_spin.set(90)  # 默认等级90

    def validate_inputs(self):
        """验证所有输入是否有效"""
        # 验证玩家等级
        try:
            player_level = int(self.expected_value_entry.get())
            if player_level < 1 or player_level > 60:
                messagebox.showerror("输入错误", "玩家等级必须在1-60之间")
                return False
        except ValueError:
            messagebox.showerror("输入错误", "玩家等级必须是整数")
            return False

        # 验证角色等级
        try:
            character_level = int(self.level_spin.get())
            if character_level < 1 or character_level > 90:
                messagebox.showerror("输入错误", "角色等级必须在1-90之间")
                return False
        except ValueError:
            messagebox.showerror("输入错误", "角色等级必须是整数")
            return False

        # 验证角色选择
        selected_character = self.character_combo.get()
        if not selected_character:
            messagebox.showerror("输入错误", "请选择一个角色")
            return False

        # 验证UID范围
        try:
            start = int(self.start_spin.get())
            end = int(self.end_spin.get())
            if start < 0 or end < start:
                messagebox.showerror("输入错误", "起始数字必须小于等于结束数字")
                return False
        except ValueError:
            messagebox.showerror("输入错误", "起始和结束数字必须是整数")
            return False

        # 验证线程数
        try:
            workers = int(self.workers_spin.get())
            if workers < 1 or workers > 50:
                messagebox.showerror("输入错误", "并发线程数必须在1-50之间")
                return False
        except ValueError:
            messagebox.showerror("输入错误", "并发线程数必须是整数")
            return False

        # 验证请求间隔
        try:
            delay = float(self.delay_entry.get())
            if delay < 0:
                messagebox.showerror("输入错误", "请求间隔不能为负数")
                return False
        except ValueError:
            messagebox.showerror("输入错误", "请求间隔必须是数字")
            return False

        return True

    def start_scan(self):
        # 验证所有输入
        if not self.validate_inputs():
            return

        # 重置停止事件
        self.stop_event.clear()

        # 禁用开始按钮，启用停止按钮
        self.start_button.config(state="disabled")
        self.stop_button.config(state="enabled")

        # 清空结果和日志
        self.result_tree.delete(*self.result_tree.get_children())
        self.log_text.config(state="normal")
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state="disabled")

        # 更新状态
        self.status_var.set("扫描中...")
        self.progress_var.set(0)
        self.progress_label.config(text="扫描中...")
        self.stats_label.config(text="")
        self.time_label.config(text="")

        # 启动扫描线程
        scan_thread = threading.Thread(target=self.run_scan, daemon=True)
        scan_thread.start()

        # 启动UI更新线程
        self.update_ui()

    def stop_scan(self):
        self.stop_event.set()
        self.status_var.set("正在停止扫描...")
        self.stop_button.config(state="disabled")

    def generate_uids(self):
        """生成所有需要查询的UID"""
        prefix = self.prefix_entry.get()
        suffix = self.suffix_entry.get()
        digits = int(self.digits_spin.get())
        start = int(self.start_spin.get())
        end = int(self.end_spin.get())

        return [f"{prefix}{str(i).zfill(digits)}{suffix}" for i in range(start, end + 1)]

    def find_player_level(self, data):
        """查找玩家等级（条件1）"""
        # 尝试直接获取玩家等级
        if isinstance(data, dict) and "playerInfo" in data:
            player_info = data["playerInfo"]
            if isinstance(player_info, dict) and "level" in player_info:
                return player_info["level"]

        # 如果直接获取失败，尝试在playerInfo部分查找第一个level值
        if not isinstance(data, dict) or "playerInfo" not in data:
            return None

        # 在playerInfo部分执行广度优先搜索
        def bfs_search(obj):
            from collections import deque
            queue = deque([obj])

            while queue:
                current = queue.popleft()

                if isinstance(current, dict):
                    if "level" in current:
                        return current["level"]
                    for value in current.values():
                        if isinstance(value, (dict, list)):
                            queue.append(value)
                elif isinstance(current, list):
                    for item in current:
                        if isinstance(item, (dict, list)):
                            queue.append(item)
            return None

        return bfs_search(data["playerInfo"])

    def contains_required_character(self, data, character_id, character_level):
        """检查是否包含指定角色和等级（条件2）"""
        # 检查avatarInfoList是否存在
        if not isinstance(data, dict) or "avatarInfoList" not in data:
            return False

        avatar_list = data["avatarInfoList"]
        if not isinstance(avatar_list, list):
            return False

        # 检查每个角色对象
        for avatar in avatar_list:
            if (isinstance(avatar, dict) and
                    avatar.get("avatarId") == character_id and
                    avatar.get("level") == character_level):
                return True

        return False

    def fetch_and_check(self, uid, api_base, delay, expected_player_level, character_id, character_level):
        """获取用户数据并检查所有条件"""
        try:
            # 添加延迟避免请求风暴
            time.sleep(delay)

            url = f"{api_base}{uid}"
            response = requests.get(url, timeout=5)

            if response.status_code != 200:
                return uid, None, f"HTTP {response.status_code}"

            try:
                data = response.json()
            except json.JSONDecodeError:
                return uid, None, "Invalid JSON"

            # 条件1: 玩家等级
            player_level = self.find_player_level(data)
            if player_level is None or player_level != expected_player_level:
                return uid, None, f"Player level={player_level} (expected {expected_player_level})"

            # 条件2: 包含指定角色和等级
            if not self.contains_required_character(data, character_id, character_level):
                return uid, None, f"Missing character {character_id} at level {character_level}"

            # 两个条件都满足
            return uid, data, "匹配成功"

        except requests.RequestException as e:
            return uid, None, f"Request error: {str(e)}"
        except Exception as e:
            return uid, None, f"Unexpected error: {str(e)}"

    def run_scan(self):
        """执行扫描的后台线程"""
        try:
            # 获取配置参数
            uids = self.generate_uids()
            total_count = len(uids)
            matched_uids = []

            api_base = self.api_entry.get()
            max_workers = int(self.workers_spin.get())
            delay = float(self.delay_entry.get())
            output_file = self.output_entry.get()
            log_file = self.log_entry.get()

            # 获取条件配置
            expected_player_level = int(self.expected_value_entry.get())

            # 获取角色和等级
            character_name = self.character_combo.get()
            character_id = CHARACTER_MAP.get(character_name)
            character_level = int(self.level_spin.get())

            if character_id is None:
                self.log_queue.put("❌ 错误：未找到选择的角色ID")
                return

            # 创建输出目录（如果需要）
            output_dir = os.path.dirname(output_file)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir)

            # 记录开始时间
            start_time = time.time()
            processed = 0

            # 打开日志文件
            with open(log_file, "w", encoding="utf-8") as log_file_obj:
                log_file_obj.write(f"扫描开始时间: {time.ctime()}\n")
                log_file_obj.write(f"总UID数量: {total_count}\n")
                log_file_obj.write(f"扫描条件:\n")
                log_file_obj.write(f"  1. 玩家等级必须为 {expected_player_level}\n")
                log_file_obj.write(f"  2. 必须包含角色: {character_name}(ID={character_id}) 等级 {character_level}\n\n")
                log_file_obj.flush()

                # 使用线程池并发处理
                with ThreadPoolExecutor(max_workers=max_workers) as executor:
                    # 提交所有任务
                    future_to_uid = {
                        executor.submit(
                            self.fetch_and_check,
                            uid,
                            api_base,
                            delay,
                            expected_player_level,
                            character_id,
                            character_level
                        ): uid for uid in uids
                    }

                    # 处理结果
                    for future in as_completed(future_to_uid):
                        if self.stop_event.is_set():
                            # 取消所有未完成的任务
                            for f in future_to_uid.keys():
                                if not f.done():
                                    f.cancel()
                            self.log_queue.put("🛑 扫描已停止")
                            break

                        uid = future_to_uid[future]
                        processed += 1

                        try:
                            uid, data, message = future.result()
                        except Exception as e:
                            uid, data, message = uid, None, f"Future error: {str(e)}"

                        # 记录日志
                        status = "✅ 匹配成功" if data else "❌ 跳过"
                        log_entry = f"{status} UID {uid}: {message}"
                        log_file_obj.write(log_entry + "\n")

                        # 添加到队列用于UI更新
                        self.log_queue.put(log_entry)

                        if data:
                            matched_uids.append({"uid": uid, "profile": data})
                            self.result_queue.put((uid, "✅ 匹配成功"))

                        # 更新进度
                        progress = processed / total_count * 100
                        elapsed = time.time() - start_time
                        ips = processed / elapsed if elapsed > 0 else 0
                        remaining = (total_count - processed) / ips if ips > 0 else 0

                        progress_info = {
                            "processed": processed,
                            "total": total_count,
                            "progress": progress,
                            "elapsed": elapsed,
                            "ips": ips,
                            "remaining": remaining,
                            "matched": len(matched_uids)
                        }
                        self.progress_queue.put(progress_info)

                        # 每10个请求刷新一次日志
                        if processed % 10 == 0:
                            log_file_obj.flush()

            # 保存结果
            if matched_uids:
                with open(output_file, "w", encoding="utf-8") as f:
                    json.dump(matched_uids, f, ensure_ascii=False, indent=2)
                self.log_queue.put(f"💾 结果已保存到: {output_file}")

            total_time = time.time() - start_time
            self.log_queue.put(f"\n✅ 扫描完成!")
            self.log_queue.put(f"🕒 总耗时: {total_time // 60:.0f}分{total_time % 60:.0f}秒")
            self.log_queue.put(f"📥 找到 {len(matched_uids)} 个符合条件的UID")
            self.log_queue.put(f"📝 详细日志: {log_file}")

        except Exception as e:
            self.log_queue.put(f"❌ 发生错误: {str(e)}")
        finally:
            # 扫描结束，恢复按钮状态
            self.progress_queue.put({"done": True})
            self.log_queue.put("SCAN_COMPLETE")

    def update_ui(self):
        """更新UI元素"""
        # 处理日志队列
        while not self.log_queue.empty():
            log_entry = self.log_queue.get()
            if log_entry == "SCAN_COMPLETE":
                self.start_button.config(state="normal")
                self.stop_button.config(state="disabled")
                self.status_var.set("扫描完成")
            else:
                self.log_text.config(state="normal")
                self.log_text.insert(tk.END, log_entry + "\n")
                self.log_text.see(tk.END)
                self.log_text.config(state="disabled")

        # 处理进度队列
        while not self.progress_queue.empty():
            progress_info = self.progress_queue.get()
            if "done" in progress_info:
                self.start_button.config(state="normal")
                self.stop_button.config(state="disabled")
                self.status_var.set("扫描完成")
            else:
                self.progress_var.set(progress_info["progress"])
                self.progress_label.config(
                    text=f"进度: {progress_info['processed']}/{progress_info['total']} "
                         f"({progress_info['progress']:.1f}%)"
                )
                self.stats_label.config(
                    text=f"速度: {progress_info['ips']:.1f} UID/秒 | "
                         f"已找到: {progress_info['matched']}个"
                )
                self.time_label.config(
                    text=f"已用时间: {progress_info['elapsed'] // 60:.0f}分{progress_info['elapsed'] % 60:.0f}秒 | "
                         f"剩余时间: {progress_info['remaining'] // 60:.0f}分{progress_info['remaining'] % 60:.0f}秒"
                )

        # 处理结果队列（限制每次更新最多10条结果）
        max_results = 10
        while not self.result_queue.empty() and max_results > 0:
            uid, status = self.result_queue.get()
            self.result_tree.insert("", "end", values=(uid, status))
            max_results -= 1

        # 每100毫秒检查一次更新
        self.root.after(100, self.update_ui)


def main():
    root = tk.Tk()
    app = UIDScannerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()