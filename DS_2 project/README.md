# NetVigil — Network Intrusion Detection (`DS_2 project`)

NetVigil is a local machine learning web app built with **Python**, **Flask**, and **scikit-learn**.  
You can upload a labeled network-traffic CSV file (such as UNSW-NB15), inspect the dataset, train and compare **3 binary classifiers**, save the best model, and classify new network records as **Normal Traffic** or **Malicious Traffic**.

---

## 1. What This Project Does

When you use NetVigil, the app:
1. Inspects your uploaded network-traffic CSV (rows, columns, missing values, duplicates, and target labels).
2. Cleans features and splits the data safely into **80% training** and **20% testing**.
3. Tunes **3 machine learning classifiers** using stratified cross-validation.
4. Picks the best model by attack **F1 score**, saves it on your computer, and lets you test live predictions through a generated form.

---

## 2. Project Files Explained

| File / Folder | What It Does |
| :--- | :--- |
| `app.py` | Main Python backend. Runs the Flask server, inspects CSVs, builds preprocessing + ML pipelines, runs GridSearchCV, saves `.joblib` models, and handles live predictions. |
| `index.html` | The HTML web page layout with sidebar navigation, upload box, comparison table, and prediction form. |
| `style.css` | Light-mode styling (White sidebar, Slate canvas, Indigo primary accent, Emerald for normal/best, Crimson for malicious/alerts). |
| `script.js` | Browser JavaScript. Checks API health, sends CSVs to `/api/inspect` and `/api/train`, draws class bars and confusion-matrix cards, and builds the live prediction form. |
| `requirements.txt` | Lists the Python packages needed to run this project. |
| `artifacts/` | Created automatically after training. Stores `best_model.joblib`, `model_bundle.joblib`, and `training_report.json`. |

---

## 3. Modules & Libraries Used (and Why)

### Python Built-in Modules (in `app.py`)
- **`pathlib.Path`**: Finds paths to the project folder and `artifacts/` directory cleanly on any OS.
- **`os`**: Reads the optional `PORT` environment variable (defaults to `5000`).
- **`json`**: Writes model scores, settings, and feature details into `artifacts/training_report.json`.
- **`logging`**: Logs server errors cleanly if dataset inspection, training, or prediction fails.
- **`tempfile`**: Writes `.joblib` files safely to a temporary file first before replacing the saved model file.
- **`typing`** & **`__future__.annotations`**: Provides clear type hints for functions and variables.

### External Python Packages (`requirements.txt`)
- **`Flask`** (`Flask`, `jsonify`, `render_template`, `request`, `send_from_directory`):
  - Runs the local web server on `127.0.0.1`.
  - Serves `index.html`, `style.css`, and `script.js`.
  - Handles API endpoints (`/api/health`, `/api/inspect`, `/api/train`, `/api/predict`) and CSV uploads up to **200 MB**.
- **`pandas`**:
  - Reads uploaded CSV files (`read_csv`).
  - Counts missing values and duplicate rows.
  - Detects numeric vs. categorical columns, calculates min/median/max summaries, and builds DataFrames for training and prediction.
- **`numpy`**:
  - Replaces infinite values (`np.inf`, `-np.inf`) with `np.nan`.
  - Converts NumPy numbers and arrays into standard Python types for JSON (`json_safe`).
- **`joblib`**:
  - Saves trained scikit-learn pipelines (`best_model.joblib`, `model_bundle.joblib`) to disk and loads them later for `/api/predict` without retraining.
