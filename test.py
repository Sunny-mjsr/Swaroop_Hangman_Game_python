import colorama
from colorama import Fore, init, Back, Style

colorama.init(autoreset=True)
print(Fore.GREEN + "Correct guess!")
print(Style.BRIGHT + "Wrong guess!")
print(Back.CYAN + "Cyan")