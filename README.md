# Elections Scraper

Vypracovaný projekt stahuje výsledky voleb do Poslanecké sněmovny 2017 pro okres Kladno. Výsledek je uložen do .csv souboru.

## Instalace knihoven

Seznam použitých knihoven je uložen v souboru ```requirements.txt```

Knihovny instalujete následujícím příkazem:

```bash pip install -r requirements.txt```

## Spuštění programu

Skript se spouští dvěma argumenty: Odkaz na výběr obcí v okrese + název výstupního csv souboru

Níže pro příklad ukázka pro okres Kladno, který byl použit v projektu:

```bash
python main.py "https://www.volby.cz/pls/ps2017nss/ps32?xjazyk=CZ&xkraj=2&xnumnuts=2103" vysledky_kladno.csv
```

## Výstup

CSV obsahuje jeden řádek pro každou obec. Sloupce jsou:

- kód obce,
- název obce,
- voliči v seznamu,
- vydané obálky,
- platné hlasy,
- další sloupce obsahují počty hlasů pro jednotlivé kandidující strany.
