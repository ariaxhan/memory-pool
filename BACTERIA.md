# Bacteria - LLM-Powered Synthesis

The bacteria metabolizes memory matter into synthesis outputs using local Ollama.

## Setup (5 minutes)

### 1. Install Ollama

```bash
# macOS/Linux
curl -fsSL https://ollama.com/install.sh | sh

# Or download from: https://ollama.com/download
```

### 2. Pull a Model

```bash
# Small & fast (recommended for testing)
ollama pull llama3.2

# Or larger/better quality
ollama pull llama3.2:3b
ollama pull mistral
```

### 3. Start Ollama (if not running)

```bash
# Ollama usually starts automatically
# Check it's running:
curl http://localhost:11434

# Should return: "Ollama is running"
```

### 4. Install Python dependency

```bash
pip install requests
```

## Usage

### Synthesize Memory Matter

```bash
# Bacteria metabolizes multiple memories into one synthesis
python synthesize_with_llm.py mm_001 mm_002 mm_003

# Output example:
# 🦠 Bacteria metabolizing 3 matter entries...
#
# 🦠 SYNTHESIS COMPLETE:
#    Type: medicine
#    Concentration: 4/5
#    Label: Boundary Protocol
#    Description: Framework for maintaining work boundaries
#    Application: Prevent burnout in future roles
#
# ✅ Harvested as so_001
```

The synthesis is automatically saved to `/data/synthesis_outputs.csv`.

## Configuration

Edit `synthesize_with_llm.py` to change:

```python
MODEL = "llama3.2"  # Change to your preferred model
OLLAMA_URL = "http://localhost:11434/api/chat"  # Change if Ollama runs elsewhere
```

## How It Works

1. **Reads** memory matter entries from `/data/memory_matter.csv`
2. **Prompts** the bacteria (LLM) with the memory content
3. **Extracts** a synthesis (medicine/material/fuel/toxin)
4. **Saves** to `/data/synthesis_outputs.csv`

The bacteria is prompted to act as the pool's metabolic system, distilling raw memory matter into usable outputs.

## Troubleshooting

### "Connection refused"
Ollama isn't running. Start it:
```bash
ollama serve
```

### "Model not found"
Pull the model first:
```bash
ollama pull llama3.2
```

### "Failed to parse synthesis response"
The LLM returned invalid JSON. Try:
- Using a better model (llama3.2:3b or mistral)
- Running again (LLMs can be inconsistent)
- Checking the raw response printed in error

## That's It

Dead simple. The bacteria metabolizes your memories. No complex setup, no cloud APIs, just local LLM synthesis.
