# SWAROOP HANGMAN GAME (TERMINAL EDITION)

It is a feature rich hangman game.I got an idea that why not just add good polished features to a basic game like hangman and later I even added colorama module which made it really look to nice at.This game is written in python.I went in a more RPG-style rogression and it even contains gradient ANSI menus, sound effects, daily challenges and even acheivements.


## Features

- **Arrow-Key Navigation** - It supports Cross-Platform terminal UI(Windows via `msvcrt`, MacOS/Linux via `termios`/`tty`) with smooth gradients by using `colorama` module. )
- **4 Difficulty Modes**
    - **Normal:** 6 Hearts | 3 Extra Clues | 1.0x XP
    - **Medium:** 5 Hearts | 2 Extra Clues | 2.0x XP
    - **Hard:** 4 Hearts | 1 Extra Clues | 2.5x XP
    - **Haedcore:** 3 Hearts | 0 Extra Clues | 3.0x XP

- **Flexible Guessing and Helpers**
    - Guess a single letter or the entire word at once
    - Type `clue` to unlock an extra hint (costs 1 ♥)
    - Typle `reveal` to reveal a random hidden letter(increasing heart cost)
    - Live alphabet tracker hidhlighting correct, wrong, and unused letters.
- **XP, Levels, and Statistics** - persistant tracking og games played, wins, losses, win rate, current/best streaks, total XP, AND LEVELS (EVERY 200XP):
- **Achievements System** - 9 unlockable badges including *Word Hunter*, *Vocabulary Master*, *Lexicon Legend*, *On Fire*, *Unstoppable*, *Perfectionist*, *No Fear*, *Daily Champion*, and *Rising Star*.
- **Daily Challenge** - One seeded word per day with a bonus +50 XP reward
- **Custom Word Packs** - Import your own JSON word packs directly from in game menu
- **Toggleable Sound Effects** - Built-in Terminal BELL audio cues with a settings menu and test beep option

## Requirements

- **Python 3.10+** (tested on Python 3.13)
- colorama (https://pypi.org/project/colorama/)

## Installation and Setup
1. Clone the repository:
    git clone https://github.com/Sunny-mjsr/Swaroop_Hangman_Game_python.git
   cd Swaroop_Hangman_Game_python

2. Install the dependency:
    pip install colorama

3. Enable bell sound:
    open Settings(Ctrl + ,)
    Search for terminal bell
    Check the box for Terminal › Integrated: Enable Bell ("terminal.integrated.enableBell": true)
    Search for accessibility signals terminal bell (or scroll to Accessibility › Signals: Terminal Bell)
    Change its Sound dropdown from auto / off to on
    If you want to set both directly in your settings.json instead (Ctrl + Shift + P → Preferences: Open User Settings (JSON)):
    change 
    {
    }

    to :
    {
    "terminal.integrated.enableBell": true,
    "accessibility.signals.terminalBell": {
        "sound": "on"
    }
}

