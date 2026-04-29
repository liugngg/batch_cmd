import time
import sys
from pathlib import Path
from datetime import timedelta
import logging
import subprocess
import yaml
from string import Template
import argparse

def format_duration(seconds):
    """将秒数格式化为：X天X小时X分钟X秒"""
    duration = timedelta(seconds=(int(seconds)))
    days = duration.days
    hours, remainder = divmod(duration.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)
    parts = []
    if days > 0: parts.append(f"{days}天")
    if hours > 0: parts.append(f"{hours}小时")
    if minutes > 0: parts.append(f"{minutes}分钟")
    parts.append(f"{seconds}秒")
    return "".join(parts)

def get_files(input_path, exts=None):
    """获取指定路径下的文件"""
    input=Path(input_path)
    files = []
    if input.is_file():
        if input.suffix.lower() in exts:
            files.append(input)
    elif input.is_dir():
        files = [f for f in input.rglob('*') if f.is_file() and f.suffix.lower() in exts]
    else:
        print(f"输入路径无效: {input}")
    return sorted(list(set(files)))

def setup_logging(log_path):
    """设置日志记录"""
    log_dir = Path(log_path).parent if Path(log_path).is_file() else Path(log_path)
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / "process_log.txt"
    logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s - %(levelname)s - %(message)s",
                    handlers=[
                        logging.FileHandler(log_file, mode="w", encoding='utf-8'),
                        logging.StreamHandler()
                    ])

def run_command(cmd_cfg, base_dir):
    cmd = Path(cmd_cfg["cli"])
    sleep_time = cmd_cfg.get("sleep_time", 1)
    cmd_dir = cmd.parent
    raw_args = cmd_cfg["args"]
    dir_support = cmd_cfg.get("support_dir_process", False)

    logging.info("#"*100)
    if dir_support:
        files = [base_dir]
        total_nums = len(files)
        logging.info(f"开始执行任务: {cmd_cfg['name']}, 命令执行时传递了目录名: {base_dir}")
    else:
        files = get_files(base_dir, exts=cmd_cfg['extensions'])
        total_nums = len(files)
        logging.info(f"开始执行任务: {cmd_cfg['name']}, 总文件数: {total_nums}")
    
    start_total = time.time()
    success_nums = 0
    for i, file in enumerate(files, 1):
        file_path = Path(file)
        replacements = {
            "input": str(file_path.absolute().as_posix()),
            # 获取除后缀外的完整输出文件名称
            "fullname": str(file_path.with_suffix('').as_posix()),
            "name": str(file_path.stem),
            "ext": str(file_path.suffix),
        }
        logging.debug(str(file_path.resolve().with_suffix('').name))
        lst_cmd = [cmd_cfg["cli"]] + raw_args.split(' ')
        # 使用 safe_substitute 可以防止因缺少某个键而抛出 KeyError
        full_cmd = [Template(s).safe_substitute(replacements) for s in lst_cmd]


        # 3. 打印调试信息：看看生成的字符串到底长什么样
        logging.debug(f"原始参数模板: {raw_args}")
        logging.debug(f"拆分后的列表: {lst_cmd}")
        logging.debug(f"最终组装参数:  {' '.join(full_cmd)}")
        
        logging.info(f"正在处理[{i}/{total_nums}]: {file_path.name} | 任务名称：{cmd_cfg['name']}")
        logging.info(f"执行命令: {' '.join(full_cmd)}")
        # --- 重点修改部分：使用 Popen 实时输出 ---
        process = subprocess.Popen(
            full_cmd, 
            cwd=cmd_dir,
            text=True, 
            encoding='utf-8', 
            # encoding='gbk', 
            errors='replace',
        )
            
        process.wait() # 等待进程结束
        
        if process.returncode == 0:
            success_nums += 1
            logging.info(f"成功：[{i}/{total_nums}]: {file_path.name} | 任务名称：{cmd_cfg['name']}")
            logging.info("*"*80)
            
        else:
            logging.error(f"失败: [{i}/{total_nums}] | 返回码: {process.returncode}")

        print(f"等待 {sleep_time} 秒后继续处理...")
        time.sleep(sleep_time)
        
    duration_total = time.time() - start_total
    logging.info(f"任务完成: {cmd_cfg['name']} | 成功数/总文件数: {success_nums}/{total_nums} | 总耗时: {format_duration(duration_total)}")
    logging.info("#"*100)

