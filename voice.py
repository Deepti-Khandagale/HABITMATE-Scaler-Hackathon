
import re
import unicodedata


# ==========================================================
# HABITMATE - MULTILINGUAL VOICE UNDERSTANDING
# English | Hindi | Kannada | Marathi
# ==========================================================


# ----------------------------------------------------------
# NUMBER WORDS
# ----------------------------------------------------------

NUMBER_WORDS = {
    # English
    "one": 1, "a": 1, "an": 1, "two": 2,
    "three": 3, "four": 4, "five": 5,
    "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "half": 0.5,

    # Hindi
    "एक": 1, "दो": 2, "तीन": 3, "चार": 4,
    "पांच": 5, "पाँच": 5, "छह": 6, "छः": 6,
    "सात": 7, "आठ": 8, "नौ": 9, "दस": 10,
    "आधा": 0.5, "आधे": 0.5,

    # Kannada
    "ಒಂದು": 1, "ಎರಡು": 2, "ಮೂರು": 3,
    "ನಾಲ್ಕು": 4, "ಐದು": 5, "ಆರು": 6,
    "ಏಳು": 7, "ಎಂಟು": 8, "ಒಂಬತ್ತು": 9,
    "ಹತ್ತು": 10, "ಅರ್ಧ": 0.5,

    # Marathi
    "एक": 1, "दोन": 2, "तीन": 3, "चार": 4,
    "पाच": 5, "सहा": 6, "सात": 7,
    "आठ": 8, "नऊ": 9, "दहा": 10,
    "अर्धा": 0.5, "अर्धे": 0.5,
}


# ----------------------------------------------------------
# HABIT ALIASES
# ----------------------------------------------------------

