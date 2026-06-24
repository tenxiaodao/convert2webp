#!/usr/bin/env python3
"""
批量图片转 WebP 工具
将此脚本放入图片文件夹，双击运行即可批量转换
转换后的图片保存在当前目录下的 webp/ 文件夹内
"""

import os
import sys

# === 自动安装依赖 ===
try:
    from PIL import Image
except ImportError:
    print("📦 首次运行，正在安装 Pillow ...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow", "-q"])
    from PIL import Image

# === 配置 ===
SUPPORTED_EXT = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', '.gif', '.ico', '.webp'}
OUTPUT_DIR = 'webp'
QUALITY = 85            # WebP 质量 (1-100)，越大越清晰，文件也越大
LOSSLESS = False        # True=无损压缩(文件大)，False=有损压缩(文件小)

def convert_to_webp(src_path, dst_path):
    """转换单张图片为 WebP"""
    try:
        img = Image.open(src_path)

        # 处理 GIF 动图：仅取第一帧
        if getattr(img, "is_animated", False):
            img = img.copy()

        # 处理 RGBA/P 模式
        if img.mode in ('RGBA', 'LA', 'PA'):
            img = img.convert('RGBA')
        elif img.mode == 'P':
            img = img.convert('RGBA')
        elif img.mode not in ('RGB', 'L'):
            img = img.convert('RGB')

        img.save(dst_path, 'webp', quality=QUALITY, lossless=LOSSLESS)
        return True
    except Exception as e:
        print(f"  ❌ 失败: {os.path.basename(src_path)} - {e}")
        return False

def main():
    # 获取脚本所在目录（即图片所在文件夹）
    script_dir = os.path.dirname(os.path.abspath(sys.argv[0]))
    os.chdir(script_dir)

    print("=" * 50)
    print("  🖼️  批量图片转 WebP 工具")
    print("=" * 50)
    print(f"📁 工作目录: {script_dir}")
    print(f"⚙️  质量: {QUALITY} | 模式: {'无损' if LOSSLESS else '有损'}")
    print()

    # 扫描图片
    files = []
    for f in os.listdir('.'):
        if os.path.isfile(f) and os.path.splitext(f)[1].lower() in SUPPORTED_EXT:
            # 跳过已经是 webp 且在输出目录外的（可选）
            files.append(f)

    if not files:
        print("⚠️  当前文件夹没有找到可转换的图片")
        print(f"   支持的格式: {', '.join(sorted(SUPPORTED_EXT))}")
        input("\n按回车键退出...")
        return

    # 排除脚本自身和启动器
    script_name = os.path.basename(sys.argv[0])
    files = [f for f in files if not f.startswith('convert2webp') and not f.startswith('Convert2WebP')]

    print(f"🔍 找到 {len(files)} 张图片\n")

    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 批量转换
    success = 0
    total_size_before = 0
    total_size_after = 0

    for i, f in enumerate(files, 1):
        ext = os.path.splitext(f)[1].lower()
        dst_name = os.path.splitext(f)[0] + '.webp'
        dst_path = os.path.join(OUTPUT_DIR, dst_name)

        # 避免文件名冲突
        counter = 1
        while os.path.exists(dst_path):
            dst_name = f"{os.path.splitext(f)[0]}_{counter}.webp"
            dst_path = os.path.join(OUTPUT_DIR, dst_name)
            counter += 1

        size_before = os.path.getsize(f)
        total_size_before += size_before

        if convert_to_webp(f, dst_path):
            size_after = os.path.getsize(dst_path)
            total_size_after += size_after
            ratio = (1 - size_after / size_before) * 100 if size_before > 0 else 0
            sign = '-' if ratio > 0 else '+'
            print(f"  [{i}/{len(files)}] ✅ {f}  {size_before/1024:.0f}KB → {size_after/1024:.0f}KB ({sign}{abs(ratio):.1f}%)")
            success += 1

    # 汇总
    print()
    print("=" * 50)
    print(f"  ✅ 成功: {success}/{len(files)}")
    if total_size_before > 0:
        total_ratio = (1 - total_size_after / total_size_before) * 100
        sign = '-' if total_ratio > 0 else '+'
        print(f"  💾 总大小: {total_size_before/1024/1024:.1f}MB → {total_size_after/1024/1024:.1f}MB ({sign}{abs(total_ratio):.1f}%)")
    print(f"  📂 输出目录: {os.path.join(script_dir, OUTPUT_DIR)}")
    print("=" * 50)

    input("\n按回车键退出...")

if __name__ == '__main__':
    main()
