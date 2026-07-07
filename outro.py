import json
import os
import sys

from dict import (
    maiores_clubes_mundo,
    maiores_clubes_brasil,
    maiores_selecoes,
    competicao,
)


def _norm(s: str) -> str:
    if s is None:
        return ""
    # mantém acentos para bater com strings do dict, mas normaliza espaços/uppercase
    return str(s).strip().upper()


def _matches(team_name: str, allowed_list: list[str]) -> bool:
    t = _norm(team_name)
    if not t:
        return False
    allowed = {_norm(x) for x in allowed_list}
    return t in allowed


def _competition_matches(league_name: str) -> bool:
    return _norm(league_name) in {_norm(x) for x in competicao}


def filter_payload(payload: dict) -> dict:
    response = payload.get("response") or []

    allowed_fixtures = []
    for item in response:
        fixture = item.get("fixture") or {}
        league = item.get("league") or {}
        teams = item.get("teams") or {}

        home = ((teams.get("home") or {}).get("name"))
        away = ((teams.get("away") or {}).get("name"))
        league_name = league.get("name")

        # regra: mantem se qualquer lado for time grande do mundo/BR, ou seleção, ou competição grande
        keep = (
            _matches(home, maiores_clubes_mundo)
            or _matches(away, maiores_clubes_mundo)
            or _matches(home, maiores_clubes_brasil)
            or _matches(away, maiores_clubes_brasil)
            or _matches(home, maiores_selecoes)
            or _matches(away, maiores_selecoes)
            or _matches(league_name, maiores_selecoes)
            or _competition_matches(league_name)
        )

        if keep:
            allowed_fixtures.append(item)

    # mantém o mesmo formato do payload, mas com response filtrado
    out = dict(payload)
    out["response"] = allowed_fixtures
    out["filtered_results"] = len(allowed_fixtures)
    out["original_results"] = len(response)
    return out


def main():
    in_path = "response_api.json"
    out_path = "response_api_filtrado.json"

    if not os.path.exists(in_path):
        print(f"Arquivo não encontrado: {in_path}")
        sys.exit(1)

    with open(in_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    filtered = filter_payload(payload)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(filtered, f, ensure_ascii=False, indent=2)

    print(f"JSON filtrado salvo em: {out_path}")
    print(f"Original: {filtered.get('original_results')} | Filtrado: {filtered.get('filtered_results')}")


if __name__ == "__main__":
    main()

