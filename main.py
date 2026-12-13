import os
#future note for me check that the while loop ends and write about telling the usrs to enable terminal output in readme

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


#HANGMAN GAME
from wordslist import words
import colorama
import time
from colorama import Fore, init, Back, Style
import random

init(autoreset=True)





#dictionary of key:()
hangman_art = {0:("   ",
                  "   ",
                  "   "),
               1:(" O ",
                  "   ",
                  "   "),
               2:(" O ",
                  " |  ",
                  "   "),
               3:(" O ",
                  "/|  ",
                  "   "),
               4:(" O ",
                  "/|\\ ",
                  "   "),
               5:(" O ",
                  "/|\\ ",
                  "/  "),
               6:(" O ",
                  "/|\\ ",
                  "/ \\ ")}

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
   t = max(0.0, min(1.0,t))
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
   pass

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
   while True:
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
         print(get_gradient_text(line, shift=i * 0.06, scale=0.7))
         time.sleep(0.11)

      print(Fore.CYAN + "║" + " " * width + "║")

      subtitle = "TERMINAL EDITION  •  SWAROOP HANGMAN".center(width)
      print(
         f"{Fore.CYAN}║{Style.RESET_ALL}{get_gradient_text(subtitle, shift=0.2, scale=0.8)}{Fore.CYAN}║"
      )

      print(Fore.CYAN + "║" + " " * width + "║")
      print(Fore.CYAN + "╠" + "═" * width + "╣")
      print(Fore.CYAN + "║" + " " * width + "║")

      menu_items = [
         f" {Fore.GREEN}[1]{Style.RESET_ALL} Play Game",
         f" {Fore.LIGHTYELLOW_EX}[2]{Style.RESET_ALL} Daily Challenge",
         f" {Fore.LIGHTCYAN_EX}[3]{Style.RESET_ALL} Mode",
         f"  {Fore.MAGENTA}[4]{Style.RESET_ALL} Achievements",
         f"  {Fore.YELLOW}[5]{Style.RESET_ALL} Leaderboard",
         f"  {Fore.BLUE}[6]{Style.RESET_ALL} Stats",
         f"  {Fore.WHITE}[7]{Style.RESET_ALL} Sound",
         f"  {Fore.LIGHTGREEN_EX}[8]{Style.RESET_ALL} Upload Word Pack",
         f"  {Fore.RED}[9]{Style.RESET_ALL} Quit",
      ]

      #Visual character count for each line
      raw_lengths = [
         15,  # "  [1] Play Game"
         21,  # "  [2] Daily Challenge"
         10,  # "  [3] Mode"
         18,  # "  [4] Achievements"
         17,  # "  [5] Leaderboard"
         11,  # "  [6] Stats"
         11,  # "  [7] Sound"
         22,  # "  [8] Upload Word Pack"
         10,  # "  [9] Quit"
      ]




    
def main():
   clear_screen()
   answer = random.choice(words)
   hint = ["_"] * len(answer)
   wrong_guesses = 0
   guessed_letters = set()
   is_running = True

   while is_running:
      show_title()
      display_man(wrong_guesses)
      display_hint(hint)
      guess = input("Enter a letter: ").lower()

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

         display_answer(answer)
         print("YOU Lose !")
         is_running = False


if __name__ == "__main__":
   main()