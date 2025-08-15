# build.py
import PyInstaller.__main__
import os

# 定义应用程序入口文件
entry_file = "GIuidScanner.py"

# 定义打包选项
options = [
    "--onefile",  # 打包成单个可执行文件
    "--windowed",  # 不显示控制台窗口（仅GUI）
    f"--icon={os.path.join('resources', 'app_icon.ico')}",  # 设置应用图标
    "--name=UIDScanner",  # 设置生成的可执行文件名
    "--add-data=resources;resources",  # 包含资源文件夹
    "--noconfirm",  # 覆盖输出目录而不询问
    "--clean",  # 清理临时文件
    entry_file
]

# 执行打包命令
PyInstaller.__main__.run(options)