import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
import joblib

# Load dataset
data = pd.read_csv("ml/career_dataset.csv")

print("Dataset shape:", data.shape)
print(data.head())

# Features and target
X = data.iloc[:, :-1]
y = data.iloc[:, -1]

# Find categorical columns
categorical_columns = X.select_dtypes(include=["object", "string"]).columns
numeric_columns = X.select_dtypes(exclude=["object"]).columns

# Encode categorical columns
preprocessor = ColumnTransformer(
    transformers=[
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_columns)
    ],
    remainder="passthrough"
)

# Transform features
X_encoded = preprocessor.fit_transform(X)

# Train-Test Split
X_train, X_test, y_train, y_test = train_test_split(
    X_encoded,
    y,
    test_size=0.2,
    random_state=42
)

# -------------------------
# Decision Tree
# -------------------------
dt_model = DecisionTreeClassifier(random_state=42)
dt_model.fit(X_train, y_train)

dt_pred = dt_model.predict(X_test)

dt_accuracy = accuracy_score(y_test, dt_pred)

print("Decision Tree Accuracy:", dt_accuracy)

# -------------------------
# Random Forest
# -------------------------
rf_model = RandomForestClassifier(
    n_estimators=100,
    random_state=42
)

rf_model.fit(X_train, y_train)

rf_pred = rf_model.predict(X_test)

rf_accuracy = accuracy_score(y_test, rf_pred)

print("Random Forest Accuracy:", rf_accuracy)

# -------------------------
# Select Best Model
# -------------------------
if rf_accuracy >= dt_accuracy:
    best_model = rf_model
    print("Random Forest selected as best model")
else:
    best_model = dt_model
    print("Decision Tree selected as best model")

# -------------------------
# Save Model + Preprocessor
# -------------------------
joblib.dump(best_model, "ml/career_model.pkl")
joblib.dump(preprocessor, "ml/preprocessor.pkl")

print("Model saved successfully!")
print("Preprocessor saved successfully!")