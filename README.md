# HABITMATE 🌱

HABITMATE is a Python-based habit tracking application.

## Features

- Create and manage habits
- Record daily activity
- Track focus time
- View analytics and progress charts
- Estimate future activity using machine learning
- SQLite database storage
- Quick text-based activity entry

## Technologies

- Python
- Streamlit
- SQLite
- Pandas
- NumPy
- Plotly
- Scikit-learn
- Docker

## Installation

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app.py --server.port 3000
```

Open:

http://localhost:3000

## Docker

```bash
docker compose up --build
```

## Important

The quick activity feature currently accepts typed sentences.
It does not yet provide live microphone speech recognition.
The machine learning prediction is experimental.