ALIASES = {
    "Study": [
        # English
        "studying", "studied", "study",
        "learning", "learned", "revision", "revised",

        # Hindi
        "पढ़ाई करना", "पढ़ाई की", "पढ़ाई",
        "पढाई", "अध्ययन", "अभ्यास",

        # Marathi
        "अभ्यास केला", "अभ्यास करणे",
        "अभ्यास करायचा", "अभ्यास", "शिकणे",
        "शिकायचे", "शिकायला",

        # Kannada
        "ಅಧ್ಯಯನ", "ಓದಿದೆನು", "ಓದಿದೆ",
        "ಓದು", "ಓದಬೇಕು", "ಓದುವುದು",
    ],

    "Reading": [
        # English
        "reading books", "read a book",
        "read books", "book reading",
        "reading", "books", "read",

        # Hindi
        "किताबें पढ़ना", "किताब पढ़नी है",
        "किताब पढ़ना है", "किताब पढ़नी",
        "किताब पढ़ना", "पुस्तक पढ़ना",
        "पुस्तक पढ़नी", "पढ़ने की आदत",

        # Marathi
        "मला पुस्तक वाचायचं आहे",
        "मला पुस्तक वाचायचे आहे",
        "पुस्तक वाचायचं आहे",
        "पुस्तक वाचायचे आहे",
        "पुस्तक वाचत आहे",
        "पुस्तक वाचते", "पुस्तक वाचतो",
        "पुस्तक वाचणे", "पुस्तक वाचन",
        "पुस्तक वाचायचं", "पुस्तक वाचायचे",
        "पुस्तक वाचायला", "वाचायचं आहे",
        "वाचायचे आहे", "वाचायचं",
        "वाचायचे", "वाचणे", "वाचन",
        "मी वाचते", "मी वाचतो",
        "वाचते", "वाचतो", "वाचत आहे",

        # Kannada
        "ಪುಸ್ತಕ ಓದಬೇಕು ಎಂದು",
        "ಪುಸ್ತಕ ಓದುವುದು",
        "ಪುಸ್ತಕ ಓದಬೇಕು",
        "ಪುಸ್ತಕ ಓದುತ್ತೇನೆ",
        "ಪುಸ್ತಕ ಓದುತ್ತಿದ್ದೇನೆ",
        "ಪುಸ್ತಕ ಓದುವುದು",
    ],

    "Walking": [
        # English
        "morning walk", "take a walk",
        "walking", "walked", "walk",

        # Hindi
        "सुबह टहलना", "पैदल चलना",
        "टहलना शुरू", "टहलना", "चलना", "घूमना",

        # Marathi
        "चालणे सुरू", "चालायला",
        "चालायचे", "फिरायला",
        "फिरणे", "चालणे",

        # Kannada
        "ಬೆಳಗಿನ ನಡಿಗೆ", "ನಡಿಗೆ ಮಾಡುವುದು",
        "ನಡೆಯಬೇಕು", "ನಡೆಯುವುದು",
        "ನಡೆದೆ", "ವಾಕಿಂಗ್",
    ],

    "Exercise": [
        "exercising", "workout", "work out",
        "exercise",
        "व्यायाम करना", "व्यायाम", "कसरत",
        "व्यायाम करणे", "कसरत करणे",
        "ವ್ಯಾಯಾಮ ಮಾಡುವುದು", "ವ್ಯಾಯಾಮ ಮಾಡಬೇಕು",
        "ವ್ಯಾಯಾಮ", "ವರ್ಕೌಟ್",
    ],

    "Running": [
        "jogging", "jogged", "running", "ran",
        "दौड़ लगाना", "दौड़ना", "दौड़ा",
        "धावणे", "धावायचे",
        "ಓಡುವುದು", "ಓಡಿದೆ", "ಓಡಬೇಕು",
    ],

    "Meditation": [
        "meditating", "meditated", "meditation",
        "ध्यान लगाना", "ध्यान करना", "ध्यान",
        "ध्यानधारणा", "ध्यान करणे",
        "ಧ್ಯಾನ ಮಾಡುವುದು", "ಧ್ಯಾನ ಮಾಡಬೇಕು", "ಧ್ಯಾನ",
    ],

    "Yoga": [
        "yoga", "योगाभ्यास", "योग करना", "योग",
        "योग करणे", "योगाभ्यास करणे",
        "ಯೋಗ ಮಾಡುವುದು", "ಯೋಗ ಮಾಡಬೇಕು", "ಯೋಗ",
    ],

    "Sleep": [
        "sleeping", "slept", "sleep",
        "अच्छी नींद", "सोना", "नींद", "सोया",
        "झोपायचे", "झोपणे", "झोप",
        "ನಿದ್ರೆ ಮಾಡಬೇಕು", "ಮಲಗುವುದು", "ನಿದ್ರೆ",
    ],

    "Badminton": [
        "playing badminton", "play badminton", "badminton",
        "बैडमिंटन खेलती हूं", "बैडमिंटन खेलता हूं",
        "बैडमिंटन खेलता हूँ", "बैडमिंटन खेलना",
        "बैडमिंटन",
        "बॅडमिंटन खेळणे", "बॅडमिंटन खेळतो",
        "बॅडमिंटन खेळते", "बॅडमिंटन",
        "ಬ್ಯಾಡ್ಮಿಂಟನ್ ಆಡುತ್ತೇನೆ",
        "ಬ್ಯಾಡ್ಮಿಂಟನ್ ಆಡ್ತೀನಿ",
        "ಬ್ಯಾಡ್ಮಿಂಟನ್ ಆಡುವುದು", "ಬ್ಯಾಡ್ಮಿಂಟನ್",
    ],

    "Music": [
        # English
        "listening to music", "listen to music",
        "listening to songs", "listen to songs",
        "listening music", "listen music",
        "hear music", "hear songs", "music",

        # Hindi
        "गाने सुनती हूं", "गाने सुनता हूं",
        "गाने सुनती हूँ", "गाने सुनता हूँ",
        "गाना सुनना", "गाने सुनना", "संगीत सुनना",

        # Marathi
        "गाणी ऐकायची आहेत", "गाणी ऐकायची",
        "गाणी ऐकतो", "गाणी ऐकते",
        "गाणे ऐकतो", "गाणे ऐकते",
        "संगीत ऐकणे", "गाणी ऐकणे",
        "गाणे ऐकणे", "संगीत ऐकायचे आहे",
        "गाणे ऐकायचे आहे", "गाणी ऐकायचे आहे",

        # Kannada
        "ಸಂಗೀತ ಕೇಳುತ್ತೇನೆ", "ಸಂಗೀತ ಕೇಳ್ತೀನಿ",
        "ಸಂಗೀತ ಕೇಳುವುದು", "ಹಾಡು ಕೇಳುತ್ತೇನೆ",
        "ಹಾಡು ಕೇಳ್ತೀನಿ", "ಹಾಡು ಕೇಳುವುದು",
        "ಹಾಡುಗಳನ್ನು ಕೇಳುವುದು",
    ],

    "Coding": [
        "programming", "coding",
        "कोडिंग करना", "प्रोग्रामिंग", "कोडिंग",
        "कोडिंग करणे",
        "ಪ್ರೋಗ್ರಾಮಿಂಗ್", "ಕೋಡಿಂಗ್ ಮಾಡುವುದು",
        "ಕೋಡಿಂಗ್",
    ],

    "Writing": [
        "writing", "wrote", "write",
        "लिखना शुरू", "लिखना", "लिखा",
        "लिहायचे", "लिहिले", "लिहिणे",
        "ಬರೆಯಬೇಕು", "ಬರೆದೆ", "ಬರೆಯುವುದು",
    ],

    "Drinking Water": [
        "drinking water", "drink water", "drank water",
        "पानी पीना है", "पानी पीना", "पानी पिया",
        "पाणी प्यायचे", "पाणी पिणे", "पाणी प्यावे",
        "ನೀರು ಕುಡಿಯಬೇಕು", "ನೀರು ಕುಡಿದೆ",
        "ನೀರು ಕುಡಿಯುವುದು",
    ],
}