- **`scikit-learn`** (`sklearn`):
  - **`SimpleImputer`**: Fills missing numeric values using the median and missing text values using the most frequent category.
  - **`StandardScaler(with_mean=False)`**: Scales numeric features inside each pipeline.
  - **`OneHotEncoder(handle_unknown="ignore")`**: Converts text columns into numeric columns and safely ignores unseen categories during prediction.
  - **`ColumnTransformer` & `Pipeline`**: Keeps preprocessing inside each model pipeline so test data never leaks into training statistics.
  - **`train_test_split`**: Downsamples large datasets cleanly (when rows exceed `max_samples`) and creates the **80/20 stratified train/test split**.
  - **`StratifiedKFold` & `GridSearchCV`**: Runs up to **5-fold cross-validation** and searches hyperparameter settings to maximize attack **F1 score**.
  - **`LogisticRegression`**: Linear classifier with `class_weight="balanced"` (tunes `C`: `0.1`, `1.0`, `10.0`).
  - **`DecisionTreeClassifier`**: Tree classifier with `class_weight="balanced"` (tunes `max_depth`: `None`, `16`, `32` and `min_samples_leaf`: `1`, `3`).
  - **`RandomForestClassifier`**: Ensemble of trees with `class_weight="balanced_subsample"` (tunes `n_estimators`: `60`, `100` and `max_depth`: `None`, `16`).
  - **`accuracy_score`, `precision_score`, `recall_score`, `f1_score`, `confusion_matrix`, `classification_report`**: Evaluates each tuned model on the untouched 20% test split.

---

## 4. Step-by-Step Workflow

1. **Check API Health (`GET /api/health`)**: When the page opens, `script.js` checks if the Flask server is running and updates the sidebar indicator.
2. **Upload & Inspect (`POST /api/inspect`)**:
   - You drop or select a `.csv` file (up to **200 MB**).
   - NetVigil scans the file and shows total rows, columns, missing values, duplicates, numeric vs. categorical feature counts, min/median/max of up to 6 numeric columns, and valid binary target columns.
3. **Choose Target & Sample Limit (`POST /api/train`)**:
   - Pick a target column (`label` is preferred when present; `attack_cat` is also supported).
   - Pick a training sample limit (**5,000**, **10,000** default, **20,000**, or **50,000** rows; backend allows **100** to **50,000**).
4. **Target Mapping & Leakage Protection**:
   - `0`, `Normal`, `Normal traffic`, `Benign`, `False`, `No` -> **`0` (Normal)**; every other label -> **`1` (Malicious)**.
   - Target/leakage columns (`label`, `attack_cat`, `target`, `class`, `is_attack`) and ID/IP columns (`id`, `flow_id`, `srcip`, `dstip`, `source_ip`, `destination_ip`) are automatically excluded from features.
5. **Train, Compare & Save**:
   - Data is split **80% train / 20% test** (stratified).
   - All 3 models are tuned with `GridSearchCV` (up to 5 folds, fewer if the minority class has fewer than 5 training rows).
   - Models are ranked by mean CV attack F1 score. Test metrics, fold scores, and confusion matrices appear on the page, and the best pipeline is saved under `artifacts/`.
6. **Live Record Prediction (`POST /api/predict`)**:
   - A feature input form is generated automatically from your dataset columns.
   - Blank fields are imputed using the values learned during training, and the saved best model returns **`Normal Traffic`** or **`Malicious Traffic`** along with a confidence score.

---

## 5. Saved Files (Under `artifacts/`)

After training finishes, NetVigil saves:
- **`best_model.joblib`** — The winning preprocessing + classification pipeline.
- **`model_bundle.joblib`** — All 3 tuned pipelines, the winning pipeline, and feature metadata.
- **`training_report.json`** — Validation fold scores, test metrics, best parameters, and feature info.

*(Do not load `.joblib` files from untrusted sources.)*

---

## 6. API Endpoints

| Method & Path | What It Does |
| :--- | :--- |
| `GET /` | Opens the NetVigil web dashboard. |
| `GET /api/health` | Returns service status and whether `artifacts/best_model.joblib` exists. |
| `POST /api/inspect` | Inspects an uploaded CSV (`file` field, max 200 MB) and returns summary & target options. |
| `POST /api/train` | Trains and compares the 3 classifiers (`file`, `target`, `max_samples`). |
| `POST /api/predict` | Classifies one record sent as JSON (`{"features": {...}}`). |

---

## 7. How to Install and Run

Make sure **Python 3.10 or newer** is installed, then run these commands in PowerShell inside `DS_2 project`:

```powershell
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. All uploaded CSV files and saved models stay on your computer.

*(If CartPulse is already running on port 5000, run NetVigil on another port like `5001`:)*
```powershell
$env:PORT = "5001"
python app.py
```

*(If you open `index.html` through VS Code Live Server on port 5500, it automatically redirects to `http://127.0.0.1:5000/`.)*
