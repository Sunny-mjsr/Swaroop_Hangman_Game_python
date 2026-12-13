import os
#future note for me check that the while loop ends and write about telling the usrs to enable terminal output in readme

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')


#HANGMAN GAME

import random

words = ("apple", "orange", "banana", "cococnut","pineapple")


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
    
def main():
   clear_screen()
   answer = random.choice(words)
   hint = ["_"] * len(answer)
   wrong_guesses = 0
   guessed_letters = set()
   is_running = True

   while is_running:
      display_man(wrong_guesses)
      display_hint(hint)
      print(answer)

      guess = input("Enter a letter: ").lower()

if __name__ == "__main__":
   main()