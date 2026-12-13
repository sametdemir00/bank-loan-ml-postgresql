import pandas as pd
import psycopg2

DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "dbname": "bank_loan_db",
    "user": "postgres",
    "password": "4714"
}

CSV_PATH = "Bank_Personal_Loan_Modelling.csv"

def main():
    df = pd.read_csv(CSV_PATH)
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()

    for _, row in df.iterrows():
        customer_id = int(row["ID_Customer"])
        age = int(row["Age"])
        experience = int(row["Experience"])
        income = int(row["Income"])
        zip_code = str(row["ZIP Code"])
        family_size = int(row["Family"])
        cc_avg = float(row["CCAvg"])
        education = int(row["Education"])

        cur.execute(
            """
            INSERT INTO customers (customer_id, age, experience, income, zip_code, family_size, cc_avg, education)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (customer_id) DO NOTHING
            """,
            (customer_id, age, experience, income, zip_code, family_size, cc_avg, education)
        )

        mortgage = int(row["Mortgage"])
        personal_loan = int(row["Personal Loan"])
        securities_account = bool(int(row["Securities Account"]))
        cd_account = bool(int(row["CD Account"]))
        online_banking = bool(int(row["Online"]))
        credit_card = bool(int(row["CreditCard"]))

        cur.execute(
            """
            INSERT INTO customer_products (customer_id, mortgage, personal_loan, securities_account, cd_account, online_banking, credit_card)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (customer_id, mortgage, personal_loan, securities_account, cd_account, online_banking, credit_card)
        )

    conn.commit()
    cur.close()
    conn.close()
    print("Veriler basariyla PostgreSQL tablolarina aktarildi.")

if __name__ == "__main__":
    main()