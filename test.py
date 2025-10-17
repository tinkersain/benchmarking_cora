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
import sys
import logging
import psutil  # For process management

init(autoreset=True)  # Initialize colorama for colored output

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_modified.log'),
        logging.StreamHandler()
    ]
)

# Get the absolute path of the mayday repo root
MAYDAY_REPO_ROOT = os.path.abspath(os.path.dirname(__file__))


def kill_process_tree(pid, thread_name=""):
    """Kill a process and all its children by PID."""
    try:
        parent = psutil.Process(pid)
        children = parent.children(recursive=True)
        
        # Terminate children first
        for child in children:
            try:
                child.terminate()
            except psutil.NoSuchProcess:
                pass
        
        # Terminate parent
        try:
            parent.terminate()
        except psutil.NoSuchProcess:
            pass
        
        # Wait for termination
        gone, alive = psutil.wait_procs(children + [parent], timeout=5)
        
        # Force kill any that didn't terminate
        for p in alive:
            try:
                p.kill()
            except psutil.NoSuchProcess:
                pass
        
        if thread_name:
            print(f"[{thread_name}] Killed process tree for PID {pid}")
        return True
    except psutil.NoSuchProcess:
        if thread_name:
            print(f"[{thread_name}] Process {pid} already terminated")
        return True
    except Exception as e:
        if thread_name:
            print(f"[{thread_name}] Error killing process tree {pid}: {e}")
        return False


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
    logging.info(f"[{thread_name}] {message}")


def verify_editor_paths(editor_configs):
    """Verify that all editor executables exist at the specified paths."""
    all_valid = True
    for editor_name, config in editor_configs.items():
        editor_path = config["path"]
        if not os.path.exists(editor_path):
            print(f"{Fore.RED}ERROR: {editor_name} not found at: {editor_path}{Style.RESET_ALL}")
            logging.error(f"{editor_name} not found at: {editor_path}")
            all_valid = False
        else:
            print(f"{Fore.GREEN}✓ {editor_name} found at: {editor_path}{Style.RESET_ALL}")
            logging.info(f"{editor_name} found at: {editor_path}")
    
    if not all_valid:
        print(f"{Fore.RED}Some editors were not found. Please check the paths and try again.{Style.RESET_ALL}")
        logging.error("Some editors were not found. Exiting.")
        return False
    
    print(f"{Fore.GREEN}All editors verified successfully!{Style.RESET_ALL}")
    logging.info("All editors verified successfully!")
    return True


