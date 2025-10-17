import subprocess
import os
import time
import sys


if len(sys.argv) < 2:
    print("Usage: python evaluate.py <predictions_file>")
    exit(1)

predictions_file = sys.argv[1]

cmd = (
    f'python -m swebench.harness.run_evaluation '
    '--dataset_name princeton-nlp/SWE-bench_Verified '
    f'--predictions_path ../{predictions_file} --max_workers 8 --run_id test'
)

print("Running evaluation...")

try:
    os.chdir("SWE-bench")
    
    start = time.time()
    
    subprocess.run(cmd, shell=True, check=True)
    
    end = time.time()
    
    print(f"Evaluation completed successfully in {end - start:.2f} seconds!")

except Exception as e:
    print(f"Unexpected error: {e}")
    exit(1)
