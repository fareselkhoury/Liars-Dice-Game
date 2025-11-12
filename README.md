# Liar's Dice Game 🎲🎮

A web-based implementation of Liar's Dice featuring a GPT AI opponent.

## Features

- 🧠 Play against GPT AI opponent
- 🎯 Interactive web interface with dice emojis
- 📊 Real-time game state tracking
- 🎮 Multiple simultaneous games support
- 📈 Score tracking across rounds

## Game Rules

Liar's Dice is a bluffing dice game:
1. Each player rolls 5 dice secretly
2. Players make bids about total dice showing a specific value
3. Bids must increase (more dice or higher value)
4. Call "Liar!" to challenge the previous bid
5. Reveal all dice - loser loses one die
6. Last player with dice wins!

## Prerequisites

- Python 3.8+
- OpenAI API key (required)
- Flask and dependencies

## Installation

### 1. Clone the repository
```bash
git clone https://github.com/fareselkhoury/Liars-Dice-Game.git
cd Liars-Dice-Game
```

### 2. Set up Python environment
```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure API Key

Create a `.env` file in the project root:
```bash
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Flask Configuration
FLASK_ENV=development
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
FLASK_DEBUG=True

# Game Configuration
DEFAULT_DICE_PLAYER=5
DEFAULT_DICE_AI=5
DEFAULT_SIDES=6
OPENAI_MODEL=gpt-4-turbo
```

## Running the Game

### Start the Backend Server
```bash
python app.py
```

Server will run on `http://localhost:5000`

### Open the Frontend

- Open `frontend/index.html` in your browser
- Update the `API_URL` in `script.js` to match your backend URL
