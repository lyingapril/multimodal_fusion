# 清理缓存
# python project_manager.py --clean --root ./multimodal_fusion

# 打包项目（包含二进制文件）
# python project_manager.py --pack --root ./multimodal_fusion --output my_project.json

# 解包项目
# python project_manager.py --unpack my_project.json

import os
import shutil
import json
import argparse
import base64
from typing import Dict, List, Tuple


def clean_cache(project_root: str) -> None:
    """清理项目中所有__pycache__文件夹及.pyc文件"""
    print(f"🔍 开始扫描项目缓存（{project_root}）...")
    cache_count = 0
    pyc_count = 0

    for root, dirs, files in os.walk(project_root):
        # 处理__pycache__文件夹
        if "__pycache__" in dirs:
            cache_path = os.path.join(root, "__pycache__")
            try:
                shutil.rmtree(cache_path)
                print(f"🗑️  删除缓存文件夹: {cache_path}")
                cache_count += 1
            except Exception as e:
                print(f"⚠️  无法删除缓存 {cache_path}: {str(e)}")
            dirs.remove("__pycache__")  # 避免重复扫描
        
        # 处理零散的.pyc文件
        for file in files:
            if file.endswith(".pyc"):
                pyc_path = os.path.join(root, file)
                try:
                    os.remove(pyc_path)
                    print(f"🗑️  删除编译文件: {pyc_path}")
                    pyc_count += 1
                except Exception as e:
                    print(f"⚠️  无法删除 {pyc_path}: {str(e)}")

    print(f"✅ 缓存清理完成 - 处理了 {cache_count} 个缓存文件夹和 {pyc_count} 个.pyc文件\n")


def _read_file_safely(file_path: str) -> Tuple[str, str, bool]:
    """
    安全读取文件内容（区分文本/二进制）
    返回: (内容, 类型标识, 是否成功)
    """
    try:
        # 尝试以文本方式读取
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read(), "text", True
    except UnicodeDecodeError:
        # 二进制文件（Base64编码）
        try:
            with open(file_path, "rb") as f:
                content_b64 = base64.b64encode(f.read()).decode("utf-8")
            return content_b64, "binary", True
        except Exception as e:
            print(f"⚠️  读取二进制文件失败 {file_path}: {str(e)}")
            return "", "", False
    except Exception as e:
        print(f"⚠️  读取文件失败 {file_path}: {str(e)}")
        return "", "", False


def collect_files(
    project_root: str,
    exclude: List[str] = None,
    include_empty: bool = False
) -> Dict[str, Dict]:
    """
    收集项目文件信息（支持文本和二进制）
    返回格式: {相对路径: {"content": 内容, "type": "text"/"binary"}}
    """
    if exclude is None:
        exclude = [
            "results/", "logs/", "multimodal_fusion/",
            "__pycache__/", ".git/", "venv/",
            "project_manager.py", "project_packed.json", "dataset/"
        ]
    
    file_dict = {}
    total_files = 0
    processed = 0

    # 先统计总文件数（用于进度提示）
    for root, _, files in os.walk(project_root):
        total_files += len(files)

    print(f"📂 开始收集文件（共约 {total_files} 个文件）...")
    
    for root, dirs, files in os.walk(project_root):
        # 过滤排除目录
        dirs[:] = [d for d in dirs if not any(
            d.startswith(e.strip('/')) or f"{d}/" in exclude
            for e in exclude
        )]
        
        for file in files:
            processed += 1
            file_path = os.path.join(root, file)
            rel_path = os.path.relpath(file_path, project_root)
            
            # 过滤排除文件
            if any(rel_path.startswith(e) or e in rel_path for e in exclude):
                continue
            
            # 过滤空文件（除非允许）
            if not include_empty and os.path.getsize(file_path) == 0:
                continue
            
            # 读取文件内容
            content, type_flag, success = _read_file_safely(file_path)
            if success:
                file_dict[rel_path] = {
                    "content": content,
                    "type": type_flag
                }
                # 每10个文件打印一次进度
                if processed % 10 == 0:
                    print(f"📥 已收集 {processed}/{total_files} 个文件（当前: {rel_path}）")
    
    print(f"✅ 文件收集完成 - 共保留 {len(file_dict)} 个有效文件\n")
    return file_dict


def pack_files(
    project_root: str,
    output_file: str = "project_packed.json",
    include_empty: bool = False
) -> None:
    """打包文件为JSON（支持文本和二进制）"""
    file_dict = collect_files(project_root, include_empty=include_empty)
    
    # 写入打包文件
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(file_dict, f, ensure_ascii=False, indent=2)
    
    # 计算文件大小
    size_kb = os.path.getsize(output_file) / 1024
    print(f"📦 打包完成 - 保存至 {output_file}（大小: {size_kb:.2f} KB）")


