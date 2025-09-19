import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score

# Load dataset
df = pd.read_csv("train_traffic_dataset.csv")

# Encode categorical variables
le_train = LabelEncoder()
le_station = LabelEncoder()
le_priority = LabelEncoder()

df["Train_ID"] = le_train.fit_transform(df["Train_ID"])
df["Station"] = le_station.fit_transform(df["Station"])
df["Priority"] = le_priority.fit_transform(df["Priority"])

# Features and target
X = df[["Train_ID", "Station", "Arrival_Minutes", "Departure_Minutes", "Track_No", "Priority", "Delay_Minutes"]]
y = df["Collision_Risk"]

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier(n_estimators=200, random_state=42)
model.fit(X_train, y_train)

# Predictions
y_pred = model.predict(X_test)

# Evaluation
print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))
