"""会议摘要生成模块 - 使用LLM"""
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama

from .config import POCConfig


def generate_summary(
    transcript: str,
    summary_type: str = "full",
    llm_provider: str | None = None,
) -> str:
    """
    生成会议摘要

    Args:
        transcript: 转写文本
        summary_type: 摘要类型 (full/brief/action_items)
        llm_provider: LLM提供商 (ollama/openai)

    Returns:
        生成的摘要文本

    Raises:
        ValueError: 无效的摘要类型
        Exception: LLM调用失败
    """
    config = POCConfig()
    llm_provider = llm_provider or config.LLM_PROVIDER

    if summary_type not in ["full", "brief", "action_items"]:
        raise ValueError(f"不支持的摘要类型: {summary_type}")

    # 获取对应的prompt模板
    prompt_template = _get_prompt_template(summary_type)

    # 初始化LLM
    llm = _init_llm(llm_provider, config)

    # 生成分段处理 (避免超出上下文窗口)
    chunks = _split_transcript(transcript, max_chunk_size=3000)

    summaries = []
    for i, chunk in enumerate(chunks, 1):
        print(f"正在处理第 {i}/{len(chunks)} 段...")

        prompt = prompt_template.format(transcript=chunk)
        summary = llm.invoke(prompt)

        summaries.append(summary)

    # 如果有多个分段，需要合并并再次总结
    if len(summaries) > 1:
        print("合并各段摘要...")
        combined = "\n\n".join(summaries)
        merge_prompt = PromptTemplate.from_template("""
        请将以下多段会议摘要整合为一个连贯的摘要：

        {combined_summaries}

        请保持结构清晰，去除重复内容。
        """)
        final_summary = llm.invoke(merge_prompt.format(combined_summaries=combined))
    else:
        final_summary = summaries[0]

    return final_summary.strip()


def _get_prompt_template(summary_type: str) -> PromptTemplate:
    """
    获取对应类型的prompt模板

    Args:
        summary_type: 摘要类型

    Returns:
        PromptTemplate对象
    """
    templates = {
        "full": """
你是一个专业的会议纪要助手。请对以下会议记录进行详细总结。

会议记录：
{transcript}

请提供以下内容的详细总结：

## 1. 会议主题
简要说明会议的核心议题和目的。

## 2. 关键讨论点
列出会议中讨论的主要话题和观点（按重要性排序）。

## 3. 决策事项
明确记录会议中做出的决策和结论。

## 4. 行动计划
提取所有提到的行动项，包括：
- 具体任务
- 负责人（如果有提及）
- 截止时间（如果有提及）

## 5. 待跟进事项
记录需要后续跟进但尚未决定的事项。

请确保总结准确、完整、条理清晰。
""",

        "brief": """
你是一个专业的会议纪要助手。请对以下会议记录进行简明扼要的总结。

会议记录：
{transcript}

请用简洁的语言总结：
1. 会议核心内容（不超过3句话）
2. 最重要的3个讨论点
3. 关键决策和行动项

要求：精炼、重点突出，总字数控制在300字以内。
""",

        "action_items": """
你是一个专业的项目管理助手。请从以下会议记录中提取所有行动项。

会议记录：
{transcript}

请按照以下格式提取行动项：

## 行动项列表

对于每个行动项，请提供：
- **任务描述**: 具体要做什么
- **负责人**: 谁负责（如果文中提到）
- **截止时间**: 何时完成（如果文中提到）
- **优先级**: 高/中/低（根据上下文判断）
- **相关背景**: 为什么需要做这个（可选）

如果没有明确的行动项，请说明原因并提供建议。
""",
    }

    return PromptTemplate.from_template(templates[summary_type])


def _init_llm(provider: str, config: POCConfig):
    """
    初始化LLM

    Args:
        provider: LLM提供商
        config: 配置对象

    Returns:
        LLM实例
    """
    if provider == "ollama":
        return Ollama(
            model=config.OLLAMA_MODEL,
            base_url=config.OLLAMA_BASE_URL,
            temperature=0.3,  # 较低的温度以获得更确定的输出
        )
    elif provider == "openai":
        # TODO: 实现OpenAI支持
        raise NotImplementedError("OpenAI支持暂未实现")
    else:
        raise ValueError(f"不支持的LLM提供商: {provider}")


def _split_transcript(text: str, max_chunk_size: int = 3000) -> list[str]:
    """
    将长文本分割为多个块

    Args:
        text: 原始文本
        max_chunk_size: 每块最大字符数

    Returns:
        文本块列表
    """
    if len(text) <= max_chunk_size:
        return [text]

    chunks = []
    # 尝试按段落分割
    paragraphs = text.split("\n\n")

    current_chunk = ""
    for para in paragraphs:
        if len(current_chunk) + len(para) + 2 <= max_chunk_size:
            if current_chunk:
                current_chunk += "\n\n" + para
            else:
                current_chunk = para
        else:
            if current_chunk:
                chunks.append(current_chunk)
            # 如果单个段落就超过限制，强制截断
            if len(para) > max_chunk_size:
                chunks.append(para[:max_chunk_size])
                current_chunk = para[max_chunk_size:]
            else:
                current_chunk = para

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def save_summary(summary: str, output_path: str | None = None) -> str:
    """
    保存摘要到文件

    Args:
        summary: 摘要文本
        output_path: 输出文件路径 (可选)

    Returns:
        保存的文件路径
    """
    config = POCConfig()
    config.ensure_dirs()

    if output_path is None:
        output_path = config.OUTPUT_DIR / "summary.md"
    else:
        output_path = Path(output_path)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(summary)

    print(f"摘要已保存到: {output_path}")
    return str(output_path)


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description="会议摘要生成工具")
    parser.add_argument("--transcript", required=True, help="转写文本文件路径")
    parser.add_argument(
        "--type",
        default="full",
        choices=["full", "brief", "action_items"],
        help="摘要类型",
    )
    parser.add_argument("--output", default=None, help="输出文件路径")

    args = parser.parse_args()

    try:
        # 读取转写文本
        transcript_file = Path(args.transcript)
        if not transcript_file.exists():
            raise FileNotFoundError(f"文件不存在: {args.transcript}")

        with open(transcript_file, "r", encoding="utf-8") as f:
            transcript = f.read()

        # 生成摘要
        print(f"正在生成{args.type}摘要...")
        summary = generate_summary(transcript, args.type)

        # 保存摘要
        output_path = save_summary(summary, args.output)

        # 打印摘要
        print("\n" + "=" * 60)
        print("生成的摘要:")
        print("=" * 60)
        print(summary)
        print("=" * 60)

    except Exception as e:
        print(f"错误: {e}")
        exit(1)
