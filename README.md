# 命令行批量执行工具

## 1.主要功能：

1. 对于给定的命令行，可以批量执行，并将状态和结果输出到CLI窗口中。

2. 需要批量执行的命令行可以保存到 yaml 文件中，还可以调用和编辑。

## 2. 打包命令

- 生成单文件格式 (pyinstaller)
  `pyinstaller -i -F batch_cmd.py --clean -n batch_cmd`

- 生成文件夹格式（Nuitka --standalone）
- 如果你还没有在当前环境中安装 nuitka，你可以使用 --with 参数让 uv 临时安装并运行它，而无需手动 pip install
  `uv run --with nuitka python -m nuitka --mingw64 --standalone --lto=yes --show-progress --output-dir=dist --remove-output batch_cmd.py`

- 生成单文件格式（Nuitka --onefile自动压缩）
- 如果你还没有在当前环境中安装 nuitka，你可以使用 --with 参数让 uv 临时安装并运行它，而无需手动 pip install
  `uv run --with nuitka python -m nuitka --mingw64 --onefile --lto=yes --show-progress --output-dir=dist --remove-output batch_cmd.py`

- 生成单文件格式（Nuitka --使用upx 压缩）
  `uv run --with nuitka python -m nuitka --mingw64 --onefile --onefile-no-compression --plugin-enable=upx --lto=yes --show-progress --output-dir=dist --remove-output batch_cmd.py`


## 3. 作者

- [liugngg (GitHub地址)](https://github.com/liugngg)
