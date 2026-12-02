"""Turn a report into an email: plain text and HTML. All feed text is escaped."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape

from ..models import Report

TOP_NEWS = 5


@dataclass(frozen=True)
class Digest:
    subject: str
    text: str
    html: str


def build_digest(report: Report, site_url: str) -> Digest:
    subject = f"📡 Signal Radar {report.date}: {len(report.ideas)} ideas to build"
    text_lines = [subject, ""]
    html_parts = [
        '<div style="font-family:system-ui,sans-serif;max-width:600px;margin:auto">',
        f"<h1>📡 Signal Radar · {escape(report.date)}</h1>",
        "<h2>💡 Today's ideas</h2>",
    ]
    for number, idea in enumerate(report.ideas, start=1):
        hot = "🔥 " if "tiny-ai" in idea.tags else ""
        link = f"{site_url}/ideas/{report.date}-{number}"
        text_lines += [
            f"{number}. {hot}{idea.title} (difficulty {idea.difficulty}/5)",
            f"   {idea.pitch}",
            f"   First step: {idea.first_step}",
            f"   {link}",
            "",
        ]
        html_parts.append(
            f'<p><b>{number}. {hot}<a href="{escape(link, quote=True)}">{escape(idea.title)}</a></b>'
            f" · difficulty {idea.difficulty}/5<br>{escape(idea.pitch)}<br>"
            f"<i>First step:</i> {escape(idea.first_step)}</p>"
        )
    text_lines.append("📰 Top stories")
    html_parts.append("<h2>📰 Top stories</h2><ul>")
    for item in report.items[:TOP_NEWS]:
        text_lines.append(f"- {item.title} ({item.source})\n  {item.url}")
        html_parts.append(
            f'<li><a href="{escape(item.url, quote=True)}">{escape(item.title)}</a> '
            f"<small>{escape(item.source)}</small></li>"
        )
    html_parts.append("</ul>")
    safe_site = escape(site_url, quote=True)
    html_parts.append(
        f'<p><small>Sent by Signal Radar · <a href="{safe_site}">open the site</a></small></p></div>'
    )
    return Digest(subject=subject, text="\n".join(text_lines), html="".join(html_parts))
