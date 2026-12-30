# SWAROOP HANGMAN GAME (TERMINAL EDITION)

It is a feature rich hangman game.I got an idea that why not just add good polished features to a basic game like hangman and later I even added colorama module which made it really look to nice at.This game is written in python.I went in a more RPG-style rogression and it even contains gradient ANSI menus, sound effects, daily challenges and even acheivements.


## Features

- **Arrow-Key Navigation** - It supports Cross-Platform terminal UI(Windows via `msvcrt`, MacOS/Linux via `termios`/`tty`) with smooth gradients by using `colorama` module. )
- **4 Difficulty Modes**
    - **Normal:** 6 Hearts | 3 Extra Clues | 1.0x XP
    - **Medium:** 5 Hearts | 2 Extra Clues | 2.0x XP
    - **Hard:** 4 Hearts | 1 Extra Clues | 2.5x XP
    - **Hardcore:** 3 Hearts | 0 Extra Clues | 3.0x XP

- **Additional Timed Mode**
    - It has a tracker of 15 seconds time limit to guesses something orelse the time runs out and you lose(best for those thrilling moments)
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
    (or else the 24-bit gradient and colours all give errors while playing)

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

## Controls

| Context | Action |
| :--- | :--- |
| Menus | UP / DOWN Arrow Keys to move,Enter to select|
|In Game | Type a single letter or full word and press Enter |
|Unlock Clue | Type `clue` and press enter (costs 1 heart) |
| Reveal Letter | Type `reveal` and press Enter (escalating heart cost) |

## Custom Word Pack Format

Select **Upload Word Pack** from the main menu and provide the path to a `.json` file structured like this:

[
  {
    "word": "compass",
    "description": "A navigation instrument showing cardinal directions.",
    "clues": [
      "Uses a magnetized needle aligned with Earth's field.",
      "Works even in fog or pitch-black nights.",
      "Can be thrown off by nearby iron or magnets."
    ]
  }
]

***other ways except this result in Key_Error mid game so use this vesion only for word packs***
Duplicates and invalid entries are automatically skipped and summarized after import.

## Data Files

The game automatically creates and updates these local json files as you play:
- `hangman_stats.json` — Stats, XP, levels, streaks, and unlocked achievements.
- `daily_challenge.json` — Tracks completion status for today's Daily Challenge.
- `custom_word.json` — Stores words imported through **Upload Word Pack**.

To reset all saved game data, delete those there JSON files and relaunch `main.py`-
they will ve recreated automatically as needed

## UNAVAILABILITY OF FREE RESOURCES TO PROVIDE DEMO URL
Actually I decided that I will give a demo url for this but every where I tried gave me errors with colorama so I intend that the person who uses this to install colorama module and use it to unlock its full potential as colorama plays a great role in improving the ui and appearance of the game

## LIBRARIES USED
The libraries that I have imported for this game are `time`, `random`, `sys`, `colorama`, `json`, `datetime`
Aditionally I have also used `msvcrt`,`termios`,`tty`

## Sample word pack
Use the `sample_word_pack.json` as a reference to create custom word packs to avoid errors

## AI DECLARATION
I have used AI to create word-list and even to create the borders for the title menus as the symbols were difficult to type and also as theu are static files but Even the AI did ,istakes and I resolved them.Find any bugs in the code and I am happy to fix them

## License

This project is open source and available for personal and educational use.