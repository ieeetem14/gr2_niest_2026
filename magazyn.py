import random
import pandas as pd


PRZYKLADOWE_TOWARY: list[str] = [
    "Mąka pszenna typ 500",
    "Ryż jaśminowy 1 kg",
    "Makaron penne 500 g",
    "Olej rzepakowy 1 l",
    "Cukier biały 1 kg",
    "Kawa ziarnista 500 g",
    "Herbata czarna ekspresowa",
    "Przecier pomidorowy passata",
]


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu spożywczego w sposób powtarzalny."""
    rng = random.Random(seed)
    wiersze: list[dict[str, object]] = []

    for nazwa in PRZYKLADOWE_TOWARY:
        liczba = rng.randint(5, 60)
        wiersze.append({"nazwa": nazwa, "liczba": int(liczba)})

    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan towaru o n sztuk (dostawa / przyjęcie) lub dopisuje nowy towar."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość przyjętego towaru musi być większa od zera.")

    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if maska.any():
        # Bezpieczne przypisanie po etykietach (bez przypisań łańcuchowych)
        wynik.loc[maska, "liczba"] = wynik.loc[maska, "liczba"] + int(n)
    else:
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa_czyszczona, "liczba": int(n)}],
            columns=["nazwa", "liczba"],
        )
        wynik = pd.concat([wynik, nowy_wiersz], ignore_index=True)

    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru o n sztuk (wydanie magazynowe). Zostawia wiersz nawet przy stanie 0."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Ilość wydawanego towaru musi być większa od zera.")

    wynik = df.copy()
    maska = wynik["nazwa"] == nazwa_czyszczona

    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    aktualny_stan = int(wynik.loc[maska, "liczba"].iloc[0])
    if int(n) > aktualny_stan:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}' na stanie (dostępne: {aktualny_stan}, żądane: {int(n)})."
        )

    nowy_stan = aktualny_stan - int(n)
    wynik.loc[maska, "liczba"] = nowy_stan
    wynik["liczba"] = wynik["liczba"].astype(int)
    return wynik


def realizuj_ruch(df: pd.DataFrame, typ_ruchu: str, nazwa: str, n: int) -> pd.DataFrame:
    """Obsługuje operację magazynową: 'Dostawa' / 'Przyjęcie' albo 'Wydanie'."""
    typ_znormalizowany = typ_ruchu.strip().lower()

    if typ_znormalizowany in {"dostawa", "przyjęcie", "przyjecie"}:
        return przyjecie(df, nazwa, n)
    if typ_znormalizowany == "wydanie":
        return wydanie(df, nazwa, n)

    raise ValueError(
        f"Nieznany typ operacji: '{typ_ruchu}'. Wybierz 'Dostawa' lub 'Wydanie'."
    )
