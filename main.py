import csv
import sys
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


FIXED_COLUMNS = [
    "kód obce",
    "název obce",
    "voliči v seznamu",
    "vydané obálky",
    "platné hlasy",
]


def clean_text(text: str) -> str:
    return text.replace("\xa0", " ").strip()


def clean_number(text: str) -> str:
    return clean_text(text).replace(" ", "")


def get_soup(url: str) -> BeautifulSoup:
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    response.encoding = "utf-8"
    return BeautifulSoup(response.text, "html.parser")


def validate_arguments(arguments: list[str]) -> tuple[str, str]:
    if len(arguments) != 3:
        raise ValueError("Použití: python main.py <url> <soubor.csv>")

    url, output_file = arguments[1], arguments[2]

    if not url.startswith("https://www.volby.cz/") or "ps32" not in url:
        raise ValueError("URL musí být odkaz na výběr obcí z webu www.volby.cz.")

    if not output_file.endswith(".csv"):
        raise ValueError("Výstupní soubor musí mít příponu .csv")

    return url, output_file


def get_municipalities(url: str) -> list[dict[str, str]]:
    soup = get_soup(url)
    municipalities = []

    for link in soup.find_all("a"):
        href = link.get("href", "")
        code = clean_text(link.get_text())

        if "ps311" not in href or "xobec" not in href or not code.isdigit():
            continue

        cells = link.find_parent("tr").find_all("td")
        municipalities.append({
            "code": code,
            "name": clean_text(cells[1].get_text()),
            "url": urljoin(url, href),
        })

    if not municipalities:
        raise ValueError("Na zadané stránce se nepodařilo najít obce.")

    return municipalities


def scrape_municipality(municipality: dict[str, str]) -> dict[str, str]:
    soup = get_soup(municipality["url"])

    result = {
        "kód obce": municipality["code"],
        "název obce": municipality["name"],
    }

    for table in soup.find_all("table"):
        for row in table.find_all("tr"):
            cells = row.find_all("td")

            if len(cells) < 3:
                continue

            if table.get("id") == "ps311_t1":
                if len(cells) >= 8 and clean_number(cells[0].get_text()).isdigit():
                    result["voliči v seznamu"] = clean_number(cells[3].get_text())
                    result["vydané obálky"] = clean_number(cells[4].get_text())
                    result["platné hlasy"] = clean_number(cells[7].get_text())

            else:
                cislo = clean_number(cells[0].get_text())
                nazev = clean_text(cells[1].get_text())
                hlasy = clean_number(cells[2].get_text())

                if cislo.isdigit() and hlasy.isdigit():
                    result[nazev] = hlasy

    return result


def get_results(url: str) -> list[dict[str, str]]:
    municipalities = get_municipalities(url)
    results = []

    for municipality in municipalities:
        print("Stahuji obec:", municipality["name"])
        results.append(scrape_municipality(municipality))

    return results


def save_to_csv(results: list[dict[str, str]], output_file: str) -> None:

    party_columns = [
        col for result in results
        for col in result
        if col not in FIXED_COLUMNS
    ]

    seen = set()
    unique_party_columns = [
        col for col in party_columns
        if not (col in seen or seen.add(col))
    ]

    header = FIXED_COLUMNS + unique_party_columns

    with open(output_file, mode="w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=header, delimiter=";")
        writer.writeheader()
        writer.writerows(results)


def main() -> None:
    try:
        url, output_file = validate_arguments(sys.argv)
        results = get_results(url)
        save_to_csv(results, output_file)
    except (requests.RequestException, ValueError) as error:
        print("Chyba:", error)
        sys.exit(1)

    print("Data byla uložena do souboru:", output_file)


if __name__ == "__main__":
    main()