CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY,
    age INTEGER NOT NULL,
    experience INTEGER NOT NULL,
    income INTEGER NOT NULL,
    zip_code VARCHAR(15),
    family_size INTEGER NOT NULL,
    cc_avg NUMERIC(8,2) NOT NULL,
    education SMALLINT NOT NULL
);

CREATE TABLE customer_products (
    product_record_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    mortgage INTEGER NOT NULL DEFAULT 0,
    personal_loan SMALLINT NOT NULL,
    securities_account BOOLEAN NOT NULL,
    cd_account BOOLEAN NOT NULL,
    online_banking BOOLEAN NOT NULL,
    credit_card BOOLEAN NOT NULL
);

CREATE TABLE loan_recommendations (
    recommendation_id SERIAL PRIMARY KEY,
    customer_id INTEGER NOT NULL REFERENCES customers(customer_id) ON DELETE CASCADE,
    model_name VARCHAR(50) NOT NULL,
    loan_probability NUMERIC(5,4) NOT NULL,
    recommended_offer BOOLEAN NOT NULL,
    recommended_package VARCHAR(50) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_customer_products_customer_id ON customer_products(customer_id);
CREATE INDEX idx_loan_recommendations_customer_id ON loan_recommendations(customer_id);
CREATE INDEX idx_loan_recommendations_package ON loan_recommendations(recommended_package);