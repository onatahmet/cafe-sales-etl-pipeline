# ☕ Cafe Sales: End-to-End Data Cleaning & Analytics Pipeline

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.0+-darkgreen.svg)](https://pandas.pydata.org/)
[![NumPy](https://img.shields.io/badge/NumPy-Scientific-blue.svg)](https://numpy.org/)
[![Matplotlib](https://img.shields.io/badge/Matplotlib-Visualization-orange.svg)](https://matplotlib.org/)
[![Logging](https://img.shields.io/badge/Logging-Production--Ready-success.svg)](https://docs.python.org/3/library/logging.html)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](#-license)

A production-style **Data Cleaning & Analytics Pipeline** developed in Python using Object-Oriented Programming (OOP), rule-based data imputation, memory optimization and centralized logging.

The project transforms the **Cafe Sales (Dirty Data for Cleaning Training)** dataset into a clean, analysis-ready dataset suitable for Exploratory Data Analysis (EDA).

---

# 📷 Project Preview

<p align="center">
  <img src="images/product_performance.png" width="48%">
  <img src="images/payment_method_distribution.png" width="48%">
</p>

<p align="center">
  <img src="images/weekly_sales_trend.png" width="48%">
  <img src="images/monthly_sales_trend.png" width="48%">
</p>

---

# 📌 Table of Contents

- Project Overview
- Features
- Project Structure
- Technologies
- Cleaning Pipeline
- Memory Optimization
- Logging Architecture
- Exploratory Data Analysis
- Installation
- Usage
- Future Improvements
- License

---

# 📖 Project Overview

Real-world datasets rarely arrive in a clean format.

The original Cafe Sales dataset contains

- Missing values
- Incorrect data types
- Duplicate rows
- Invalid categorical values
- Inconsistent formatting
- Logical inconsistencies
- Missing financial information

Instead of filling missing values randomly, this project reconstructs the data using **business rules** and **deductive reasoning**.

For example,

Instead of

```
Item = NaN
```

the project determines the correct product from

```
Price Per Unit
```

making the recovered values significantly more reliable than traditional imputation methods.

---

# 🎯 Project Goals

The primary objectives of this project are:

✅ Build a reusable OOP cleaning architecture

✅ Standardize raw data

✅ Recover missing product names

✅ Recover missing financial information

✅ Optimize memory usage

✅ Create production-level logging

✅ Produce an analysis-ready dataset

---

# ⭐ Features

## Data Cleaning

- Duplicate removal
- Missing value handling
- Invalid value detection
- Category normalization
- Numeric conversion
- Data type optimization

---

## Deductive Imputation

Missing product names are inferred using

```
price_per_unit
```

instead of random filling.

Example:

| Price | Product |
|-------:|---------|
|1.0|Cookie|
|1.5|Tea|
|2.0|Coffee|
|5.0|Salad|

---

## Formula-Based Imputation

Financial columns are reconstructed using business formulas.

```
Total = Quantity × Price
```

```
Quantity = Total / Price
```

```
Price = Total / Quantity
```

This significantly reduces information loss.

---

## Memory Optimization

The project minimizes memory consumption by

- converting object → category
- converting object → string
- numeric downcasting
- removing unnecessary duplicates

---

## Production Logging

Every cleaning step is logged using

- Console Handler
- Rotating File Handler

making debugging and monitoring much easier.

---

# 📂 Project Structure

```text
DATA_CLEANING
│
├── data
│   ├── raw
│   │   └── dirty_cafe_sales.csv
│   │
│   └── processed
│       └── clean_cafe_sales.csv
│
├── images
│   ├── monthly_sales_trend.png
│   ├── payment_method_distribution.png
│   ├── product_performance.png
│   └── weekly_sales_trend.png
│
├── logs
│   └── uygulama_YYYYMMDD.log
│
├── src
│   ├── __init__.py
│   ├── Data_Cleaning.py
│   └── logging_config.py
│
├── analiz.ipynb
├── requirements.txt
├── README.md
└── .gitignore
```

---

# 🛠 Technologies Used

| Category | Libraries |
|-----------|-----------|
| Language | Python 3.10+ |
| Data Manipulation | Pandas |
| Numerical Computing | NumPy |
| Visualization | Matplotlib |
| Statistical Visualization | Seaborn |
| Logging | Logging Module |
| Utilities | OS, Datetime |

---

# 🚀 Data Cleaning Pipeline

The cleaning pipeline executes several sequential stages.

---

# 1. Column Standardization

Original

```
Price Per Unit
```

↓

```
price_per_unit
```

Operations

- lowercase conversion
- whitespace removal
- underscore replacement

---

# 2. Duplicate Removal

Completely duplicated rows are removed using

```python
drop_duplicates()
```

This prevents duplicate transactions from affecting the analysis.

---

# 3. Text Cleaning

Applied on

- item
- payment_method
- location

Operations

- strip()
- lower()
- invalid value replacement
- unknown normalization

Examples

```
 Coffee
```

↓

```
coffee
```

```
ERROR
```

↓

```
NaN
```

---

# 4. Data Type Conversion

String representations of numbers are converted into numeric values using

```python
pd.to_numeric(errors="coerce")
```

Invalid entries automatically become

```
NaN
```

making them easier to process later.

---

# 5. Recovering Missing Product Names

Instead of replacing missing products randomly,

the algorithm searches for unique relationships between

```
price_per_unit
```

and

```
item
```
The following mapping is used:

| Price Per Unit | Product |
|---------------:|---------|
| 1.0 | Cookie |
| 1.5 | Tea |
| 2.0 | Coffee |
| 5.0 | Salad |

For example,

```
price_per_unit = 2.0
```

↓

```
item = coffee
```

This rule-based approach recovers a large portion of missing product names without introducing random values.

Unknown products that cannot be inferred are labeled as:

```
unknown
```

---

# 6. Formula-Based Financial Imputation

The three financial columns are logically dependent:

```
Quantity
Price Per Unit
Total Spent
```

The pipeline reconstructs missing values using business formulas.

### Missing Quantity

```
Quantity = Total Spent / Price Per Unit
```

---

### Missing Price

```
Price Per Unit = Total Spent / Quantity
```

---

### Missing Total

```
Total Spent = Quantity × Price Per Unit
```

This strategy allows the dataset to preserve real business relationships.

---

# 7. Group Median Imputation

If values still remain missing after applying business rules,

they are filled using the median value of each product group.

Example

```python
df.groupby("item")["price_per_unit"].transform("median")
```

Using the median instead of the mean makes the imputation more robust against outliers.

---

# 8. Memory Optimization

After cleaning is completed, the dataset is optimized to reduce memory usage.

Optimizations include:

- object → category
- object → string
- integer downcasting
- float downcasting

Benefits:

- Lower RAM usage
- Faster processing
- Better scalability

---

# 🪵 Logging Architecture

A centralized logging configuration is implemented in

```
src/logging_config.py
```

using Python's `dictConfig`.

The logger writes information to both:

- Console
- Log File

Each log entry contains:

- Timestamp
- Log Level
- File Name
- Line Number
- Message

Example

```text
2026-01-10 14:33:02 | INFO | Data_Cleaning.py:187 | Missing values filled successfully.
```

---

## Rotating File Handler

To prevent log files from growing indefinitely:

- Maximum file size: **5 MB**
- Backup files: **3**

This ensures stable long-term logging without consuming excessive disk space.

---

# 📈 Exploratory Data Analysis (EDA)

After cleaning, several business insights are generated.

---

## 📊 Product Performance

**product_performance.png**

Provides insights into:

- Best-selling products
- Highest revenue products
- Product popularity

---

## 💳 Payment Method Distribution

**payment_method_distribution.png**

Shows customer preferences among payment methods such as:

- Cash
- Credit Card
- Digital Wallet

---

## 📅 Weekly Sales Trend

**weekly_sales_trend.png**

Visualizes sales distribution across weekdays and helps identify peak sales periods.

---

## 📆 Monthly Sales Trend

**monthly_sales_trend.png**

Illustrates monthly revenue changes and seasonal purchasing behavior.

---

# 📊 Cleaning Pipeline Summary

```text
Raw Dataset
      │
      ▼
Column Standardization
      │
      ▼
Duplicate Removal
      │
      ▼
Text Cleaning
      │
      ▼
Data Type Conversion
      │
      ▼
Deductive Product Recovery
      │
      ▼
Formula-Based Imputation
      │
      ▼
Median Imputation
      │
      ▼
Memory Optimization
      │
      ▼
Clean Dataset
      │
      ▼
EDA & Visualization
```

---

# 💻 Installation

Clone the repository

```bash
git clone https://github.com/onatahmet/cafe-sales-etl-pipeline.git
```

Move into the project folder

```bash
cd DATA_CLEANING
```

Install dependencies

```bash
pip install -r requirements.txt
```

---

# ▶️ Usage

Run the cleaning pipeline

```bash
python src/Data_Cleaning.py
```

After execution,

the cleaned dataset will be generated in

```
data/processed/
```

and log files will be written to

```
logs/
```

---

Run the Jupyter notebook

```bash
jupyter notebook analiz.ipynb
```

to reproduce all visualizations and analyses.

---

# 📁 Output Files

```
clean_cafe_sales.csv
```

contains

- standardized columns
- cleaned categorical variables
- optimized data types
- reconstructed financial information
- missing value handling

---

# 🚀 Future Improvements

Possible future enhancements include:

- 🐘 Store the cleaned dataset in a PostgreSQL database instead of only exporting it as a CSV file.
- 🐳 Containerize the entire project using Docker for reproducible and portable deployments.
- 📊 Develop an interactive dashboard using Streamlit or Power BI for business insights.
- ✅ Add automated data validation and quality checks.
- 🧪 Write unit tests with PyTest to improve reliability.

---

# 📚 Skills Demonstrated

This project demonstrates experience with:

- Python
- Object-Oriented Programming
- Pandas
- NumPy
- Data Cleaning
- Data Wrangling
- Missing Value Imputation
- Exploratory Data Analysis
- Logging
- Memory Optimization
- Data Visualization
- Git & GitHub

---

# 📌 Key Achievements

✅ Production-style project structure

✅ Reusable OOP architecture

✅ Rule-based missing value recovery

✅ Financial data reconstruction

✅ Memory optimization

✅ Centralized logging

✅ Business-oriented EDA

✅ Analysis-ready dataset

---

# 📜 License

This project is licensed under the MIT License.

---

# 👨‍💻 Author

**Ahmet İhsan Onat**

Computer Engineer

Data Engineering • Artificial Intelligence • Data Science

GitHub:

```
https://github.com/onatahmet
```

LinkedIn:

```
https://www.linkedin.com/in/ahmet-ihsan-onat/
```

---

⭐ If you found this project useful, consider giving it a star on GitHub!