import os
#future note for me check that the while loop ends and write about telling the usrs to enable terminal output in readme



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


def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


def get_key():
   if os.name == 'nt':
      ch = msvcrt.getch()
      while msvcrt.kbhit():
         if ch in (b'\x00', b'\xe0'):
            break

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

      

def display_man(wrong_guesses):
   print("=================")
   for line in hangman_art[wrong_guesses]:
        print(line)
   print("=================")

def display_hint(hint):
   print(" ".join(hint))

def display_answer(answer):
   print(" ".join(answer))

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
   answer = random.choice(words).lower()
   hint = ["_"] * len(answer)
   wrong_guesses = 0
   guessed_letters = set()
   is_running = True

   while is_running:
      display_man(wrong_guesses)
      display_hint(hint)
      guess = input('\nEnter a letter: ').lower()

      if len(guess) != 1 or not guess.isalpha():
         print("Invalid Input")
         input("Press Enter to continue...")
         clear_screen()
         continue

      if guess in guessed_letters:
         print(f"{guess} is already guessed")
         input("Press Enter to continue...")
         clear_screen()
         continue

      guessed_letters.add(guess)

      if guess in answer:
         for i in range(len(answer)):
            if answer[i] == guess:
               clear_screen()
               hint[i] = guess

      else:
         wrong_guesses += 1
         clear_screen()

      if "_" not in hint:
         display_man(wrong_guesses)
         display_answer(answer)
         print("YOU WON !")
         is_running = False

      elif wrong_guesses >= len(hangman_art) - 1:
         clear_screen()
         display_man(wrong_guesses)
         display_answer(answer)
         print("YOU Lose !")
         is_running = False

def daily_challenge():
   pass

def select_mode():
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