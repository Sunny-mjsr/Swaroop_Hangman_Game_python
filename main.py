import os
#alphabets and able to put entire word also

#HANGMAN GAME
from wordslist import words
import time
from colorama import Fore, init, Style
import random
import sys
import json
from datetime import date

#Cross platform
if os.name == 'nt':
   import msvcrt
else:
   import termios
   import tty

init(autoreset=True)

current_mode = "Normal"
sound_enabled = True
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATS_FILE = os.path.join(BASE_DIR, "hangman_stats.json")
CUSTOM_WORDS_FILE = os.path.join(BASE_DIR, "custom_word.json")
BASE_WORDS = list(words)
DAILY_FILE = os.path.join(BASE_DIR, "daily_challenge.json")

MODES = {
   "Normal": {"lives": 6, "extra_clues": 3, "color": Fore.GREEN, "xp_mult": 1.0},
   "Medium": {"lives": 5, "extra_clues": 2, "color": Fore.YELLOW, "xp_mult": 2.0},
   "Hard": {"lives": 4, "extra_clues": 1, "color": Fore.LIGHTRED_EX, "xp_mult": 2.5},
   "Hardcore": {"lives": 3, "extra_clues": 0, "color": Fore.RED, "xp_mult": 3.0},
}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')
    print('\033[2J\033[3J\033[H', end='', flush=True)


def get_key():
   if os.name == 'nt':
      ch = msvcrt.getch()

      if ch in (b'\x00',b'\xe0'):
         ch2 = msvcrt.getch()
         if ch2 == b'H':
            return 'UP'
         elif ch2 == b'P':
            return 'DOWN'
      elif ch == b'\r':
         return 'ENTER'
      return None
   else:
      fd = sys.stdin.fileno()
      old_settings = termios.tcgetattr(fd)
      try:
         tty.setraw(fd)
         ch = os.read(fd, 1).decode(errors="ignore")
         if ch == '\x03':
            raise KeyboardInterrupt
         if ch == '\x1b':
            ch2 = os.read(fd, 2).decode(errors="ignore")
            if ch2 == '[A':
               return 'UP'
            elif ch2 == '[B':
               return 'DOWN'
         elif ch in ('\r','\n'):
            return 'ENTER'
         return None
      finally:
         termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

def calculate_xp(won: bool, wrong_guesses: int,max_lives:int, mode_name:str, is_daily: bool = False) -> int:
   if not won:
      return 10
   base_xp = 50
   life_bonus = (max_lives - wrong_guesses) * 15
   mode_mult = MODES[mode_name]["xp_mult"]
   daily_bonus = 50 if is_daily else 0
   return int((base_xp + life_bonus) * mode_mult) + daily_bonus

