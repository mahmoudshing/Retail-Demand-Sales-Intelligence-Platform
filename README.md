# 🟦 Retail Sales Prediction 🟧
### Machine Learning Regression & Analytics Project

> 🛍️ **Predicting transaction-level `Sales_Amount` using customer, product, pricing, and store/channel features.**

---

## 📌 Project Overview

This project builds an end-to-end supervised machine learning workflow to inspect, clean, explore, and predict retail transaction sales (`Sales_Amount`) from historical order records[cite: 1].

Starting from raw transactional data, the workflow covers initial diagnostic checks, text standardization, domain anomaly handling, sales formula consistency checks, feature filtering, missing-value imputation, exploratory data analysis (EDA), regression modeling, and visual reporting via an interactive **Streamlit** dashboard[cite: 1].

---

## 🎯 Project Objectives

- 🔎 Inspect dataset structure, column types, missingness, and duplicate records[cite: 1].
- 🔤 Standardize inconsistent categorical text labels across customer, location, product, payment, and order fields[cite: 1].
- 🧹 Flag and handle unusual or out-of-range values (`Customer_Age`, `Quantity`, `Discount_Percentage`, and product-level `Unit_Price`)[cite: 1].
- 🧮 Verify recorded `Sales_Amount` against expected discounted revenue (`Quantity * Unit_Price * (1 - Discount_Percentage / 100)`)[cite: 1].
- 📊 Explore distributions and patterns in `Sales_Amount`, `Quantity`, and `Unit_Price` through EDA[cite: 1].
- 🤖 Train, tune, and compare regression models—including **Decision Tree**, **Random Forest**, **K-Nearest Neighbors (KNN)**, **Linear Regression**, and **Support Vector Machine (SVM)**—using **MAE**, **RMSE**, and **R²**[cite: 1].
- 📈 Present insights and predictions through a **Streamlit** dashboard[cite: 1].

---

## 📊 Dataset Description

The notebook loads the dataset via `kagglehub` (`danielsowah123/retail-sales-dataset`), reading `Sales_transactions_2022_2025.csv` alongside `sales_data_dictionary.csv`[cite: 1].

| Dataset Information | Details |
|---|---|
| Source | Kaggle (`danielsowah123/retail-sales-dataset`)[cite: 1] |
| Primary File | `Sales_transactions_2022_2025.csv`[cite: 1] |
| Time Span | 2022–2025 (`Order_Year`)[cite: 1] |
| Raw Shape | 18,045 rows × 36 columns[cite: 1] |
| After Full Deduplication | 18,000 rows × 36 columns[cite: 1] |
| Filtered & Imputed Modeling Table | 17,991 rows × 19 columns (0 missing values)[cite: 1] |
| Target Variable | `Sales_Amount` (continuous regression target)[cite: 1] |

### Key Columns in Raw Dataset

- **Identifiers & People:** `Transaction_ID`, `Order_ID`, `Customer_ID`, `Customer_Name`, `Sales_Representative`[cite: 1]
- **Customer Attributes:** `Customer_Age`, `Customer_Gender`, `Customer_Segment`[cite: 1]
- **Time, Channel & Location:** `Order_Date`, `Order_Time`, `Order_Year`, `Sales_Channel`, `Store_ID`, `Store_Name`, `Country`, `Region`, `City`[cite: 1]
- **Product & Pricing:** `Product_ID`, `Product_Name`, `Product_Category`, `Product_Subcategory`, `Quantity`, `Unit_Price`, `Discount_Percentage`, `Sales_Amount`, `Cost_Amount`, `Profit`, `Inventory_Level`[cite: 1]
- **Fulfillment, Payment & Feedback:** `Payment_Method`, `Order_Status`, `Shipping_Method`, `Delivery_Days`, `Return_Flag`, `Return_Reason`, `Promotion_Code`, `Customer_Rating`[cite: 1]

---

## 🔍 Data Cleaning & Preprocessing Workflow

