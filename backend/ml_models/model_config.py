# 
# CropSense  ML Model Configuration
# Defines all 7 ML models with hyperparameters
# Used by both train_crop.py & train_fertilizer.py
# 

from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier

# 
# All 7 models with optimized hyperparameters
# Each model has:
#   - name        : Display name for UI
#   - short_name  : Short code for storage
#   - model       : Initialized model instance
#   - description : What the model does
# 

MODELS = [
    {
        "name"        : "Random Forest",
        "short_name"  : "RF",
        "description" : "Ensemble of 200 decision trees  votes majority",
        "model"       : RandomForestClassifier(
            n_estimators      = 200,
            max_depth         = None,
            min_samples_split = 2,
            min_samples_leaf  = 1,
            max_features      = "sqrt",
            bootstrap         = True,
            random_state      = 42,
            n_jobs            = -1,
            verbose           = 0
        )
    },
    {
        "name"        : "XGBoost",
        "short_name"  : "XGB",
        "description" : "Gradient boosting  builds trees sequentially",
        "model"       : XGBClassifier(
            n_estimators      = 200,
            max_depth         = 6,
            learning_rate     = 0.1,
            subsample         = 0.8,
            colsample_bytree  = 0.8,
            use_label_encoder = False,
            eval_metric       = "mlogloss",
            random_state      = 42,
            verbosity         = 0
        )
    },
    {
        "name"        : "Decision Tree",
        "short_name"  : "DT",
        "description" : "Single tree  splits data by best feature",
        "model"       : DecisionTreeClassifier(
            max_depth         = 10,
            min_samples_split = 5,
            min_samples_leaf  = 2,
            criterion         = "gini",
            random_state      = 42
        )
    },
    {
        "name"        : "K-Nearest Neighbors",
        "short_name"  : "KNN",
        "description" : "Finds K nearest data points  majority vote",
        "model"       : KNeighborsClassifier(
            n_neighbors = 5,
            weights     = "distance",
            algorithm   = "auto",
            metric      = "euclidean",
            n_jobs      = -1
        )
    },
    {
        "name"        : "Support Vector Machine",
        "short_name"  : "SVM",
        "description" : "Finds best hyperplane to separate classes",
        "model"       : SVC(
            kernel      = "rbf",
            C           = 10,
            gamma       = "scale",
            probability = True,
            random_state= 42
        )
    },
    {
        "name"        : "Naive Bayes",
        "short_name"  : "NB",
        "description" : "Probabilistic model based on Bayes theorem",
        "model"       : GaussianNB(
            var_smoothing = 1e-9
        )
    },
    {
        "name"        : "Logistic Regression",
        "short_name"  : "LR",
        "description" : "Linear model  finds decision boundary",
        "model"       : LogisticRegression(
            max_iter    = 1000,
            C           = 1.0,
            solver      = "lbfgs",
            multi_class = "multinomial",
            random_state= 42,
            n_jobs      = -1
        )
    }
]


#  Best Model Config 
# Model used in production for predictions
PRODUCTION_MODEL = "Random Forest"

#  Evaluation Metrics 
# Metrics used to compare all models
EVALUATION_METRICS = [
    "accuracy",
    "precision",
    "recall",
    "f1_score",
    "train_time"
]

#  Train/Test Split 
TEST_SIZE    = 0.20   # 20% for testing
RANDOM_STATE = 42     # For reproducibility

#  Cross Validation 
CV_FOLDS = 5          # 5-fold cross validation

#  Helper  Get Model by Name 
def get_model_by_name(name: str):
    """Get model config by name"""
    for m in MODELS:
        if m["name"] == name or m["short_name"] == name:
            return m
    return None

#  Helper  Get All Model Names 
def get_all_model_names() -> list:
    """Get list of all model names"""
    return [m["name"] for m in MODELS]