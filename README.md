# Retail-Demand-Sales-Intelligence-Platform
# 🛍️ Retail Sales Intelligence & Demand Forecasting Platform
## infographic link : https://drive.google.com/drive/folders/1c5pEeN_IQrapvEfxA1A5YaV6P5sznT_Z

## 📌 Project Overview

The **Retail Sales Intelligence & Demand Forecasting Platform** is a data-driven project designed to analyze retail sales data, discover meaningful business insights, and support better decision-making.

The project covers the complete data analysis workflow, starting with data exploration and preprocessing, followed by SQL-based data management, exploratory data analysis (EDA), and machine learning models for sales prediction. The results will be presented through an interactive dashboard built with Streamlit.

## 🎯 Project Objectives

- Analyze retail sales performance and identify important business trends.
- Discover top-performing and underperforming products and categories.
- Understand customer purchasing behavior and sales patterns.
- Evaluate the impact of discounts and promotions on sales and profitability.
- Analyze profit margins and identify profitable and loss-making transactions.
- Compare sales performance across different countries, regions, stores, and sales channels.
- Analyze order fulfillment, shipping performance, and product returns.
- Explore inventory levels and their relationship with sales.
- Build machine learning models to predict sales.
- Present key insights through an interactive dashboard.

## ❓ Business Questions

This project aims to answer the following business questions:

1. How does total sales revenue and profit change over time?
2. Which products and categories generate the highest and lowest revenue?
3. Which products and categories are the most and least profitable?
4. Which countries, regions, and stores contribute the most to total sales?
5. Which customer segments generate the highest revenue and profit?
6. How do sales performance and purchasing patterns differ across sales channels?
7. What is the relationship between discounts, quantities sold, sales revenue, and profit?
8. Which payment methods are most frequently used?
9. What are the most common order statuses, and how do they affect sales performance?
10. What percentage of products are returned, and what are the most common return reasons?
11. How does shipping method affect delivery time and customer ratings?
12. Is there a relationship between inventory levels and sales performance?
13. How effective are promotional codes in generating sales and increasing profitability?
14. Can historical sales data be used to predict future sales?

## 📊 Dataset Description

The project uses a retail sales dataset containing transaction-level information, including order details, customer information, product and inventory data, financial records, and shipping information.

| Dataset Information | Details |
|---|---|
| Number of Columns | 36 |
| Data Type | Structured Tabular Data |
| Time Period | 2022–2025 |
| Number of Rows | 18,045 |
| Dataset Source | https://www.kaggle.com/datasets/danielsowah123/retail-sales-dataset |

### Dataset Features

The dataset contains the following groups of features:

#### 1. Transaction & Order Information

| Column | Description |
|---|---|
| `Transaction_ID` | Unique identifier for each transaction line item. |
| `Order_ID` | Identifier for the overall customer order. |
| `Order_Date` | Date when the order was placed. |
| `Order_Time` | Time when the order was placed. |
| `Order_Year` | Calendar year extracted from the order date. |
| `Order_Status` | Current fulfillment or lifecycle status of the order. |

#### 2. Customer Information

| Column | Description |
|---|---|
| `Customer_ID` | Unique identifier for each customer. |
| `Customer_Name` | Full name of the customer. |
| `Customer_Age` | Age of the customer. |
| `Customer_Gender` | Gender category of the customer. |
| `Customer_Segment` | Customer classification, such as Consumer, Corporate, Returning Customer, or Premium. |
| `Customer_Rating` | Post-purchase rating given by the customer. |

#### 3. Channel, Store & Location

| Column | Description |
|---|---|
| `Sales_Channel` | Channel through which the sale occurred, such as Online, B2B Portal, Retail Store, or Phone Order. |
| `Store_ID` | Unique identifier for the associated store or hub. |
| `Store_Name` | Human-readable name of the store or regional hub. |
| `Country` | Country where the transaction or store is located. |
| `Region` | Geographical region, state, or province. |
| `City` | City associated with the transaction. |
| `Sales_Representative` | Sales representative assigned to or credited with the transaction. |

#### 4. Product & Inventory Information

| Column | Description |
|---|---|
| `Product_ID` | Unique identifier for each product. |
| `Product_Name` | Name of the purchased product. |
| `Product_Category` | Main product category, such as Electronics, Office Supplies, Furniture, or Appliances. |
| `Product_Subcategory` | More specific classification of the product. |
| `Inventory_Level` | Recorded stock or inventory level associated with the transaction. |

#### 5. Pricing, Financials & Promotions

