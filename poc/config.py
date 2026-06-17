"""POC配置管理"""
from dataclasses import dataclass
from pathlib import Path


@dataclass
class POCConfig:
    """POC配置类"""

    # 音频配置
    SUPPORTED_FORMATS: list[str] = [".mp3", ".wav", ".m4a", ".flac"]
    MAX_AUDIO_SIZE_MB: int = 100

    # Whisper模型配置
    WHISPER_MODEL_SIZE: str = "base"  # tiny, base, small, medium, large
    WHISPER_LANGUAGE: str | None = None  # None=自动检测, "zh"=中文, "en"=英文

    # LLM配置
    LLM_PROVIDER: str = "ollama"  # ollama, openai
    OLLAMA_MODEL: str = "qwen2:7b"
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # 输出配置
    OUTPUT_DIR: Path = Path("poc/output")

    @classmethod
    def ensure_dirs(cls) -> None:
        """确保输出目录存在"""
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
