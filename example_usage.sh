#!/bin/bash
# Example usage of the Synthesis Pool system

echo "=== SYNTHESIS POOL — Example Usage ==="
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

echo "1. Feeding memories to the pool..."
echo ""

# Feed first memory
python pool.py feed \
  --date 2024-12-15 \
  --source journal \
  --raw "Difficult conversation with manager about project scope. Felt overwhelmed and unable to set boundaries." \
  --layers "work|self" \
  --tags "conflict,boundaries,overwhelm" \
  --toxicity 4 \
  --nutrient 2

echo ""

# Feed second memory
python pool.py feed \
  --date 2024-12-20 \
  --source recall \
  --raw "Realized I've been saying yes to everything. Pattern of people-pleasing at work." \
  --layers "work|self" \
  --tags "boundaries,realization,patterns" \
  --toxicity 3 \
  --nutrient 4

echo ""

# Feed third memory
python pool.py feed \
  --date 2024-12-25 \
  --source journal \
  --raw "Had a breakthrough conversation with therapist about work boundaries. Starting to see the pattern clearly." \
  --layers "self|relational" \
  --tags "therapy,breakthrough,boundaries,growth" \
  --toxicity 2 \
  --nutrient 5

echo ""

# Feed fourth memory (positive)
python pool.py feed \
  --date 2025-01-05 \
  --source journal \
  --raw "Successfully said no to extra project. Felt empowered. Manager respected the boundary." \
  --layers "work|self" \
  --tags "boundaries,success,empowerment" \
  --toxicity 1 \
  --nutrient 5

echo ""
echo "2. Observing pool state..."
echo ""

python pool.py observe -v

echo ""
echo "3. Querying memories..."
echo ""

python pool.py query --tag boundaries --limit 5

echo ""
echo "4. Harvesting synthesis..."
echo ""

python pool.py harvest \
  --type medicine \
  --from "mm_001,mm_002,mm_003,mm_004" \
  --concentration 4 \
  --label "Boundary Framework" \
  --description "Understanding that boundaries are not rejection but self-preservation. Pattern of saying yes stems from fear of conflict. Practice: pause before committing, check internal state, respond rather than react." \
  --application "Apply in all future work situations. Use as reminder when feeling overwhelmed. Foundation for healthy professional relationships."

echo ""
echo "5. Generating visualizations..."
echo ""

python pool.py viz all

echo ""
echo "=== Example complete! ==="
echo ""
echo "Check the following:"
echo "  - data/ directory for CSV files"
echo "  - visualizations/ directory for interactive charts"

