import json
from datetime import datetime

import requests
from apikey import API_KEY


def _parse_date(date_str: str) -> str:
    """Retorna HH:MM (UTC) a partir de date_str do endpoint."""
    if not date_str:
        return ""
    try:
        # Ex: '2026-07-07T15:30:00+00:00'
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        return dt.strftime("%H:%M")
    except Exception:
        return ""


def _safe_score(score: dict, key: str):
    if not score:
        return None
    return score.get(key, {}).get("home"), score.get(key, {}).get("away")


def normalize_fixtures(api_payload: dict):
    """Transforma payload do endpoint em uma lista de linhas prontas para tabela."""
    fixtures = api_payload.get("response") or []

    rows = []
    for fx in fixtures:
        fixture = fx.get("fixture", {})
        league = fx.get("league", {})
        teams = fx.get("teams", {})
        score = fx.get("score", {})

        home = (teams.get("home") or {}).get("name", "")
        away = (teams.get("away") or {}).get("name", "")

        status = (fixture.get("status") or {})
        status_long = status.get("long") or ""
        status_short = status.get("short") or ""

        # placar: tenta FT (fulltime). Se vier None, deixa vazio.
        ft = score.get("fulltime") or {}
        ht = score.get("halftime") or {}
        pen = score.get("penalty") or {}

        ht_home, ht_away = ht.get("home"), ht.get("away")
        ft_home, ft_away = ft.get("home"), ft.get("away")
        pen_home, pen_away = pen.get("home"), pen.get("away")

        if ft_home is not None and ft_away is not None:
            result = f"{ft_home}-{ft_away}"
        elif pen_home is not None and pen_away is not None:
            result = f"({pen_home}-{pen_away})"
        else:
            result = "-"

        comp = league.get("name") or ""
        round_ = league.get("round") or ""
        league_label = f"{comp} - {round_}".strip(" -")

        date_str = fixture.get("date")
        time_str = _parse_date(date_str)

        rows.append(
            {
                "id": fixture.get("id"),
                "data": (date_str or "")[:10] if date_str else "",
                "hora": time_str,
                "competicao": league_label,
                "status": status_short or status_long,
                "mandante": home,
                "visitante": away,
                "placar": result,
            }
        )

    return rows


def render_table(rows, max_rows=30):
    # cabeçalho
    headers = ["Data", "Hora", "Competição", "Status", "Mandante", "Visitante", "Placar"]

    # largura dinâmica simples
    def col(i, key):
        vals = [str(r.get(key, "")) for r in rows[:max_rows]]
        return max([len(headers[i])] + [len(v) for v in vals])

    widths = [
        col(0, "data"),
        col(1, "hora"),
        col(2, "competicao"),
        col(3, "status"),
        col(4, "mandante"),
        col(5, "visitante"),
        col(6, "placar"),
    ]

    sep = " | "
    line = "-+-".join("-" * w for w in widths)

    out = []
    header_line = sep.join(headers[i].ljust(widths[i]) for i in range(len(headers)))
    out.append(header_line)
    out.append(line)

    for r in rows[:max_rows]:
        out.append(
            sep.join(
                [
                    str(r.get("data", "")).ljust(widths[0]),
                    str(r.get("hora", "")).ljust(widths[1]),
                    str(r.get("competicao", "")).ljust(widths[2]),
                    str(r.get("status", "")).ljust(widths[3]),
                    str(r.get("mandante", "")).ljust(widths[4]),
                    str(r.get("visitante", "")).ljust(widths[5]),
                    str(r.get("placar", "")).ljust(widths[6]),
                ]
            )
        )

    if len(rows) > max_rows:
        out.append(f"... (mostrando {max_rows} de {len(rows)} linhas)")

    return "\n".join(out)


def main():
    url = "https://v3.football.api-sports.io/fixtures?date=2026-07-07"

    headers = {"x-apisports-key": API_KEY}

    resp = requests.get(url, headers=headers, timeout=30)
    resp.raise_for_status()

    payload = resp.json()

    # salva o JSON em um arquivo
    with open("response_api.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    rows = normalize_fixtures(payload)

    print("JSON salvo em: response_api.json")
    print(f"Total fixtures: {len(rows)}")
    print()
    print(render_table(rows, max_rows=30))


if __name__ == "__main__":
    main()

