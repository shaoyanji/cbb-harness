# CBB Agentic Harness — Design Document

## Aesthetic Philosophy

The design treats the interface as a **diagnostic instrument**, not a consumer wellness dashboard. The Chinese Black Box model is fundamentally about observing an unknowable system from the outside — the UI should feel like peering into that black box, reading signals from an opaque process.

## Color System

| Token | Value | Role |
|-------|-------|------|
| `--bg` | `#0a0a0c` | Deepest layer — the black box itself |
| `--bg-elev` | `#111114` | Header, elevated surfaces |
| `--bg-card` | `#16161a` | Content panels |
| `--border` | `#222228` | Structural hairlines |
| `--text` | `#c8c8d0` | Primary readable text |
| `--text-dim` | `#6e6e78` | Labels, secondary info |
| `--cyan` | `#00c4e0` | Observation layer — what the system reads |
| `--gold` | `#d4af37` | Prescription layer — what the system prescribes |
| `--yang` | `#ff4d4d` | Activity / heat / excess |
| `--yin` | `#4d79ff` | Structivity / cold / deficiency |

**Rationale**: Cyan and gold are Matt's stated preferences. The split between them creates a visual contract — cyan encodes diagnostic data (polarity vector, criteria, hexagram), gold encodes therapeutic output (foramina points, lifestyle advice, intensity). Red and blue are reserved exclusively for the yang/yin polarity bars, making them the only warm/cool elements in an otherwise neutral field. This forces the eye to the core abstraction first.

## Typography

- **JetBrains Mono** at 300–400 weight, sizes 0.65rem–1.1rem
- Section headers: uppercase, `letter-spacing: 0.08em`, gold underline
- Uppercase + wide tracking signals "instrument label" rather than "marketing headline"
- Density is high — this is a tool for an observer making decisions, not a patient-facing app

## Layout

Two-column grid: inputs pinned left (control panel), outputs flowing right.

```
+-------------+---------------------------+
|  INPUTS     |  POLARITY | 8 CRITERIA   |
|  (sensors)  |---------------------------|
|             |  HEXAGRAM | SYSTEM STATE |
|  LLM        |---------------------------|
|  OBSERVER   |  TREATMENT PLAN           |
|             |---------------------------|
|             |  DIAGNOSTIC PATH          |
+-------------+---------------------------+
```

Panels use 1px borders (`--border`), 6px border-radius, zero shadows. The stacking creates elevation through nesting, not effects.

## Visual Encoding

### Hexagram
Rendered as 6 horizontal lines — solid for yang (1), split for yin (0). Upper trigram above, lower trigram below. Directly maps to the 6-bit encoding from `Generate_Daoist_Pattern()`. Not decorative; it is the live bitstring output of the polarity vector.

### Bifurcation Badge
Severity gradient tied to Feigenbaum levels:
- Level 0 (equilibrium): green — `#2d5a2d` on `#7ee787`
- Level 1 (oscillation): amber — `#5a4a1a` on `#f0d060`
- Level 2 (complex): red — `#5a2d2d` on `#ff8888`
- Level 3 (chaotic): purple — `#3a1a3a` on `#d080ff`

### Treatment Points
Small bordered tags: gold outline, transparent fill. Evoke physical labels on a body map or acupuncture chart.

### Bars
Track (`--bg`) + fill (`--cyan`, `--yang`, `--yin`, `--gold`). Animate width transitions so drift between diagnostic cycles is visible.

## What Was Rejected

- **No gradients, glow, glassmorphism** — the paper argues TCM resists quantitative reduction; a glossy dashboard would contradict that
- **No charts/graphs libraries** — no D3, no Chart.js. The hexagram *is* the visualization
- **No frameworks** — pure CSS, vanilla JS, server-rendered HTML. Matches user preference, keeps the metaphor honest
- **No rounded pill buttons, no emojis, no color outside the system** — austerity reinforces the "instrument" reading

## Architecture

Zero-dependency Python 3 stdlib only. The engine and server are decoupled — `engine.py` can run standalone (CLI demo), `server.py` wraps it in HTTP.

**State model**: single mutable `CBBEngine` instance held in server process. No persistence layer (yet) — the diagnostic path lives in memory per session, true to the paper's iterative IPO cycle.

## References

- Theodorou M, Fleckenstein J. *The Chinese Black Box – A Scientific Model of Traditional Chinese Medicine*. J Acupunct Res. 2019;36(1):1-11.
- Porkert M. *The Theoretical Foundations of Chinese Medicine*. MIT Press, 1974.
