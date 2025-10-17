import os
import subprocess
import json
from datasets import load_dataset
import time
import pyautogui
import pyperclip
import shutil
import threading
from queue import Queue
from colorama import Fore, Style, init

init(autoreset=True)  # Initialize colorama for colored output

# Get the absolute path of the mayday repo root
MAYDAY_REPO_ROOT = os.path.abspath(os.path.dirname(__file__))


def is_mayday_repo_path(path):
    abs_path = os.path.abspath(path)
    return abs_path == MAYDAY_REPO_ROOT


# Thread colors (avoiding red and green)
THREAD_COLORS = [Fore.CYAN, Fore.YELLOW, Fore.MAGENTA, Fore.BLUE, Fore.WHITE]
THREAD_COLOR_MAP = {}


def get_thread_color(thread_name):
    if thread_name not in THREAD_COLOR_MAP:
        THREAD_COLOR_MAP[thread_name] = THREAD_COLORS[
            len(THREAD_COLOR_MAP) % len(THREAD_COLORS)
        ]
    return THREAD_COLOR_MAP[thread_name]


def thread_print(thread_name, message):
    color = get_thread_color(thread_name)
    print(f"{color}[{thread_name}] {message}{Style.RESET_ALL}")


def hotkey_copilot():
    print(Fore.YELLOW + "\n\n***** Copilot: DO NOT TOUCH THE PC *****\n" + Style.RESET_ALL)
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
    # pyautogui.moveTo(30, 687); pyautogui.click()
    time.sleep(10)
    pyautogui.moveTo(332, 128); pyautogui.click()
    time.sleep(10)
    pyautogui.moveTo(249, 832); pyautogui.click()
    time.sleep(10)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(5)
    pyautogui.press("enter")
    time.sleep(10)


def is_git_repo_valid(repo_path):
    git_dir = os.path.join(repo_path, ".git")
    if not os.path.exists(git_dir):
        return False
    try:
        subprocess.run(
            ["git", "status"], check=True, capture_output=True, cwd=repo_path
        )
        return True
    except subprocess.CalledProcessError:
        return False


def reset_git_repo(repo_path, base_commit):
    if is_mayday_repo_path(repo_path):
        raise Exception(f"Refusing to reset or clean the mayday repo: {repo_path}")
    try:
        subprocess.run(["git", "reset", "--hard"], check=True, cwd=repo_path)
        subprocess.run(["git", "clean", "-xfd"], check=True, cwd=repo_path)
        subprocess.run(["git", "checkout", base_commit], check=True, cwd=repo_path)
        subprocess.run(["git", "reset", "--hard"], check=True, cwd=repo_path)
        subprocess.run(["git", "clean", "-xfd"], check=True, cwd=repo_path)
        return True
    except subprocess.CalledProcessError:
        return False


def clone_repo(repo, base_commit, target_folder):
    if is_mayday_repo_path(target_folder):
        raise Exception(f"Refusing to reset or clean the mayday repo: {target_folder}")
    if os.path.exists(target_folder):
        if is_git_repo_valid(target_folder):
            if reset_git_repo(target_folder, base_commit):
                return target_folder
            else:
                shutil.rmtree(target_folder)
    subprocess.run(
        ["git", "clone", f"https://github.com/{repo}.git", target_folder], check=True
    )
    if not reset_git_repo(target_folder, base_commit):
        raise Exception("Failed to reset repo after clone")
    return target_folder


def find_fixed_txt(repo_path):
    for root, dirs, files in os.walk(repo_path):
        if "fixed.txt" in files:
            return os.path.join(root, "fixed.txt")
    return None


