# Análise de dados COVID-19 | Brasil

Dashboard exploratório em **Python, pandas, Plotly e Streamlit** para investigar séries temporais de casos e óbitos nas 27 unidades federativas.

## Perguntas de análise

- Como variam os registros diários de casos e óbitos?
- Como evoluem os indicadores acumulados por 100 mil habitantes?
- Quais diferenças aparecem entre as UFs selecionadas, e qual é a cobertura do recorte?

## Demonstração e funcionalidades

- Comparação de uma ou mais UFs e de um indicador por vez.
- Filtro por período, gráficos interativos e tabela de resumo.
- Indicadores de cobertura: UFs, observações válidas e dias do intervalo.
- Exportação do recorte em CSV para exploração adicional (Excel/Power BI).
- Auditoria de registros excluídos, duplicatas, métricas ausentes e revisões negativas.
- Validação do esquema e detecção de conflitos de granularidade UF/data.

## Como executar

Requisitos: Python 3.10 ou 3.11 recomendado para as dependências atuais e conexão à internet para a base remota.

```bash
git clone https://github.com/EmanoelBusson/analise-dados-covid19.git
cd analise-dados-covid19
python -m venv .venv
# Ative o ambiente: Windows .venv\Scripts\activate | Linux/macOS source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run main.py
```

## Organização

```text
main.py                # interface e visualização
analysis.py            # limpeza, validação, filtros e resumo
smoke_live.py          # validação da fonte pública e interface Streamlit
tests/test_analysis.py # testes com dados sintéticos
requirements.txt       # dependências
```

Execute:

```bash
python -m unittest discover -s tests -v
```

## Metodologia

A fonte é o CSV público [wcota/covid19br](https://github.com/wcota/covid19br). Cada linha analisada tem granularidade de UF e data. Datas inválidas e agregados fora das 27 UFs são excluídos; duplicatas exatas das colunas analisadas são eliminadas. Conflitos na chave UF/data interrompem a análise em vez de produzir resultados ambíguos.

Valores ausentes são mantidos e revisões negativas são preservadas. Para novos casos/óbitos, o resumo soma apenas os registros observados; para métricas acumuladas por 100 mil habitantes, usa a última observação disponível e mostra sua data. Não são calculados totais populacionais a partir de taxas acumuladas.

O projeto é descritivo e educacional, não uma ferramenta oficial de saúde pública. Notificações podem sofrer atrasos, revisões e diferenças de cobertura. Datas de atualização dependem da fonte.

## Validação reproduzível

[Execução aprovada no GitHub Actions](https://github.com/EmanoelBusson/analise-dados-covid19/actions/runs/52583372270), em 29/12/2026:

- Cinco testes de unidade aprovados.
- CSV público extraído às 18:14:54 UTC: 29.724 linhas válidas, 27 UFs, período de 25/02/2020 a 18/03/2023.
- SHA-256 do CSV: `53e1113af720c6ca160dded4b53151b07bb2ddef91b3b07b4833a1be13c40c6c`.
- AppTest verificou indicadores, resumo e filtro vazio sem exceções, usando a mesma cópia da fonte. Não constitui inspeção visual em navegador nem publicação do app.

Reproduza com `python smoke_live.py` após instalar as dependências. O CSV não é republicado: o script registra os dados de proveniência da extração e usa um arquivo temporário. O dashboard aceita a variável `COVID_DATA_SOURCE` para reprodução com uma cópia local da mesma fonte.

A melhoria técnica de portfólio foi desenvolvida com assistência de IA; é recomendável revisar e executar o código para dominar a metodologia.
