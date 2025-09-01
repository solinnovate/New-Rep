import pandas as pd
from datetime import datetime

# === CONFIG ===
SOURCE_SHEETS = ["Trainings 2020", "Trainings 2021", "Trainings 2022", "Trainings 2023", "Trainings 2024"]
REF_SHEETS = {
    "farmers": "farmers",
    "farmer_groups": "farmergroups",  # corrected
    "locations": "locations"
}
TARGET_SHEETS = {
    "activityTypes": "target_activitytypes",
    "activities": "target_activities",
    "beneficiaries": "target_activitybeneficiary"
}
DATE_FORMAT = "%Y-%m-%d"
ATTENDANCE_MARK = "P"


# === HELPERS ===
def make_short_code(name, existing_codes):
    """Generate a short code from activity name."""
    base = "".join([w[0].upper() for w in name.split() if w])
    code = base
    i = 1
    while code in existing_codes:
        code = f"{base}{i}"
        i += 1
    return code


def process_trainings(df, year, activity_types, activities, beneficiaries,
                      farmer_groups_df, existing_codes):
    """Process a single training year tab"""

    # Assume rows: row0=topic, row1=date, row2=instructor, row3=location, row5+ = farmers
    topic_row, date_row, instructor_row, location_row, data_start_row = 0, 1, 2, 3, 5

    for col in df.columns[2:]:
        topic = str(df.iloc[topic_row][col]).strip()
        if not topic or topic.lower() == "nan":
            continue

        total = df[col].iloc[-1]
        if pd.isna(total) or total == 0:
            continue

        # activity type
        if topic not in activity_types["activityTypeName"].values:
            code = make_short_code(topic, existing_codes)
            existing_codes.add(code)
            activity_types.loc[len(activity_types)] = [topic, len(activity_types)+1, code]
        else:
            code = activity_types.loc[activity_types["activityTypeName"] == topic, "shortCode"].values[0]

        # activity
        raw_date = str(df.iloc[date_row][col]).split(",")[0].strip()
        try:
            date = datetime.strptime(raw_date[:10], "%Y-%m-%d").strftime(DATE_FORMAT)
        except Exception:
            date = raw_date

        operator = str(df.iloc[instructor_row][col]).split(",")[0].strip()
        locations = str(df.iloc[location_row][col]).split(",")

        for loc in locations:
            loc = loc.strip()
            if not loc:
                continue
            act_code = f"{code}_{len(activities)+1}"
            activities.loc[len(activities)] = [code, date, operator, loc, len(activities)+1, act_code]

            # beneficiaries
            for i, row in df.iloc[data_start_row:-1].iterrows():
                farmer_code = str(row.iloc[0]).strip()
                mark = str(row[col]).strip()
                if mark == ATTENDANCE_MARK:
                    farmer_group = ""
                    fg_match = farmer_groups_df[farmer_groups_df["farmerCode"] == farmer_code]
                    if not fg_match.empty:
                        farmer_group = ";".join(fg_match["farmergroupCode"].unique())
                    beneficiaries.loc[len(beneficiaries)] = [act_code, farmer_code, farmer_group]


# === MAIN ===
def main(input_file, output_file="processed_data.xlsx"):
    # read all sheets
    xls = pd.ExcelFile(input_file)
    farmers_df = pd.read_excel(xls, REF_SHEETS["farmers"])
    farmer_groups_df = pd.read_excel(xls, REF_SHEETS["farmer_groups"])
    locations_df = pd.read_excel(xls, REF_SHEETS["locations"])

    # prepare target dfs
    activity_types = pd.DataFrame(columns=["activityTypeName", "prefix.skip", "shortCode"])
    activities = pd.DataFrame(columns=["activityTypeCode", "date", "operator", "locationCode", "skip.prefix", "shortCode"])
    beneficiaries = pd.DataFrame(columns=["activityCode", "beneficiaryCode", "farmergroupCode"])

    existing_codes = set()

    for sheet in SOURCE_SHEETS:
        if sheet in xls.sheet_names:
            df = pd.read_excel(xls, sheet)
            process_trainings(df, sheet, activity_types, activities, beneficiaries,
                              farmer_groups_df, existing_codes)

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        activity_types.to_excel(writer, sheet_name=TARGET_SHEETS["activityTypes"], index=False)
        activities.to_excel(writer, sheet_name=TARGET_SHEETS["activities"], index=False)
        beneficiaries.to_excel(writer, sheet_name=TARGET_SHEETS["beneficiaries"], index=False)

    print(f"✅ Process complete. Output saved to {output_file}")


if __name__ == "__main__":
    main("input_file.xlsx")
