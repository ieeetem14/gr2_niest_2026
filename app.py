import streamlit as st
from magazyn import generuj_towary, realizuj_ruch



st.set_page_config(
    page_title="Magazyn towarów spożywczych — Etap 1",
    page_icon="🥫",
    layout="centered",
)

st.title("Magazyn towarów spożywczych")
st.caption("Etap 1/3: dane przechowywane wyłącznie w pamięci sesji (bez zapisu do pliku i bazy danych).")

# Inicjalizacja stanu magazynowego tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

if "komunikat_ok" not in st.session_state:
    st.session_state["komunikat_ok"] = None

if "komunikat_blad" not in st.session_state:
    st.session_state["komunikat_blad"] = None

df_aktualny = st.session_state["towary"]
dostepne_nazwy = df_aktualny["nazwa"].tolist()

# Formularz obsługi dostawy oraz wydania towaru
with st.form("formularz_ruchu_magazynowego", clear_on_submit=False):
    st.subheader("Rejestracja ruchu magazynowego (Dostawa / Wydanie)")

    typ_operacji = st.radio(
        "Rodzaj operacji",
        options=["Wydanie", "Dostawa"],
        horizontal=True,
    )

    # Możliwość wyboru istniejącego towaru albo wpisania własnej nazwy (np. nowej dostawy)
    tryb_nazwy = st.radio(
        "Wybór towaru",
        options=["Wybierz z listy", "Wpisz nazwę ręcznie"],
        horizontal=True,
    )

    if tryb_nazwy == "Wybierz z listy" and dostepne_nazwy:
        nazwa_towaru = st.selectbox("Towar", options=dostepne_nazwy)
    else:
        nazwa_towaru = st.text_input("Towar", placeholder="Np. Mleko UHT 3,2% 1 l")

    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)

    zatwierdz = st.form_submit_button("Zatwierdź operację")

if zatwierdz:
    st.session_state["komunikat_ok"] = None
    st.session_state["komunikat_blad"] = None

    try:
        zaktualizowany_df = realizuj_ruch(
            df=st.session_state["towary"],
            typ_ruchu=typ_operacji,
            nazwa=nazwa_towaru,
            n=int(ilosc),
        )
        st.session_state["towary"] = zaktualizowany_df
        st.session_state["komunikat_ok"] = (
            f"Zrealizowano operację: {typ_operacji.lower()} — '{nazwa_towaru.strip()}' ({int(ilosc)} szt.)."
        )
    except ValueError as exc:
        st.session_state["komunikat_blad"] = str(exc)

# Wyświetlanie komunikatów po przetworzeniu formularza
if st.session_state["komunikat_blad"]:
    st.error(st.session_state["komunikat_blad"])
elif st.session_state["komunikat_ok"]:
    st.success(st.session_state["komunikat_ok"])

st.subheader("Aktualny stan magazynu")
st.dataframe(
    st.session_state["towary"],
    use_container_width=True,
    hide_index=True,
)