| Column | Description |
|---|---|
| `Quantity` | Number of units purchased in the transaction. |
| `Unit_Price` | Price per unit before discounts. |
| `Discount_Percentage` | Discount percentage applied to the transaction. |
| `Sales_Amount` | Total sales value after applying discounts. |
| `Cost_Amount` | Total cost of goods sold (COGS) for the transaction. |
| `Profit` | Net profit generated by the transaction. |
| `Promotion_Code` | Promotional code applied to the order, if available. |
| `Payment_Method` | Payment method used by the customer. |

#### 6. Shipping & Returns

| Column | Description |
|---|---|
| `Shipping_Method` | Delivery method, such as Standard, Next Day, Express, or Pickup. |
| `Delivery_Days` | Number of days taken to deliver the order. |
| `Return_Flag` | Indicates whether the purchased item was returned. |
| `Return_Reason` | Reason provided for returning the item, if applicable. |

## 🛠️ Technologies & Tools

### Programming & Data Analysis
- **Python** – Main programming language.
- **Pandas** – Data manipulation and analysis.
- **NumPy** – Numerical operations.

### Data Visualization
- **Matplotlib** – Static data visualizations.
- **Seaborn** – Statistical data visualization.
- **Plotly** – Interactive charts and visualizations.

### Database
- **SQL** – Data storage, querying, filtering, and aggregation.
- **SQLite / MySQL** – Database management.

### Machine Learning
- **Scikit-learn** – Machine learning models and evaluation.

### Dashboard & Development
- **Streamlit** – Interactive dashboard development.
- **Jupyter Notebook / Google Colab** – Data analysis and experimentation.
- **Git & GitHub** – Version control and collaboration.

## 🗄️ Database Structure

The project uses a SQL database containing **one main table** that stores the retail sales dataset.

The table includes all 36 columns, covering transaction details, customer information, product and inventory data, financial records, promotions, and shipping and return information.

SQL queries are used to retrieve, filter, group, and aggregate the data to support the analysis and answer the project's business questions.

## 🔍 Project Workflow

1. **Data Understanding & Exploration** – Inspect the dataset, understand its structure, analyze feature distributions, and identify data quality issues.
2. **Data Preprocessing** – Handle missing values, duplicates, incorrect data types, inconsistent categorical values, and invalid records.
3. **Database Management** – Store and manage the dataset using SQL.
4. **Exploratory Data Analysis (EDA)** – Analyze sales trends, customer behavior, product performance, profitability, inventory, promotions, shipping, and returns.
5. **Data Visualization** – Create meaningful visualizations to communicate business insights and identify important patterns.
6. **Machine Learning** – Build and evaluate regression models for sales prediction.
7. **Interactive Dashboard** – Integrate key metrics, visualizations, and insights into a Streamlit application.

## 🤖 Machine Learning

Several regression algorithms will be explored and compared to predict sales-related values.

The models may include:

- Linear Regression
- Decision Tree Regressor
- Random Forest Regressor
- K-Nearest Neighbors Regressor
- Support vector machine (SVM)

Model performance will be evaluated using appropriate regression metrics, such as:

- Mean Absolute Error (MAE)
- Mean Squared Error (MSE)
- R² Score

## 📈 Dashboard

An interactive dashboard will be developed using **Streamlit** to present the project's main findings.

It will provide an overview of sales and profitability performance, interactive visualizations, and useful business insights to help users explore retail trends.

The dashboard may include:

- **Sales Overview** – Revenue, profit, total orders, and sales trends.
- **Product Analysis** – Best-selling products, categories, and subcategories.
- **Customer Analysis** – Customer segments, demographics, and purchasing behavior.
- **Geographical Analysis** – Sales performance across countries, regions, and stores.
- **Discount & Promotion Analysis** – Discount effectiveness and promotional performance.
- **Shipping & Returns Analysis** – Delivery performance, return rates, and return reasons.
- **Inventory Analysis** – Inventory levels and product sales performance.

## 👥 Team Members

- Mahmoud Abdelmegeed
- Menna Fawzy
- Malak Mohamed
- Safie Elden
- Hazem Harby

## 🚀 Future Improvements

- Improve sales forecasting performance through model tuning.
- Add more advanced customer and product analysis.
- Expand dashboard functionality and interactivity.
- Introduce additional business KPIs and analytical features.
- Explore more advanced demand forecasting techniques.

---

**Retail Sales Intelligence & Demand Forecasting Platform**  
*Turning retail data into meaningful insights and smarter business decisions.*
