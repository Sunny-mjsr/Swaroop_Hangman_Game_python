import os
#alphabets and able to put entire word also

#HANGMAN GAME
from wordslist import words
import colorama
import time
from colorama import Fore, init, Back, Style
import random
import sys

#Cross platform
if os.name == 'nt':
   import msvcrt
else:
   import termios
   import tty

init(autoreset=True)

current_mode = "Normal"


MODES = {
   "Normal": {"lives": 6, "extra_clues": 3, "color": Fore.GREEN},
   "Medium": {"lives": 5, "extra_clues": 2, "color": Fore.YELLOW},
   "Hard": {"lives": 4, "extra_clues": 1, "color": Fore.LIGHTRED_EX},
   "Hardcore": {"lives": 3, "extra_clues": 0, "color": Fore.RED},
}

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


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
         ch = sys.stdin.read(1)
         if ch == '\x1b':
            ch2 = sys.stdin.read(2)
            if ch2 == '[A':
               return 'UP'
            elif ch2 == '[B':
               return 'DOWN'
         elif ch in ('\r','\n'):
            return 'ENTER'
         return None
      finally:
         termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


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
   hearts = (Fore.RED + "♥ " * lives_left) + (Fore.LIGHTBLACK_EX + "♡ " * (max_lives - lives_left))
   print(f"Lives: {hearts}")

def display_hint(hint):
   print("\nWord: " + Fore.LIGHTYELLOW_EX + " ".join(hint))

def display_answer(answer):
   print("\nWord: " + Fore.GREEN + " ".join(answer))

def display_alphabet_bar(guessed_letters, answer):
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


#Placeholders for now
def play_game():
   clear_screen()
   mode_config = MODES[current_mode]
   max_lives = mode_config["lives"]
   clues_remaining = mode_config["extra_clues"]

   entry = random.choice(words)
   answer = entry["word"].lower()
   description = entry["description"]
   available_clues = list(entry["clues"])
   random.shuffle(available_clues)

   unlocked_clues = []
   if available_clues:
      unlocked_clues.append(available_clues.pop(0))


   hint = [" " if ch == " " else "_" for ch in answer]
   wrong_guesses = 0
   reveal_cost = 1
   guessed_letters = set()
   message = ""

   while True:
      clear_screen()
      lives_left = max_lives - wrong_guesses

      #header info
     
      print(
         f"Mode: {mode_config['color']}{current_mode}{Style.RESET_ALL} | "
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

      display_alphabet_bar(guessed_letters, answer)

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


      guess = input(prompt_text).strip().lower()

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
            message = f"{Fore.RED}You have no extra clues left in {current_mode} mode!"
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
               input("\nPress Enter to return to menu...")
               break

            message = (
               f"{Fore.LIGHTGREEN_EX}Revealed '{target_letter.upper()}' "
               f"(cost {spent} ♥ — next reveal costs {reveal_cost} ♥)."
            )
         continue


      if len(guess) > 1:
         if not all(ch.isalpha() or ch == " " for ch in guess):
            message = f"{Fore.RED}Invalid input.Enter a single letter or the full word"
            continue

         if guess == answer:
            clear_screen()
            display_hearts(max_lives - wrong_guesses, max_lives)
            display_man(wrong_guesses, max_lives)
            display_answer(answer)
            print(f"\n{Fore.GREEN}{Style.BRIGHT}🎉 YOU WON! 🎉")
            input("\nPress Enter to return to menu...")
            break
         else:
            wrong_guesses += 1
            if wrong_guesses >= max_lives:
               clear_screen()
               display_hearts(0, max_lives)
               display_man(max_lives, max_lives)
               display_answer(answer)
               print(f"\n{Fore.RED}{Style.BRIGHT}💀 YOU LOST! 💀")
               input("\nPress Enter to return to menu...")
               break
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
         for i in range(len(answer)):
            if answer[i] == guess:
               hint[i] = guess

      else:
         wrong_guesses += 1

      if "_" not in hint:
         clear_screen()
         display_hearts(max_lives - wrong_guesses, max_lives)
         display_man(wrong_guesses, max_lives)
         display_answer(answer)
         print(f"\n{Fore.GREEN}{Style.BRIGHT}🎉 YOU WON! 🎉")
         input("\nPress Enter to return to menu...")
         break

      elif wrong_guesses >= max_lives:
         clear_screen()
         display_hearts(0, max_lives)
         display_man(max_lives, max_lives)
         display_answer(answer)
         print(f"\n{Fore.RED}{Style.BRIGHT}💀 YOU LOST! 💀")
         input("\nPress Enter to return to menu...")
         break

      
def daily_challenge():
   pass


def show_achievements():
   pass

def show_leaderboard():
   pass

def show_stats():
   pass

def toggle_sound():
   pass

def upload_word_pack():
   pass


def show_title():
   selected = 0
   color_shift = 0.0
   first_draw = True

   options = [
      ('Play Game', Fore.GREEN, play_game),
      ('Daily Challenge', Fore.LIGHTYELLOW_EX, daily_challenge),
      ('Mode', Fore.LIGHTCYAN_EX, select_mode),
      ('Achievements', Fore.MAGENTA, show_achievements),
      ('Leaderboard', Fore.YELLOW, show_leaderboard),
      ('Stats', Fore.BLUE, show_stats),
      ('Sound', Fore.WHITE, toggle_sound),
      ('Upload Word Pack', Fore.LIGHTGREEN_EX, upload_word_pack),
      ('Quit', Fore.RED, None),
   ]

   clear_screen()
   print('\033[?25l', end='')

   try:
      while True:
         print('\033[2J\033[H', end='')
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
   show_title()