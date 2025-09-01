# Training Sheet Processor

This Python script transforms Google Sheet data according to specifications for activity types, activities, and beneficiaries.

## Overview

The script processes training data from multiple source tabs (Trainings 2020-2024) and transforms it into three target tabs:
- `target_activitytypes` - Training topics with unique codes
- `target_activities` - Individual training sessions
- `target_activitybeneficiary` - Participants and their farmer groups

## Features

- Automatically generates unique activity codes from training topics
- Processes multiple training columns from source tabs
- Handles date parsing and formatting
- Maps locations to farmer groups
- Creates beneficiary records for participants
- Skips columns with zero participants
- Generates unique short codes for all entities

## Requirements

- Python 3.7+
- Required packages (see requirements.txt):
  - pandas
  - openpyxl
  - xlrd

## Installation

1. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

1. Run the script:
```bash
python process_training_sheet.py
```

2. When prompted, enter the path to your input Excel file

3. The script will process the data and create `processed_sheet.xlsx` as output

## Input File Structure

The script expects an Excel file with the following tabs:

### Source Tabs (to be processed):
- Trainings 2020
- Trainings 2021
- Trainings 2022
- Trainings 2023
- Trainings 2024

### Reference Tabs:
- farmers
- farmer_groups
- locations

### Target Tabs (will be created):
- target_activitytypes
- target_activities
- target_activitybeneficiary

## Processing Logic

1. **Activity Types**: Creates unique codes for each training topic
2. **Activities**: Creates records for each training session with location, date, instructor
3. **Beneficiaries**: Maps participants to activities and farmer groups

## Output

The script generates `processed_sheet.xlsx` with three new tabs containing the transformed data.

## Notes

- The script automatically generates unique codes but you should verify them visually
- Columns with zero participants are automatically skipped
- Multiple locations create separate activity records
- Farmer group mappings are combined from both farmer and location lookups
