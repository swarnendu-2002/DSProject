# CartPulse — Customer Insights & Analytics (`DS_1 project`)

CartPulse is a simple machine learning web app built with **Python**, **Flask**, and **scikit-learn**.  
You can view insights from the built-in sample customer dataset right away, or upload your own CSV file to see customer spending predictions, customer groups, purchase chances, and product recommendations.

---

## 1. What This Project Does

When you open the web app, CartPulse:
1. Reads a customer shopping CSV file (default sample file or your uploaded CSV).
2. Cleans messy data automatically (duplicate rows, extra spaces, missing values).
3. Trains **4 machine learning models** on the data.
4. Shows easy-to-read charts, KPI cards, recommendations, and a customer table in the browser.

---

## 2. Project Files Explained

| File / Folder | What It Does |
| :--- | :--- |
| `app.py` | Main Python backend. Runs the Flask server, cleans CSV data, trains all 4 ML models, and sends JSON results to the web page. |
| `data/customers.csv` | Built-in sample dataset (40 rows covering 20 customers `C1001`–`C1020` across 5 months). Loads automatically when you open the app. |
| `templates/index.html` | The HTML web page layout for the dashboard. |
| `static/styles.css` | Light-mode design and colors (Cobalt Blue, Emerald, Amber on clean slate surfaces). |
| `static/app.js` | Browser JavaScript. Calls `/api/analysis`, updates KPI cards, draws category and monthly charts, and refreshes data when you pick a customer or upload a file. |
| `tests/test_app.py` | Automated `unittest` checks (10 tests) for CSV cleaning, error handling, API responses, and CORS headers. |
| `requirements.txt` | Lists the Python packages needed to run this project. |

---

## 3. Modules & Libraries Used (and Why)

### Python Built-in Modules (in `app.py`)
- **`pathlib.Path`**: Finds the exact path to `data/customers.csv` on any operating system.
- **`re`** (Regular Expressions): Cleans messy column headers (for example, turning `"Customer ID"` or `"Purchase Amount"` into `"customer_id"` and `"purchase_amount"`).
- **`urllib.parse.urlparse`**: Checks the `Origin` header safely so local Live Server pages (ports `5500`–`5599`) can talk to the Flask API during development.

### External Python Packages (`requirements.txt`)
- **`Flask`** (`Flask`, `jsonify`, `render_template`, `request`, `send_file`):
  - Runs the local web server.
  - Serves `index.html`, lets you download `sample.csv`, accepts uploaded CSV files, and returns analysis data as JSON.
- **`pandas`**:
  - Reads CSV files (`read_csv`) and auto-detects separators like commas (`,`) or semicolons (`;`).
  - Drops duplicate rows and missing `customer_id` rows.
  - Groups data by `customer_id` and `product_category`, and creates monthly revenue totals when `purchase_date` is included.
- **`numpy`**:
  - Checks for invalid/infinite numbers (`np.isfinite`, `np.nan`) during data cleaning and JSON formatting.
- **`scikit-learn`** (`sklearn`):
  - **`SimpleImputer`**: Fills missing numbers with the median and missing text values with the most common value.
  - **`StandardScaler`**: Scales numeric columns so big numbers (like age or minutes) and small numbers (like rating) are on a fair scale.
  - **`OneHotEncoder`**: Turns text columns (`gender`, `region`, `product_category`) into numeric columns that ML models can understand.
  - **`ColumnTransformer` & `Pipeline`**: Bundles data preparation and the ML model into one clean step.
  - **`LinearRegression`**: Predicts how much money each customer is likely to spend (`predicted_spending`).
  - **`KMeans`**: Groups customers into up to 3 clusters, then labels them **`Occasional`**, **`Regular`**, or **`Premium`** based on average spend.
  - **`LogisticRegression`**: Predicts the chance (`0%` to `100%`) that a customer will make a purchase (`purchase_probability`).
  - **`NearestNeighbors` (KNN)**: Finds up to 6 similar customers using Euclidean distance and recommends up to **3 products** that the selected customer has not bought yet.
  - **`KFold` & `cross_val_score`**: Tests how accurate the spending model (MAE) and purchase model (Accuracy %) are on unseen splits of the data.

---

## 4. Step-by-Step Workflow

1. **Open Dashboard (`GET /`)**: Browser loads `index.html` and `app.js`.
2. **Initial Load (`GET /api/analysis`)**: `app.js` requests default analysis using `data/customers.csv` (or you can upload a CSV via `POST /api/analysis`).
3. **Clean the CSV (`read_dataset`)**:
   - Normalizes header names using `COLUMN_ALIASES` (e.g., `Category` -> `product_category`, `Spent` -> `purchase_amount`, `City` -> `region`).
   - Checks that all 13 required columns are present.
   - Removes duplicate rows and blank `customer_id` rows.
   - Fills missing values and keeps numbers within valid bounds (for example, rating between `0` and `5`, purchase as `0` or `1`).
4. **Build Customer Profiles (`_customer_features`)**: Combines multiple rows for the same `customer_id` into one summary profile.
5. **Run Models & Evaluate (`analyze` & `_recommendations`)**: Trains Linear Regression, K-Means, Logistic Regression, and Nearest Neighbors, and computes cross-validation scores.
6. **Show Results in Browser**: Updates the 4 overview cards, customer outlook card, 3 product recommendations, category bar chart, monthly sales chart, customer table, and model metrics strip.

---

## 5. Required CSV Columns

Your CSV (up to **5 MB**) must include these 13 columns (or accepted human-readable variations):

- `customer_id` (e.g., `Customer ID`, `Customer`)
- `age`
- `gender`
- `region` (e.g., `Location`, `City`)
- `product_id` (e.g., `Item ID`)
- `product_name` (e.g., `Product`, `Item`)
- `product_category` (e.g., `Category`, `Item Category`)
- `browsing_minutes` (e.g., `Session Duration`)
- `pages_viewed` (e.g., `Page Views`)
- `rating` (e.g., `Product Rating`, `Customer Rating`)
- `purchase_count` (e.g., `Total Purchases`)
- `purchase_amount` (e.g., `Amount Spent`, `Spent`)
- `purchase` (`0` or `1`; e.g., `Purchased`)
- *(Optional)* `purchase_date` — enables the **Monthly sales trend** chart.

*Minimum data requirement:* At least **2 unique customers** and both `0` and `1` examples in the `purchase` column.

---

## 6. API Endpoints

| Method & Path | What It Does |
| :--- | :--- |
| `GET /` | Opens the CartPulse web dashboard. |
| `GET /sample.csv` | Downloads the built-in `data/customers.csv` file. |
| `GET /api/analysis` | Runs analysis on `data/customers.csv` (supports optional `?customer_id=...`). |
| `POST /api/analysis` | Runs analysis on an uploaded CSV (`file` field, max 5 MB, optional `customer_id`). |

---

## 7. How to Install, Run, and Test

Open PowerShell inside `DS_1 project`:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

To run the automated tests:

```powershell
python -m unittest discover -s tests -v
```
