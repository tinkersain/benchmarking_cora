#!/usr/bin/env python
import json
import jsonlines
import csv
import numpy as np

# File paths
copilot_results_path = "Copilot-GPT41-Results.json"
cursor_results_path = "Cursor-Auto-Results.json"
copilot_predictions_path = "predictions-VS_Code-GPT41.jsonl"
cursor_predictions_path = "predictions-Cursor-Auto.jsonl"

# Load results files
with open(copilot_results_path, "r") as f:
    copilot_results = json.load(f)

with open(cursor_results_path, "r") as f:
    cursor_results = json.load(f)

# Initialize data structures to hold time taken
copilot_times = []
cursor_times = []

# Read predictions files and extract time taken
with jsonlines.open(copilot_predictions_path) as reader:
    for item in reader:
        if "time_taken" in item:
            copilot_times.append(item["time_taken"])

with jsonlines.open(cursor_predictions_path) as reader:
    for item in reader:
        if "time_taken" in item:
            cursor_times.append(item["time_taken"])

# Calculate metrics
copilot_metrics = {
    "model": "Copilot (GPT 4.1)",
    "avg_time": np.mean(copilot_times) if copilot_times else 0,
    "n_resolved": copilot_results.get("resolved_instances", 0),
    "n_error": copilot_results.get("error_instances", 0),
    "n_empty_patch": copilot_results.get("empty_patch_instances", 0),
}

cursor_metrics = {
    "model": "Cursor (Auto)",
    "avg_time": np.mean(cursor_times) if cursor_times else 0,
    "n_resolved": cursor_results.get("resolved_instances", 0),
    "n_error": cursor_results.get("error_instances", 0),
    "n_empty_patch": cursor_results.get("empty_patch_instances", 0),
}

# Print summary
print(f"Metrics Summary:")
print(f"===============")
print(f"{copilot_metrics['model']}:")
print(f"  Average Time: {copilot_metrics['avg_time']:.2f} seconds")
print(f"  Resolved Instances: {copilot_metrics['n_resolved']}")
print(f"  Error Instances: {copilot_metrics['n_error']}")
print(f"  Empty Patch Instances: {copilot_metrics['n_empty_patch']}")
print()
print(f"{cursor_metrics['model']}:")
print(f"  Average Time: {cursor_metrics['avg_time']:.2f} seconds")
print(f"  Resolved Instances: {cursor_metrics['n_resolved']}")
print(f"  Error Instances: {cursor_metrics['n_error']}")
print(f"  Empty Patch Instances: {cursor_metrics['n_empty_patch']}")

# Write to CSV
with open("model_metrics.csv", "w", newline="") as csvfile:
    fieldnames = ["Model", "AVG_TIME", "N_RESOLVED", "N_ERROR", "N_EMPTY_PATCH"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    writer.writeheader()
    writer.writerow(
        {
            "Model": copilot_metrics["model"],
            "AVG_TIME": f"{copilot_metrics['avg_time']:.2f}",
            "N_RESOLVED": copilot_metrics["n_resolved"],
            "N_ERROR": copilot_metrics["n_error"],
            "N_EMPTY_PATCH": copilot_metrics["n_empty_patch"],
        }
    )
    writer.writerow(
        {
            "Model": cursor_metrics["model"],
            "AVG_TIME": f"{cursor_metrics['avg_time']:.2f}",
            "N_RESOLVED": cursor_metrics["n_resolved"],
            "N_ERROR": cursor_metrics["n_error"],
            "N_EMPTY_PATCH": cursor_metrics["n_empty_patch"],
        }
    )

print(f"\nResults saved to model_metrics.csv")