# ----------------------------------------------------------
# INTENT WORDS
# ----------------------------------------------------------

CREATE_WORDS = [
    # English
    "i want to", "i would like to", "i'd like to",
    "i wish to", "i plan to", "i need to start",
    "help me start", "help me build",
    "create a habit", "add a habit", "new habit",
    "make a habit", "start doing", "build a routine",
    "get into the habit", "develop a habit",
    "make it a routine",

    # Hindi
    "मुझे शुरू करना है", "मुझे आदत डालनी है",
    "नई आदत", "आदत जोड़ो", "आदत बनानी है",
    "मुझे रोज", "मुझे रोज़", "मुझे हर दिन",
    "रोज करना है", "हर दिन करना है",
    "करना चाहता हूं", "करना चाहती हूं",
    "शुरू करना चाहता हूं", "शुरू करना चाहती हूं",
    "मैं रोज", "मैं रोज़", "मैं हर दिन",
    "आदत डालना चाहता", "आदत डालना चाहती",

    # Kannada
    "ನಾನು ಪ್ರಾರಂಭಿಸಬೇಕು", "ಪ್ರಾರಂಭಿಸಬೇಕು",
    "ಹೊಸ ಅಭ್ಯಾಸ", "ಅಭ್ಯಾಸ ಸೇರಿಸಿ",
    "ಅಭ್ಯಾಸ ಬೆಳೆಸಬೇಕು", "ನಾನು ಪ್ರತಿದಿನ",
    "ಪ್ರತಿದಿನ", "ಪ್ರತಿ ದಿನ", "ಪ್ರತಿ ಬೆಳಿಗ್ಗೆ",
    "ಮಾಡಲು ಬಯಸುತ್ತೇನೆ", "ಆರಂಭಿಸಬೇಕು",
    "ಮಾಡಬೇಕು ಎಂದುಕೊಂಡಿದ್ದೇನೆ",
    "ಅಭ್ಯಾಸ ಮಾಡಿಕೊಳ್ಳಬೇಕು",

    # Marathi
    "मला रोज", "मला रोज़", "मला दररोज",
    "दररोज", "नवीन सवय", "सवय लावायची आहे",
    "सवय जोडा", "मला सुरू करायचे आहे",
    "मला सुरुवात करायची आहे",
    "मला पुस्तक", "मला वाचन",
    "मला वाचायचं आहे", "मला वाचायचे आहे",
    "करायचे आहे", "करायची आहे",
    "करायला पाहिजे", "करायचे ठरवले आहे",
    "मला शिकायचे आहे", "सुरू करायचे आहे",
    "मी रोज", "मी दररोज",
    "मला गाणी ऐकायची आहेत",
    "मला संगीत ऐकायचे आहे",
    "ऐकायचे आहे", "ऐकायची आहेत",
]


DELETE_WORDS = [
    "delete", "remove", "stop this habit",
    "delete my habit", "remove my habit",
    "हटाओ", "हटा दो", "बंद करो",
    "अभ्यास काढा", "अभ्यास हटवा",
    "ಅಳಿಸಿ", "ತೆಗೆದುಹಾಕಿ", "ನಿಲ್ಲಿಸಿ", "ಕೈಬಿಡಿ",
    "काढून टाका", "बंद करा", "हटवा",
]


