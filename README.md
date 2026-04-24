# CBB Agentic Harness

Chinese Black Box (CBB) diagnostic engine based on *Theodorou & Fleckenstein, J Acupunct Res 2019*.

Implements the paper’s core concepts:
- **IPO cycle** — Input-Process-Output diagnostic loop
- **8 Guiding Criteria** — extima/intima, calor/algor, repletio/depletio
- **Polarity vector** — yang (activity) vs yin (structivity) with complementarity
- **3-level abstraction** — criteria → agents/seasons → orbis/conduits
- **Feigenbaum bifurcation** — complexity levels 0-3
- **Daoist pattern generation** — hexagram encoding from polarities
- **Treatment planning** — foramina selection + butterfly-effect intensity scaling
- **LLM Observer layer** — prompt builder + response ingestion

## Run

```bash
cd /var/lib/hermes/workspace/share/projects/cbb-harness
python3 server.py
```

Open http://localhost:8787

## CLI Demo

```bash
python3 engine.py
```

## Stack

- Python 3 (stdlib only — zero dependencies)
- Pure CSS / vanilla JS frontend
- Dark theme, JetBrains Mono, cyan + gold accents
