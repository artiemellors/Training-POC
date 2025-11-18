# Getting Started with Hyrox Training Block Builder

Quick start guide to get your first training block generated.

## Prerequisites

1. **Python 3.8+** installed
2. **Anthropic API Key** ([get one here](https://console.anthropic.com/))
3. Basic understanding of Hyrox racing (optional but helpful)

## Installation

### Step 1: Clone or Navigate to Directory

```bash
cd poc-v3
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `anthropic` - Claude API client
- `rich` - Better terminal output (optional)

### Step 3: Set API Key

**Option A: Environment Variable**
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

**Option B: .env File**
Create a `.env` file in the project root:
```
ANTHROPIC_API_KEY=your-api-key-here
```

## Quick Test

### Run the Example

```bash
python create_training_block.py
```

This will:
1. Create a 6-week training block for the example athlete
2. Generate detailed workouts for each day
3. Validate the block for safety
4. Save output to `output/training_block_*.json`

Expected runtime: **2-3 minutes** (depending on API latency)

## Customize for Your Athlete

Edit the `user_input` dictionary in `create_training_block.py`:

```python
user_input = {
    "athleteData": {
        "age": 35,  # Your age
        "fitnessLevel": "beginner",  # beginner|intermediate|advanced
        "hrMax": 185,  # Your max heart rate
        "zone2HR": {"low": 111, "high": 129},  # Your Zone 2 range
        "thresholdPaces": {
            "T1": "5:00/km",  # Your lactate threshold pace
            "T2": "4:40/km"   # Your critical velocity
        },
        "estimatedMaxes": {
            "backSquat": "100kg",
            "deadlift": "120kg"
        },
        "equipment": ["barbell", "dumbbells", "rower", "sleds"]
    },
    "raceDate": "2026-06-01",
    "blockGoal": "Your training goal here",
    "weeksInBlock": 8,  # 4-12 weeks recommended
    "trainingDaysPerWeek": 4,
    "sessionsPerWeek": 4,
    "availableDays": ["monday", "wednesday", "friday", "sunday"],
    "preferredRestDays": ["tuesday", "thursday", "saturday"]
}
```

## Understanding the Output

The generated JSON file contains:

1. **Block Strategy** - Overall plan and weekly objectives
2. **Weekly Plans** - Detailed workouts for each week
3. **Validation Report** - Safety checks and recommendations

### Example Output Structure

```
output/
└── training_block_6weeks_20250117_143022.json
```

Open this file to see:
- Week-by-week progression
- Daily workout details
- Paces, loads, reps, rest periods
- Coaching cues and rationale

## Testing Without API Calls

To test the structure without making API calls:

```bash
python test_structure.py
```

This validates:
- All imports work
- Agent classes initialize correctly
- File structure is correct

## Common Issues

### "ANTHROPIC_API_KEY not found"
- Make sure you've exported the environment variable
- Check spelling and that the key is valid

### "API call failed"
- Check your internet connection
- Verify your API key is active
- Check Anthropic status page for outages

### "Invalid JSON response"
- This is usually a temporary issue
- Try running again
- If persists, check the logs for the raw response

## What to Expect

### First Run (Example Athlete)
- **Time:** 2-3 minutes
- **API Calls:** ~30-40 calls (depends on weeks and sessions)
- **Cost:** ~$0.50 - $1.00 (at current Claude rates)
- **Output:** Complete 6-week training block

### Custom Athlete
- **Time:** Varies by weeks and sessions per week
- **API Calls:** Approximately (1 + weeks * (1 + sessions_per_week) + 1)
  - 1 for block strategy
  - weeks * (1 + sessions) for week orchestrator + workouts
  - 1 for validation
- **Example:** 8 weeks * 5 sessions = ~48 API calls

## Next Steps

1. **Review Output:** Open the generated JSON and review the training plan
2. **Iterate:** Adjust prompts in agent files if needed
3. **Customize:** Add your own athlete data
4. **Extend:** Add new coaches or modify existing ones
5. **Integrate:** Build a web interface or export to PDF

## Tips for Best Results

### Accurate Athlete Data
- Use real HR zones and paces (not estimates)
- Be honest about fitness level
- List all available equipment

### Realistic Goals
- Match block length to race date
- Don't over-schedule (more isn't always better)
- Include rest days!

### Review Validation
- Always check the validation report
- Address any "NEEDS_REVISION" issues
- Follow recommendations for safety

## Getting Help

### Check the Docs
- `README.md` - Full architecture and design
- `IMPLEMENTATION_SUMMARY.md` - Technical details
- Agent files - Each has detailed system prompts

### Debug Mode
Add print statements in agents to see intermediate outputs:

```python
print(json.dumps(response, indent=2))
```

### Modify Prompts
Each agent has a `_create_system_prompt()` method you can customize.

## Example Workflow

```bash
# 1. Set up environment
cd poc-v3
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-key"

# 2. Test the system
python test_structure.py

# 3. Run with example data
python create_training_block.py

# 4. Review output
cat output/training_block_*.json | jq .

# 5. Customize for your athlete
# Edit create_training_block.py
# Run again
python create_training_block.py
```

## Success Criteria

You'll know it's working when:
- ✅ Script runs without errors
- ✅ Output file is generated
- ✅ Validation status is APPROVED or APPROVED_WITH_NOTES
- ✅ Workouts are specific and detailed
- ✅ Progressive overload is visible week-to-week

Happy training! 🏃‍♂️💪
