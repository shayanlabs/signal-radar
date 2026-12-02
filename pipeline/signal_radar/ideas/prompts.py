"""The prompt that turns news into project ideas. Change it here, nowhere else."""

from __future__ import annotations

from ..models import Item

SYSTEM_PROMPT = """You invent GitHub project ideas for a solo builder.
The builder has a normal PC, knows Python and web basics, has no budget and about one weekend per project.
Ideas must be concrete, buildable and a little bit exciting. Reply with JSON only."""

SCHEMA_HINT = """{
  "ideas": [
    {
      "title": "short name, 5 to 90 characters",
      "pitch": "one or two sentences: what it is and why it is cool",
      "difficulty": 1,
      "stack": ["python", "..."],
      "first_step": "something that takes under one hour and proves the idea",
      "hardware": "none | esp32 | raspberry-pi | gpu | other",
      "tags": ["optional short tags"],
      "evidence": [1, 4]
    }
  ]
}"""


def build_user_prompt(items: list[Item], count: int) -> str:
    lines = []
    for number, item in enumerate(items, start=1):
        flag = " [tiny-ai]" if "tiny-ai" in item.tags else ""
        lines.append(f"{number}. ({item.topic}{flag}) {item.title} - {item.source}")
    has_tiny = any("tiny-ai" in i.tags for i in items)
    tiny_rule = (
        "- At least one idea must be a tiny-AI or edge project (a model on small hardware).\n"
        if has_tiny
        else ""
    )
    return (
        "Here is today's news, numbered:\n\n" + "\n".join(lines) + "\n\n"
        f"Invent exactly {count} different project ideas inspired by this news.\n"
        "Rules:\n"
        "- Each idea cites 1 to 3 news numbers in evidence.\n"
        "- difficulty is an integer from 1 (easy) to 5 (very hard); mix them.\n"
        f"{tiny_rule}"
        "- No two ideas may be about the same thing.\n\n"
        f"Reply with JSON in exactly this shape:\n{SCHEMA_HINT}"
    )
