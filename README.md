# Data Science Web Projects

This folder has two easy-to-use machine learning web apps built with **Python**, **Flask**, and **scikit-learn**:

1. **[CartPulse (`DS_1 project/`)](./DS_1%20project/)** — A customer analytics dashboard. It predicts customer spending, groups customers, checks purchase chances, and suggests products.
2. **[NetVigil (`DS_2 project/`)](./DS_2%20project/)** — A network security tool. It trains and compares machine learning models to check if network traffic is normal or an attack.

---

## Folder Structure

```text
3rd/
├── README.md                    # Main guide for both projects
├── .gitignore                   # Keeps cache and model files out of Git
├── DS_1 project/                # CartPulse (Customer Insights)
│   ├── app.py                   # Python backend & ML models
│   ├── requirements.txt         # Needed Python packages
│   ├── data/
│   │   └── customers.csv        # Sample customer data (40 rows, 20 customers)
│   ├── static/
│   │   ├── app.js               # Frontend JavaScript
│   │   └── styles.css           # Light-mode page styling
│   ├── templates/
│   │   └── index.html           # Web page layout
│   └── tests/
│       └── test_app.py          # Automated tests
└── DS_2 project/                # NetVigil (Network Intrusion Detection)
    ├── app.py                   # Python backend & ML training/prediction
    ├── index.html               # Web page layout
    ├── script.js                # Frontend JavaScript
    ├── style.css                # Light-mode page styling
    ├── requirements.txt         # Needed Python packages
    └── README.md                # Guide for NetVigil
```

---

## Before You Start

- Install **Python 3.10 or newer** (tested on Python 3.15).
- Both apps use `http://127.0.0.1:5000` by default, so run **one app at a time**, or change the `PORT` for the second app.

---

## 1. CartPulse (`DS_1 project`)

CartPulse helps you understand customer shopping data from a CSV file.

### What It Does
- **Cleans your CSV data**: Removes duplicate rows, fixes missing values, and matches common column names automatically.
- **Predicts spending**: Uses **Linear Regression** to estimate how much a customer will spend.
- **Groups customers**: Uses **K-Means** to put customers into 3 groups: `Occasional`, `Regular`, and `Premium`.
- **Checks purchase chance**: Uses **Logistic Regression** to find how likely a customer is to buy.
- **Recommends products**: Uses **Nearest Neighbors (KNN)** to suggest up to 3 products a customer has not bought yet.

### How to Run CartPulse
Open PowerShell in this folder and run:

```powershell
cd "DS_1 project"
python -m pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

### How to Run Tests
```powershell
cd "DS_1 project"
python -m unittest discover -s tests -v
```

### Main Endpoints
- `GET /` — Opens the web dashboard
- `GET /sample.csv` — Downloads the sample [customers.csv](./DS_1%20project/data/customers.csv) file
- `GET /api/analysis` — Runs analysis on the sample data
- `POST /api/analysis` — Runs analysis on your uploaded CSV file (up to 5 MB)

---

## 2. NetVigil (`DS_2 project`)

NetVigil helps detect malicious (attack) network traffic using labeled CSV datasets like UNSW-NB15.

### What It Does
- **Checks your CSV file**: Shows total rows, columns, missing values, duplicates, and target labels (`label` or `attack_cat`).
- **Trains 3 models**: Splits data (80% train, 20% test) and tunes **Logistic Regression**, **Decision Tree**, and **Random Forest** using cross-validation (up to 5 folds).
- **Picks the best model**: Compares all 3 models by attack F1 score and saves the best model in `DS_2 project/artifacts/` (`best_model.joblib`, `model_bundle.joblib`, and `training_report.json`).
- **Live prediction**: Lets you enter feature values in a form and check if a record looks **Normal** or **Malicious**.

### How to Run NetVigil
Open PowerShell in this folder and run:

```powershell
cd "DS_2 project"
python -m pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

*(If CartPulse is already using port 5000, run NetVigil on another port like 5001:)*
```powershell
$env:PORT = "5001"
python app.py
```

### Main Endpoints
- `GET /` — Opens the web dashboard
- `GET /api/health` — Checks if the server is running
- `POST /api/inspect` — Checks an uploaded CSV file (up to 200 MB)
- `POST /api/train` — Trains and compares the 3 models (100 to 50,000 rows, default 10,000)
- `POST /api/predict` — Predicts whether a new record is normal or malicious
