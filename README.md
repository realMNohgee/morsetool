# morsetool 📻
![CI](https://github.com/realMNohgee/morsetool/actions/workflows/ci.yml/badge.svg) ![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg) ![License](https://img.shields.io/badge/license-MIT-blue.svg)

**Morse code encode, decode, and audio generation.** Zero dependencies, pure Python stdlib.

> Part of the **Trust & Reliability Layer for Agentic AI**

## Why it exists
Morse code remains relevant for accessibility, amateur radio, and low-bandwidth communication. `morsetool` lets you encode text to Morse, decode Morse back to text, and generate WAV audio files — all from the command line with no external dependencies.

## One tool, many domains

| Domain | What morsetool does |
|---|---|
| **Accessibility** | Generate audio signals for assistive tech |
| **Amateur radio** | Practice CW (continuous wave) encoding |
| **Agentic AI** | Encode LLM outputs as audio beacons |
| **Education** | Learn Morse code with audio playback |
| **IoT / embedded** | Generate low-bandwidth signal data |

## Install

```bash
git clone git@github.com:realMNohgee/morsetool.git
cd morsetool
python3 morsetool.py --help
```

## Quick start

```bash
# Encode text to Morse
python3 morsetool.py encode "HELLO WORLD"

# Decode Morse to text
python3 morsetool.py decode ".... . .-.. .-.. --- / .-- --- .-. .-.. -.."

# Generate WAV audio
python3 morsetool.py play "SOS" --wpm 20 --freq 800 --output sos.wav

# Pipe text in
echo "CQ CQ DE K1ABC" | python3 morsetool.py encode -
```

## License

MIT — see [LICENSE](LICENSE).

---
🧰 **[Tool on Hermtica Marketplace](https://hermtica.com/marketplace)**
