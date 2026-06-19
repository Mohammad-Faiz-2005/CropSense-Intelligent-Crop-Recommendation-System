# 
# CropSense  Fertilizer Prediction Model Training
# Trains & evaluates all 7 ML models on fertilizer dataset
# Saves best model as fertilizer_model.pkl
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
    classification_report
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
DATASET_PATH = os.path.join(BASE_DIR, "datasets", "fertilizer_prediction.csv")
MODEL_PATH   = os.path.join(BASE_DIR, "fertilizer_model.pkl")
ENCODER_PATH = os.path.join(BASE_DIR, "fertilizer_encoder.pkl")


#  Step 1  Load Dataset 
def load_dataset() -> pd.DataFrame:
    """Load and validate fertilizer prediction dataset"""
    try:
        logger.info("📂 Loading fertilizer dataset...")

        if not os.path.exists(DATASET_PATH):
            raise FileNotFoundError(
                f"Dataset not found at: {DATASET_PATH}\n"
                "Download from: kaggle.com/datasets/gdabhishek/fertilizer-prediction"
            )

        df = pd.read_csv(DATASET_PATH)

        logger.info(f" Dataset loaded: {df.shape[0]} rows, {df.shape[1]} cols")
        logger.info(f" Columns found: {df.columns.tolist()}")

        return df

    except FileNotFoundError as e:
        logger.error(f" {str(e)}")
        sys.exit(1)

    except Exception as e:
        logger.error(f" Dataset loading error: {str(e)}")
        sys.exit(1)


#  Step 2  Preprocess Data 
def preprocess_data(df: pd.DataFrame):
    """
    Clean and preprocess fertilizer dataset.
    Handles categorical encoding for soil type & crop type.
    Performs data augmentation to increase dataset size.
    """
    try:
        logger.info("🔧 Preprocessing fertilizer dataset...")

        #  Standardize Column Names 
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

        logger.info(f" Standardized columns: {df.columns.tolist()}")

        #  Handle Missing Values 
        missing = df.isnull().sum()
        if missing.any():
            logger.warning(f" Missing values:\n{missing[missing > 0]}")
            df = df.dropna()

        #  Handle Duplicates 
        dupes = df.duplicated().sum()
        if dupes > 0:
            logger.warning(f" {dupes} duplicates found  removing")
            df = df.drop_duplicates()

        #  Encode Categorical Columns 
        label_encoders = {}
        cat_columns    = df.select_dtypes(include=["object"]).columns.tolist()

        # Remove target column from cat_columns
        target_col = "fertilizer_name" if "fertilizer_name" in df.columns else df.columns[-1]
        cat_columns = [c for c in cat_columns if c != target_col]

        logger.info(f" Encoding categorical columns: {cat_columns}")

        for col in cat_columns:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            label_encoders[col] = le

        #  Encode Target Column 
        target_encoder    = LabelEncoder()
        df[target_col]    = target_encoder.fit_transform(
            df[target_col].astype(str)
        )
        label_encoders[target_col] = target_encoder

        # Save encoder
        with open(ENCODER_PATH, "wb") as f:
            pickle.dump(label_encoders, f)
        logger.info(f" Encoders saved: {ENCODER_PATH}")

        #  Feature & Target Split 
        feature_cols = [c for c in df.columns if c != target_col]
        X            = df[feature_cols].values
        y            = df[target_col].values

        logger.info(f" Feature cols  : {feature_cols}")
        logger.info(f" Features shape: {X.shape}")
        logger.info(f" Target shape  : {y.shape}")
        logger.info(
            f" Classes found : "
            f"{target_encoder.classes_.tolist()}"
        )

        #  Data Augmentation (Small Dataset Fix) 
        logger.info("🔄 Applying data augmentation...")
        X_aug, y_aug = augment_data(X, y)
        logger.info(
            f" Augmented size: {X_aug.shape[0]} rows "
            f"(original: {X.shape[0]})"
        )

        return X_aug, y_aug, feature_cols, target_encoder

    except Exception as e:
        logger.error(f" Preprocessing error: {str(e)}")
        sys.exit(1)


#  Data Augmentation 
def augment_data(
    X: np.ndarray,
    y: np.ndarray,
    factor: int = 5
) -> tuple:
    """
    Augment small dataset by adding Gaussian noise to features.
    Multiplies dataset size by factor (default 5x).
    Helps prevent overfitting on small fertilizer dataset.
    """
    try:
        X_aug = [X]
        y_aug = [y]

        for _ in range(factor - 1):
            noise   = np.random.normal(0, 0.05, X.shape)
            X_noisy = X + noise
            X_aug.append(X_noisy)
            y_aug.append(y)

        return np.vstack(X_aug), np.hstack(y_aug)

    except Exception as e:
        logger.warning(f" Augmentation failed: {str(e)}  using original")
        return X, y


