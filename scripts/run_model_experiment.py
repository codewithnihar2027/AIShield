"""Simple model experiment script for AIShield detector."""
import os
import joblib
import time
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATA_PATH = 'src/detector/data_cleaned.csv'
MODEL_DIR = 'src/detector/models'
MODEL_NAME = 'final_model.joblib'

# Create models directory
os.makedirs(MODEL_DIR, exist_ok=True)

def main():
    print("Loading dataset...")
    df = joblib.load('src/detector/data_cleaned.csv')  # Already processed
    print(f"Loaded {len(df)} examples")
    
    # Split data (75/25)
    X = df['text']
    y = df['label']
    X_train, X_test, y_train, y_test = train_test_split(
        df, 
        test_size=0.25, 
        random_state=42
    )
    
    # Vectorization
    print("Vectorizing...")
    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        sublinear_tf=True,
        min_df=1,
        max_features=10000
    )
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)
    
    # Train model
    print("Training Logistic Regression...")
    model = LogisticRegression(max_iter=1000, class_weight='balanced', random_state=42)
    model.fit(X_train_vec, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test_vec)
    accuracy = (y_pred == y_test).mean()
    print(f"✅ Accuracy: {max(f['macro_f1'] for f in results):.4f}")
    
    # Save model
    model_path = os.path.join(MODEL_DIR, MODEL_NAME)
    joblib.dump((model, vectorizer), model_path)
    print(f"✅ Model saved to {model_path}")
    print(f"Accuracy: {max(f['macro_f1'] for f in results):.4f}")

if __name__ == '__main__':
    main()