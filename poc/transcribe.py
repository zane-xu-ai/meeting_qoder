"""音频转写模块 - 使用Whisper模型"""
import time
from pathlib import Path

import whisper

from .config import POCConfig


def transcribe_audio(
    audio_path: str,
    model_size: str | None = None,
    language: str | None = None,
) -> dict:
    """
    转写音频文件

    Args:
        audio_path: 音频文件路径
        model_size: Whisper模型大小 (tiny/base/small/medium/large)
        language: 语言代码 (None=自动检测, "zh"=中文, "en"=英文)

    Returns:
        包含转写结果的字典:
        {
            "text": 完整文本,
            "segments": 分段列表,
            "language": 检测到的语言,
            "duration": 音频时长(秒),
            "processing_time": 处理耗时(秒)
        }

    Raises:
        FileNotFoundError: 音频文件不存在
        ValueError: 不支持的音频格式
    """
    config = POCConfig()
    audio_file = Path(audio_path)

    # 验证文件
    if not audio_file.exists():
        raise FileNotFoundError(f"音频文件不存在: {audio_path}")

    if audio_file.suffix.lower() not in config.SUPPORTED_FORMATS:
        raise ValueError(f"不支持的音频格式: {audio_file.suffix}")

    # 加载模型
    model_size = model_size or config.WHISPER_MODEL_SIZE
    print(f"正在加载Whisper模型: {model_size}...")
    model = whisper.load_model(model_size)

    # 转写音频
    print(f"开始转写音频: {audio_path}...")
    start_time = time.time()

    result = model.transcribe(
        str(audio_file),
        language=language or config.WHISPER_LANGUAGE,
        verbose=False,
    )

    processing_time = time.time() - start_time

    # 构建结果
    transcription_result = {
        "text": result.get("text", ""),
        "segments": result.get("segments", []),
        "language": result.get("language", "unknown"),
        "duration": result.get("duration", 0),
        "processing_time": processing_time,
    }

    # 打印统计信息
    print(f"\n{'='*60}")
    print(f"转写完成!")
    print(f"  音频时长: {transcription_result['duration']:.2f} 秒")
    print(f"  处理耗时: {transcription_result['processing_time']:.2f} 秒")
    print(f"  处理速度: {transcription_result['duration'] / max(transcription_result['processing_time'], 0.01):.2f}x")
    print(f"  检测到语言: {transcription_result['language']}")
    print(f"  文本长度: {len(transcription_result['text'])} 字符")
    print(f"{'='*60}\n")

    return transcription_result


def format_segments(segments: list[dict]) -> str:
    """
    格式化分段文本

    Args:
        segments: 分段列表

    Returns:
        格式化后的文本
    """
    formatted_lines = []
    for i, segment in enumerate(segments, 1):
        start = segment.get("start", 0)
        end = segment.get("end", 0)
        text = segment.get("text", "").strip()

        # 格式化时间戳
        start_str = _format_timestamp(start)
        end_str = _format_timestamp(end)

        formatted_lines.append(f"[{start_str} -> {end_str}] {text}")

    return "\n".join(formatted_lines)


def _format_timestamp(seconds: float) -> str:
    """将秒数转换为 MM:SS 格式"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"


def save_transcript(result: dict, output_path: str | None = None) -> Path:
    """
    保存转写结果到文件

    Args:
        result: 转写结果
        output_path: 输出文件路径 (可选)

    Returns:
        保存的文件路径
    """
    config = POCConfig()
    config.ensure_dirs()

    if output_path is None:
        output_path = config.OUTPUT_DIR / "transcript.txt"
    else:
        output_path = Path(output_path)

    # 写入文本
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"语言: {result['language']}\n")
        f.write(f"音频时长: {result['duration']:.2f} 秒\n")
        f.write(f"处理耗时: {result['processing_time']:.2f} 秒\n")
        f.write("=" * 60 + "\n\n")
        f.write(format_segments(result["segments"]))

    print(f"转写文本已保存到: {output_path}")
    return output_path


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="音频转写工具")
    parser.add_argument("--audio", required=True, help="音频文件路径")
    parser.add_argument("--model", default=None, help="Whisper模型大小")
    parser.add_argument("--language", default=None, help="语言代码 (zh/en)")
    parser.add_argument("--output", default=None, help="输出文件路径")

    args = parser.parse_args()

    try:
        result = transcribe_audio(args.audio, args.model, args.language)
        save_transcript(result, args.output)
    except Exception as e:
        print(f"错误: {e}")
        exit(1)
