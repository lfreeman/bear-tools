from datetime import date


def daily_journal(target_date: date | None = None) -> tuple[str, str, list[str]]:
    day = target_date or date.today()
    title = day.strftime("%b %d, %Y")
    # text = "## Highlights\n- \n\n## Tasks\n- [ ] \n\n## Notes\n- \n\n"
    tag = f".journal/{day.strftime('%Y/%m/%d')}"
    text = f"## Highlights\n- \n\n## Tasks\n- [ ] \n\n## Notes\n- \n\n#{tag}"

    return (title, text, [tag])
