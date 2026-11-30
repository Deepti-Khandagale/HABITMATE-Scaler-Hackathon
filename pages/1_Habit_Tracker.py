import streamlit as st
from datetime import date
from database import(
    initialize_database,
    get_all_habits,
    get_habit_logs,
    log_habit,
    delete_habit
)

st.set_page_config(
    page_title="Habit Tracker",
    page_icon ="🎯",
    layout="wide"
)
initialize_database()

st.title("🎯 Habit Tracker")
habits=get_all_habits()
st.subheader("Record Your Daily Progress")
 
 if habits:
    options = {
        f"{h['name]}({h['category']})":h
        for h in Habits
    }

    with st.form("record_form"):
        selected = st.selectbox(
            "Choose habit",
            list(options.keys())
        )
        activity_date = st.date_input(
            "Activity date",
            value=date.today()
        )

        minutes = st.number_input(
            "Minutes spent",
            min_value=1,
            max_value=1440,
            value=30
        )

        notes = st.text_area("Notes")

        submitted = st.form submit button ("Save Activity")

        if submitted:
            habit = options[selected]

            log_habit(
                habit["id"],
                int(minutes),
                notes,
                activity_date.isoformat()
            )

            st.success("Activity saved succesfully!")
            st.rerun()

        else:

    st.info("Create your first habit on the Dashboard.")

st.divider()

st.subheader("Manage Habits")

for habit in habits:

    with st.expander(habit["name"]):

        st.write("Category:", habit["category"])

        st.write(
            "Daily target:",
            habit["target_minutes"],
            "minutes"
        )

        if st.button(
            "Delete Habit",
            key=f"delete_{habit['id']}"
        ):

            delete_habit(habit["id"])

            st.success("Habit deleted.")
            st.rerun()

st.divider()

st.subheader("Activity History")

logs = get_habit_logs()

if logs:

    st.dataframe(
        logs,
        use_container_width=True,
        hide_index=True
    )

else:

    st.info("No activity recorded yet.")
