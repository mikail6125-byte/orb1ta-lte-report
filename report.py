"""Подсчет результатов Orb1ta VPN по снимку измерений с мобильных модемов."""
import argparse
import csv
import json
from pathlib import Path

SOURCE = Path(__file__).with_name("mobile-2026-12-05.csv")
COLUMNS = ["region", "operator", "A", "B", "C"]


def read(path=SOURCE):
    with open(path, newline="", encoding="utf-8-sig") as src:
        reader = csv.reader(src)
        if next(reader, []) != COLUMNS:
            raise ValueError("Ожидаются столбцы " + ",".join(COLUMNS))
        pairs = {}
        for n, row in enumerate(reader, 2):
            if len(row) != 5 or any(not v.strip() for v in row[:2]):
                raise ValueError(f"Строка {n}. Проверьте столбцы и названия.")
            pair = tuple(row[:2])
            if pair in pairs or set(row[2:]) - {"NA", "0", "1", "2", "3", "4", "5"}:
                raise ValueError(f"Строка {n}. Повтор пары или неверная оценка.")
            pairs[pair] = row[2:]
    if not pairs:
        raise ValueError("В выборке нет наблюдений.")
    return pairs


def summarize(pairs):
    out = {"pairs": len(pairs), "operators": len({op for _, op in pairs}),
           "measured": 0, "missing": 0, "successful": 0, "unsuccessful": 0,
           "inconclusive": 0, "by_entry": {}}
    for i, key in enumerate(COLUMNS[2:]):
        values = [row[i] for row in pairs.values()]
        measured = len(values) - values.count("NA")
        out["by_entry"][key] = {"full": values.count("5"), "measured": measured}
        out["measured"] += measured
        out["missing"] += values.count("NA")
    for row in pairs.values():
        if "5" in row:
            out["successful"] += 1
        elif "NA" in row:
            out["inconclusive"] += 1
        else:
            out["unsuccessful"] += 1
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", default=SOURCE, type=Path)
    parser.add_argument("--region", help="Например, ПФО")
    parser.add_argument("--operator", help="Например, МТС")
    args = parser.parse_args()
    try:
        sample = {(r, o): cells for (r, o), cells in read(args.csv).items()
                  if (not args.region or args.region.casefold() == r.casefold())
                  and (not args.operator or args.operator.casefold() == o.casefold())}
    except (ValueError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    if not sample:
        parser.error("В выборке нет такой комбинации.")
    print(json.dumps(summarize(sample), ensure_ascii=False, indent=2))
