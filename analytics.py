import pandas as pd

def prepare_activity_data(logs):

    if not logs:
         return pd.DataFrame()

    data=pd.DataFrame(logs)
    data["activity_date"] = pd.to.datetime(
        data["activity_date"]
    )

    data["duration_minutes"] = pd.to_numeric(
        data["duration_minutes"],
        errors="coerce"
    ).fillna(0)

    return data

def get_habit_totals(data):
    if data.empty:
        return pd.DataFrame()

    return(
        data.groupby("habit_name")["duration_minutes"]
        .sum()
        .reset_index()
        .sort_values(
            "duration_minutes",
            ascending = False
        )
    )

def get_daily_totals(data):
     if data.empty:
        return pd.DataFrame()
    
    return(
        data.groupby("activity_date")["duration_minutes"]
        .sum()
        .reset_index()
        .sort_values("activity_date")
    )

def get_active_days(data):
    if data.empty:
        return 0
    
    return int(data["activity_date"].nunique())

def get_consistency(data):
    if data.empty:
        return 0
    
     first = data["activity_date"].min()
    last = data["activity_date"].max()

    total_days = (last - first).days + 1

    return round(
        get_active_days(data) / total_days * 100,
        1
    )