def unpack_files(packed_file: str, target_dir: str = "multimodal_fusion") -> None:
    """从打包文件恢复项目结构"""
    if not os.path.exists(packed_file):
        raise FileNotFoundError(f"❌ 打包文件不存在: {packed_file}")
    
    # 创建目标目录（先清空旧目录）
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir)
    os.makedirs(target_dir, exist_ok=True)
    
    # 读取打包内容
    with open(packed_file, "r", encoding="utf-8") as f:
        file_dict = json.load(f)
    
    total = len(file_dict)
    print(f"📤 开始解包（共 {total} 个文件）至 {target_dir}...")
    
    for i, (rel_path, info) in enumerate(file_dict.items(), 1):
        target_path = os.path.join(target_dir, rel_path)
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        
        # 区分文本和二进制写入
        if info["type"] == "text":
            with open(target_path, "w", encoding="utf-8") as f:
                f.write(info["content"])
        else:
            content_bin = base64.b64decode(info["content"].encode("utf-8"))
            with open(target_path, "wb") as f:
                f.write(content_bin)
        
        # 进度提示
        if i % 10 == 0 or i == total:
            print(f"📤 已恢复 {i}/{total} 个文件（当前: {rel_path}）")
    
    print(f"✅ 解包完成 - 所有文件已恢复至 {target_dir}")


def create_project_structure(root_dir: str = "multimodal_fusion") -> None:
    """创建标准化的项目目录结构和空文件"""
    print(f"🏗️  开始创建项目结构（根目录: {root_dir}）...")
    
    # 定义文件夹结构
    folders = [
        f"{root_dir}/data",
        f"{root_dir}/dataset",
        f"{root_dir}/algorithm",
        f"{root_dir}/evaluation",
        f"{root_dir}/config",
        f"{root_dir}/utils",
        f"{root_dir}/results/trajectories",
        f"{root_dir}/results/plots",
        f"{root_dir}/results/logs"
    ]
    
    # 创建文件夹
    for folder in folders:
        if not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
            print(f"📁 创建文件夹: {folder}")
        else:
            print(f"📁 文件夹已存在: {folder}")
    
    # 定义空文件列表
    files = [
        f"{root_dir}/data/__init__.py",
        f"{root_dir}/data/loader.py",
        f"{root_dir}/data/preprocessor.py",
        f"{root_dir}/data/converter.py",
        f"{root_dir}/algorithm/__init__.py",
        f"{root_dir}/algorithm/visual_odometry.py",
        f"{root_dir}/algorithm/motion_model.py",
        f"{root_dir}/algorithm/ekf_filter.py",
        f"{root_dir}/algorithm/optimizer.py",
        f"{root_dir}/evaluation/__init__.py",
        f"{root_dir}/evaluation/metrics.py",
        f"{root_dir}/evaluation/visualizer.py",
        f"{root_dir}/config/params.yaml",
        f"{root_dir}/config/paths.yaml",
        f"{root_dir}/utils/__init__.py",
        f"{root_dir}/utils/geometry.py",
        f"{root_dir}/utils/file_io.py",
        f"{root_dir}/utils/timer.py",
        f"{root_dir}/main.py",
        f"{root_dir}/requirements.txt"
    ]
    
    # 创建空文件（UTF-8无BOM编码）
    for file in files:
        if not os.path.exists(file):
            with open(file, "w", encoding="utf-8") as f:
                pass  # 创建空文件
            print(f"📄 创建文件（UTF-8无BOM）: {file}")
        else:
            print(f"📄 文件已存在: {file}")
    
    print(f"✅ 项目结构创建完成！根目录: {root_dir}\n")


def main():
    parser = argparse.ArgumentParser(
        description="📋 项目管理工具（清理缓存+文件打包/解包+结构创建）",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--root", default=".", help="项目根目录（默认当前目录）")
    parser.add_argument("--clean", action="store_true", help="清理__pycache__和.pyc文件")
    parser.add_argument("--pack", action="store_true", help="打包文件为JSON（支持文本和二进制）")
    parser.add_argument("--unpack", help="从打包文件解包（如：--unpack project_packed.json）")
    parser.add_argument("--create", action="store_true", help="创建标准化项目目录结构")
    parser.add_argument("--output", default="project_packed.json", help="打包输出文件名")
    parser.add_argument("--include-empty", action="store_true", help="打包时包含空文件")
    parser.add_argument("--structure-root", default="multimodal_fusion", 
                      help="创建项目结构时的根目录（默认multimodal_fusion）")
    args = parser.parse_args()

    # 执行清理
    if args.clean:
        clean_cache(args.root)
    
    # 执行打包
    if args.pack:
        pack_files(
            project_root=args.root,
            output_file=args.output,
            include_empty=args.include_empty
        )
    
    # 执行解包
    if args.unpack:
        unpack_files(args.unpack)
    
    # 创建项目结构
    if args.create:
        create_project_structure(args.structure_root)


if __name__ == "__main__":
    main()
