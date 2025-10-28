# Where to Find Video Visuals

## 1. Dashboard Demo
**Location**: `docs/dashboard.html`

**How to show**: 
- Open in browser: `open docs/dashboard.html`
- Enter Driver ID: 1, Base Premium: 1000
- Click "Calculate Risk & Premium"
- Show the results

**What to record**: Screen recording of the dashboard showing risk score, premium adjustment, and trip history table.

---

## 2. Feature Importance Chart
**Location**: `models/feature_importance.csv`

**How to show**:
```bash
cat models/feature_importance.csv
```

**Top 5 features** (for reference):
1. avg_brakes_per_100km: 0.224
2. max_avg_speed_kph: 0.142
3. max_speed_kph: 0.108
4. avg_night_ratio: 0.105
5. total_hard_brakes: 0.083

**What to record**: Open the CSV file in Excel/Google Sheets or just show the terminal output. You can mention these during recording or create a simple bar chart.

---

## 3. Pricing Formula Visualization
**Location**: Code in `src/pricing_engine.py`

**Formula shown in code** (lines 45-55):
```python
adjustment_factor = 1 + self.alpha * (risk_score - 0.5) * 2
multiplier = np.clip(adjustment_factor, self.min_multiplier, self.max_multiplier)
```

Where:
- alpha = 0.25
- min_multiplier = 0.7 (30% discount)
- max_multiplier = 1.25 (25% surcharge)

**What to record**: Show the pricing formula in the code, or mention the formula and caps verbally.

---

## 4. Architecture Diagram
**Location**: `docs/design.md`

**Simple flow**: Data → Features → Model → Pricing → API → Dashboard

**What to record**: Either:
- Draw it on a whiteboard/paper
- Show the architecture diagram from `docs/design.md`
- Or just describe it verbally

---

## Quick Start for Recording

### Terminal Commands:
```bash
# Navigate to project
cd /Users/felixynx/Documents/telematics

# Show feature importance
cat models/feature_importance.csv | head -5

# Show pricing code
grep -A 10 "def calculate_premium" src/pricing_engine.py

# Show architecture from design doc
cat docs/design.md | grep -A 20 "Architecture Overview"

# Open dashboard
open docs/dashboard.html
```

### Visual Elements You Can Use:

1. **Dashboard** - Already created and working
2. **Feature Importance** - CSV file with data
3. **Pricing Formula** - In code, can show terminal or IDE
4. **Architecture** - Describe verbally OR draw

---

## Creating a Quick Visual

If you want to create a simple chart for feature importance:

1. Open `models/feature_importance.csv` in Excel
2. Select the top 5 rows
3. Insert a bar chart
4. Take a screenshot

Or use this Python one-liner:
```python
python3 -c "import pandas as pd; import matplotlib.pyplot as plt; df = pd.read_csv('models/feature_importance.csv').head(5); df.plot(x='feature', y='importance', kind='bar'); plt.show()"
```
