from html import escape


def render_email_template(title: str, intro: str, rows: list[tuple[str, str]], action_label: str = "", action_url: str = "") -> tuple[str, str]:
    """Generate clean HTML and plain-text email bodies for Text Tech Ai innovations."""
    plain_lines = [title, "", intro, ""]
    html_rows = []
    for label, value in rows:
        plain_lines.append(f"{label}: {value}")
        html_rows.append(
            f"<tr><td style='padding:8px 12px;border-bottom:1px solid #E2E8F0;font-weight:600;color:#111827;width:160px'>{escape(label)}</td>"
            f"<td style='padding:8px 12px;border-bottom:1px solid #E2E8F0;color:#334155'>{escape(value)}</td></tr>"
        )
    if action_label and action_url:
        plain_lines.extend(["", f"{action_label}: {action_url}"])
        action_block = (
            f"<p style='margin:24px 0 8px'><a href='{escape(action_url)}' "
            f"style='display:inline-block;padding:12px 20px;border-radius:10px;background:#2563EB;color:#ffffff;text-decoration:none;font-weight:600'>"
            f"{escape(action_label)}</a></p>"
        )
    else:
        action_block = ""

    plain_lines.extend(["", "— Text Tech Ai innovations", "https://texttechsolutions.com"])

    html_body = f"""<!doctype html>
<html>
  <body style="margin:0;padding:24px;background:#F8FAFC;font-family:Inter,Arial,sans-serif;color:#111827;">
    <div style="max-width:600px;margin:0 auto;background:#ffffff;border:1px solid #E2E8F0;border-radius:16px;overflow:hidden;">
      <div style="background:#0B1220;padding:20px 24px;color:#ffffff;">
        <div style="font-size:12px;letter-spacing:0.12em;text-transform:uppercase;color:#22D3EE;font-weight:600;">Text Tech Ai innovations</div>
        <h1 style="margin:6px 0 0;font-size:20px;line-height:1.3;color:#ffffff;">{escape(title)}</h1>
      </div>
      <div style="padding:24px;">
        <p style="margin:0 0 18px;font-size:15px;line-height:1.6;color:#334155;">{escape(intro)}</p>
        <table style="width:100%;border-collapse:collapse;font-size:14px;">
          {''.join(html_rows)}
        </table>
        {action_block}
      </div>
      <div style="padding:14px 24px;background:#F1F5F9;font-size:12px;color:#64748B;">
        Text Tech Ai innovations · Karachi, Pakistan · admin@texttechsolutions.com
      </div>
    </div>
  </body>
</html>"""
    return "\n".join(plain_lines), html_body
