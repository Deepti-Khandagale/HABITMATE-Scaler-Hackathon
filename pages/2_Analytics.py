
import streamlit as st
import plotly.express as px

from database import initialize_database, get_habit_logs

from analytics import (
    prepare_activity_data,
    get_total_minutes,
    get_habit_totals,
    get_daily_totals,
    get_active_days,
    get_consistency
)

st.set_page_config(
    page_title="HABITMATE Analytics",
    page_icon="📊",
    layout="wide"
)

initialize_database()

st.title("📊 Habit Analytics")

st.write(
    "Understand your progress and celebrate your consistency."
)

logs = get_habit_logs()

data = prepare_activity_data(logs)

if data.empty:

    st.info("Record some activities to see your analytics.")
    st.stop()

# Summary metrics
c1, c2, c3 = st.columns(3)

c1.metric(
    "Total Focus Time",
    f"{get_total_minutes(data)} min"
)

c2.metric(
    "Active Days",
    get_active_days(data)
)

c3.metric(
    "Consistency",
    f"{get_consistency(data)}%"
)

st.divider()

# Daily activity
st.subheader("📈 Daily Activity")

daily = get_daily_totals(data)

fig = px.line(
    daily,
    x="activity_date",
    y="duration_minutes",
    markers=True,
    title="Daily activity"
)

st.plotly_chart(
    fig,
    use_container_width=True
)

# Habit performance
st.subheader("🏆 Habit Performance")

habits = get_habit_totals(data)

fig2 = px.bar(
    habits,
    x="habit_name",
    y="duration_minutes",
    title="Time spent on each habit"
)

st.plotly_chart(
    fig2,
    use_container_width=True
)

st.subheader("📋 Your Activity Records")

st.dataframe(
    data,
    use_container_width=True,
    hide_index=True
)
