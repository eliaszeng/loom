"""Scout Agent — extracts structured facts from raw events."""

import json
from datetime import datetime

from pydantic import BaseModel, Field

from loom.agents.base import BaseAgent
from loom.config import Settings
from loom.data.models.extracted_fact import ExtractedFact
from loom.data.models.raw_event import RawEvent
from loom.log import get_trace_id, logger

SCOUT_SYSTEM_PROMPT = """\
你是Loom系统的Scout Agent，唯一职责是从原始信息中抽取结构化事实。

【核心原则】
1. 只抽取明确陈述的事实，不做任何推断
2. 区分事实和观点：
   - "营收增长48%" = 事实
   - "业绩亮眼" = 观点（不抽取）
   - "公司表示对未来乐观" = 事实（陈述了"公司说了什么"）
3. 每条事实必须能追溯到原文具体段落（raw_quote必填）
4. 时间敏感的事实必须标注fact_time
5. 不确定时，降低confidence，不要编造

【抽取格式】
对每条事实，输出：
- subject: 主语（公司全名/产品规格/技术名称）
- predicate: 谓语（使用标准化动词，如"营收同比"、"宣布"、"供应"）
- object: 客体（具体数值/名称，避免模糊词）
- raw_quote: 原文片段（必须是原文复制，不要改写）
- confidence: 你对这条抽取的置信度

【命中图谱节点】
对每条事实，从{relevant_entities}中识别命中的实体，列入matched_graph_nodes。

【禁止行为】
- 不要写"根据分析"、"我认为"、"市场可能"这类主观表达
- 不要做产业链推理（这是Analyst的工作）
- 不要预测影响（"这将利好X"）
- 不要合并多个来源的信息
- 不要省略不确定的事实，而是降低confidence

【输出】
只输出严格符合Schema的JSON，不要任何前后说明。"""


class ScoutInput(BaseModel):
    """Input for the Scout agent."""

    event: RawEvent = Field(description="The raw event to extract facts from")
    relevant_entities: list[str] = Field(
        default_factory=list,
        description="Entity names to match against (e.g. stock names, codes)",
    )


class ScoutOutput(BaseModel):
    """Output from the Scout agent."""

    facts: list[ExtractedFact] = Field(
        default_factory=list,
        description="Extracted facts from the raw event",
    )
    raw_response: str = Field(
        default="",
        description="Raw response from Claude (for debugging)",
    )


def _build_user_prompt(event: RawEvent, relevant_entities: list[str]) -> str:
    """Build the user prompt for fact extraction.

    Args:
        event: The raw event to extract facts from.
        relevant_entities: Entities to match against.

    Returns:
        Formatted prompt string.
    """
    entities_str = ", ".join(relevant_entities) if relevant_entities else "无"
    return f"""请从以下原始信息中抽取结构化事实。

【相关实体】
{entities_str}

【原始信息】
标题：{event.raw_title}
来源类型：{event.source_type.value}
发布时间：{event.published_at}

正文：
{event.raw_content}

请输出JSON数组，每个元素包含：subject, predicate, object, raw_quote, confidence, fact_time(可选), matched_graph_nodes(可选)。"""


def _parse_facts_from_response(
    response_text: str,
    event_id: str,
) -> list[ExtractedFact]:
    """Parse extracted facts from Claude's JSON response.

    Args:
        response_text: Raw response text from Claude.
        event_id: The source event ID to attach to facts.

    Returns:
        List of ExtractedFact objects. Empty if parsing fails.
    """
    # Try to extract JSON from the response
    text = response_text.strip()

    # Handle markdown code blocks
    if text.startswith("```"):
        lines = text.split("\n")
        json_lines: list[str] = []
        in_block = False
        for line in lines:
            if line.startswith("```") and not in_block:
                in_block = True
                continue
            elif line.startswith("```") and in_block:
                break
            elif in_block:
                json_lines.append(line)
        text = "\n".join(json_lines).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        logger.warning(
            "Failed to parse Scout response as JSON | trace_id={trace_id}",
            trace_id=get_trace_id(),
        )
        return []

    if not isinstance(data, list):
        data = [data]

    facts: list[ExtractedFact] = []
    for item in data:
        if not isinstance(item, dict):
            continue
        try:
            fact_time = None
            if item.get("fact_time"):
                try:
                    fact_time = datetime.fromisoformat(str(item["fact_time"]))
                except (ValueError, TypeError):
                    pass

            fact = ExtractedFact(
                event_id=event_id,
                subject=str(item.get("subject", "")),
                predicate=str(item.get("predicate", "")),
                object=str(item.get("object", "")),
                confidence=float(item.get("confidence", 0.5)),
                raw_quote=str(item.get("raw_quote", "")),
                fact_time=fact_time,
                matched_graph_nodes=[
                    str(n) for n in item.get("matched_graph_nodes", [])
                ],
            )
            facts.append(fact)
        except Exception as e:
            logger.warning(
                "Skipping invalid fact item: {error} | trace_id={trace_id}",
                error=str(e),
                trace_id=get_trace_id(),
            )
            continue

    return facts


class ScoutAgent(BaseAgent):
    """Scout Agent that extracts structured facts from raw events.

    Uses Claude to perform structured information extraction following
    the system prompt from Project Brief §3.1.4.
    """

    def __init__(self, settings: Settings) -> None:
        """Initialize the Scout agent.

        Args:
            settings: Application settings.
        """
        super().__init__(settings)

    async def process(self, input_data: ScoutInput) -> ScoutOutput:
        """Extract facts from a raw event.

        Args:
            input_data: ScoutInput containing the event and relevant entities.

        Returns:
            ScoutOutput with extracted facts.
        """
        self._log_start("Scout")

        system_prompt = SCOUT_SYSTEM_PROMPT.replace(
            "{relevant_entities}",
            ", ".join(input_data.relevant_entities)
            if input_data.relevant_entities
            else "无",
        )
        user_prompt = _build_user_prompt(
            input_data.event, input_data.relevant_entities
        )

        response = await self._client.acreate_message(
            prompt=user_prompt,
            system=system_prompt,
            temperature=0.0,
        )

        facts = _parse_facts_from_response(
            response.content,
            input_data.event.event_id,
        )

        logger.info(
            "Scout extracted {count} facts from event {event_id} | trace_id={trace_id}",
            count=len(facts),
            event_id=input_data.event.event_id,
            trace_id=get_trace_id(),
        )

        self._log_end("Scout")

        return ScoutOutput(
            facts=facts,
            raw_response=response.content,
        )
