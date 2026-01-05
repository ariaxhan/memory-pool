# ● DEBUG | Fix Issues

## Ω Goal
Systematically identify and resolve bugs.

## → Protocol

1. **Reproduce**
   - Get exact error message
   - Identify trigger steps
   - Note environment (browser, terminal)

2. **Isolate**
   - Check relevant logs
   - Add debug logging if needed
   - Binary search to find source

3. **Diagnose**
   - Read the code around error
   - Check recent changes
   - Search for similar patterns

4. **Fix**
   - Make minimal change
   - Test the fix
   - Check for side effects

5. **Verify**
   - Run type checker
   - Test original issue
   - Test related functionality

## → Quick Checks

### Backend
```bash
# Check logs
tail -f api/logs/*.log

# Test endpoint
curl http://localhost:8000/api/[endpoint]

# Validate data
python -c "import pandas as pd; print(pd.read_csv('data/[file].csv').head())"
```

### Frontend
```bash
# Type check
cd frontend && npm run check

# Check build
npm run build

# Browser console
# F12 -> Console tab
```

### Data
```bash
# Validate CSV headers
head -1 data/*.csv

# Check for malformed rows
wc -l data/*.csv
```

## Δ Output Format

```
●DEBUG: [issue summary]

Π Symptoms:
- [what's broken]
- [error message]

→ Investigation:
1. [check performed] -> [result]
2. [check performed] -> [result]

Γ Root Cause:
- [why it broke]

⊕ Fix:
- [file]: [change made]

Ω Verified: [yes/no]
```
