# 
# CropSense  Crop Recommendation Model Training
# Trains & evaluates all 7 ML models on crop dataset
# Saves best model as crop_model.pkl
# 

import os
import sys
import time
import pickle
import logging
import numpy as np
import pandas as pd
from datetime import datetime

from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    classification_report,
    confusion_matrix
)

#  Add parent directory to path 
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ml_models.model_config import (
    MODELS,
    PRODUCTION_MODEL,
    TEST_SIZE,
    RANDOM_STATE,
    CV_FOLDS
)

#  Logger Setup 
logging.basicConfig(
    level  = logging.INFO,
    format = "%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

#  Paths 
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "datasets", "crop_recommendation.csv")
MODEL_PATH   = os.path.join(BASE_DIR, "crop_model.pkl")
SCALER_PATH  = os.path.join(BASE_DIR, "scaler.pkl")


#  Step 1  Load Dataset 
def load_dataset() -> pd.DataFrame:
    """Load and validate crop recommendation dataset"""
    try:
        logger.info("📂 Loading crop dataset...")

        if not os.path.exists(DATASET_PATH):
            raise FileNotFoundError(
                f"Dataset not found at: {DATASET_PATH}\n"
                "Download from: kaggle.com/datasets/atharvaingle/crop-recommendation-dataset"
            )

        df = pd.read_csv(DATASET_PATH)

        #  Validate Required Columns 
        required_cols = [
            "N", "P", "K",
            "temperature", "humidity",
            "ph", "rainfall", "label"
        ]
        missing = [c for c in required_cols if c not in df.columns]
        if missing:
            raise ValueError(f"Missing columns: {missing}")

        logger.info(f" Dataset loaded: {df.shape[0]} rows, {df.shape[1]} cols")
        logger.info(f" Crops found: {df['label'].nunique()} unique crops")
        logger.info(f" Crops: {sorted(df['label'].unique().tolist())}")

        return df

    except FileNotFoundError as e:
        logger.error(f" {str(e)}")
        sys.exit(1)

    except Exception as e:
        logger.error(f" Dataset loading error: {str(e)}")
        sys.exit(1)


#  Step 2  Preprocess Data 
def preprocess_data(df: pd.DataFrame):
    """Clean, validate and preprocess dataset"""
    try:
        logger.info("🔧 Preprocessing dataset...")

        #  Check for Missing Values 
        missing_vals = df.isnull().sum()
        if missing_vals.any():
            logger.warning(f" Missing values found:\n{missing_vals[missing_vals > 0]}")
            df = df.dropna()
            logger.info(f" Dropped missing rows  remaining: {len(df)}")

        #  Check for Duplicates 
        dupes = df.duplicated().sum()
        if dupes > 0:
            logger.warning(f" {dupes} duplicate rows found  removing")
            df = df.drop_duplicates()

        #  Validate Value Ranges 
        validations = {
            "N"          : (0,   140),
            "P"          : (0,   145),
            "K"          : (0,   205),
            "temperature": (-10, 55),
            "humidity"   : (0,   100),
            "ph"         : (0,   14),
            "rainfall"   : (0,   5000)
        }

        for col, (min_val, max_val) in validations.items():
            invalid = df[(df[col] < min_val) | (df[col] > max_val)]
            if len(invalid) > 0:
                logger.warning(
                    f" {len(invalid)} invalid rows in '{col}' "
                    f"(range: {min_val}-{max_val})  removing"
                )
                df = df[
                    (df[col] >= min_val) &
                    (df[col] <= max_val)
                ]

        #  Feature & Target Split 
        feature_cols = [
            "N", "P", "K",
            "temperature", "humidity",
            "ph", "rainfall"
        ]

        X = df[feature_cols].values
        y = df["label"].values

        logger.info(f" Features shape : {X.shape}")
        logger.info(f" Target shape   : {y.shape}")
        logger.info(f" Class balance  :\n{pd.Series(y).value_counts()}")

        return X, y, feature_cols

    except Exception as e:
        logger.error(f" Preprocessing error: {str(e)}")
        sys.exit(1)


#  Step 3  Scale Features 
def scale_features(X_train, X_test):
    """Normalize features using StandardScaler"""
    try:
        logger.info("⚖️  Scaling features...")

        scaler   = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled  = scaler.transform(X_test)

        # Save scaler
        with open(SCALER_PATH, "wb") as f:
            pickle.dump(scaler, f)

        logger.info(f" Scaler saved: {SCALER_PATH}")
        return X_train_scaled, X_test_scaled, scaler

    except Exception as e:
        logger.error(f" Scaling error: {str(e)}")
        sys.exit(1)


