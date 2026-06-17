"""POC模块单元测试"""
import pytest
from pathlib import Path
from unittest.mock import Mock, patch

from poc.config import POCConfig
from poc.transcribe import transcribe_audio, format_segments, _format_timestamp
from poc.summarize import generate_summary, _split_transcript


class TestConfig:
    """测试配置类"""

    def test_default_config(self):
        """测试默认配置"""
        config = POCConfig()
        assert config.WHISPER_MODEL_SIZE == "base"
        assert config.LLM_PROVIDER == "ollama"
        assert config.OLLAMA_MODEL == "qwen2:7b"
        assert len(config.SUPPORTED_FORMATS) > 0

    def test_ensure_dirs(self):
        """测试目录创建"""
        config = POCConfig()
        config.ensure_dirs()
        assert config.OUTPUT_DIR.exists()


class TestTranscribe:
    """测试转写模块"""

    def test_format_timestamp(self):
        """测试时间戳格式化"""
        assert _format_timestamp(0) == "00:00"
        assert _format_timestamp(65) == "01:05"
        assert _format_timestamp(125.5) == "02:05"

    def test_format_segments(self):
        """测试分段格式化"""
        segments = [
            {"start": 0.0, "end": 5.5, "text": "第一段"},
            {"start": 6.0, "end": 12.5, "text": "第二段"},
        ]
        result = format_segments(segments)
        assert "[00:00 -> 00:05]" in result
        assert "第一段" in result
        assert "[00:06 -> 00:12]" in result
        assert "第二段" in result

    def test_transcribe_file_not_found(self):
        """测试文件不存在的情况"""
        with pytest.raises(FileNotFoundError):
            transcribe_audio("nonexistent.mp3")

    def test_transcribe_unsupported_format(self, tmp_path):
        """测试不支持的格式"""
        test_file = tmp_path / "test.xyz"
        test_file.write_text("test")

        with pytest.raises(ValueError):
            transcribe_audio(str(test_file))

    @patch("poc.transcribe.whisper.load_model")
    @patch("poc.transcribe.whisper.transcribe")
    def test_transcribe_mocked(self, mock_transcribe, mock_load_model, tmp_path):
        """测试转写功能（mock）"""
        # Mock模型和转写结果
        mock_model = Mock()
        mock_load_model.return_value = mock_model
        mock_transcribe.return_value = {
            "text": "测试文本",
            "segments": [{"start": 0, "end": 5, "text": "测试"}],
            "language": "zh",
            "duration": 10.0,
        }

        # 创建测试文件
        test_file = tmp_path / "test.mp3"
        test_file.write_bytes(b"fake audio data")

        result = transcribe_audio(str(test_file))

        assert result["text"] == "测试文本"
        assert result["language"] == "zh"
        assert result["duration"] == 10.0
        assert "processing_time" in result


class TestSummarize:
    """测试摘要模块"""

    def test_split_transcript_short(self):
        """测试短文本不需要分割"""
        text = "这是一段很短的文本"
        chunks = _split_transcript(text)
        assert len(chunks) == 1
        assert chunks[0] == text

    def test_split_transcript_long(self):
        """测试长文本分割"""
        # 创建超过限制的文本
        text = "\n\n".join([f"段落{i}" for i in range(100)])
        chunks = _split_transcript(text, max_chunk_size=500)

        assert len(chunks) > 1
        # 验证每个chunk不超过限制（有一定容差）
        for chunk in chunks:
            assert len(chunk) <= 600  # 允许一定的溢出

    def test_split_transcript_with_paragraphs(self):
        """测试按段落分割"""
        paragraphs = ["短段落"] * 10
        text = "\n\n".join(paragraphs)

        chunks = _split_transcript(text, max_chunk_size=200)
        assert len(chunks) >= 1

    @patch("poc.summarize.Ollama")
    def test_generate_summary_mocked(self, mock_ollama):
        """测试摘要生成（mock）"""
        mock_llm = Mock()
        mock_llm.invoke.return_value = "这是生成的摘要"
        mock_ollama.return_value = mock_llm

        transcript = "会议讨论了很多内容..."
        summary = generate_summary(transcript, summary_type="brief")

        assert summary == "这是生成的摘要"
        mock_llm.invoke.assert_called_once()

    def test_invalid_summary_type(self):
        """测试无效的摘要类型"""
        with pytest.raises(ValueError):
            generate_summary("test", summary_type="invalid")


class TestIntegration:
    """集成测试"""

    @pytest.mark.skip(reason="需要实际的音频文件和LLM服务")
    def test_full_pipeline(self):
        """测试完整流程（需要真实环境）"""
        from poc.pipeline import run_pipeline

        # 这个测试需要真实的音频文件和运行的Ollama服务
        result = run_pipeline("test_audio.mp3")

        assert "transcription" in result
        assert "summary" in result
        assert "output_files" in result