UPDATE_WORDS = [
    "change", "update", "increase", "decrease",
    "modify", "target to", "change my target",
    "बदल दो", "बदलना है", "कम करो", "बढ़ाओ",
    "बदलना चाहता", "बदलना चाहती",
    "ಬದಲಾಯಿಸಿ", "ಹೆಚ್ಚಿಸಿ", "ಕಡಿಮೆ ಮಾಡಿ",
    "ಬದಲಿಸಬೇಕು",
    "बदलायचे आहे", "बदला", "वाढवा", "कमी करा",
]


# ----------------------------------------------------------
# TEXT HELPERS
# ----------------------------------------------------------

def normalize_text(text):
    text = unicodedata.normalize("NFKC", str(text or ""))
    text = text.lower().strip()
    text = re.sub(r"[।!?.,;:]+", " ", text)
    return " ".join(text.split())


def contains_any(text, phrases):
    return any(
        normalize_text(phrase) in text
        for phrase in phrases
    )


def has_daily_frequency(text):
    frequency_words = [
        # English
        "every day", "daily", "every morning",
        "each day", "everyday", "every night",
        "every evening", "each morning",

        # Hindi
        "रोज", "रोज़", "हर दिन", "प्रतिदिन",
        "हर सुबह", "हर रात",

        # Kannada
        "ಪ್ರತಿದಿನ", "ಪ್ರತಿ ದಿನ", "ಪ್ರತಿ ಬೆಳಿಗ್ಗೆ",
        "ಪ್ರತಿ ರಾತ್ರಿ", "ದಿನವೂ",

        # Marathi
        "दररोज", "रोज", "दर दिवशी",
        "प्रत्येक दिवशी", "दर सकाळी",
        "दर रात्री",
    ]

    return contains_any(normalize_text(text), frequency_words)


# ----------------------------------------------------------
# DURATION EXTRACTION
# ----------------------------------------------------------

def duration_in_minutes(text):
    text = normalize_text(text)

    number_words = sorted(
        NUMBER_WORDS.keys(),
        key=len,
        reverse=True
    )

    number_options = "|".join(
        re.escape(word) for word in number_words
    )

    units = [
        # English
        "hours", "hour", "hrs", "hr",
        "minutes", "minute", "mins", "min",

        # Hindi
        "मिनटों", "मिनट", "घंटों", "घंटे", "घंटा",

        # Kannada
        "ನಿಮಿಷಗಳು", "ನಿಮಿಷ", "ಗಂಟೆಗಳು", "ಗಂಟೆ",

        # Marathi
        "मिनिटांसाठी", "मिनिटांकरिता",
        "मिनिटे", "मिनिटं", "मिनिट",
        "तासभर", "तास",
    ]

    unit_options = "|".join(
        re.escape(unit)
        for unit in sorted(units, key=len, reverse=True)
    )

    number_pattern = (
        rf"(\d+(?:\.\d+)?|{number_options})"
    )

    pattern = (
        rf"(?<!\w){number_pattern}"
        rf"\s*(?:(?:of\s+)?(?:an?|एक)\s*)?"
        rf"({unit_options})(?!\w)"
    )

    match = re.search(pattern, text)

    if not match:
        return None

    amount_text = match.group(1)
    unit = match.group(2)

    amount = NUMBER_WORDS.get(amount_text)

    if amount is None:
        try:
            amount = float(amount_text)
        except ValueError:
            return None

    is_hour = any(
        word in unit
        for word in ["hour", "hr", "घंट", "ಗಂಟೆ", "तास"]
    )

    result = int(amount * 60) if is_hour else int(amount)

    return result if result > 0 else None


# ----------------------------------------------------------
# ACTIVITY RECOGNITION
# ----------------------------------------------------------

def detect_activity_name(text):
    text = normalize_text(text)
    matches = []

    for habit_name, aliases in ALIASES.items():
        for alias in aliases:
            alias = normalize_text(alias)

            if alias and alias in text:
                matches.append((len(alias), habit_name))

    if not matches:
        return None

    # Longest phrase wins.
    # Specific phrases such as "ಪುಸ್ತಕ ಓದಬೇಕು"
    # take priority over generic words such as "ಓದು".
    matches.sort(key=lambda item: (item[0], item[1]), reverse=True)

    return matches[0][1]


