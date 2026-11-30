
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

from database import (
    initialize_database,
    get_all_habits,
    get_habit_logs,
    add_habit,
    log_habit,
    delete_habit,
)

from voice import parse_voice_intent, supportive_response

try:
    from streamlit_mic_recorder import speech_to_text
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="HABITMATE",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

initialize_database()

defaults = {
    "pending_activities": [],
    "pending_intent": None,
    "recognized_text": "",
    "voice_text_area": "",
    "mood": "Good",
    "navigation": "🎙️ Voice Assistant",
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def open_voice_assistant():
    st.session_state.navigation = "🎙️ Voice Assistant"


def understand_request(text):
    """Process recognised or typed user input safely."""

    result = parse_voice_intent(
        text,
        get_all_habits()
    )

    if not isinstance(result, dict):
        result = {
            "intent": "UNKNOWN",
            "message": "Please tell me what habit you want to build."
        }

    st.session_state.pending_intent = result
    st.session_state.pending_activities = []
    st.session_state.recognized_text = text


def get_habit_emoji(habit_name):

    name = habit_name.lower().strip()

    emoji_mapping = {
        "study": "📚",
        "studying": "📚",
        "reading": "📖",
        "writing": "✍️",
        "music": "🎧",
        "listening to music": "🎧",
        "coding": "💻",
        "programming": "💻",
        "yoga": "🧘",
        "walking": "🚶",
        "walk": "🚶",
        "running": "🏃",
        "exercise": "🏋️",
        "workout": "🏋️",
        "meditation": "🧘",
        "sleep": "😴",
        "sleeping": "😴",
        "badminton": "🏸",
        "drinking water": "💧",
        "water": "💧",
        "journaling": "📓",
        "reading books": "📖",
    }

    for keyword, emoji in emoji_mapping.items():
        if keyword in name:
            return emoji

    return "🌱"


# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .welcome-card {
        padding: 25px;
        border-radius: 18px;
        background: linear-gradient(120deg, #e4f7ed, #f1f9ff);
        color: #174c38;
        margin-bottom: 20px;
    }

    .voice-card {
        padding: 24px;
        border-radius: 20px;
        border: 2px solid #b9dfc9;
        text-align: center;
        margin-bottom: 18px;
    }

    .voice-heading {
        font-size: 22px;
        font-weight: 700;
        color: #27966b;
    }

    .voice-description {
        color: #777777;
        font-size: 15px;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 🌱 HABITMATE")
    st.caption("Your Personal Voice-First AI Habit Companion")
    st.divider()

    pages = [
        "🎙️ Voice Assistant",
        "🎯 My Habits",
        "📊 My Progress",
        "🤗 AI Coach",
    ]

    if st.session_state.navigation not in pages:
        st.session_state.navigation = "🎙️ Voice Assistant"

    page = st.radio(
        "NAVIGATION",
        pages,
        key="navigation",
    )

    st.divider()
    st.caption("Small steps. Real progress. 💚")
    st.caption("Made with care in India 🇮🇳")


# --------------------------------------------------
# VOICE ASSISTANT
# --------------------------------------------------

if page == "🎙️ Voice Assistant":

    st.title("🎙️ Talk to HABITMATE")

    st.markdown("""
    <div class="welcome-card">
        <h3>Hi! Welcome to HABITMATE 🌱</h3>
        <p>I'm here to help you build better habits.</p>
        <p>What would you like to improve in your daily routine?</p>
    </div>
    """, unsafe_allow_html=True)

    st.write(
        "Speak naturally to create a new habit or tell me about "
        "an activity you have completed."
    )

    language_options = {
        "English (India)": "en-IN",
        "Hindi": "hi-IN",
        "Kannada": "kn-IN",
        "Marathi": "mr-IN",
    }

    language_label = st.selectbox(
        "Choose your speaking language",
        list(language_options.keys()),
    )

    language = language_options[language_label]

    st.markdown("""
    <div class="voice-card">
        <div class="voice-heading">🎤 Talk to HABITMATE</div>
        <p class="voice-description">
            Tap the microphone, speak naturally and let HABITMATE
            understand your request.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # ----------------------------------------------
    # MICROPHONE
    # ----------------------------------------------

    if VOICE_AVAILABLE:

        try:
            spoken_text = speech_to_text(
                language=language,
                start_prompt="🎙️ TAP TO SPEAK",
                stop_prompt="⏹️ STOP RECORDING",
                just_once=True,
                use_container_width=True,
                key="habitmate_speech",
            )

            # Automatically process newly recognised speech
            if spoken_text and spoken_text.strip():

                cleaned_text = spoken_text.strip()

                st.session_state.voice_text_area = cleaned_text

                st.session_state.recognized_text = cleaned_text

                st.success("🎉 I heard you!")
                
                st.info(cleaned_text)

                understand_request(cleaned_text)

        except Exception as error:
            st.warning(
                f"Microphone issue: {error}. "
                "You can use the text input below."
            )

    else:

        st.info(
            "Microphone package unavailable. "
            "Please use the text input below."
        )

    # ----------------------------------------------
    # TEXT FALLBACK
    # ----------------------------------------------

    st.markdown("### ✍️ Or type your request")
    
    spoken_input = st.text_area(
        "Voice Input",
        height=110,
        key="voice_text_area",
    )

    if st.button(
        "🔍 Understand my request",
        type="primary",
        use_container_width=True,
    ):

        if not spoken_input.strip():

            st.warning("Please speak or type something first.")

        else:

            understand_request(spoken_input.strip())

    # ----------------------------------------------
    # CONFIRMATION AND INTENT HANDLING
    # ----------------------------------------------

    pending = st.session_state.pending_intent

    if pending:

        st.divider()

        st.subheader("🤖 Here's what I understood")

        if st.session_state.recognized_text:

            st.caption("Your recognised message:")

            st.info(st.session_state.recognized_text)

        st.write("Please review the details before saving.")

        # ------------------------------------------
        # CREATE NEW HABIT
        # ------------------------------------------

        if pending.get("intent") == "CREATE_HABIT":

            st.success(
                "🌱 You want to create a new habit!"
            )

            with st.form("confirm_new_habit"):

                habit_name = st.text_input(
                    "Habit name",
                    value=pending.get("habit_name") or "",
                )

                category = st.selectbox(
                    "Choose category",
                    [
                        "Personal Growth",
                        "Study",
                        "Fitness",
                        "Health",
                        "Reading",
                        "Productivity",
                        "Other",
                    ],
                )

                target = st.number_input(
                    "Daily target (minutes)",
                    min_value=1,
                    max_value=1440,
                    value=int(
                        pending.get("target_minutes") or 30
                    ),
                )

                frequency = st.selectbox(
                    "Frequency",
                    ["Daily", "Weekly"],
                    index=(
                        0 if pending.get("frequency") == "Daily"
                        else 1
                    ),
                )

                col1, col2 = st.columns(2)

                with col1:

                    confirm_create = st.form_submit_button(
                        "✅ Confirm and Create",
                        type="primary",
                    )

                with col2:

                    cancel_create = st.form_submit_button(
                        "❌ Cancel"
                    )

            if confirm_create:

                if habit_name.strip():

                    result = add_habit(
                        habit_name.strip(),
                        category,
                        int(target),
                    )

                    if result:

                        st.success(
                            f"🎉 Your {habit_name} habit has been created!"
                        )

                        st.session_state.pending_intent = None
                        st.session_state.recognized_text = ""
                        st.session_state.voice_text_area = ""

                        st.rerun()

                    else:

                        st.warning(
                            "This habit already exists or the name is invalid."
                        )

                else:

                    st.warning("Please enter a habit name.")

            if cancel_create:

                st.session_state.pending_intent = None
                st.session_state.recognized_text = ""

                st.rerun()

        # ------------------------------------------
        # LOG ACTIVITY
        # ------------------------------------------

        elif pending.get("intent") == "LOG_ACTIVITY":

            st.success(
                "📝 You want to log an activity!"
            )

            activities = pending.get("activities", [])

            if activities:

                refreshed_habits = get_all_habits()

                habit_names = [
                    h["name"] for h in refreshed_habits
                ]

                with st.form("confirm_activities"):

                    edited_activities = []

                    for index, item in enumerate(activities):

                        st.markdown(
                            f"**Activity {index + 1}**"
                        )

                        default_name = item.get("habit_name") or ""

                        options = [
                            "-- Select a habit --"
                        ] + habit_names

                        default_index = (
                            options.index(default_name)
                            if default_name in options
                            else 0
                        )

                        selected_name = st.selectbox(
                            "Habit",
                            options,
                            index=default_index,
                            key=f"confirm_habit_{index}",
                        )

                        minutes = st.number_input(
                            "Duration (minutes)",
                            min_value=1,
                            max_value=1440,
                            value=int(
                                item.get("duration_minutes") or 30
                            ),
                            key=f"confirm_minutes_{index}",
                        )

                        completed = st.checkbox(
                            "Mark as completed",
                            value=True,
                            key=f"confirm_completed_{index}",
                        )

                        edited_activities.append({
                            "habit_name": (
                                None
                                if selected_name == "-- Select a habit --"
                                else selected_name
                            ),
                            "duration": int(minutes),
                            "completed": completed,
                        })

                        st.divider()

                    confirm_log = st.form_submit_button(
                        "✅ Confirm and Save Activities",
                        type="primary",
                    )

                    cancel_log = st.form_submit_button(
                        "❌ Cancel"
                    )

                if confirm_log:

                    if not refreshed_habits:

                        st.error(
                            "Please create a habit first."
                        )

                    elif any(
                        item["habit_name"] is None
                        for item in edited_activities
                    ):

                        st.error(
                            "Please select a matching habit for every activity."
                        )

                    else:

                        success_count = 0

                        for item in edited_activities:

                            selected_habit = next(
                                (
                                    h for h in refreshed_habits
                                    if h["name"] == item["habit_name"]
                                ),
                                None,
                            )

                            if selected_habit:

                                saved = log_habit(
                                    selected_habit["id"],
                                    item["duration"],
                                    "Added using HABITMATE voice assistant",
                                    date.today().isoformat(),
                                    item["completed"],
                                )

                                if saved:
                                    success_count += 1

                        if success_count:

                            st.success(
                                f"🎉 Successfully saved {success_count} activities!"
                            )

                            st.session_state.pending_intent = None
                            st.session_state.recognized_text = ""

                            st.rerun()

                        else:

                            st.error("No activities were saved.")

                if cancel_log:

                    st.session_state.pending_intent = None
                    st.session_state.recognized_text = ""

                    st.rerun()

            else:

                st.warning(
                    "I couldn't find any activities to log."
                )

        # ------------------------------------------
        # UPDATE HABIT
        # ------------------------------------------

        elif pending.get("intent") == "UPDATE_HABIT":

            st.info(
                "I understood that you want to update a habit. "
                "Please visit My Habits to manage your habit details."
            )

            if st.button("Got it"):

                st.session_state.pending_intent = None
                st.session_state.recognized_text = ""

                st.rerun()

        # ------------------------------------------
        # DELETE HABIT
        # ------------------------------------------

        elif pending.get("intent") == "DELETE_HABIT":

            st.info(
                "I understood that you want to delete a habit. "
                "Please visit My Habits to delete it safely."
            )

            if st.button("Got it"):

                st.session_state.pending_intent = None
                st.session_state.recognized_text = ""

                st.rerun()

        # ------------------------------------------
        # UNKNOWN REQUEST
        # ------------------------------------------

        else:

            st.warning(
                "I couldn't confidently identify your request. "
                "That's okay! Let's understand what you want to do. 💚"
            )

            st.markdown(
                "### 🌱 Tell me about your new habit"
            )

            st.caption(
                "You can enter the habit name in your own words. "
                "For example: Morning walking, Reading, Yoga."
            )

            fallback_name = st.text_input(
                "What habit would you like to build?",
                placeholder="Example: Morning walking",
                key="fallback_habit_name",
            )

            fallback_target = st.number_input(
                "Your daily target (minutes)",
                min_value=1,
                max_value=1440,
                value=30,
                key="fallback_habit_target",
            )

            if st.button(
                "Continue to confirmation",
                type="primary",
                key="fallback_continue",
            ):

                if fallback_name.strip():

                    st.session_state.pending_intent = {
                        "intent": "CREATE_HABIT",
                        "habit_name": fallback_name.strip(),
                        "target_minutes": int(fallback_target),
                        "frequency": "Daily",
                    }

                    st.rerun()

                else:

                    st.warning(
                        "Please enter your habit name."
                    )

            if st.button(
                "Cancel",
                key="fallback_cancel",
            ):

                st.session_state.pending_intent = None
                st.session_state.recognized_text = ""

                st.rerun()

    st.caption(
        "HABITMATE asks for confirmation before saving. "
        "Voice recognition may vary by browser and language."
    )


# --------------------------------------------------
# MY HABITS
# --------------------------------------------------

elif page == "🎯 My Habits":

    st.title("🎯 My Habits")

    st.write(
        "Create goals that fit your daily life."
    )

    with st.form("create_habit"):

        name = st.text_input(
            "Habit name",
            placeholder="Example: Morning walk",
        )

        category = st.selectbox(
            "Category",
            [
                "Study",
                "Fitness",
                "Health",
                "Reading",
                "Productivity",
                "Personal Growth",
                "Other",
            ],
        )

        target = st.number_input(
            "Daily target (minutes)",
            min_value=1,
            max_value=1440,
            value=30,
        )

        submitted = st.form_submit_button(
            "➕ Create Habit"
        )

        if submitted:

            if name.strip():

                result = add_habit(
                    name.strip(),
                    category,
                    int(target),
                )

                if result:

                    st.success(
                        "Your new habit has been created! 🌱"
                    )

                    st.rerun()

                else:

                    st.warning(
                        "Habit already exists or name is invalid."
                    )

            else:

                st.warning(
                    "Please enter a habit name."
                )

    st.divider()

    st.subheader("Your current habits")

    habits = get_all_habits()

    if habits:

        for habit in habits:

            emoji = get_habit_emoji(habit["name"])

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:

                    st.markdown(
                        f"### {emoji} {habit['name']}"
                    )

                    st.write(
                        f"Category: {habit['category']}"
                    )

                    st.write(
                        f"Daily target: {habit['target_minutes']} minutes"
                    )

                with col2:

                    if st.button(
                        "🗑️ Delete",
                        key=f"delete_habit_{habit['id']}",
                    ):

                        st.session_state[
                            f"confirm_delete_{habit['id']}"
                        ] = True

                if st.session_state.get(
                    f"confirm_delete_{habit['id']}", False
                ):

                    st.warning(
                        f"Are you sure you want to delete {habit['name']}? "
                        "Its activity history will also be deleted."
                    )

                    yes_col, no_col = st.columns(2)

                    with yes_col:

                        if st.button(
                            "Yes, delete",
                            key=f"yes_delete_{habit['id']}",
                        ):

                            delete_habit(habit["id"])

                            st.session_state.pop(
                                f"confirm_delete_{habit['id']}",
                                None,
                            )

                            st.success("Habit deleted.")

                            st.rerun()

                    with no_col:

                        if st.button(
                            "Cancel",
                            key=f"cancel_delete_{habit['id']}",
                        ):

                            st.session_state.pop(
                                f"confirm_delete_{habit['id']}",
                                None,
                            )

                            st.rerun()

    else:

        st.info(
            "No habits yet. Create your first one above!"
        )


# --------------------------------------------------
# MY PROGRESS
# --------------------------------------------------

elif page == "📊 My Progress":

    st.title("📊 My Progress")

    st.write(
        "See how consistently you're building better habits. 🌱"
    )

    logs = get_habit_logs()

    if logs:

        df = pd.DataFrame(logs)

        df["duration_minutes"] = pd.to_numeric(
            df["duration_minutes"],
            errors="coerce",
        ).fillna(0)

        df["completed"] = df["completed"].astype(bool)

        total_time = int(
            df["duration_minutes"].sum()
        )

        completed_count = int(
            df["completed"].sum()
        )

        total_activities = len(df)

        average_time = round(
            total_time / total_activities,
            1,
        )

        c1, c2 = st.columns(2)
        c3, c4 = st.columns(2)

        c1.metric(
            "⏱️ Total recorded time",
            f"{total_time} min"
        )

        c2.metric(
            "✅ Completed activities",
            completed_count
        )

        c3.metric(
            "📝 Total activities",
            total_activities
        )

        c4.metric(
            "📈 Average activity time",
            f"{average_time} min"
        )

        st.divider()

        st.subheader("📅 Daily Activity")

        daily = (
            df.groupby("activity_date", as_index=False)
            ["duration_minutes"].sum()
        )

        daily = daily.sort_values(
            "activity_date"
        )

        fig = px.bar(
            daily,
            x="activity_date",
            y="duration_minutes",
            title="Your daily habit activity",
            labels={
                "activity_date": "Date",
                "duration_minutes": "Minutes",
            },
            text="duration_minutes",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

        st.divider()

        st.subheader("🌿 Breakdown by Habit")

        if "habit_name" in df.columns:

            by_habit = (
                df.groupby("habit_name", as_index=False)
                ["duration_minutes"].sum()
            )

            by_habit["display_name"] = by_habit[
                "habit_name"
            ].apply(
                lambda name: (
                    f"{get_habit_emoji(name)} {name}"
                )
            )

            fig2 = px.pie(
                by_habit,
                names="display_name",
                values="duration_minutes",
                hole=0.4,
                title="Where your time goes",
            )

            st.plotly_chart(
                fig2,
                use_container_width=True,
            )

            st.subheader("⏱️ Habit-wise time")

            for _, item in by_habit.iterrows():

                emoji = get_habit_emoji(
                    item["habit_name"]
                )

                st.write(
                    f"{emoji} **{item['habit_name']}** — "
                    f"{int(item['duration_minutes'])} minutes"
                )

        st.divider()

        st.subheader("📋 Recent Activities")

        display_columns = [
            col for col in [
                "activity_date",
                "habit_name",
                "duration_minutes",
                "completed",
                "notes",
            ]
            if col in df.columns
        ]

        recent = df[display_columns].sort_values(
            "activity_date",
            ascending=False,
        )

        st.dataframe(
            recent,
            use_container_width=True,
            hide_index=True,
        )

    else:

        st.info(
            "No activities recorded yet. Visit Voice Assistant and tell "
            "HABITMATE what you did to see your progress here! 🎙️"
        )


# --------------------------------------------------
# AI COACH
# --------------------------------------------------

elif page == "🤗 AI Coach":

    st.title("🤗 Your Supportive Habit Coach")

    st.write(
        "No guilt. No pressure. Let's find a small step "
        "that works for you today."
    )

    mood = st.selectbox(
        "How are you feeling?",
        [
            "Good",
            "Happy",
            "Tired",
            "Stressed",
            "Unmotivated",
        ],
    )

    if st.button(
        "💚 Get my encouragement",
        type="primary",
    ):

        st.success(
            supportive_response(mood)
        )

    st.divider()

    st.subheader("A gentle reminder")

    st.write(
        "If a two-hour goal feels difficult today, try just 15 minutes. "
        "Consistency grows from realistic actions, not pressure."
    )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "🌱 HABITMATE | Progress over perfection | "
    "Your personal habit companion"
)