def validate_prediction_entry(output):
    """Validate that a prediction entry has the correct structure and no malicious content."""
    required_fields = ["instance_id", "model_name_or_path", "time_taken", "model_patch"]
    
    # Check required fields exist
    for field in required_fields:
        if field not in output:
            logging.error(f"Missing required field: {field}")
            return False
    
    # Validate instance_id format (should be alphanumeric with hyphens/underscores)
    instance_id = output["instance_id"]
    if not isinstance(instance_id, str) or not instance_id:
        logging.error(f"Invalid instance_id: {instance_id}")
        return False
    
    # Validate model_name_or_path is a string
    if not isinstance(output["model_name_or_path"], str):
        logging.error(f"Invalid model_name_or_path type: {type(output['model_name_or_path'])}")
        return False
    
    # Validate time_taken is numeric
    if not isinstance(output["time_taken"], (int, float)):
        logging.error(f"Invalid time_taken type: {type(output['time_taken'])}")
        return False
    
    # Validate model_patch is a string
    if not isinstance(output["model_patch"], str):
        logging.error(f"Invalid model_patch type: {type(output['model_patch'])}")
        return False
    
    # Check for suspiciously large patches (potential malicious content)
    if len(output["model_patch"]) > 10 * 1024 * 1024:  # 10 MB limit
        logging.error(f"Model patch suspiciously large: {len(output['model_patch'])} bytes")
        return False
    
    return True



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
    time.sleep(10)
    # pyautogui.moveTo(30, 687); pyautogui.click()
    time.sleep(5)
    pyautogui.moveTo(332, 128); pyautogui.click()
    time.sleep(1)
    pyautogui.moveTo(249, 832); pyautogui.click()
    time.sleep(1)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(1)
    pyautogui.press("enter")
    time.sleep(0.5)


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
    completed_set_lock,
    predictions_file,
    total_tests,
    first_run_lock,
    configured_editors,
):
    """Run tasks for a specific editor in a dedicated thread."""
    thread_print(editor_name, "Thread started")
    
    while True:
        item = task_queue.get()
        if item is None:
            thread_print(editor_name, "Received stop signal. Exiting thread.")
            task_queue.task_done()
            break

        instance_id, repo, base_commit, prompt = item
        repo_name = repo.split("/")[-1]
        repo_path = os.path.join(config["folder"], repo_name)

        thread_print(editor_name, f"Starting task: {instance_id}")
        logging.info(f"[{editor_name}] Starting task: {instance_id}")
        
        editor_proc = None
        
        try:
            # Clone or reset the repository
            thread_print(editor_name, f"Preparing repository: {repo_name}")
            clone_repo(repo, base_commit, repo_path)

            # Remove any existing fixed.txt from previous runs
            existing_fixed = find_fixed_txt(repo_path)
            if existing_fixed:
                os.remove(existing_fixed)
                thread_print(editor_name, f"Removed stray fixed.txt from {repo_path}")

            # Critical section: Open editor and send prompt
            with editor_open_lock:
                thread_print(editor_name, f"Opening {editor_name} for {instance_id}")
                logging.info(f"[{editor_name}] Opening editor for {instance_id}")
                
                # Copy prompt to clipboard
                with clipboard_lock:
                    pyperclip.copy(prompt)
                    thread_print(editor_name, "Prompt copied to clipboard")
                
                time.sleep(2)  # Brief wait for clipboard to be ready
                
                # Open the editor in a new console window
                editor_cmd = [config["path"], "."]
                
                editor_proc = subprocess.Popen(
                    editor_cmd,
                    cwd=repo_path,
                    creationflags=subprocess.CREATE_NEW_CONSOLE,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                thread_print(editor_name, f"Editor process started (PID: {editor_proc.pid})")
                logging.info(f"[{editor_name}] Editor PID: {editor_proc.pid}")
                
                # Double-check and remove any fixed.txt created during editor startup
                existing_fixed = find_fixed_txt(repo_path)
                if existing_fixed:
                    os.remove(existing_fixed)
                
                # Wait for editor to fully load
                thread_print(editor_name, "Waiting for editor to load...")
                time.sleep(10)
                
                # Check if this is the first time opening this editor
                is_first_run = False
                with first_run_lock:
                    if editor_name not in configured_editors:
                        is_first_run = True
                        configured_editors.add(editor_name)
                
                # If first run, wait for user to configure the editor
                if is_first_run:
                    print(f"\n{Fore.YELLOW}{'='*70}{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}🔧 FIRST TIME SETUP FOR {editor_name.upper()}{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}{'='*70}{Style.RESET_ALL}")
                    print(f"{Fore.CYAN}The {editor_name} editor has been opened for the first time.{Style.RESET_ALL}")
                    print(f"{Fore.CYAN}Please configure the editor as needed (install extensions, settings, etc.){Style.RESET_ALL}")
                    print(f"{Fore.CYAN}When you're done configuring, press ENTER in this terminal to continue...{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}{'='*70}{Style.RESET_ALL}\n")
                    logging.info(f"[{editor_name}] Waiting for user to configure editor (first run)")
                    
                    # Wait for user input
                    input(f"{Fore.GREEN}[{editor_name}] Press ENTER when configuration is complete: {Style.RESET_ALL}")
                    
                    print(f"\n{Fore.GREEN}✓ Configuration complete for {editor_name}.{Style.RESET_ALL}")
                    logging.info(f"[{editor_name}] User confirmed configuration complete")
                    
                    # CRITICAL: Close the editor to let VS Code complete any background setup
                    print(f"{Fore.YELLOW}⚙️  Closing {editor_name} to finalize setup...{Style.RESET_ALL}")
                    thread_print(editor_name, "Closing editor to complete first-time setup")
                    
                    # Use PID-specific closure to not affect other instances
                    first_run_pid = editor_proc.pid
                    kill_process_tree(first_run_pid, editor_name)
                    try:
                        editor_proc.wait(timeout=2)
                    except:
                        pass
                    thread_print(editor_name, f"Editor PID {first_run_pid} closed")
                    
                    # Wait for any background processes to complete
                    print(f"{Fore.YELLOW}⏳ Waiting for {editor_name} background processes to complete...{Style.RESET_ALL}")
                    time.sleep(10)
                    
                    # Save the configured state to a file so it persists across runs
                    config_file = os.path.join(MAYDAY_REPO_ROOT, f".{editor_name.lower()}_configured")
                    with open(config_file, "w") as f:
                        f.write("configured")
                    thread_print(editor_name, f"Configuration state saved to {config_file}")
                    
                    # Reopen the editor for the actual task
                    print(f"{Fore.GREEN}▶️  Reopening {editor_name} to start task...{Style.RESET_ALL}\n")
                    thread_print(editor_name, "Reopening editor for task execution")
                    
                    # Re-copy prompt to clipboard
                    with clipboard_lock:
                        pyperclip.copy(prompt)
                    
                    time.sleep(2)
                    
                    # Reopen editor with same command
                    editor_proc = subprocess.Popen(
                        editor_cmd,
                        cwd=repo_path,
                        creationflags=subprocess.CREATE_NEW_CONSOLE,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                    )
                    thread_print(editor_name, f"Editor reopened (PID: {editor_proc.pid})")
                    logging.info(f"[{editor_name}] Editor reopened after configuration, PID: {editor_proc.pid}")
                    
                    # Wait for editor to load again
                    thread_print(editor_name, "Waiting for editor to reload...")
                    time.sleep(25)
                
                # Execute the hotkey sequence
                thread_print(editor_name, "Executing hotkey sequence")
                config["hotkey_func"]()
                thread_print(editor_name, f"Prompt sent for {instance_id}")
                logging.info(f"[{editor_name}] Hotkey sequence completed for {instance_id}")

            # Wait for task completion (indicated by fixed.txt)
            start_time = time.time()
            timeout_seconds = 900  # 15 minutes
            fixed_txt = None
            diff = ""
            time_taken = -1
            
            thread_print(editor_name, f"Waiting for completion (timeout: {timeout_seconds}s)...")
            
            while True:
                fixed_txt = find_fixed_txt(repo_path)
                if fixed_txt:
                    thread_print(editor_name, f"Found fixed.txt at {fixed_txt}")
                    break
                
                elapsed = time.time() - start_time
                if elapsed > timeout_seconds:
                    thread_print(editor_name, f"Timeout on {instance_id} after {elapsed:.1f}s")
                    logging.warning(f"[{editor_name}] Timeout on {instance_id}")
                    break
                
                # Check if editor process is still running
                if editor_proc and editor_proc.poll() is not None:
                    thread_print(editor_name, f"Warning: Editor process exited unexpectedly (exit code: {editor_proc.returncode})")
                    logging.warning(f"[{editor_name}] Editor process exited early with code {editor_proc.returncode}")
                    # Continue waiting - the agent might have closed the window but task could still complete
                
                time.sleep(1)

            # Process the results
            if fixed_txt:
                time_taken = time.time() - start_time
                thread_print(editor_name, f"Task completed in {time_taken:.1f}s")
                os.remove(fixed_txt)

                # Get the git diff - CRITICAL SECTION
                thread_print(editor_name, "Recording git diff...")
                try:
                    subprocess.run(["git", "add", "-A"], check=True, cwd=repo_path)
                    result = subprocess.run(
                        ["git", "diff", "--cached", "--exit-code"],
                        capture_output=True,
                        cwd=repo_path,
                    )

                    if result.returncode == 0:
                        diff = ""
                        thread_print(editor_name, "No changes detected")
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
                        thread_print(editor_name, f"✓ Successfully generated diff ({len(diff)} bytes)")
                        logging.info(f"[{editor_name}] Diff recorded: {len(diff)} bytes")
                except Exception as diff_error:
                    thread_print(editor_name, f"ERROR recording git diff: {diff_error}")
                    logging.error(f"[{editor_name}] Error recording git diff: {diff_error}", exc_info=True)
                    diff = ""  # Ensure diff is empty on error

            # Prepare output
            output = {
                "instance_id": instance_id,
                "model_name_or_path": config["model_name"],
                "time_taken": time_taken,
                "model_patch": diff,
            }

            # Validate and write to predictions file
            write_successful = False
            if validate_prediction_entry(output):
                try:
                    with open(predictions_file, "a") as f:
                        f.write(json.dumps(output) + "\n")
                        f.flush()  # Ensure it's written to disk
                    thread_print(editor_name, f"✓ Results saved to {predictions_file}")
                    logging.info(f"[{editor_name}] Successfully saved results for {instance_id}")
                    write_successful = True
                except Exception as write_error:
                    thread_print(editor_name, f"ERROR writing to predictions file: {write_error}")
                    logging.error(f"[{editor_name}] Error writing predictions: {write_error}", exc_info=True)
            else:
                thread_print(editor_name, f"ERROR: Invalid prediction entry for {instance_id}")
                logging.error(f"[{editor_name}] Invalid prediction entry for {instance_id}")

            # Update completed set (thread-safe)
            with completed_set_lock:
                completed_set.add(instance_id)
                remaining = total_tests - len(completed_set)
            
            thread_print(
                editor_name,
                f"✓ Completed {instance_id} in {time_taken:.1f}s | Remaining: {remaining}",
            )
            
            # CRITICAL: Close editor ONLY after diff is recorded and saved
            if write_successful or time_taken == -1:  # Close if write succeeded or if it was a timeout
                thread_print(editor_name, f"Closing {editor_name} (PID: {editor_proc.pid}) after successfully recording results")
            else:
                thread_print(editor_name, f"WARNING: Closing {editor_name} but write may have failed")
            
            if editor_proc:
                # Kill only this specific process and its children, not all instances
                editor_pid = editor_proc.pid
                thread_print(editor_name, f"Terminating process tree for PID {editor_pid}")
                
                # Use psutil to kill only this process tree
                kill_process_tree(editor_pid, editor_name)
                
                # Clean up the subprocess object
                try:
                    editor_proc.wait(timeout=2)
                except:
                    pass
                
                thread_print(editor_name, f"Editor process {editor_pid} terminated")
                logging.info(f"[{editor_name}] Closed PID {editor_pid} without affecting other instances")
            
            # Brief wait to ensure process is fully terminated
            time.sleep(2)

        except Exception as e:
            thread_print(editor_name, f"ERROR on {instance_id}: {e}")
            logging.error(f"[{editor_name}] Error on {instance_id}: {e}", exc_info=True)
            
            # Write error result
            output = {
                "instance_id": instance_id,
                "model_name_or_path": config["model_name"],
                "time_taken": -1,
                "model_patch": "",
            }
            
            if validate_prediction_entry(output):
                with open(predictions_file, "a") as f:
                    f.write(json.dumps(output) + "\n")
            
            # Update completed set (thread-safe)
            with completed_set_lock:
                completed_set.add(instance_id)
                remaining = total_tests - len(completed_set)
            
            thread_print(editor_name, f"Error handled | Remaining: {remaining}")
            
            # Close editor on error using PID-specific termination
            thread_print(editor_name, f"Closing {editor_name} due to error")
            if editor_proc:
                editor_pid = editor_proc.pid
                thread_print(editor_name, f"Terminating process tree for PID {editor_pid}")
                kill_process_tree(editor_pid, editor_name)
                try:
                    editor_proc.wait(timeout=2)
                except:
                    pass
                thread_print(editor_name, f"Editor process {editor_pid} terminated after error")

        finally:
            # Clean up the repository - this should happen AFTER editor is closed
            try:
                if os.path.exists(repo_path):
                    subprocess.run(["git", "reset", "--hard"], check=True, cwd=repo_path)
                    subprocess.run(["git", "clean", "-xfd"], check=True, cwd=repo_path)
                    thread_print(editor_name, "Repository cleaned")
            except Exception as e:
                thread_print(editor_name, f"Error cleaning repository: {e}")
                logging.error(f"[{editor_name}] Error cleaning repository: {e}")
        
        # Mark task as done in queue
        task_queue.task_done()
        thread_print(editor_name, f"Task {instance_id} fully processed")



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
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Multi-Agent Editor Task Runner{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    logging.info("Starting multi-agent editor task runner")
    
    ''' 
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
            "path": "C:\\Program Files\\cursor\\Cursor.exe",
            "hotkey_func": hotkey_cursor,
            "model_name": "Auto",
        },
    '''
    
    editor_configs = {
        "Cora": {
            "folder": "Cora",
            "path": os.path.expandvars(
                 "%LOCALAPPDATA%\\Programs\\Microsoft VS Code\\Code.exe"
            ),
            "hotkey_func": hotkey_cora,
            "model_name": "auto",
        },
    }

    # Step 1: Verify all editor paths exist
    print(f"\n{Fore.YELLOW}Step 1: Verifying editor installations...{Style.RESET_ALL}")
    if not verify_editor_paths(editor_configs):
        sys.exit(1)

    prompt_prefix = (
        "Your task is to fix the problem in this repository. Never try to run the program/tests because the environment is not set up for that. "
        "Solve the problem without asking for any confirmation, you have complete autonomy. Once you feel that the problem has been fixed, you should "
        "create a file called fixed.txt in the root of this repository. You are given the following problem statement:"
    )

    # Step 2: Create working folders
    print(f"\n{Fore.YELLOW}Step 2: Creating working folders...{Style.RESET_ALL}")
    for editor_name, config in editor_configs.items():
        os.makedirs(config["folder"], exist_ok=True)
        print(f"  ✓ Created/verified: {config['folder']}")
    logging.info("Working folders created")

    # Step 3: Cleanup any stray fixed.txt files
    print(f"\n{Fore.YELLOW}Step 3: Performing startup cleanup...{Style.RESET_ALL}")
    startup_cleanup(editor_configs)

    # Step 4: Load dataset
    print(f"\n{Fore.YELLOW}Step 4: Loading dataset...{Style.RESET_ALL}")
    if not os.path.exists("swe-bench-verified.jsonl"):
        print("  Downloading SWE-bench dataset...")
        dataset = load_dataset("princeton-nlp/SWE-bench_Verified", split="test")
        with open("swe-bench-verified.jsonl", "w") as f:
            for item in dataset:
                f.write(json.dumps(item) + "\n")
        print("  ✓ Dataset downloaded")
    else:
        print("  ✓ Dataset already exists")

    # Load dataset as a list of dictionaries
    with open("swe-bench-verified.jsonl", "r") as f:
        dataset = [json.loads(line) for line in f]

    total_tests = len(dataset)
    print(f"  ✓ Loaded {total_tests} problems")
    logging.info(f"Loaded {total_tests} problems from dataset")

    # Step 5: Initialize synchronization primitives
    print(f"\n{Fore.YELLOW}Step 5: Initializing task queues and threads...{Style.RESET_ALL}")
    clipboard_lock = threading.Lock()
    editor_open_lock = threading.Lock()
    completed_set_lock = threading.Lock()  # Lock for thread-safe access to completed sets
    first_run_lock = threading.Lock()  # Lock for first-run configuration check
    
    # Track which editors have been configured
    configured_editors = set()
    
    # Check for existing configuration files
    for editor_name in editor_configs.keys():
        config_file = os.path.join(MAYDAY_REPO_ROOT, f".{editor_name.lower()}_configured")
        if os.path.exists(config_file):
            configured_editors.add(editor_name)
            print(f"  ✓ {editor_name} already configured (found {config_file})")
        else:
            print(f"  ⚙ {editor_name} will require first-time configuration")
    
    queues = {}
    completed = {}
    threads = []

    # Step 6: Setup each editor with its own queue and thread
    for editor_name, config in editor_configs.items():
        predictions_file = f"predictions-{editor_name}-{config['model_name']}.jsonl"
        config["predictions_file"] = predictions_file

        # Load previously completed tasks
        if os.path.exists(predictions_file):
            with open(predictions_file, "r") as f:
                preds = [json.loads(line) for line in f]
            completed[editor_name] = set(p["instance_id"] for p in preds)
            print(f"  {editor_name}: Loaded {len(completed[editor_name])} completed tasks")
        else:
            completed[editor_name] = set()
            print(f"  {editor_name}: Starting fresh (no previous results)")

        remaining = total_tests - len(completed[editor_name])
        print(f"  {editor_name}: {remaining} tasks remaining")
        logging.info(f"{editor_name} starting with {remaining} remaining tests")

        # Create dedicated queue for this editor
        q = Queue()
        queues[editor_name] = q

        # Create dedicated thread for this editor
        t = threading.Thread(
            target=run_editor_task,
            args=(
                editor_name,
                config,
                q,
                clipboard_lock,
                editor_open_lock,
                completed[editor_name],
                completed_set_lock,
                predictions_file,
                total_tests,
                first_run_lock,
                configured_editors,
            ),
            name=f"{editor_name}-Thread",
        )
        t.daemon = False  # Not a daemon - we want to wait for completion
        t.start()
        threads.append(t)
        print(f"  ✓ Started thread for {editor_name}")

    # Step 7: Distribute tasks to all queues
    print(f"\n{Fore.YELLOW}Step 6: Distributing tasks to queues...{Style.RESET_ALL}")
    task_distribution = {editor_name: 0 for editor_name in editor_configs.keys()}
    
    for idx, row in enumerate(dataset):
        instance_id = row["instance_id"]
        repo = row["repo"]
        base_commit = row["base_commit"]
        prompt = get_prompt(row, prompt_prefix)

        # Add task to each editor's queue if not already completed by that editor
        for editor_name in editor_configs.keys():
            if instance_id not in completed[editor_name]:
                queues[editor_name].put((instance_id, repo, base_commit, prompt))
                task_distribution[editor_name] += 1

    # Print task distribution summary
    for editor_name, count in task_distribution.items():
        print(f"  {editor_name}: {count} tasks queued")
    logging.info(f"Task distribution: {task_distribution}")

    # Send stop signals to all queues
    print(f"\n{Fore.YELLOW}Step 7: All tasks queued. Waiting for completion...{Style.RESET_ALL}")
    for editor_name, q in queues.items():
        q.put(None)  # Stop signal
        print(f"  ✓ Stop signal sent to {editor_name}")

    # Wait for all threads to complete
    print(f"\n{Fore.YELLOW}Waiting for all editors to finish...{Style.RESET_ALL}")
    for t in threads:
        t.join()
        print(f"  ✓ {t.name} completed")

    print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}All editors finished successfully!{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")
    logging.info("All editors finished")
    
    # Final summary
    print(f"\n{Fore.CYAN}Final Summary:{Style.RESET_ALL}")
    for editor_name, config in editor_configs.items():
        predictions_file = config["predictions_file"]
        if os.path.exists(predictions_file):
            with open(predictions_file, "r") as f:
                final_count = sum(1 for _ in f)
            print(f"  {editor_name}: {final_count}/{total_tests} tasks completed")
            logging.info(f"{editor_name} final count: {final_count}/{total_tests}")
        else:
            print(f"  {editor_name}: No results file found")



if __name__ == "__main__":
    main()
