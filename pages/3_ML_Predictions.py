
import streamlit as st

from database import initialize_database, get_habit_logs
from ml_model import predict_activity

st.set_page_config(
    page_title="HABITMATE Predictions",
    page_icon="🤖",
    layout="wide"
)

initialize_database()

st.title("🤖 Smart Habit Insights")

st.write(
    "HABITMATE estimates your next day's focus time "
    "using your recorded activity."
)

logs = get_habit_logs()

if not logs:

    st.info(
        "Start recording activities to generate insights."
    )

else:

    active_days = len({
        item["activity_date"]
        for item in logs
    })

    total_minutes = sum(
        item["duration_minutes"]
        for item in logs
    )

    c1, c2 = st.columns(2)

    c1.metric(
        "Recorded Active Days",
        active_days
    )

    c2.metric(
        "Total Recorded Minutes",
        total_minutes
    )

    prediction = predict_activity(logs)

    if prediction is None:

        st.warning(
            "Record activities on at least three different "
            "days to generate an estimate."
        )

    else:

        st.success("Your prediction is ready!")

        st.metric(
            "Estimated Focus Time for Next Day",
            f"{prediction} minutes"
        )

        st.caption(
            "This is an experimental trend estimate, "
            "not a guaranteed prediction."
        )

st.divider()

st.success(
    "Every small step counts. Keep going! 🌱"
)
