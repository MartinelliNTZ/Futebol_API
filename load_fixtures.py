import json
from FootbalModel import Fixture


def load_fixtures_from_file(filepath: str) -> list[Fixture]:
    """Carrega fixtures de um arquivo JSON filtrado."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    response = data.get("response", [])
    fixtures = [Fixture.from_api_response(item) for item in response]
    return fixtures


def main():
    # Exemplo: carregar fixtures de hoje
    filepath = "json/response_20260707_filtrado.json"
    
    try:
        fixtures = load_fixtures_from_file(filepath)
        
        print(f"\n{'='*70}")
        print(f"FIXTURES CARREGADOS ({len(fixtures)} jogos)")
        print(f"{'='*70}\n")
        
        for fixture in fixtures:
            print(fixture)
            print(f"  Mandante: {fixture.home_team.name} ({fixture.home_team.id})")
            print(f"  Visitante: {fixture.away_team.name} ({fixture.away_team.id})")
            print(f"  Competição: {fixture.league}")
            print(f"  Placar: {fixture.score.get_result_string()}")
            print(f"  Status: {fixture.status_long}")
            if fixture.venue:
                print(f"  Local: {fixture.venue}, {fixture.city}")
            print()
        
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {filepath}")
        print("Execute o script unificado primeiro: python unified_script.py")


if __name__ == "__main__":
    main()