#  Step 3  Scale Features 
def scale_features(X_train, X_test):
    """Normalize features using StandardScaler"""
    try:
        logger.info("⚖️  Scaling features...")

        scaler         = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled  = scaler.transform(X_test)

        logger.info(" Features scaled successfully")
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
    logger.info("🤖 Training all 7 ML models on fertilizer dataset...")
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
            accuracy  = round(
                accuracy_score(y_test, y_pred) * 100, 2
            )
            precision = round(
                precision_score(
                    y_test, y_pred,
                    average="weighted",
                    zero_division=0
                ) * 100, 2
            )
            recall    = round(
                recall_score(
                    y_test, y_pred,
                    average="weighted",
                    zero_division=0
                ) * 100, 2
            )
            f1        = round(
                f1_score(
                    y_test, y_pred,
                    average="weighted",
                    zero_division=0
                ) * 100, 2
            )

            #  Cross Validation 
            cv_scores = cross_val_score(
                model, X_train, y_train,
                cv=CV_FOLDS, scoring="accuracy"
            )
            cv_mean = round(cv_scores.mean() * 100, 2)
            cv_std  = round(cv_scores.std()  * 100, 2)

            #  Classification Report 
            report = classification_report(
                y_test, y_pred,
                zero_division=0,
                output_dict=True
            )

            #  Log Results 
            logger.info(f"   Accuracy    : {accuracy}%")
            logger.info(f"   Precision   : {precision}%")
            logger.info(f"   Recall      : {recall}%")
            logger.info(f"   F1 Score    : {f1}%")
            logger.info(f"   CV Score    : {cv_mean}% ± {cv_std}%")
            logger.info(f"   Train Time  : {train_time}s")

            results.append({
                "model_name"  : model_name,
                "short_name"  : config["short_name"],
                "description" : config["description"],
                "dataset_type": "fertilizer",
                "accuracy"    : accuracy,
                "precision"   : precision,
                "recall"      : recall,
                "f1_score"    : f1,
                "cv_mean"     : cv_mean,
                "cv_std"      : cv_std,
                "train_time"  : train_time,
                "is_best"     : False,
                "trained_at"  : datetime.utcnow().isoformat()
            })

        except Exception as e:
            logger.error(
                f" Failed to train {model_name}: {str(e)}"
            )
            continue

    return results


#  Step 5  Save Best Model 
def save_best_model(results: list) -> dict:
    """Save the best performing fertilizer model"""
    try:
        # Sort by accuracy
        results_sorted = sorted(
            results,
            key=lambda x: x["accuracy"],
            reverse=True
        )

        # Mark best
        best_result         = results_sorted[0]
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
            os.path.dirname(
                os.path.dirname(os.path.abspath(__file__))
            )
        )
        from database import model_results_collection

        # Clear old results
        model_results_collection.delete_many(
            {"dataset_type": "fertilizer"}
        )

        # Insert new results
        model_results_collection.insert_many(results)

        logger.info(
            f" {len(results)} fertilizer model "
            f"results saved to MongoDB"
        )

    except Exception as e:
        logger.warning(f" Could not save to MongoDB: {str(e)}")
        logger.info("Results saved locally only")


#  Step 7  Print Final Summary 
def print_summary(results: list):
    """Print final model comparison table"""
    logger.info("\n" + "=" * 60)
    logger.info(" FINAL MODEL COMPARISON  FERTILIZER PREDICTION")
    logger.info("=" * 60)
    logger.info(
        f"{'Model':<25} {'Accuracy':>10} "
        f"{'F1':>10} {'Time':>10}"
    )
    logger.info("-" * 60)

    for r in sorted(
        results,
        key=lambda x: x["accuracy"],
        reverse=True
    ):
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
    logger.info("🌱 CropSense  Fertilizer Model Training Started")
    logger.info(f"⏰ Started at: {datetime.utcnow()}")
    logger.info("=" * 60)

    # Step 1  Load dataset
    df = load_dataset()

    # Step 2  Preprocess + augment
    X, y, feature_cols, encoder = preprocess_data(df)

    # Step 3  Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y,
        test_size    = TEST_SIZE,
        random_state = RANDOM_STATE,
        stratify     = y
    )
    logger.info(
        f" Train: {len(X_train)} | Test: {len(X_test)}"
    )

    # Step 4  Scale features
    X_train_s, X_test_s, scaler = scale_features(X_train, X_test)

    # Step 5  Train all models
    results = train_all_models(
        X_train_s, X_test_s,
        y_train,   y_test
    )

    # Step 6  Save best model
    best = save_best_model(results)

    # Step 7  Save to MongoDB
    save_results_to_db(results)

    # Step 8  Print summary
    print_summary(results)

    logger.info(f"\n Training complete!")
    logger.info(
        f" Best model : {best['model_name']} "
        f"({best['accuracy']}%)"
    )
    logger.info(f"📁 Saved to   : {MODEL_PATH}")
    logger.info(f"⏰ Finished   : {datetime.utcnow()}")


if __name__ == "__main__":
    main()