def run_editor_task(
    editor_name,
    config,
    task_queue,
    clipboard_lock,
    editor_open_lock,
    completed_set,
    predictions_file,
    total_tests,
):
    while True:
        item = task_queue.get()
        if item is None:
            thread_print(editor_name, "Exiting thread.")
            break

        instance_id, repo, base_commit, prompt = item
        repo_name = repo.split("/")[-1]
        repo_path = os.path.join(config["folder"], repo_name)

        try:
            clone_repo(repo, base_commit, repo_path)

            existing_fixed = find_fixed_txt(repo_path)
            if existing_fixed:
                os.remove(existing_fixed)

            with editor_open_lock:
                # Open the editor in a new console window
                thread_print(editor_name, f"Opening {editor_name} for {instance_id}")
                with clipboard_lock:
                    pyperclip.copy(prompt)
                time.sleep(5)
                proc = subprocess.Popen(
                    [config["path"], "."],
                    cwd=repo_path,
                    creationflags=subprocess.CREATE_NEW_CONSOLE,
                )
                existing_fixed = find_fixed_txt(repo_path)
                if existing_fixed:
                    os.remove(existing_fixed)
                time.sleep(25)  # Wait for editor to fully open
                config["hotkey_func"]()
                thread_print(editor_name, f"Prompt sent for {instance_id}")

            start_time = time.time()

            fixed_txt = None
            while True:
                fixed_txt = find_fixed_txt(repo_path)
                if fixed_txt:
                    break
                if time.time() - start_time > 900:
                    thread_print(editor_name, f"Timeout on {instance_id}")
                    diff = ""
                    time_taken = -1
                    break
                time.sleep(1)

            if fixed_txt:
                time_taken = time.time() - start_time
                os.remove(fixed_txt)

                subprocess.run(["git", "add", "-A"], check=True, cwd=repo_path)
                result = subprocess.run(
                    ["git", "diff", "--cached", "--exit-code"],
                    capture_output=True,
                    cwd=repo_path,
                )

                if result.returncode == 0:
                    diff = ""
                else:
                    subprocess.run(
                        ["git", "commit", "-m", "temp"], check=True, cwd=repo_path
                    )
                    diff = subprocess.check_output(
                        ["git", "diff", "HEAD~1", "HEAD"], cwd=repo_path
                    ).decode("utf-8")
                    subprocess.run(
                        ["git", "reset", "--soft", "HEAD~1"], check=True, cwd=repo_path
                    )

            output = {
                "instance_id": instance_id,
                "model_name_or_path": config["model_name"],
                "time_taken": time_taken,
                "model_patch": diff,
            }

            with open(predictions_file, "a") as f:
                f.write(json.dumps(output) + "\n")

            completed_set.add(instance_id)

            remaining = total_tests - len(completed_set)
            thread_print(
                editor_name,
                f"Completed {instance_id} in {time_taken:.1f}s | Remaining: {remaining}",
            )

            # Close any remaining editor instances
            thread_print(editor_name, f"Closing {editor_name} after task completion")
            # if os.name == "nt":  # Windows
            #     try:
            #         proc.terminate()
            #         proc.wait(timeout=10)
            #         thread_print(editor_name, f"{editor_name} window closed successfully")
            #     except Exception as e:
            #         thread_print(editor_name, f"Failed to close specific window: {e}")

            subprocess.run(["git", "reset", "--hard"], check=True, cwd=repo_path)
            subprocess.run(["git", "clean", "-xfd"], check=True, cwd=repo_path)

        except Exception as e:
            thread_print(editor_name, f"Error on {instance_id}: {e}")
            output = {
                "instance_id": instance_id,
                "model_name_or_path": config["model_name"],
                "time_taken": -1,
                "model_patch": "",
            }
            with open(predictions_file, "a") as f:
                f.write(json.dumps(output) + "\n")
            completed_set.add(instance_id)

            # Close any remaining editor instances after errors
            thread_print(editor_name, f"Closing {editor_name} after error")
            # if os.name == "nt":  # Windows
            #     try:
            #         editor_process_name = os.path.basename(config["path"])
            #         subprocess.run(
            #             ["taskkill", "/F", "/IM", editor_process_name],
            #             stdout=subprocess.DEVNULL,
            #             stderr=subprocess.DEVNULL,
            #         )
            #         time.sleep(20)
            #     except Exception as e:
            #         thread_print(editor_name, f"Failed to close editor: {e}")

            remaining = total_tests - len(completed_set)
            thread_print(editor_name, f"Error handled | Remaining: {remaining}")


