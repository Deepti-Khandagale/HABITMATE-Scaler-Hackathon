import numpy as np 
from sklearn.lineara_model import LinearRegression

def predict_activity(logs):
    daily_totals = {}
     for item in logs:
        day = item ["activity_date"]
        daily_totals[day] = (
            daily_totals.get(day,0)
            + int(item["duration_minutes"])
        )

    if len (daily_totals)<3:
        return None
    
    sorted_days= sorted(daily_totals)

    values = [
        daily_totals[day]
        for day in sorted_days
    ]

    x=np.arrange(
        len(values)
    ).reshape(-1,1)

    y=np.array(values)

    model = LinearRegression()

    model.fit(x,y)

    prediction = model.predict(
        np.array([[len(values)]])
    )[0]

    return max(0, round(float(prediction)))