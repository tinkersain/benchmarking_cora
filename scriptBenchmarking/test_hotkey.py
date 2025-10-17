import time
import pyautogui
from colorama import Fore, Style

def hotkey_copilot():
    print(Fore.YELLOW + "\n\n***** VS Code: DO NOT TOUCH THE PC *****\n" + Style.RESET_ALL)
    time.sleep(4)
    for _ in range(10):
        pyautogui.hotkey("ctrl", "w")
    time.sleep(1)
    pyautogui.hotkey("ctrl", "shift", "i")
    time.sleep(1)
    pyautogui.hotkey("ctrl", "l")
    time.sleep(1)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.5)
    pyautogui.press("enter")
    time.sleep(1)

def hotkey_cursor():
    print(Fore.YELLOW + "\n\n***** Cursor: DO NOT TOUCH THE PC *****\n" + Style.RESET_ALL)
    time.sleep(4)
    for _ in range(10):
        pyautogui.hotkey("ctrl", "w")
    time.sleep(1)
    pyautogui.hotkey("ctrl", "alt", "b")
    time.sleep(1)
    pyautogui.hotkey("ctrl", "n")
    time.sleep(1)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.5)
    pyautogui.press("enter")
    time.sleep(0.5)

def hotkey_cora():
    print(Fore.YELLOW + "\n\n***** Cora Codemate AI: DO NOT TOUCH THE PC *****\n" + Style.RESET_ALL)
    time.sleep(4)
    for _ in range(10):
        pyautogui.hotkey("ctrl", "w")
    time.sleep(1)
    pyautogui.moveTo(30, 687); pyautogui.click()
    time.sleep(8)
    pyautogui.moveTo(332, 128); pyautogui.click()
    time.sleep(8)
    pyautogui.moveTo(249, 832); pyautogui.click()
    time.sleep(8)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.5)
    pyautogui.press("enter")
    time.sleep(1)

def run_all():
    print(Fore.CYAN + "\n\n===== STARTING AUTOMATION SEQUENCE =====\n" + Style.RESET_ALL)
    # hotkey_copilot()
    # print(Fore.GREEN + "\n\n--- Copilot Done ---\n" + Style.RESET_ALL)
    # time.sleep(3)
    # hotkey_cursor()
    # print(Fore.GREEN + "\n\n--- Cursor Done ---\n" + Style.RESET_ALL)
    # time.sleep(3)
    hotkey_cora()
    print(Fore.GREEN + "\n\n--- Cora Done ---\n" + Style.RESET_ALL)
    print(Fore.CYAN + "\n\n===== ALL TASKS COMPLETED =====\n" + Style.RESET_ALL)

if __name__ == "__main__":
    run_all()