#  Step 4  Train & Evaluate All Models 
def train_all_models(
    X_train, X_test,
    y_train, y_test
) -> list:
    """Train all 7 models & collect metrics"""
    results = []

    logger.info("=" * 60)
    logger.info("🤖 Training all 7 ML models...")
    logger.info("=" * 60)

    for config in MODELS:
        model_name = config["name"]
        model      = config["model"]

        try:
            logger.info(f"\n Training: {model_name}")

            #  Train 
            start_time = time.time()
            model.fit(X_train, y_train)
            train_time = round(time.time() - start_time, 4)

            #  Predict 
            y_pred = model.predict(X_test)

            #  Metrics 
            accuracy  = round(accuracy_score(y_test, y_pred)                               * 100, 2)
            precision = round(precision_score(y_test, y_pred, average="weighted", zero_division=0) * 100, 2)
            recall    = round(recall_score(y_test, y_pred, average="weighted", zero_division=0)    * 100, 2)
            f1        = round(f1_score(y_test, y_pred, average="weighted", zero_division=0)        * 100, 2)

            #  Cross Validation 
            cv_scores = cross_val_score(
                model, X_train, y_train,
                cv=CV_FOLDS, scoring="accuracy"
            )
            cv_mean = round(cv_scores.mean() * 100, 2)
            cv_std  = round(cv_scores.std()  * 100, 2)

            #  Log Results 
            logger.info(f"   Accuracy    : {accuracy}%")
            logger.info(f"   Precision   : {precision}%")
            logger.info(f"   Recall      : {recall}%")
            logger.info(f"   F1 Score    : {f1}%")
            logger.info(f"   CV Score    : {cv_mean}% ± {cv_std}%")
            logger.info(f"   Train Time  : {train_time}s")

            results.append({
                "model_name"   : model_name,
                "short_name"   : config["short_name"],
                "description"  : config["description"],
                "dataset_type" : "crop",
                "accuracy"     : accuracy,
                "precision"    : precision,
                "recall"       : recall,
                "f1_score"     : f1,
                "cv_mean"      : cv_mean,
                "cv_std"       : cv_std,
                "train_time"   : train_time,
                "is_best"      : False,
                "trained_at"   : datetime.utcnow().isoformat()
            })

        except Exception as e:
            logger.error(f" Failed to train {model_name}: {str(e)}")
            continue

    return results


#  Step 5  Save Best Model 
def save_best_model(results: list) -> dict:
    """Save the best performing model as crop_model.pkl"""
    try:
        # Sort by accuracy
        results_sorted = sorted(
            results, key=lambda x: x["accuracy"], reverse=True
        )

        # Mark best model
        best_result = results_sorted[0]
        best_result["is_best"] = True

        # Find best model instance
        best_config = next(
            m for m in MODELS
            if m["name"] == best_result["model_name"]
        )
        best_model  = best_config["model"]

        # Save model
        with open(MODEL_PATH, "wb") as f:
            pickle.dump(best_model, f)

        logger.info("=" * 60)
        logger.info(f" Best Model    : {best_result['model_name']}")
        logger.info(f"   Accuracy      : {best_result['accuracy']}%")
        logger.info(f"   F1 Score      : {best_result['f1_score']}%")
        logger.info(f" Model saved   : {MODEL_PATH}")
        logger.info("=" * 60)

        return best_result

    except Exception as e:
        logger.error(f" Save model error: {str(e)}")
        sys.exit(1)


#  Step 6  Save Results to MongoDB 
def save_results_to_db(results: list):
    """Save all model comparison results to MongoDB"""
    try:
        sys.path.append(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        )
        from database import model_results_collection

        # Clear old results
        model_results_collection.delete_many({"dataset_type": "crop"})

        # Insert new results
        model_results_collection.insert_many(results)

        logger.info(f" {len(results)} model results saved to MongoDB")

    except Exception as e:
        logger.warning(f" Could not save to MongoDB: {str(e)}")
        logger.info("Results saved locally only")


#  Step 7  Print Final Summary 
def print_summary(results: list):
    """Print final model comparison table"""
    logger.info("\n" + "=" * 60)
    logger.info(" FINAL MODEL COMPARISON  CROP PREDICTION")
    logger.info("=" * 60)
    logger.info(
        f"{'Model':<25} {'Accuracy':>10} {'F1':>10} {'Time':>10}"
    )
    logger.info("-" * 60)

    for r in sorted(results, key=lambda x: x["accuracy"], reverse=True):
        flag = "" if r["is_best"] else "  "
        logger.info(
            f"{flag} {r['model_name']:<23} "
            f"{r['accuracy']:>9}% "
            f"{r['f1_score']:>9}% "
            f"{r['train_time']:>9}s"
        )
    logger.info("=" * 60)


#  Main 
def main():
    logger.info("=" * 60)
    logger.info("🌱 CropSense  Crop Model Training Started")
    logger.info(f"⏰ Started at: {datetime.utcnow()}")
    logger.info("=" * 60)

    # Step 1  Load dataset
    df = load_dataset()

    # Step 2  Preprocess
    X, y, feature_cols = preprocess_data(df)

    # Step 3  Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size    = TEST_SIZE,
        random_state = RANDOM_STATE,
        stratify     = y
    )
    logger.info(f" Train size: {len(X_train)} | Test size: {len(X_test)}")

    # Step 4  Scale features
    X_train_s, X_test_s, scaler = scale_features(X_train, X_test)

    # Step 5  Train all models
    results = train_all_models(X_train_s, X_test_s, y_train, y_test)

    # Step 6  Save best model
    best = save_best_model(results)

    # Step 7  Save to MongoDB
    save_results_to_db(results)

    # Step 8  Print summary
    print_summary(results)

    logger.info(f"\n Training complete!")
    logger.info(f" Best model: {best['model_name']} ({best['accuracy']}%)")
    logger.info(f"📁 Saved to  : {MODEL_PATH}")
    logger.info(f"⏰ Finished  : {datetime.utcnow()}")


if __name__ == "__main__":
    main()