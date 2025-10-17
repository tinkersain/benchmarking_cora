import os
import subprocess
import json
from datasets import load_dataset
import time
import pyperclip
import shutil
from colorama import Fore, Style, init
import sys
import logging

init(autoreset=True)  # Initialize colorama for colored output

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_manual.log'),
        logging.StreamHandler()
    ]
)

# Get the absolute path of the mayday repo root
MAYDAY_REPO_ROOT = os.path.abspath(os.path.dirname(__file__))


def is_mayday_repo_path(path):
    abs_path = os.path.abspath(path)
    return abs_path == MAYDAY_REPO_ROOT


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


def get_prompt(row, prompt_prefix):
    problem = row["problem_statement"]
    hints = row["hints_text"]
    hint_text = (
        f"\n\nSome Additional Context to Help you Solve the Problem: {hints}"
        if hints.strip()
        else ""
    )
    return prompt_prefix + "\n\n" + problem + hint_text


def main():
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.CYAN}Manual Editor Task Runner{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'='*60}{Style.RESET_ALL}\n")
    logging.info("Starting manual editor task runner")
    
    # Configuration
    editor_name = "Manual"
    model_name = "manual"
    working_folder = "Manual"
    predictions_file = f"predictions-{editor_name}-{model_name}.jsonl"

    prompt_prefix = (
        "Your task is to fix the problem in this repository. Never try to run the program/tests because the environment is not set up for that. "
        "Solve the problem without asking for any confirmation, you have complete autonomy. Once you feel that the problem has been fixed, you should "
        "create a file called fixed.txt in the root of this repository. You are given the following problem statement:"
    )

    # Step 1: Create working folder
    print(f"\n{Fore.YELLOW}Step 1: Creating working folder...{Style.RESET_ALL}")
    os.makedirs(working_folder, exist_ok=True)
    print(f"  ✓ Created/verified: {working_folder}")
    logging.info("Working folder created")

    # Step 2: Load dataset
    print(f"\n{Fore.YELLOW}Step 2: Loading dataset...{Style.RESET_ALL}")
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

    # Step 3: Load previously completed tasks
    print(f"\n{Fore.YELLOW}Step 3: Checking previous progress...{Style.RESET_ALL}")
    completed = set()
    if os.path.exists(predictions_file):
        with open(predictions_file, "r") as f:
            preds = [json.loads(line) for line in f]
        completed = set(p["instance_id"] for p in preds)
        print(f"  ✓ Loaded {len(completed)} completed tasks")
    else:
        print(f"  ✓ Starting fresh (no previous results)")

    remaining = total_tests - len(completed)
    print(f"  ✓ {remaining} tasks remaining")
    logging.info(f"Starting with {remaining} remaining tests")

    # Step 4: Process each task
    print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}Starting manual task processing{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")

    for idx, row in enumerate(dataset):
        instance_id = row["instance_id"]
        
        # Skip if already completed
        if instance_id in completed:
            print(f"{Fore.CYAN}[{idx+1}/{total_tests}] Skipping {instance_id} (already completed){Style.RESET_ALL}")
            continue

        repo = row["repo"]
        base_commit = row["base_commit"]
        prompt = get_prompt(row, prompt_prefix)
        
        repo_name = repo.split("/")[-1]
        repo_path = os.path.join(working_folder, repo_name)

        print(f"\n{Fore.YELLOW}{'='*60}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Task [{idx+1}/{total_tests}]: {instance_id}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Repo: {repo}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}{'='*60}{Style.RESET_ALL}\n")
        logging.info(f"Starting task {idx+1}/{total_tests}: {instance_id}")

        try:
            # Clone or reset the repository
            print(f"{Fore.CYAN}📂 Preparing repository: {repo_name}{Style.RESET_ALL}")
            clone_repo(repo, base_commit, repo_path)
            print(f"{Fore.GREEN}✓ Repository ready at: {repo_path}{Style.RESET_ALL}\n")

            # Copy prompt to clipboard
            pyperclip.copy(prompt)
            print(f"{Fore.GREEN}✓ Prompt copied to clipboard!{Style.RESET_ALL}\n")
            
            # Show instructions
            print(f"{Fore.CYAN}{'─'*60}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}📋 INSTRUCTIONS:{Style.RESET_ALL}")
            print(f"{Fore.CYAN}1. Open your editor in: {repo_path}{Style.RESET_ALL}")
            print(f"{Fore.CYAN}2. Paste the prompt (Ctrl+V) and give it to your AI assistant{Style.RESET_ALL}")
            print(f"{Fore.CYAN}3. Work on the problem until it's solved{Style.RESET_ALL}")
            print(f"{Fore.CYAN}4. When done, come back here and press ENTER{Style.RESET_ALL}")
            print(f"{Fore.CYAN}{'─'*60}{Style.RESET_ALL}\n")
            
            # Record start time
            start_time = time.time()
            
            # Wait for user to finish
            input(f"{Fore.GREEN}⏸️  Press ENTER when you're done with this task: {Style.RESET_ALL}")
            
            # Calculate time taken
            time_taken = time.time() - start_time
            
            print(f"\n{Fore.YELLOW}⚙️  Processing results...{Style.RESET_ALL}")

            # Get the git diff
            diff = ""
            try:
                subprocess.run(["git", "add", "-A"], check=True, cwd=repo_path)
                result = subprocess.run(
                    ["git", "diff", "--cached", "--exit-code"],
                    capture_output=True,
                    cwd=repo_path,
                )

                if result.returncode == 0:
                    diff = ""
                    print(f"{Fore.YELLOW}⚠️  No changes detected{Style.RESET_ALL}")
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
                    print(f"{Fore.GREEN}✓ Successfully recorded diff ({len(diff)} bytes){Style.RESET_ALL}")
                    logging.info(f"Diff recorded: {len(diff)} bytes")
            except Exception as diff_error:
                print(f"{Fore.RED}ERROR recording git diff: {diff_error}{Style.RESET_ALL}")
                logging.error(f"Error recording git diff: {diff_error}", exc_info=True)
                diff = ""

            # Prepare output
            output = {
                "instance_id": instance_id,
                "model_name_or_path": model_name,
                "time_taken": time_taken,
                "model_patch": diff,
            }

            # Validate and write to predictions file
            if validate_prediction_entry(output):
                try:
                    with open(predictions_file, "a") as f:
                        f.write(json.dumps(output) + "\n")
                        f.flush()
                    print(f"{Fore.GREEN}✓ Results saved to {predictions_file}{Style.RESET_ALL}")
                    logging.info(f"Successfully saved results for {instance_id}")
                    completed.add(instance_id)
                except Exception as write_error:
                    print(f"{Fore.RED}ERROR writing to predictions file: {write_error}{Style.RESET_ALL}")
                    logging.error(f"Error writing predictions: {write_error}", exc_info=True)
            else:
                print(f"{Fore.RED}ERROR: Invalid prediction entry for {instance_id}{Style.RESET_ALL}")
                logging.error(f"Invalid prediction entry for {instance_id}")

            remaining = total_tests - len(completed)
            print(f"{Fore.GREEN}✓ Task completed in {time_taken:.1f}s | Remaining: {remaining}{Style.RESET_ALL}")

            # Clean up the repository
            try:
                subprocess.run(["git", "reset", "--hard"], check=True, cwd=repo_path)
                subprocess.run(["git", "clean", "-xfd"], check=True, cwd=repo_path)
                print(f"{Fore.GREEN}✓ Repository cleaned{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}Error cleaning repository: {e}{Style.RESET_ALL}")
                logging.error(f"Error cleaning repository: {e}")

        except Exception as e:
            print(f"{Fore.RED}ERROR on {instance_id}: {e}{Style.RESET_ALL}")
            logging.error(f"Error on {instance_id}: {e}", exc_info=True)
            
            # Write error result
            output = {
                "instance_id": instance_id,
                "model_name_or_path": model_name,
                "time_taken": -1,
                "model_patch": "",
            }
            
            if validate_prediction_entry(output):
                with open(predictions_file, "a") as f:
                    f.write(json.dumps(output) + "\n")
            
            completed.add(instance_id)
            remaining = total_tests - len(completed)
            print(f"{Fore.YELLOW}Error handled | Remaining: {remaining}{Style.RESET_ALL}")

    print(f"\n{Fore.GREEN}{'='*60}{Style.RESET_ALL}")
    print(f"{Fore.GREEN}All tasks finished!{Style.RESET_ALL}")
    print(f"{Fore.GREEN}{'='*60}{Style.RESET_ALL}\n")
    logging.info("All tasks finished")
    
    # Final summary
    print(f"\n{Fore.CYAN}Final Summary:{Style.RESET_ALL}")
    if os.path.exists(predictions_file):
        with open(predictions_file, "r") as f:
            final_count = sum(1 for _ in f)
        print(f"  Completed: {final_count}/{total_tests} tasks")
        logging.info(f"Final count: {final_count}/{total_tests}")
    else:
        print(f"  No results file found")


if __name__ == "__main__":
    main()