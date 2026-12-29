"""Validate the public source and render the Streamlit app with that exact snapshot."""
import hashlib
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from datetime import datetime, timezone
import pandas as pd
from streamlit.testing.v1 import AppTest
from analysis import prepare

SOURCE = "https://raw.githubusercontent.com/wcota/covid19br/master/cases-brazil-states.csv"

with urlopen(SOURCE, timeout=60) as response:
    snapshot = response.read()
with TemporaryDirectory() as folder:
    path = Path(folder) / "source.csv"
    path.write_bytes(snapshot)
    data, report = prepare(pd.read_csv(path))
    assert not data.empty, "Fonte sem linhas válidas"
    assert "SP" in set(data["state"]), "UF SP ausente da fonte"
    print("UTC extração:", datetime.now(timezone.utc).isoformat())
    print("SHA256:", hashlib.sha256(snapshot).hexdigest())
    print("Linhas válidas:", report["linhas_validas"])
    print("UFs:", data["state"].nunique())
    print("Período:", data["date"].min().date(), data["date"].max().date())
    os.environ["COVID_DATA_SOURCE"] = str(path)
    app = AppTest.from_file("main.py", default_timeout=60).run()
    assert not app.exception, [str(x) for x in app.exception]
    assert not app.error, [x.value for x in app.error]
    assert len(app.metric) == 3, "Indicadores não renderizados"
    assert len(app.dataframe) == 1, "Resumo não renderizado"
    assert len(app.sidebar.multiselect) == 1, "Filtro UF não renderizado"
    app.sidebar.multiselect[0].set_value([]).run()
    assert app.info, "Estado vazio não apresentado"
    assert not app.exception, [str(x) for x in app.exception]
    print("PASS: fonte validada e interface Streamlit renderizada com AppTest (sem navegador visual)")
