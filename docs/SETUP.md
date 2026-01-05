# ● SETUP | Installation & Running

## Π Prerequisites

- Python 3.11+
- Node.js 18+
- npm 9+

## → Quick Start

```bash
# 1. Clone
git clone https://github.com/ariaxhan/memory-pool.git
cd memory-pool

# 2. Backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cd api && pip install -r requirements.txt && cd ..

# 3. Frontend
cd frontend && npm install && cd ..

# 4. Initialize data
mkdir -p data
cp data.example/* data/  # Copy sample schemas

# 5. Run (two terminals)
# Terminal 1:
cd api && python -m uvicorn main:app --reload --port 8000

# Terminal 2:
cd frontend && npm run dev
```

## → Access Points

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| API Docs | http://localhost:8000/docs |
| API Base | http://localhost:8000/api |

## → CLI Usage

```bash
source venv/bin/activate

# Feed memory
python pool.py feed --date 2024-12-15 --source journal \
  --raw "Content" --layers work|self --toxicity 3 --nutrient 4

# Observe pool
python pool.py observe

# Query
python pool.py query --layer work --after 2024-01-01

# Harvest synthesis
python pool.py harvest --type medicine --from mm_001,mm_002 \
  --concentration 4 --label "Name" --description "Desc"
```

## ● TROUBLESHOOTING

### Γ Backend Issues

**Port in use**
```bash
lsof -i :8000  # Find process
kill -9 <PID>  # Kill it
```

**Module not found**
```bash
pip install -r requirements.txt
pip install -r api/requirements.txt
```

**CORS errors**
- Ensure backend runs on :8000
- Check `api/main.py` CORS config

### Γ Frontend Issues

**Build errors**
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
npm run check  # Type check
```

**Blank page**
- Check browser console (F12)
- Verify API is running
- Check Vite proxy config in `vite.config.ts`

### Γ Data Issues

**CSV parsing errors**
- Verify headers match schema in `docs/SCHEMA.md`
- Check for unescaped quotes in content
- Ensure UTF-8 encoding

**Empty responses**
- Confirm `data/*.csv` files exist
- Check file permissions
- Review backend logs

### Γ Common Fixes

```bash
# Reset frontend
cd frontend && rm -rf .svelte-kit node_modules && npm install

# Reset backend venv
rm -rf venv && python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Check ports
lsof -i :8000 -i :5173
```
