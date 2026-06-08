"""
本地视频帧提取工具

用法:
    python video_frame_extractor.py <视频路径> <时间戳1> [时间戳2] ...

示例:
    python video_frame_extractor.py video.mp4 00:00:05 00:01:23 00:10:00
"""

import sys
import os
import argparse

import cv2


def parse_timestamp(ts: str) -> float:
    """将 "HH:MM:SS" 格式的时间戳解析为秒数。"""
    parts = ts.strip().split(":")
    if len(parts) != 3:
        raise ValueError(f"时间戳格式错误: '{ts}'，应为 HH:MM:SS")
    try:
        h, m, s = int(parts[0]), int(parts[1]), int(parts[2])
    except ValueError:
        raise ValueError(f"时间戳包含非数字字符: '{ts}'")
    if m < 0 or m >= 60 or s < 0 or s >= 60 or h < 0:
        raise ValueError(f"时间戳数值超出范围: '{ts}'")
    return h * 3600 + m * 60 + s


def extract_frames(video_path: str, timestamps: list[str], output_dir: str = ".") -> list[str]:
    """
    从视频中按时间戳列表提取帧并保存为 JPEG。

    Args:
        video_path: 视频文件路径
        timestamps: 时间戳列表，格式 "HH:MM:SS"
        output_dir: 输出目录，默认当前目录

    Returns:
        成功保存的文件路径列表

    Raises:
        FileNotFoundError: 视频文件不存在
        ValueError: 时间戳格式错误或无法打开视频
    """
    if not os.path.isfile(video_path):
        raise FileNotFoundError(f"视频文件不存在: {video_path}")

    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise ValueError(f"无法打开视频文件: {video_path}")

    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if fps <= 0 or total_frames <= 0:
        cap.release()
        raise ValueError(f"无法读取视频信息 (fps={fps}, frames={total_frames})")

    duration = total_frames / fps
    video_name = os.path.splitext(os.path.basename(video_path))[0]

    os.makedirs(output_dir, exist_ok=True)

    saved_files = []
    total = len(timestamps)

    print(f"视频: {video_path}")
    print(f"时长: {int(duration // 3600):02d}:{int((duration % 3600) // 60):02d}:{int(duration % 60):02d} | FPS: {fps:.2f} | 总帧数: {total_frames}")
    print(f"待提取: {total} 帧")
    print("-" * 50)

    for i, ts in enumerate(timestamps):
        progress = f"[{i + 1}/{total}]"

        try:
            seconds = parse_timestamp(ts)
        except ValueError as e:
            print(f"{progress} 跳过 - {e}")
            continue

        if seconds >= duration:
            print(
                f"{progress} 跳过 {ts} - 超出视频时长 "
                f"({int(duration // 3600):02d}:{int((duration % 3600) // 60):02d}:{int(duration % 60):02d})"
            )
            continue

        frame_number = int(seconds * fps)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = cap.read()

        if not ret:
            print(f"{progress} 跳过 {ts} - 读取帧失败")
            continue

        ts_safe = ts.replace(":", "-")
        filename = f"{video_name}_frame_{ts_safe}.jpg"
        filepath = os.path.join(output_dir, filename)

        cv2.imwrite(filepath, frame)
        saved_files.append(filepath)
        print(f"{progress} 已保存: {filename}")

    cap.release()

    print("-" * 50)
    print(f"完成: 成功 {len(saved_files)}/{total}，保存至 {os.path.abspath(output_dir)}")
    return saved_files


def main():
    parser = argparse.ArgumentParser(description="本地视频帧提取工具")
    parser.add_argument("video", help="视频文件路径")
    parser.add_argument("timestamps", nargs="+", help='时间戳列表，格式 HH:MM:SS（如 00:01:23）')
    parser.add_argument("-o", "--output", default=".", help="输出目录（默认当前目录）")

    args = parser.parse_args()

    try:
        extract_frames(args.video, args.timestamps, args.output)
    except (FileNotFoundError, ValueError) as e:
        print(f"错误: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
