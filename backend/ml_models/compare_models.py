
# CropSense  Model Comparison & Visualization
# Fetches results from MongoDB & generates comparison report
# Used by ModelComparison.jsx page via admin_routes.py

import os
import sys
import json
import logging
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Optional

#  Add parent directory to path 
sys.path.append(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

#  Logger Setup 
logging.basicConfig(
    level  = logging.INFO,
    format = "%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

#  Paths 
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
RESULTS_PATH = os.path.join(BASE_DIR, "comparison_results.json")


#  Fetch Results from MongoDB 
def fetch_results_from_db(
    dataset_type: str = "crop"
) -> list:
    """
    Fetch model comparison results from MongoDB.
    Falls back to local JSON if MongoDB unavailable.
    """
    try:
        from database import model_results_collection

        results = list(
            model_results_collection.find(
                {"dataset_type": dataset_type},
                {"_id": 0}
            ).sort("accuracy", -1)
        )

        if not results:
            logger.warning(
                f" No results in MongoDB for: {dataset_type} "
                f" run training first"
            )
            return []

        logger.info(
            f" Fetched {len(results)} results "
            f"from MongoDB for: {dataset_type}"
        )
        return results

    except Exception as e:
        logger.warning(f" MongoDB fetch failed: {str(e)}")
        return fetch_results_from_json(dataset_type)


#  Fetch Results from JSON (Fallback) 
def fetch_results_from_json(
    dataset_type: str = "crop"
) -> list:
    """Fallback load results from local JSON file"""
    try:
        if not os.path.exists(RESULTS_PATH):
            logger.error(
                " No results found "
                "run train_crop.py & train_fertilizer.py first"
            )
            return []

        with open(RESULTS_PATH, "r") as f:
            all_results = json.load(f)

        results = [
            r for r in all_results
            if r.get("dataset_type") == dataset_type
        ]

        logger.info(
            f" Loaded {len(results)} results "
            f"from JSON for: {dataset_type}"
        )
        return results

    except Exception as e:
        logger.error(f" JSON fetch failed: {str(e)}")
        return []


#  Generate Comparison Report 
def generate_comparison_report(
    dataset_type: str = "crop"
) -> dict:
    """
    Generate complete model comparison report.
    Returns structured data for ModelComparison.jsx page.
    """
    try:
        logger.info("=" * 60)
        logger.info(
            f" Generating comparison report for: {dataset_type}"
        )
        logger.info("=" * 60)

        #  Fetch Results 
        results = fetch_results_from_db(dataset_type)

        if not results:
            return {
                "error"  : "No results found",
                "message": "Run training scripts first"
            }

        #  Sort by Accuracy 
        results_sorted = sorted(
            results,
            key=lambda x: x["accuracy"],
            reverse=True
        )

        #  Best & Worst Model 
        best_model  = results_sorted[0]
        worst_model = results_sorted[-1]

        #  Calculate Statistics 
        accuracies  = [r["accuracy"]  for r in results]
        f1_scores   = [r["f1_score"]  for r in results]
        train_times = [r["train_time"] for r in results]

        stats = {
            "accuracy" : {
                "mean" : round(np.mean(accuracies), 2),
                "std"  : round(np.std(accuracies),  2),
                "max"  : round(max(accuracies),      2),
                "min"  : round(min(accuracies),      2)
            },
            "f1_score" : {
                "mean" : round(np.mean(f1_scores),  2),
                "std"  : round(np.std(f1_scores),   2),
                "max"  : round(max(f1_scores),      2),
                "min"  : round(min(f1_scores),      2)
            },
            "train_time": {
                "mean" : round(np.mean(train_times), 4),
                "max"  : round(max(train_times),     4),
                "min"  : round(min(train_times),     4)
            }
        }

        #  Chart.js Data 
        # Bar chart data for ModelComparison.jsx
        chart_data = {
            "labels"   : [r["model_name"]  for r in results_sorted],
            "accuracy" : [r["accuracy"]    for r in results_sorted],
            "precision": [r["precision"]   for r in results_sorted],
            "recall"   : [r["recall"]      for r in results_sorted],
            "f1_score" : [r["f1_score"]    for r in results_sorted],
            "train_time": [r["train_time"] for r in results_sorted],
            "colors"   : _get_bar_colors(results_sorted)
        }

        #  Rankings 
        rankings = []
        for i, r in enumerate(results_sorted):
            rankings.append({
                "rank"       : i + 1,
                "model_name" : r["model_name"],
                "short_name" : r.get("short_name", ""),
                "description": r.get("description", ""),
                "accuracy"   : r["accuracy"],
                "precision"  : r["precision"],
                "recall"     : r["recall"],
                "f1_score"   : r["f1_score"],
                "cv_mean"    : r.get("cv_mean",    0),
                "cv_std"     : r.get("cv_std",     0),
                "train_time" : r["train_time"],
                "is_best"    : i == 0,
                "badge"      : _get_rank_badge(i)
            })

        #  Insights 
        insights = _generate_insights(
            results_sorted,
            best_model,
            worst_model,
            stats
        )

        #  Build Final Report 
        report = {
            "dataset_type"  : dataset_type,
            "total_models"  : len(results),
            "best_model"    : {
                "name"      : best_model["model_name"],
                "accuracy"  : best_model["accuracy"],
                "f1_score"  : best_model["f1_score"],
                "description": best_model.get("description", "")
            },
            "worst_model"   : {
                "name"      : worst_model["model_name"],
                "accuracy"  : worst_model["accuracy"],
                "f1_score"  : worst_model["f1_score"]
            },
            "statistics"    : stats,
            "chart_data"    : chart_data,
            "rankings"      : rankings,
            "insights"      : insights,
            "generated_at"  : datetime.utcnow().isoformat()
        }

        #  Save to JSON 
        _save_report_to_json(report, dataset_type)

        #  Print Summary 
        _print_summary(rankings, dataset_type)

        logger.info(f" Comparison report generated successfully")
        return report

    except Exception as e:
        logger.error(f" Comparison report error: {str(e)}")
        return {"error": str(e)}


#  Helper Bar Colors 
def _get_bar_colors(results: list) -> list:
    """
    Assign colors to bars in Chart.js.
    Best model → green, worst → red, others → blue shades
    """
    colors = []
    for i, r in enumerate(results):
        if i == 0:
            colors.append("#22c55e")   # Green best
        elif i == len(results) - 1:
            colors.append("#ef4444")   # Red worst
        else:
            colors.append("#3b82f6")   # Blue others
    return colors


#  Helper Rank Badge 
def _get_rank_badge(rank: int) -> str:
    """Get emoji badge for model rank"""
    badges = {0: "🥇", 1: "🥈", 2: "🥉"}
    return badges.get(rank, f"#{rank + 1}")


#  Helper Generate Insights 
def _generate_insights(
    results    : list,
    best_model : dict,
    worst_model: dict,
    stats      : dict
) -> list:
    """
    Generate human-readable insights from model comparison.
    Shown as bullet points on ModelComparison.jsx page.
    """
    insights = []

    # Best model insight
    insights.append(
        f" {best_model['model_name']} achieved the highest accuracy "
        f"of {best_model['accuracy']}%  selected for production use"
    )

    # Accuracy range insight
    acc_range = stats["accuracy"]["max"] - stats["accuracy"]["min"]
    insights.append(
        f" Accuracy range across all models: "
        f"{stats['accuracy']['min']}% to {stats['accuracy']['max']}% "
        f"(spread of {round(acc_range, 2)}%)"
    )

    # Fastest model
    fastest = min(results, key=lambda x: x["train_time"])
    insights.append(
        f"⚡ {fastest['model_name']} trained fastest "
        f"in {fastest['train_time']}s"
    )

    # Slowest model
    slowest = max(results, key=lambda x: x["train_time"])
    insights.append(
        f"🐢 {slowest['model_name']} took longest "
        f"to train at {slowest['train_time']}s"
    )

    # Worst model insight
    insights.append(
        f" {worst_model['model_name']} had the lowest accuracy "
        f"of {worst_model['accuracy']}%  "
        f"not suitable for this dataset"
    )

    # Average accuracy insight
    insights.append(
        f"📈 Average accuracy across all models: "
        f"{stats['accuracy']['mean']}% "
        f"(± {stats['accuracy']['std']}%)"
    )

    return insights


#  Helper  Save to JSON 
def _save_report_to_json(
    report      : dict,
    dataset_type: str
):
    """Save comparison report to local JSON file as backup"""
    try:
        # Load existing data
        all_reports = {}
        if os.path.exists(RESULTS_PATH):
            with open(RESULTS_PATH, "r") as f:
                all_reports = json.load(f)

        # Update with new report
        all_reports[dataset_type] = report

        # Save
        with open(RESULTS_PATH, "w") as f:
            json.dump(all_reports, f, indent=2, default=str)

        logger.info(f" Report saved to JSON: {RESULTS_PATH}")

    except Exception as e:
        logger.warning(f" Could not save to JSON: {str(e)}")


#  Helper  Print Summary 
def _print_summary(rankings: list, dataset_type: str):
    """Print formatted comparison table to console"""
    logger.info("\n" + "=" * 70)
    logger.info(
        f" MODEL COMPARISON REPORT  "
        f"{dataset_type.upper()} PREDICTION"
    )
    logger.info("=" * 70)
    logger.info(
        f"{'Rank':<6} {'Model':<25} {'Accuracy':>10} "
        f"{'F1':>10} {'Time':>10}"
    )
    logger.info("-" * 70)

    for r in rankings:
        logger.info(
            f"{r['badge']:<6} {r['model_name']:<25} "
            f"{r['accuracy']:>9}% "
            f"{r['f1_score']:>9}% "
            f"{r['train_time']:>9}s"
        )

    logger.info("=" * 70)


#  Get Comparison for API 
def get_comparison_for_api(
    dataset_type: str = "crop"
) -> dict:
    """
    Get model comparison data formatted for API response.
    Called by admin_routes.py /admin/models/comparison endpoint.
    """
    try:
        results = fetch_results_from_db(dataset_type)

        if not results:
            return {
                "message"     : "No results found",
                "dataset_type": dataset_type,
                "models"      : [],
                "best_model"  : "",
                "best_accuracy": 0
            }

        # Sort by accuracy
        results_sorted = sorted(
            results,
            key=lambda x: x["accuracy"],
            reverse=True
        )

        # Mark best
        results_sorted[0]["is_best"] = True

        return {
            "message"      : "Model comparison fetched successfully",
            "dataset_type" : dataset_type,
            "total_models" : len(results_sorted),
            "models"       : results_sorted,
            "best_model"   : results_sorted[0]["model_name"],
            "best_accuracy": results_sorted[0]["accuracy"],
            "chart_data"   : {
                "labels"   : [r["model_name"] for r in results_sorted],
                "accuracy" : [r["accuracy"]   for r in results_sorted],
                "f1_score" : [r["f1_score"]   for r in results_sorted],
                "colors"   : _get_bar_colors(results_sorted)
            }
        }

    except Exception as e:
        logger.error(f" Get comparison for API error: {str(e)}")
        return {"error": str(e)}


#  Main 
def main():
    """
    Run full model comparison for both datasets.
    Call after running train_crop.py & train_fertilizer.py.
    """
    logger.info("=" * 60)
    logger.info("🌱 CropSense  Model Comparison Started")
    logger.info(f"⏰ Started at: {datetime.utcnow()}")
    logger.info("=" * 60)

    # Generate crop comparison
    logger.info("\n Comparing CROP prediction models...")
    crop_report = generate_comparison_report("crop")

    # Generate fertilizer comparison
    logger.info("\n Comparing FERTILIZER prediction models...")
    fert_report = generate_comparison_report("fertilizer")

    logger.info("\n" + "=" * 60)
    logger.info(" All comparisons complete!")
    logger.info(
        f" Best crop model      : "
        f"{crop_report.get('best_model', {}).get('name', 'N/A')}"
    )
    logger.info(
        f" Best fertilizer model: "
        f"{fert_report.get('best_model', {}).get('name', 'N/A')}"
    )
    logger.info(f"⏰ Finished at: {datetime.utcnow()}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()