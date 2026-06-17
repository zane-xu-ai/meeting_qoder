"""端到端POC流程 - 音频上传到摘要生成"""
import time
from pathlib import Path

from .config import POCConfig
from .summarize import generate_summary, save_summary
from .transcribe import save_transcript, transcribe_audio


def run_pipeline(
    audio_path: str,
    summary_type: str = "full",
    model_size: str | None = None,
    language: str | None = None,
    output_dir: str | None = None,
) -> dict:
    """
    运行完整的音频处理流程

    Args:
        audio_path: 音频文件路径
        summary_type: 摘要类型
        model_size: Whisper模型大小
        language: 语言代码
        output_dir: 输出目录

    Returns:
        包含所有结果的字典
    """
    config = POCConfig()
    config.ensure_dirs()

    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = config.OUTPUT_DIR

    print("=" * 60)
    print("会议语音转写与摘要系统 - POC")
    print("=" * 60)
    print(f"\n输入文件: {audio_path}\n")

    total_start = time.time()

    # Step 1: 音频转写
    print("Step 1/3: 音频转写")
    print("-" * 60)
    try:
        transcription_result = transcribe_audio(
            audio_path,
            model_size=model_size,
            language=language,
        )
    except Exception as e:
        print(f"转写失败: {e}")
        raise

    # 保存转写结果
    transcript_file = save_transcript(
        transcription_result,
        output_path / "transcript.txt",
    )

    # Step 2: 生成摘要
    print("\nStep 2/3: 生成会议摘要")
    print("-" * 60)
    try:
        summary = generate_summary(
            transcription_result["text"],
            summary_type=summary_type,
        )
    except Exception as e:
        print(f"摘要生成失败: {e}")
        raise

    # 保存摘要
    summary_file = save_summary(summary, output_path / "summary.md")

    # Step 3: 生成报告
    print("\nStep 3/3: 生成处理报告")
    print("-" * 60)

    total_time = time.time() - total_start

    report = {
        "input_file": audio_path,
        "transcription": {
            "language": transcription_result["language"],
            "duration": transcription_result["duration"],
            "processing_time": transcription_result["processing_time"],
            "text_length": len(transcription_result["text"]),
            "segments_count": len(transcription_result["segments"]),
        },
        "summary": {
            "type": summary_type,
            "length": len(summary),
        },
        "total_processing_time": total_time,
        "output_files": {
            "transcript": str(transcript_file),
            "summary": str(summary_file),
        },
    }

    # 打印报告
    print(f"\n{'='*60}")
    print("处理完成报告")
    print(f"{'='*60}")
    print(f"输入文件: {report['input_file']}")
    print(f"\n转写结果:")
    print(f"  语言: {report['transcription']['language']}")
    print(f"  音频时长: {report['transcription']['duration']:.2f} 秒")
    print(f"  转写耗时: {report['transcription']['processing_time']:.2f} 秒")
    print(f"  处理速度: {report['transcription']['duration'] / max(report['transcription']['processing_time'], 0.01):.2f}x")
    print(f"  文本长度: {report['transcription']['text_length']} 字符")
    print(f"  分段数量: {report['transcription']['segments_count']}")
    print(f"\n摘要结果:")
    print(f"  类型: {report['summary']['type']}")
    print(f"  长度: {report['summary']['length']} 字符")
    print(f"\n总处理时间: {total_time:.2f} 秒")
    print(f"\n输出文件:")
    print(f"  转写文本: {report['output_files']['transcript']}")
    print(f"  会议摘要: {report['output_files']['summary']}")
    print(f"{'='*60}\n")

    return report


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="会议音频处理完整流程")
    parser.add_argument("--audio", required=True, help="音频文件路径")
    parser.add_argument(
        "--summary-type",
        default="full",
        choices=["full", "brief", "action_items"],
        help="摘要类型",
    )
    parser.add_argument("--model", default=None, help="Whisper模型大小")
    parser.add_argument("--language", default=None, help="语言代码 (zh/en)")
    parser.add_argument("--output", default=None, help="输出目录")

    args = parser.parse_args()

    try:
        result = run_pipeline(
            args.audio,
            summary_type=args.summary_type,
            model_size=args.model,
            language=args.language,
            output_dir=args.output,
        )
        print("✅ 处理成功!")
    except Exception as e:
        print(f"\n❌ 处理失败: {e}")
        exit(1)
