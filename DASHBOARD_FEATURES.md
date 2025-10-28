# Dashboard Features

## Summary
The dashboard has been enhanced with a trips table feature to display driver trip history.

## Features Implemented

### 1. Risk Scoring Display ✓
- Risk score visualization (0-1 scale)
- Premium calculations (base, adjusted, change)
- Color-coded premium changes (green for discounts, red for increases)

### 2. Trips Table ✓
- Displays up to 10 most recent trips for a driver
- Columns include:
  - Trip ID
  - Date and time
  - Distance (km)
  - Duration
  - Average speed (kph)
  - Maximum speed (kph)
  - Hard brakes count
  - Harsh accelerations count
  - Night driving ratio

### 3. API Endpoints
- **POST /score**: Calculate risk score and premium
- **GET /trips/{driver_id}**: Get trip history for a driver
- **GET /health**: Health check

## Usage

1. Start the API server:
   ```bash
   python3 src/api_server.py
   ```

2. Open the dashboard:
   ```bash
   open docs/dashboard.html
   ```

3. Enter a driver ID (1-100) and base premium

4. Click "Calculate Risk & Premium"

5. View:
   - Risk score and premium calculation
   - Trip history table

## Dashboard Layout

```
┌─────────────────────────────────────────┐
│  Telematics Insurance Dashboard        │
├─────────────────────────────────────────┤
│  Driver Input Form                      │
│  - Driver ID                            │
│  - Base Premium                         │
├─────────────────────────────────────────┤
│  Risk Assessment Results                │
│  - Risk Score (large display)           │
│  - Base Premium, Adjusted Premium, etc. │
├─────────────────────────────────────────┤
│  Recent Trips Table                     │
│  - Trip details in table format         │
└─────────────────────────────────────────┘
```

## Future Enhancements

Optional enhancements that could be added:
- Map visualization of GPS polylines
- Trip timeline visualization
- Risk trend charts
- Export trip data to CSV
- Filter trips by date range