1. **Initial Inspection & Diagnostics:** Checked `.info()`, missing counts/percentages, and duplicates (45 full duplicate rows / `Transaction_ID` duplicates; 3,504 repeated `Order_ID`s; 13,163 repeated `Customer_ID`s)[cite: 1].
2. **Exact Deduplication:** Removed 45 identical rows, leaving 18,000 records[cite: 1].
3. **Text Standardization:** Trimmed whitespace, normalized casing, and unified variant labels across `Customer_Gender`, `Region`, `City`, `Product_Category`, `Payment_Method`, and `Order_Status`[cite: 1].
4. **Anomaly & Price Checks:**
   - Flagged `Customer_Age < 18` or `> 100` (3 rows) and set invalid ages to `NaN` for median imputation[cite: 1].
   - Inspected `Quantity <= 0` (8 rows) and `Discount_Percentage > 100` (1 row) in context[cite: 1].
   - Replaced `Unit_Price` values outside `[0.67 × product_median, 1.5 × product_median]` (3 rows) with their `Product_ID` median price[cite: 1].
5. **Sales Consistency Check:** Computed `Expected_Sales` and `Sales_Difference = Sales_Amount - Expected_Sales` to audit pricing discrepancies, then dropped those temporary columns prior to modeling[cite: 1].
6. **Feature Selection & Validity Filtering:** Dropped identifier/descriptive columns and `Cost_Amount` / `Profit`, filtered to `Quantity > 0` and `0 <= Discount_Percentage <= 100` (17,991 rows), and removed out-of-scope status/date/rating/return/delivery fields[cite: 1].
7. **Missing-Value Imputation:** Filled missing `Promotion_Code` with `"No_Promotion"`, missing `Customer_Gender` and `Payment_Method` with `"Unknown"`, and imputed `Customer_Age` and `Inventory_Level` with column medians[cite: 1].

> **Note:** In the current notebook, median and category imputations are applied before the train-test split; moving imputation inside a scikit-learn `Pipeline` fitted strictly on training folds is recommended to prevent data leakage[cite: 1].

---

## 📊 Exploratory Data Analysis (EDA)

The notebook includes univariate distributions (`histplot` with KDE / discrete counts) covering[cite: 1]:
- **`Sales_Amount`:** Strongly right-skewed—most transactions sit below 1,000, tapering sharply with extreme transactions extending past 14,000[cite: 1].
- **`Quantity`:** Concentrated in small unit counts (peaking at quantity 1 with ~9,000 rows, followed by 2–3, up to a max of 11 units)[cite: 1].
- **`Unit_Price`:** Right-skewed across low-to-mid priced items up to higher-ticket products[cite: 1].

---

## 🤖 Machine Learning Models & Evaluation

The target variable is **`Sales_Amount`** (`float64`)[cite: 1]. Models covered or being integrated into the notebook include:
- **Decision Tree Regressor**[cite: 1]
- **Random Forest Regressor** (with cross-validation hyperparameter tuning)[cite: 1]
- **K-Nearest Neighbors Regressor (KNN)** *(to be added)*
- **Linear Regression** *(to be added)*
- **Support Vector Machine Regressor (SVR)** *(to be added)*

### Evaluation Metrics
- **Mean Absolute Error (MAE)**[cite: 1]
- **Root Mean Squared Error (RMSE)**[cite: 1]
- **R² Score**[cite: 1]

---

## 📈 Streamlit Dashboard

An interactive **Streamlit** application pairs with the project to display sales metrics, exploratory visuals, and model insights for interactive exploration[cite: 1].

---

## 🛠️ Technologies & Tools

- **Python, Pandas, NumPy** – Data loading, cleaning, feature filtering, and numerical analysis[cite: 1]
- **Matplotlib, Seaborn** – Exploratory data visualizations[cite: 1]
- **Scikit-learn** – Preprocessing, cross-validation, and regression models[cite: 1]
- **KaggleHub** – Dataset retrieval[cite: 1]
- **Streamlit** – Interactive dashboard app[cite: 1]
- **Jupyter Notebook / Google Colab & Git/GitHub** – Experimentation and version control[cite: 1]

---

## 👥 Team Members

- Mahmoud Abdelmegeed[cite: 1]
- Menna Fawzy[cite: 1]
- Hazem Harby[cite: 1]
- Malak Mohamed[cite: 1]
- Safie eldin[cite: 1]

---

## 🚀 Next Steps

- Add and benchmark **KNN**, **Linear Regression**, and **SVR** alongside **Decision Tree** and **Random Forest** using identical splits and cross-validation[cite: 1].
- Move imputation and categorical encoding into a leakage-safe preprocessing pipeline[cite: 1].
- Connect and document the **Streamlit** dashboard setup/run instructions and latest model comparison metrics in the repo.
