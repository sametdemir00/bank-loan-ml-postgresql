import pandas as pd
import psycopg2
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split

DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "dbname": "bank_loan_db",
    "user": "postgres",
    "password": "4714"
}

def determine_package(row, prob):
    if prob < 0.50:
        return "Oneri Yok"
    if row["income"] >= 120 or prob >= 0.85:
        return "Yuksek Limit Paket"
    if row["income"] >= 70 or prob >= 0.65:
        return "Orta Limit Paket"
    return "Standart Paket"

def main():
    conn = psycopg2.connect(**DB_CONFIG)

    query = """
        SELECT
            c.customer_id,
            c.age,
            c.experience,
            c.income,
            c.family_size,
            c.cc_avg,
            c.education,
            p.mortgage,
            p.securities_account,
            p.cd_account,
            p.online_banking,
            p.credit_card,
            p.personal_loan
        FROM customers c
        JOIN customer_products p ON c.customer_id = p.customer_id
    """
    df = pd.read_sql_query(query, conn)

    df["experience"] = df["experience"].clip(lower=0)
    for col in ["securities_account", "cd_account", "online_banking", "credit_card"]:
        df[col] = df[col].astype(int)

    feature_cols = [
        "age", "experience", "income", "family_size", "cc_avg",
        "education", "mortgage", "securities_account", "cd_account",
        "online_banking", "credit_card"
    ]

    X = df[feature_cols]
    y = df["personal_loan"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(n_estimators=150, random_state=42, class_weight="balanced")
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print(f"Accuracy : {accuracy_score(y_test, y_pred):.4f}")
    print(f"Precision: {precision_score(y_test, y_pred):.4f}")
    print(f"Recall   : {recall_score(y_test, y_pred):.4f}")
    print(f"F1-Score : {f1_score(y_test, y_pred):.4f}")

    probabilities = model.predict_proba(X)[:, 1]
    cur = conn.cursor()
    cur.execute("DELETE FROM loan_recommendations")

    for idx, row in df.iterrows():
        prob = float(probabilities[idx])
        offer = bool(prob >= 0.50)
        package = determine_package(row, prob)
        cur.execute(
            """
            INSERT INTO loan_recommendations (customer_id, model_name, loan_probability, recommended_offer, recommended_package)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (int(row["customer_id"]), "RandomForest", round(prob, 4), offer, package)
        )

    conn.commit()
    cur.close()
    conn.close()
    print("Oneriler loan_recommendations tablosuna kaydedildi.")

if __name__ == "__main__":
    main()