def identify_habit(sentence, habits):
    sentence = normalize_text(sentence)
    canonical = detect_activity_name(sentence)

    for habit in habits:
        name = normalize_text(habit.get("name", ""))

        if name and name in sentence:
            return habit

        if canonical and name:
            if normalize_text(name) == normalize_text(canonical):
                return habit

    return None


# ----------------------------------------------------------
# ACTIVITY LOGGING
# ----------------------------------------------------------

def extract_activities(text, habits):
    if not text:
        return []

    text = normalize_text(text)

    clauses = re.split(
        r"\s+(?:and|then|also|ಮತ್ತು|आणि|और)\s+|[,;]",
        text
    )

    results = []

    for clause in clauses:
        minutes = duration_in_minutes(clause)

        if not minutes:
            continue

        habit = identify_habit(clause, habits)

        if habit:
            results.append({
                "habit_id": habit["id"],
                "habit_name": habit["name"],
                "duration_minutes": minutes,
            })
        else:
            detected_name = detect_activity_name(clause)

            if detected_name:
                results.append({
                    "habit_id": None,
                    "habit_name": detected_name,
                    "duration_minutes": minutes,
                })

    return results


# ----------------------------------------------------------
# INTENT DETECTION
# ----------------------------------------------------------

def parse_voice_intent(text, habits=None):
    text = normalize_text(text)
    habits = habits or []

    if not text:
        return {
            "intent": "UNKNOWN",
            "message": "Please say something."
        }

    activity_name = detect_activity_name(text)
    minutes = duration_in_minutes(text)
    matched_habit = identify_habit(text, habits)

    # ----------------------------------------------
    # DELETE HABIT
    # ----------------------------------------------

    if contains_any(text, DELETE_WORDS):
        return {
            "intent": "DELETE_HABIT",
            "habit": matched_habit,
            "habit_name": (
                matched_habit["name"] if matched_habit
                else activity_name
            ),
        }

    # ----------------------------------------------
    # UPDATE HABIT
    # ----------------------------------------------

    if contains_any(text, UPDATE_WORDS):
        return {
            "intent": "UPDATE_HABIT",
            "habit": matched_habit,
            "habit_name": (
                matched_habit["name"] if matched_habit
                else activity_name
            ),
            "target_minutes": minutes,
        }

    # ----------------------------------------------
    # CREATE HABIT
    # ----------------------------------------------

    create_intent = (
        contains_any(text, CREATE_WORDS)
        or (
            activity_name is not None
            and has_daily_frequency(text)
            and matched_habit is None
        )
    )

    if create_intent:
        if not activity_name:
            return {
                "intent": "UNKNOWN",
                "message": "Which habit would you like to create?",
            }

        return {
            "intent": "CREATE_HABIT",
            "habit_name": activity_name,
            "target_minutes": minutes,
            "frequency": "Daily",
        }

    # ----------------------------------------------
    # LOG COMPLETED ACTIVITY
    # ----------------------------------------------

    activities = extract_activities(text, habits)

    if activities:
        return {
            "intent": "LOG_ACTIVITY",
            "activities": activities,
        }

    # ----------------------------------------------
    # UNKNOWN REQUEST
    # ----------------------------------------------

    return {
        "intent": "UNKNOWN",
        "message": (
            "I couldn't identify the habit. "
            "Please try another sentence."
        ),
    }


# ----------------------------------------------------------
# SUPPORTIVE COACH RESPONSES
# ----------------------------------------------------------

def supportive_response(mood):
    responses = {
        "Tired": (
            "It's okay to slow down. Try a small 10-minute task. "
            "You don't need to do everything today. 💚"
        ),

        "Stressed": (
            "Take a gentle pause. Breathe, drink some water, "
            "and choose just one manageable task. 🌱"
        ),

        "Happy": (
            "That's wonderful! Use that positive energy to "
            "celebrate a small win today. 🎉"
        ),

        "Unmotivated": (
            "Motivation comes and goes. Let's start with just "
            "five minutes. Small steps count! 💚"
        ),

        "Good": (
            "Glad to hear that! Keep building your routine "
            "one small step at a time. 🌟"
        ),
    }

    return responses.get(
        mood,
        "Whatever today feels like, one small step is enough. 💚"
    )