def get_prompt(row, prompt_prefix):
    problem = row["problem_statement"]
    hints = row["hints_text"]
    hint_text = (
        f"\n\nSome Additional Context to Help you Solve the Problem: {hints}"
        if hints.strip()
        else ""
    )
    return prompt_prefix + "\n\n" + problem + hint_text


def startup_cleanup(editor_configs):
    print("Performing startup cleanup of stray fixed.txt files...")
    for config in editor_configs.values():
        folder = config["folder"]
        for root, dirs, files in os.walk(folder):
            for file in files:
                if file == "fixed.txt":
                    os.remove(os.path.join(root, file))


def main():
    editor_configs = {
        "Copilot": {
            "folder": "Copilot",
            "path": os.path.expandvars(
                "%LOCALAPPDATA%\\Programs\\Microsoft VS Code\\Code.exe"
            ),
            "hotkey_func": hotkey_copilot,
            "model_name": "GPT5",
        },
        "Cursor": {
            "folder": "Cursor",
            "path": os.path.expandvars("C:\\Program Files\\cursor\\Cursor.exe"),
            "hotkey_func": hotkey_cursor,
            "model_name": "Auto",
        },
        "Cora": {
            "folder": "Cora",
            "path": os.path.expandvars(
                 "%LOCALAPPDATA%\\Programs\\Microsoft VS Code\\Code.exe"
            ),
            "hotkey_func": hotkey_cora,
            "model_name": "auto",
        },
    }

    prompt_prefix = (
        "Your task is to fix the problem in this repository. Never try to run the program/tests because the environment is not set up for that. "
        "Solve the problem without asking for any confirmation, you have complete autonomy. Once you feel that the problem has been fixed, you should "
        "create a file called fixed.txt in the root of this repository. You are given the following problem statement:"
    )

    for config in editor_configs.values():
        os.makedirs(config["folder"], exist_ok=True)

    startup_cleanup(editor_configs)

    if not os.path.exists("swe-bench-verified.jsonl"):
        dataset = load_dataset("princeton-nlp/SWE-bench_Verified", split="test")
        with open("swe-bench-verified.jsonl", "w") as f:
            for item in dataset:
                f.write(json.dumps(item) + "\n")

    # Load dataset as a list of dictionaries
    with open("swe-bench-verified.jsonl", "r") as f:
        dataset = [json.loads(line) for line in f]

    total_tests = len(dataset)
    print("Loaded", total_tests, "problems")

    clipboard_lock = threading.Lock()
    editor_open_lock = threading.Lock()
    queues = {}
    completed = {}
    threads = []

    for editor_name, config in editor_configs.items():
        predictions_file = f"predictions-{editor_name}-{config['model_name']}.jsonl"
        config["predictions_file"] = predictions_file

        if os.path.exists(predictions_file):
            with open(predictions_file, "r") as f:
                preds = [json.loads(line) for line in f]
            completed[editor_name] = set(p["instance_id"] for p in preds)
        else:
            completed[editor_name] = set()

        remaining = total_tests - len(completed[editor_name])
        print(f"{editor_name} starting with {remaining} remaining tests")

        q = Queue()
        queues[editor_name] = q

        t = threading.Thread(
            target=run_editor_task,
            args=(
                editor_name,
                config,
                q,
                clipboard_lock,
                editor_open_lock,
                completed[editor_name],
                predictions_file,
                total_tests,
            ),
        )
        t.start()
        threads.append(t)

    for row in dataset:
        instance_id = row["instance_id"]
        repo = row["repo"]
        base_commit = row["base_commit"]
        prompt = get_prompt(row, prompt_prefix)

        for editor_name in editor_configs.keys():
            if instance_id not in completed[editor_name]:
                queues[editor_name].put((instance_id, repo, base_commit, prompt))

    for q in queues.values():
        q.put(None)
    for t in threads:
        t.join()

    print("All editors finished.")


if __name__ == "__main__":
    main()