def main():
    parser = argparse.ArgumentParser("命令行批量执行工具，后面-i1 -i2 可以添加批量命令执行的起始路径，默认为config.yaml里的配置路径")
    parser.add_argument("-i1", "--i1", help="这是所选第1个命令的输入路径")
    parser.add_argument("-i2", "--i2", help="这是所选第2个命令的输入路径")
    parser.add_argument("-i3", "--i3", help="这是所选第3个命令的输入路径")
    parser.add_argument("-i4", "--i4", help="这是所选第4个命令的输入路径")
    parser.add_argument("-i5", "--i5", help="这是所选第5个命令的输入路径")
    args = parser.parse_args()

    # 判断是否在打包环境中运行，如是，则使用打包后的文件路径
    config_file = Path(sys.argv[0]).resolve().parent / "config.yaml"

    print(f"使用配置文件: {config_file}\n")
    # 2. 检查并加载配置文件
    if not config_file.exists():
        # 默认生成新结构的配置
        default_config = {
            "description": "如果输入文件为[d:\\test\\test.mp4]，则：${name}=test | ${fullname}=d:/test/test | ${ext}=.mp4",
            "commands": [
                {
                    "name": "提取音频",
                    "description": "从视频中无损提取音频",
                    "cli": "ffmpeg.exe",
                    "args": "-hide_banner -i ${input} -vn -c:a copy -v quiet -y ${fullname}.aac",
                    "base_dir": "D:/Video",
                    "extensions": [".mp4",".mkv",".avi", ".mov", ".wmv", ".flv", ".m4v", ".mpg", ".mpeg"],
                    "support_dir_process": False,
                    "sleep_time": 1
                },
                {
                    "name": "高质量CPU转码",
                    "description": "将视频转换成h265编码，cq=16",
                    "cli": "ffmpeg.exe",
                    "args": "-hide_banner -i ${input} -c:v libx265 -preset medium -cq 16 -c:a copy -y ${fullname}_done.mp4",
                    "base_dir": "D:/Video",
                    "extensions": [".mp4",".mkv",".avi", ".mov", ".wmv", ".flv", ".m4v", ".mpg", ".mpeg"],
                    "support_dir_process": False,
                    "sleep_time": 1
                },
                {
                    "name": "jasna-1K",
                    "description": "对1080P的视频进行修复",
                    "cli": "wsl.exe",
                    "args": "bash -li /home/liug/unmask-jasna.sh ${input}",
                    "base_dir": "D:/Video/restore/waiting",
                    "extensions": [".mp4",".mkv",".avi", ".mov", ".wmv", ".flv", ".m4v", ".mpg", ".mpeg"],
                    "support_dir_process": True,
                    "sleep_time": 1
                },
                {
                    "name": "字幕ASR",
                    "description": "利用Faster-Whisper-XXL进行ASR提取字幕",
                    "cli": "D:/Programs/Faster-Whisper-XXL/faster-whisper-xxl.exe",
                    "args": "${input} --model large-v3 --device cuda --compute_type float16 --language ja --standard_asia --vad_threshold 0.35 -pp --batched --output_dir source",
                    "base_dir": "D:/Video/NVIDIA/4srt",
                    "extensions": [".mp4",".mkv",".avi", ".mov", ".wmv", ".flv", ".m4v", ".mpg", ".mpeg", ".aac", ".mp3", ".mka", ".ogg", ".m4a"],
                    "support_dir_process": False,
                    "sleep_time": 1
                },
                {
                    "name": "字幕翻译",
                    "description": "利用LLM将SRT格式的日文字幕翻译成中文",
                    "cli": "D:/Programs/sub_llm_translator/sub_trans.exe",
                    # 使用的大模型API的名称：n1n aizex aabao kaka  polo sb 
                    "args": "-i ${input} --format ass -a aizex",
                    "base_dir": "D:/Video/NVIDIA/4srt",
                    "extensions": [".srt"],
                    "support_dir_process": True,
                    "sleep_time": 1
                }
            ]
        }
        with open(config_file, 'w', encoding='utf-8') as f:
            yaml.dump(default_config, f, sort_keys=False, default_flow_style=None, allow_unicode=True)
        print(f"[*] 已生成默认配置文件 {'config.yaml'}，请修改后运行。")
        sys.exit(0)
    with open(config_file, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    cmds = config["commands"]
    print("请选择命令 (输入数字，多个以空格分隔):")
    for i, cmd in enumerate(cmds, 1):
        print(f"{i}. {cmd['name']} - {cmd['description']}")
    selections = input("> ").split()
    cmd_indexes = [int(s) - 1 for s in selections if s.isdigit() and 0 <= int(s) - 1 < len(cmds)]
    for j, idx in enumerate(cmd_indexes, 1):
        cmd_cfg = cmds[idx]
        arg_name = f"i{j}"
        override_base_dir = getattr(args, arg_name)
        base_dir = override_base_dir or cmd_cfg["base_dir"]
        setup_logging(base_dir)
        logging.info(f"\n--- 执行任务: {cmd_cfg['name']} ---")
        logging.info(f"处理目录/文件: {base_dir}")
        run_command(cmd_cfg, base_dir)

if __name__ == "__main__":
    main()