def get_level_info(total_xp: int):
   level = (total_xp // 200) + 1
   xp_in_level  = total_xp % 200
   return level, xp_in_level, 200

ACHIEVEMENTS = [
   {
      "id": "win_10",
      "name": "Word Hunter",
      "desc": "Win 10 games total",
      "check": lambda s: s["won"] >= 10,
   },
   {
      "id": "win_50",
      "name": "Vocabulary Master",
      "desc": "Win 50 games total",
      "check": lambda s: s["won"] >= 50,
   },
   {
      "id": "win_100",
      "name": "Lexicon Legend",
      "desc": "Win 100 games total",
      "check": lambda s: s["won"] >= 100,
   },
   {
      "id": "streak_5",
      "name": "On Fire",
      "desc": "Reach a win streak of 5",
      "check": lambda s: s["best_streak"] >= 5,
   },
   {
      "id": "streak_15",
      "name": "Unstoppable",
      "desc": "Reach a win streak of 15",
      "check": lambda s: s["best_streak"] >= 15,
   },
   {
      "id": "flawless_5",
      "name": "Perfectionist",
      "desc": "5 wins with 0 wrong guesses",
      "check": lambda s: s["flawless_wins"] >= 5,
   },
   {
      "id": "hardcore_5",
      "name": "No Fear",
      "desc": "Win 5 Hardcore mode games",
      "check": lambda s: s["hardcore_wins"] >= 5,
   },
   {
      "id": "daily_7",
      "name": "Daily Champion",
      "desc": "Win 7 Daily Challenges",
      "check": lambda s: s["daily_wins"] >= 7,
   },
   {
      "id": "level_10",
      "name": "Rising Star",
      "desc": "Reach Level 10 (1800+ XP)",
      "check": lambda s: s["xp"] >= 1800,
   },
]



hangman_art = {
   0: ('   ', '   ', '   '),
   1: (' O ', '   ', '   '),
   2: (' O ', ' | ', '   '),
   3: (' O ', '/| ', '   '),
   4: (' O ', '/|\\', '   '),
   5: (' O ', '/|\\', '/  '),
   6: (' O ', '/|\\', '/ \\'),
}

      

def display_man(wrong_guesses, max_lives):
   if max_lives == 6:
      art_stage = wrong_guesses
   else:
      art_stage = round((wrong_guesses / max_lives) * 6)

   art_stage = min(6, max(0, art_stage))

   print(Fore.CYAN + "=================")
   for line in hangman_art[art_stage]:
        print(Fore.WHITE + "      " + line)
   print(Fore.CYAN + "=================")

def display_hearts(lives_left, max_lives):
   lives_left = max(0, lives_left)
   hearts = (Fore.RED + "♥ " * lives_left) + (Fore.LIGHTBLACK_EX + "♡ " * (max_lives - lives_left))
   print(f"Lives: {hearts}")

def display_hint(hint):
   print("\nWord: " + Fore.LIGHTYELLOW_EX + " ".join(hint))

def display_answer(answer):
   print("\nWord: " + Fore.GREEN + " ".join(answer))

def display_alphabet_bar(guessed_letters, answer, wrong_word_guesses=None):
   if wrong_word_guesses:
      tried = ", ".join(w.upper() for w in sorted(wrong_word_guesses))
      print(f"{Fore.LIGHTBLACK_EX}Failed words: {tried}{Style.RESET_ALL}")
   alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
   styled_letters = []
   dark_grey = "\033[38;2;95;95;95m"

   for ch in alphabet:
      ch_lower = ch.lower()
      if ch_lower in guessed_letters:
         if ch_lower in answer:
            styled_letters.append(Fore.GREEN + Style.BRIGHT + ch + Style.RESET_ALL)
         else:
            styled_letters.append(dark_grey + ch + Style.RESET_ALL)
      else:
         styled_letters.append(Fore.WHITE + ch + Style.RESET_ALL)

   print("\n" + Fore.CYAN + "┌─────────────────────────────────────────────────────┐")
   print(f"{Fore.CYAN}| {' '.join(styled_letters)} |")  
   print(Fore.CYAN + "└─────────────────────────────────────────────────────┘")        

def select_mode():
   global current_mode
   mode_names = list(MODES.keys())
   selected = mode_names.index(current_mode)

   print('\033[?25l', end="")
   try:
      while True:
         clear_screen()
         print(Fore.CYAN + "╔══════════════════════════════════════════╗")
         print(Fore.CYAN + "║" + Fore.WHITE + "           SELECT DIFFICULTY MODE         ".center(42) + Fore.CYAN + "║")
         print(Fore.CYAN + "╠══════════════════════════════════════════╣")

         for idx, name in enumerate(mode_names):
            info = MODES[name]
            prefix = " ▶ " if idx == selected else "   "
            text = f"{prefix}{name:<10} | {info['lives']} Hearts | {info['extra_clues']} Extra Clues"
            color = info["color"] + (Style.BRIGHT if idx == selected else "")
            print(f"{Fore.CYAN}║ {color}{text:<40} {Fore.CYAN}║")

         print(Fore.CYAN + "╠══════════════════════════════════════════╣")
         print(Fore.CYAN + "║" + Fore.LIGHTBLACK_EX + "      Use ↑ / ↓ Arrow Keys + Enter        ".center(42) + Fore.CYAN + "║")
         print(Fore.CYAN + "╚══════════════════════════════════════════╝")

         key = get_key()
         if key == 'UP':
            selected = (selected - 1) % len(mode_names)
         elif key == 'DOWN':
            selected = (selected + 1) % len(mode_names)
         elif key == 'ENTER':
            current_mode = mode_names[selected]
            break
   finally:
      print('\033[?25h', end='')

def get_grad_color(t: float):
   stops = [(0, 210, 255), (160, 100, 255), (255, 90, 170), (255, 170, 60)]
   t = t % 1.0
   pos = t * (len(stops) - 1)
   i = min(int(pos), len(stops) - 2)
   f = pos - i

   a = stops[i]
   b = stops[i + 1]
   r = int(a[0] + (b[0] - a[0]) * f)
   g = int(a[1] + (b[1] - a[1]) * f)
   bl = int(a[2] + (b[2] - a[2]) * f)
   return r, g ,bl

def get_gradient_text(text:str, shift:float = 0.0, scale: float = 1.0) -> str:
   result = []
   n = max(1, len(text) - 1)
   for i,ch in enumerate(text):
      if ch == " ":
         result.append(" ")
         continue
      r, g, b = get_grad_color(shift + (i / n) * scale)
      result.append(f"\033[38;2;{r};{g};{b}m{ch}")

   result.append("\033[0m")
   return "".join(result)

def play_sound(effect):
   if not sound_enabled:
      return
   print("\a", end="", flush = True)
   if effect in ("win", "lose"):
      time.sleep(0.15)
      print("\a", end = "", flush = True)

def load_stats():
   default_stats = {"played": 0,"won": 0,"lost": 0,"current_streak": 0,"best_streak": 0, "xp": 0,"flawless_wins": 0,"hardcore_wins": 0,"daily_wins": 0,"achievements": []}
   if not os.path.exists(STATS_FILE):
      return default_stats
   try:
      with open(STATS_FILE, "r") as f:
         data = json.load(f)

      for k, v in default_stats.items():
         data.setdefault(k, v)
      return data
   except (json.JSONDecodeError, IOError):
      if os.path.exists(STATS_FILE):
         os.replace(STATS_FILE, STATS_FILE + ".bak")
      return default_stats

def record_game(won: bool,xp_earned: int=0, wrong_guesses: int = 0, mode_name: str = "Normal", is_daily: bool = False):
   stats = load_stats()
   stats["played"] += 1
   stats["xp"] = stats.get("xp", 0) + xp_earned
   if won:
      stats["won"] += 1
      stats["current_streak"] += 1
      if stats["current_streak"] > stats["best_streak"]:
         stats["best_streak"] = stats["current_streak"]
      if wrong_guesses == 0:
         stats["flawless_wins"] += 1
      if mode_name == "Hardcore":
         stats["hardcore_wins"] += 1
      if is_daily:
         stats["daily_wins"] += 1
   else:
      stats["lost"] += 1
      stats["current_streak"] = 0

   newly_unlocked = []
   unlocked_ids = set(stats.get("achievements", []))
   for ach in ACHIEVEMENTS:
      if ach["id"] not in unlocked_ids and ach["check"](stats):
         unlocked_ids.add(ach["id"])
         newly_unlocked.append(ach)

   stats["achievements"] = sorted(unlocked_ids)
   with open(STATS_FILE, "w") as f:
      json.dump(stats, f, indent = 4)

   return newly_unlocked

def load_custom_words():
   if not os.path.exists(CUSTOM_WORDS_FILE):
      return
   try:
      with open(CUSTOM_WORDS_FILE, "r", encoding="utf-8") as f:
         custom_entries = json.load(f)
   except (OSError, json.JSONDecodeError):
      return

   if not isinstance(custom_entries, list):
      return

   existing = {item["word"].strip().lower() for item in words}
   for entry in custom_entries:
      if not isinstance(entry, dict):
         continue
      word = entry.get("word")
      desc = entry.get("description", "")
      clues = entry.get("clues")
      if (
         isinstance(word,str) and word.strip()
         and isinstance(desc,str) and desc.strip()
         and isinstance(clues,list) and all(isinstance(c, str) and c.strip() for c in clues)   
      ):
         key = word.strip().lower()
         if key not in existing:
            words.append({
               "word": word.strip(),
               "description": desc.strip(),
               "clues": [c.strip() for c in clues]
            })
            existing.add(key)

def upload_word_pack():
   clear_screen()
   print(Fore.CYAN + "╔══════════════════════════════════════════╗")
   print(Fore.CYAN + "║" + Fore.WHITE + "            UPLOAD WORD PACK              ".center(42) + Fore.CYAN + "║")
   print(Fore.CYAN + "╠══════════════════════════════════════════╣")
   print(f"{Fore.CYAN}║  {Fore.LIGHTBLACK_EX}Expected JSON format:{' ' * 19}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.LIGHTYELLOW_EX}[{{\"word\": \"...\", \"description\": \"...\",{' ' * 2}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.LIGHTYELLOW_EX}  \"clues\": [\"c1\", \"c2\", \"c3\"]}}]{' ' * 9}{Fore.CYAN}║")
   print(Fore.CYAN + "╠══════════════════════════════════════════╣")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Total words currently loaded: {Fore.GREEN}{len(words):<10}{Fore.CYAN}║")
   print(Fore.CYAN + "╚══════════════════════════════════════════╝")

   path = input(
      f"\n{Fore.LIGHTCYAN_EX}Enter path to JSON file{Style.RESET_ALL}"
      f"(or press Enter to cancel): "
   ).strip().strip('"').strip("'")

   if not path:
      return

   if not os.path.exists(path):
      print(f"\n{Fore.RED}File not found: {Fore.WHITE}{path}")
      input("\nPress Enter to return to menu...")
      return

   try:
      with open(path, "r", encoding="utf-8") as f:
         pack = json.load(f)
   except (OSError, json.JSONDecodeError) as err:
      print(f"\n{Fore.RED}Could not read JSON file: {Fore.WHITE}{err}")
      input("\nPress Enter to return to menu...")
      return

   if not isinstance(pack, list):
      print(f"\n{Fore.RED}Invalid format: JSON root must be a list of word objects.")
      input("\nPress Enter to return to menu...")
      return

   existing = {item["word"].strip().lower() for item in words}
   added_entries = []
   skipped_invalid = 0
   skipped_duplicate = 0

   for entry in pack:
      if not isinstance(entry, dict):
         skipped_invalid += 1
         continue

      word = entry.get("word")
      desc = entry.get("description")
      clues = entry.get("clues")

      if(
         not isinstance(word, str) or not word.strip()
         or not isinstance(desc, str) or not desc.strip()
         or not isinstance(clues, list)
         or not all(isinstance(c, str) and c.strip() for c in clues)
      ):
         skipped_invalid += 1
         continue
      clean_word = word.strip()
      key = clean_word.lower()
      if key in existing:
         skipped_duplicate += 1
         continue

      clean_entry = {
         "word": clean_word,
         "description": desc.strip(),
         "clues": [c.strip() for c in clues],
      }
      words.append(clean_entry)
      added_entries.append(clean_entry)
      existing.add(key)

   if added_entries:
      saved = []
      if os.path.exists(CUSTOM_WORDS_FILE):
         try:
            with open(CUSTOM_WORDS_FILE, "r", encoding="utf-8") as f:
               data = json.load(f)
               if isinstance(data, list):
                  saved = data
         except (OSError, json.JSONDecodeError):
            saved = []
      saved.extend(added_entries)
      with open(CUSTOM_WORDS_FILE, "w", encoding="utf-8") as f:
         json.dump(saved, f, indent=4)

   print(f"\n{Fore.CYAN}┌──────────────── SUMMARY ─────────────────┐")
   print(f"{Fore.CYAN}│  {Fore.GREEN}Added              : {len(added_entries):<19}{Fore.CYAN}│")
   print(f"{Fore.CYAN}│  {Fore.YELLOW}Skipped (duplicate): {skipped_duplicate:<19}{Fore.CYAN}│")
   print(f"{Fore.CYAN}│  {Fore.RED}Skipped (invalid)  : {skipped_invalid:<19}{Fore.CYAN}│")
   print(f"{Fore.CYAN}│  {Fore.WHITE}New total words    : {len(words):<19}{Fore.CYAN}│")
   print(f"{Fore.CYAN}└──────────────────────────────────────────┘")
   play_sound("correct" if added_entries else "wrong")
   input("\nPress Enter to return to menu...")
   
def play_game(forced_entry=None, mode_name=None):
   clear_screen()
   active_mode = mode_name if mode_name is not None else current_mode
   mode_config = MODES[active_mode]
   max_lives = mode_config["lives"]
   clues_remaining = mode_config["extra_clues"]

   if not words and forced_entry is None:
      print("No words available!")
      input("Press Enter to continue...")
      return False
   entry = forced_entry if forced_entry is not None else random.choice(words)

   answer = entry["word"].lower()
   description = entry["description"]
   available_clues = list(entry["clues"])
   random.shuffle(available_clues)

   unlocked_clues = []
   if available_clues:
      unlocked_clues.append(available_clues.pop(0))


   hint = [ch if not ch.isalpha() else "_" for ch in answer]
   wrong_guesses = 0
   reveal_cost = 1
   guessed_letters = set()
   wrong_word_guesses = set()
   message = ""

   while True:
      clear_screen()
      lives_left = max_lives - wrong_guesses

      #header info
     
      print(
         f"Mode: {mode_config['color']}{active_mode}{Style.RESET_ALL} | "
         f"Extra Clues Left: {Fore.CYAN}{clues_remaining}{Style.RESET_ALL} | "
         f"Reveal Cost: {Fore.RED}{reveal_cost} ♥"
      )

      display_hearts(lives_left, max_lives)
      display_man(wrong_guesses, max_lives)

      #description and clues
      print(f"{Fore.LIGHTBLUE_EX}Category/Desc:{Style.RESET_ALL} {description}")
      print(f"{Fore.MAGENTA}Clues:{Style.RESET_ALL}")
      for i, clue in enumerate(unlocked_clues, 1):
         print(f"  {i}. {clue}")

      display_hint(hint)

      display_alphabet_bar(guessed_letters, answer, wrong_word_guesses)

      if message:
         print(f"\n{message}")   
         message = ""

      #Dynamic prompt showing available commands
      options_hint = []
      if clues_remaining > 0 and available_clues:
         options_hint.append(f"{Fore.CYAN}'clue'{Style.RESET_ALL} for a hint")
      if lives_left > reveal_cost and "_" in hint:
         heart_word = "life" if reveal_cost == 1 else "lives"
         options_hint.append(f"{Fore.LIGHTGREEN_EX}'reveal'{Style.RESET_ALL} for a letter ({reveal_cost} {heart_word})")  

      prompt_text = "\nEnter a letter or the full word"
      if options_hint:
         prompt_text += f" (or type {' / '.join(options_hint)})"
      prompt_text += ": "


      guess = " ".join(input(prompt_text).strip().lower().split())

      if not guess:
         message = f"{Fore.YELLOW}Please enter  a letter, a full word, or a command."
         continue

      if guess == "clue":
         if clues_remaining > 0 and available_clues:
            if lives_left <= 1:
               message = f"{Fore.RED}Not enough lives! You need at least 2 ♥ to unlock a clue."
            else:
               unlocked_clues.append(available_clues.pop(0))
               clues_remaining -= 1
               wrong_guesses += 1
               message = f"{Fore.CYAN}New clue unlocked! (Cost 1 ♥)"
         elif not available_clues:
            message = f"{Fore.YELLOW}No more clues exist for this word!"
         else:
            message = f"{Fore.RED}You have no extra clues left in {active_mode} mode!"
         continue

      if guess == "reveal":
         unrevealed_indices = [i for i,ch in enumerate(hint) if ch == "_"]
         if not unrevealed_indices:
            message = f"{Fore.YELLOW}All letters are already revealed!"
         elif lives_left <= reveal_cost:
            message = f"{Fore.RED}Not enough lives! You need at least {reveal_cost + 1} ♥ to survive a reveal."
         else:
            target_letter = answer[random.choice(unrevealed_indices)]
            for i, ch in enumerate(answer):
               if ch == target_letter:
                  hint[i] = target_letter
            guessed_letters.add(target_letter)

            wrong_guesses += reveal_cost
            spent = reveal_cost
            reveal_cost += 1

            #check if the revealed letter won the game
            if "_" not in hint:
               clear_screen()
               display_hearts(max_lives - wrong_guesses, max_lives)
               display_man(wrong_guesses, max_lives)
               display_answer(answer)
               print(f"\n{Fore.GREEN}{Style.BRIGHT}🎉 YOU WON! 🎉")
               play_sound("win")
               is_daily = forced_entry is not None
               xp = calculate_xp(True, wrong_guesses, max_lives, active_mode, is_daily=(forced_entry is not None))
               unlocked = record_game(True, xp, wrong_guesses=wrong_guesses, mode_name=active_mode, is_daily=is_daily)
               print(f"{Fore.LIGHTYELLOW_EX}+{xp} XP earned!{Style.RESET_ALL}")
               for ach in unlocked:
                  print(f"{Fore.MAGENTA}{Style.BRIGHT}🏆 Achievement Unlocked: {ach['name']} — {ach['desc']}{Style.RESET_ALL}")
               input("\nPress Enter to return to menu...")
               return True

            message = (
               f"{Fore.LIGHTGREEN_EX}Revealed '{target_letter.upper()}' "
               f"(cost {spent} ♥ — next reveal costs {reveal_cost} ♥)."
            )
         continue


      if len(guess) > 1:
         if not all(ch.isalpha() or ch in (" ", "-", "'") for ch in guess):
            message = f"{Fore.RED}Invalid input. Enter a single letter or the full word"
            continue

         if guess == answer:
            clear_screen()
            display_hearts(max_lives - wrong_guesses, max_lives)
            display_man(wrong_guesses, max_lives)
            display_answer(answer)
            print(f"\n{Fore.GREEN}{Style.BRIGHT}🎉 YOU WON! 🎉")
            play_sound("win")
            is_daily = forced_entry is not None
            xp = calculate_xp(True, wrong_guesses, max_lives, active_mode, is_daily=(forced_entry is not None))
            unlocked = record_game(True, xp, wrong_guesses=wrong_guesses, mode_name=active_mode, is_daily=is_daily)
            print(f"{Fore.LIGHTYELLOW_EX}+{xp} XP earned!{Style.RESET_ALL}")
            for ach in unlocked:
               print(f"{Fore.MAGENTA}{Style.BRIGHT}🏆 Achievement Unlocked: {ach['name']} — {ach['desc']}{Style.RESET_ALL}")
            input("\nPress Enter to return to menu...")
            return True
         else:
            if guess in wrong_word_guesses:
               message= f"{Fore.YELLOW}You already tried '{guess.upper()}' and it wasn't the word."
               continue
            wrong_word_guesses.add(guess)
            wrong_guesses += 1
            play_sound("wrong")
            if wrong_guesses >= max_lives:
               clear_screen()
               display_hearts(0, max_lives)
               display_man(max_lives, max_lives)
               display_answer(answer)
               print(f"\n{Fore.RED}{Style.BRIGHT}💀 YOU LOST! 💀")
               play_sound("lose")
               is_daily = forced_entry is not None
               xp = calculate_xp(False, max_lives, max_lives, active_mode, is_daily=is_daily)
               unlocked = record_game(False, xp, wrong_guesses=max_lives, mode_name=active_mode, is_daily=is_daily)
               print(f"{Fore.LIGHTBLACK_EX}+{xp} XP (participation){Style.RESET_ALL}")
               for ach in unlocked:
                  print(f"{Fore.MAGENTA}{Style.BRIGHT}🏆 Achievement Unlocked: {ach['name']} — {ach['desc']}{Style.RESET_ALL}")
               input("\nPress Enter to return to menu...")
               return False

            message = f"{Fore.RED}'{guess.upper()}' is not the word! (-1 ♥)"
            continue

      if len(guess) != 1 or not guess.isalpha():
         message = f"{Fore.RED}Invalid input. Please enter a single letter or the full word."
         continue

      if guess in guessed_letters:
         message = f"{Fore.YELLOW}'{guess.upper()}' was already guessed."
         continue

      guessed_letters.add(guess)

      if guess in answer:
         play_sound("correct")
         for i in range(len(answer)):
            if answer[i] == guess:
               hint[i] = guess

      else:
         play_sound("wrong")
         wrong_guesses += 1

      if "_" not in hint:
         clear_screen()
         display_hearts(max_lives - wrong_guesses, max_lives)
         display_man(wrong_guesses, max_lives)
         display_answer(answer)
         print(f"\n{Fore.GREEN}{Style.BRIGHT}🎉 YOU WON! 🎉")
         play_sound("win")
         is_daily = forced_entry is not None
         xp = calculate_xp(True, wrong_guesses, max_lives, active_mode, is_daily=(forced_entry is not None))
         unlocked = record_game(True, xp, wrong_guesses=wrong_guesses, mode_name=active_mode, is_daily=is_daily)
         print(f"{Fore.LIGHTYELLOW_EX}+{xp} XP earned!{Style.RESET_ALL}")
         for ach in unlocked:
            print(f"{Fore.MAGENTA}{Style.BRIGHT}🏆 Achievement Unlocked: {ach['name']} — {ach['desc']}{Style.RESET_ALL}")
         input("\nPress Enter to return to menu...")
         return True

      elif wrong_guesses >= max_lives:
         clear_screen()
         display_hearts(0, max_lives)
         display_man(max_lives, max_lives)
         display_answer(answer)
         print(f"\n{Fore.RED}{Style.BRIGHT}💀 YOU LOST! 💀")
         play_sound("lose")
         is_daily = forced_entry is not None
         xp = calculate_xp(False, max_lives, max_lives, active_mode, is_daily=is_daily)
         unlocked = record_game(False, xp, wrong_guesses=max_lives, mode_name=active_mode, is_daily=is_daily)
         print(f"{Fore.LIGHTBLACK_EX}+{xp} XP (participation){Style.RESET_ALL}")
         for ach in unlocked:
            print(f"{Fore.MAGENTA}{Style.BRIGHT}🏆 Achievement Unlocked: {ach['name']} — {ach['desc']}{Style.RESET_ALL}")
         input("\nPress Enter to return to menu...")
         return False


def get_daily_entry():
   pool = BASE_WORDS if BASE_WORDS else words
   seed = date.today().toordinal()
   rng = random.Random(seed)
   return rng.choice(pool)

def load_daily_status():
   today_key = date.today().isoformat()
   if not os.path.exists(DAILY_FILE):
      return {"date": today_key, "completed":False, "won":None}
   try:
      with open(DAILY_FILE, "r", encoding="utf-8") as f:
         data = json.load(f)
      if not isinstance(data, dict) or data.get("date") != today_key:
         return {"date": today_key, "completed":False, "won":None}
      return data
   except(OSError, json.JSONDecodeError):
      return {"date": today_key, "completed":False, "won":None}

def save_daily_status(won: bool):
   payload = {
      "date": date.today().isoformat(),
      "completed": True,
      "won": won,
   }
   with open(DAILY_FILE, "w", encoding="utf-8") as f:
      json.dump(payload, f,indent=4)
      
def daily_challenge():
   clear_screen()
   pool = BASE_WORDS if BASE_WORDS else words
   if not pool:
      print(f"{Fore.RED}No words available for Daily Challenge")
      input("\nPress Enter to return to menu...")
      return

   status = load_daily_status()
   entry = get_daily_entry()

   if status.get("completed"):
      outcome = "WON" if status.get("won") else "LOST"
      color = Fore.GREEN if status.get("won") else Fore.RED
      print(Fore.CYAN + "╔══════════════════════════════════════════╗")
      print(Fore.CYAN + "║" + Fore.WHITE + "             DAILY CHALLENGE              ".center(42) + Fore.CYAN + "║")
      print(Fore.CYAN + "╠══════════════════════════════════════════╣")
      print(f"{Fore.CYAN}║  Date   : {Fore.YELLOW}{date.today().isoformat():<31}{Fore.CYAN}║")
      print(f"{Fore.CYAN}║  Status : {color}{outcome:<31}{Fore.CYAN}║")
      print(f"{Fore.CYAN}║  Word   : {Fore.GREEN}{entry['word'].upper():<31}{Fore.CYAN}║")
      print(Fore.CYAN + "╚══════════════════════════════════════════╝")
      input("\nAlready completed today. Press Enter to return to menu...")
      return

   won = play_game(forced_entry=entry, mode_name="Normal")
   save_daily_status(won)


def show_achievements():
   clear_screen()
   stats = load_stats()
   unlocked_ids = set(stats.get("achievements", []))
   total = len(ACHIEVEMENTS)
   unlocked_count = len(unlocked_ids)
   width = 58

   print(Fore.CYAN + "╔" + "═" * width + "╗")
   print(Fore.CYAN + "║" + Fore.WHITE + f"ACHIEVEMENTS ({unlocked_count}/{total})".center(width) + Fore.CYAN + "║")
   print(Fore.CYAN + "╠" + "═" * width + "╣")

   for ach in ACHIEVEMENTS:
      if ach["id"] in unlocked_ids:
         status_icon = f"{Fore.GREEN}✔"
         name_color = Fore.GREEN + Style.BRIGHT
      else:
         status_icon = f"{Fore.LIGHTBLACK_EX}✖"
         name_color = Fore.LIGHTBLACK_EX

      line = f"{ach['name']} - {ach['desc']}"
      print(f"{Fore.CYAN}║  {status_icon} {name_color}{line:<54}{Fore.CYAN}║")

   print(Fore.CYAN + "╚" + "═" * width + "╝")
   input("\nPress Enter to return to menu...")

def show_stats():
   clear_screen()
   stats = load_stats()
   win_rate = (stats["won"] / stats["played"] * 100) if stats["played"] > 0 else 0.0

   level, xp_in_lvl, xp_needed = get_level_info(stats["xp"])

   print(Fore.CYAN + "╔══════════════════════════════════════════╗")
   print(Fore.CYAN + "║" + Fore.WHITE + "              PLAYER STATISTICS           ".center(42) + Fore.CYAN + "║")
   print(Fore.CYAN + "╠══════════════════════════════════════════╣")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Games Played   : {Fore.YELLOW}{stats['played']:<23}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Games Won      : {Fore.GREEN}{stats['won']:<23}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Games Lost     : {Fore.RED}{stats['lost']:<23}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Win Percentage : {Fore.LIGHTCYAN_EX}{win_rate:>5.1f}%{' ' * 17}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Current Streak : {Fore.MAGENTA}{stats['current_streak']:<23}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Best Streak    : {Fore.LIGHTYELLOW_EX}{stats['best_streak']:<23}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Total XP       : {Fore.LIGHTGREEN_EX}{stats['xp']:<23}{Fore.CYAN}║")
   print(f"{Fore.CYAN}║  {Fore.WHITE}Level          : {Fore.LIGHTCYAN_EX}{f'{level} ({xp_in_lvl}/{xp_needed})':<23}{Fore.CYAN}║")
   print(Fore.CYAN + "╚══════════════════════════════════════════╝")


   input("\nPress Enter to return to menu...")

def sound_settings():
   global sound_enabled
   selected = 0
   status_msg = f""
   print('\033[?25l', end="")
   try:
      while True:
         clear_screen()
         state_text = f"{Fore.GREEN}ON" if sound_enabled else f"{Fore.RED}OFF"
         menu_items = [
            f"Toggle Sound (Currently: {'ON' if sound_enabled else 'OFF' })",
            "Test Audio Beep",
            "Back to Main Menu",
         ]

         print(Fore.CYAN + "╔══════════════════════════════════════════╗")
         print(Fore.CYAN + "║" + Fore.WHITE + "               SOUND SETTINGS             ".center(42) + Fore.CYAN + "║")
         print(Fore.CYAN + "╠══════════════════════════════════════════╣")
         print(f"{Fore.CYAN}║  {Fore.WHITE}Audio Status: {state_text}{' ' * (23 if sound_enabled else 22)}{Fore.CYAN}║")
         print(Fore.CYAN + "╠══════════════════════════════════════════╣")

         for idx, item in enumerate(menu_items):
            prefix = " ▶ " if idx == selected else "   "
            color = (Fore.LIGHTCYAN_EX + Style.BRIGHT) if idx == selected else Fore.WHITE
            print(f"{Fore.CYAN}║ {color}{prefix}{item:<37} {Fore.CYAN}║")

         print(Fore.CYAN + "╠══════════════════════════════════════════╣")
         print(Fore.CYAN + "║" + Fore.LIGHTBLACK_EX + "      Use ↑ / ↓ Arrow Keys + Enter        ".center(42) + Fore.CYAN + "║")
         print(Fore.CYAN + "╚══════════════════════════════════════════╝")

         if status_msg:
            print(f"\n {status_msg}")
            status_msg = ""

         key = get_key()
         if key == 'UP':
            selected = (selected - 1) % len(menu_items)
         elif key == 'DOWN':
            selected = (selected + 1) % len(menu_items)
         elif key == 'ENTER':
            if selected == 0:
               sound_enabled = not sound_enabled
               if sound_enabled:
                  play_sound("correct")
                  status_msg = f"{Fore.GREEN}Sound turned ON!"
               else:
                  status_msg = f"{Fore.YELLOW}Sound turned OFF!"
            elif selected == 1:
               if sound_enabled:
                  play_sound("win")
                  status_msg = f"{Fore.CYAN}Played test beep! (Check terminal bell setting if silent)"
               else:
                  status_msg = f"{Fore.RED}Sound is OFF! Turn it ON first to test."
            elif selected == 2:
               break
   finally:
      print('\033[?25h', end='')

def show_title():
   selected = 0
   color_shift = 0.0
   first_draw = True

   clear_screen()
   print('\033[?25l', end='')

   try:
      while True:
         options = [
            ('Play Game', Fore.GREEN, play_game),
            ('Daily Challenge', Fore.LIGHTYELLOW_EX, daily_challenge),
            ('Mode', Fore.LIGHTCYAN_EX, select_mode),
            ('Achievements', Fore.MAGENTA, show_achievements),
            ('Stats', Fore.BLUE, show_stats),
            ('Sound', Fore.WHITE, sound_settings),
            ('Upload Word Pack', Fore.LIGHTGREEN_EX, upload_word_pack),
            ('Quit', Fore.RED, None),
         ]
         clear_screen()
         width = 58

         print(Fore.CYAN + "╔" + "═" * width + "╗")
         print(Fore.CYAN + "║" + " " * width + "║")

         title = [
            r"  _   _    _    _   _  ____ __  __    _    _   _ ",
            r" | | | |  / \  | \ | |/ ___|  \/  |  / \  | \ | |",
            r" | |_| | / _ \ |  \| | |  _| |\/| | / _ \ |  \| |",
            r" |  _  |/ ___ \| |\  | |_| | |  | |/ ___ \| |\  |",
            r" |_| |_/_/   \_\_| \_|\____|_|  |_/_/   \_\_| \_|",
         ]

         for i, line in enumerate(title):
            padded_line = line.center(width)
            grad_line = get_gradient_text(
               padded_line, shift=color_shift + (i * 0.06), scale=0.7
            )
            print(f"{Fore.CYAN}║{Style.RESET_ALL}{grad_line}{Fore.CYAN}║")
            if first_draw:
               time.sleep(0.08)


         print(Fore.CYAN + "║" + " " * width + "║")

         subtitle = "TERMINAL EDITION  •  SWAROOP HANGMAN".center(width)
         print(
            f"{Fore.CYAN}║{Style.RESET_ALL}{get_gradient_text(subtitle, shift=0.2, scale=0.8)}{Fore.CYAN}║"
         )

         print(Fore.CYAN + "║" + " " * width + "║")
         print(Fore.CYAN + "╠" + "═" * width + "╣")
         print(Fore.CYAN + "║" + " " * width + "║")

         for idx, (label, color, _) in enumerate(options):
            if idx == selected:
               plain_text = f"   ▶  {label}"
               styled_text = (
                  f'   {color}{Style.BRIGHT}▶  '
                  f'{get_gradient_text(label, shift=color_shift, scale=0.5)}{Style.RESET_ALL}' 
               )

            else:
               plain_text = f"      {label}"
               styled_text = f"      {color}{label}{Style.RESET_ALL}"

            padding = ' ' * (width - len(plain_text))
            print(f"{Fore.CYAN}║{Style.RESET_ALL}{styled_text}{padding}{Fore.CYAN}║")

         print(Fore.CYAN + '║' + ' ' * width + '║')
         footer = "Use ↑ / ↓ Arrow Keys + Enter".center(width)
         print(
               f'{Fore.CYAN}║{Fore.LIGHTBLACK_EX}{footer}{Fore.CYAN}║'
            )
         print(Fore.CYAN + '╚' + '═' * width + '╝')

         first_draw = False
         key = get_key()

         if key == 'UP':
            selected = (selected - 1) % len(options)
            color_shift += 0.08

         elif key == 'DOWN':
            selected = (selected + 1) % len(options)
            color_shift += 0.08

         elif key == 'ENTER':
            action = options[selected][2]
               
            if action is None:
               print('\033[?25h', end='')
               clear_screen()
               sys.exit()
            else:
               print('\033[?25h', end='')
               action()
               clear_screen()
               print('\033[?25l', end='')
               first_draw = True

   finally:
         print("\033[?25h", end='')




if __name__ == "__main__":
   load_custom_words()
   try:
      show_title()
   except KeyboardInterrupt:
      print("\033[?25h", end="")
      clear_screen()
      print("Goodbye!")