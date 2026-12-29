"""Transformações para a exploração de séries de COVID-19 por UF."""
import pandas as pd

UF = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
METRICS = {
    "newCases": "Novos casos",
    "newDeaths": "Novos óbitos",
    "totalCases_per_100k_inhabitants": "Casos acumulados por 100 mil hab.",
    "deaths_per_100k_inhabitants": "Óbitos acumulados por 100 mil hab.",
}
DAILY = {"newCases", "newDeaths"}


def prepare(raw):
    """Normaliza datas e métricas; preserva valores ausentes e revisões negativas."""
    required = ["date", "state", *METRICS]
    missing = set(required) - set(raw.columns)
    if missing:
        raise ValueError("Colunas ausentes: " + ", ".join(sorted(missing)))
    df = raw[required].copy()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
    df["state"] = df["state"].astype("string").str.strip().str.upper()
    for col in METRICS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    valid = df["date"].notna() & df["state"].isin(UF)
    excluded = int((~valid).sum())
    df = df.loc[valid].copy()
    duplicates = int(df.duplicated().sum())
    df = df.drop_duplicates()
    if df.duplicated(["state", "date"]).any():
        raise ValueError("Há registros conflitantes para a mesma UF e data. Revise a fonte.")
    report = {
        "linhas_fonte": len(raw),
        "linhas_excluidas": excluded,
        "duplicatas_exatas": duplicates,
        "linhas_validas": len(df),
        "ausentes_por_indicador": {METRICS[k]: int(df[k].isna().sum()) for k in METRICS},
        "revisoes_negativas": {METRICS[k]: int(df[k].lt(0).sum()) for k in DAILY},
    }
    return df.sort_values(["state", "date"]).reset_index(drop=True), report


def select_period(df, states, start, end):
    return df.loc[df["state"].isin(states) & df["date"].between(pd.Timestamp(start), pd.Timestamp(end))].copy()


def summarize(df, metric):
    """Totais observados para indicadores diários; último valor disponível para acumulados."""
    if metric not in METRICS:
        raise ValueError("Indicador desconhecido")
    result = []
    for state, part in df.groupby("state", sort=True):
        observed = part.dropna(subset=[metric]).sort_values("date")
        value = observed[metric].sum(min_count=1) if metric in DAILY else (
            observed[metric].iloc[-1] if not observed.empty else None
        )
        result.append({
            "UF": state,
            "Valor": value,
            "Dias com dados": len(observed),
            "Última observação": observed["date"].iloc[-1].date().isoformat() if not observed.empty else None,
        })
    return pd.DataFrame(result, columns=["UF", "Valor", "Dias com dados", "Última observação"])
