"""Собирает operators.md по опубликованным замерам от 5 декабря 2026 года."""
from pathlib import Path

from report import read, summarize

OUTPUT = Path(__file__).with_name("operators.md")
AREAS = {
    "ЦФО": "Центральный федеральный округ",
    "ПФО": "Приволжский федеральный округ",
    "СФО": "Сибирский федеральный округ",
    "УФО": "Уральский федеральный округ",
    "ЮФО": "Южный федеральный округ",
    "Калининград": "Отдельная точка в Калининграде",
}


def render():
    pairs = read()
    if {region for region, _ in pairs} != set(AREAS):
        raise ValueError("Проверьте список регионов и обновите навигацию.")
    counts = summarize(pairs)
    if any(v not in {"0", "5", "NA"} for row in pairs.values() for v in row):
        raise ValueError("Для частичных результатов нужно обновить легенду.")
    lines = [
        "# Как работал Orb1ta VPN при белых списках по операторам и регионам",
        "",
        "5 декабря 2026 года мы проверили мобильные модемы в сетях "
        f"{counts['operators']} операторов. Каждую пару «оператор и регион» учитывали один раз. "
        f"Всего проверили **{counts['pairs']}** точку. На **{counts['successful']}** из них "
        "все пять сайтов открылись хотя бы через один вход.",
        "",
        " · ".join(f"[{area}](#{area.lower()})" for area in AREAS),
        "",
        "Входы A, B и C проверяли по отдельности. **5** означает, что открылись все пять "
        "контрольных сайтов, **0** означает, что не открылся ни один. **Нет замера** "
        "означает, что результат неизвестен. Если оператора нет в таблице округа, "
        "такого сочетания в выборке не было.",
        "",
        "Результат относится к одному модему в момент проверки. По нему нельзя предсказать "
        "работу на другой SIM-карте или успех автоматического подключения.",
        "",
    ]
    for area, name in AREAS.items():
        lines += [f"## {area}", "", name, "", "| Оператор | A | B | C |", "|---|---:|---:|---:|"]
        rows = [(op, values) for (region, op), values in pairs.items() if region == area]
        for op, values in sorted(rows, key=lambda row: row[0].casefold()):
            cells = ["Нет замера" if v == "NA" else v for v in values]
            lines.append("| " + " | ".join([op] + cells) + " |")
        lines.append("")
    lines += [
        "## Что проверить у себя",
        "",
        "Например, у Т2 в ЮФО два входа открыли все сайты, а у Yota в том же округе "
        "ни один сайт не открылся. Для своей SIM-карты сравните одно действие в одном "
        "месте без VPN, с обычным подключением и с режимом LTE.",
        "",
        "[Бланк на телефон](phone-test.md) · [Что делать при перебоях связи](mobilnyy-internet.md) "
        "· [Методика](measurements.md) · [CSV](mobile-2026-12-05.csv) · [На главную](README.md)",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    OUTPUT.write_text(render(), encoding="utf-8")
