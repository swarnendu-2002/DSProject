# NetVigil — Network Intrusion Detection

A simple local web app to train and compare machine learning models that spot normal vs. malicious (attack) network traffic.

## How to Run

Make sure **Python 3.10 or newer** is installed, then run these commands in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open **http://127.0.0.1:5000** in your browser. All uploaded CSV files and saved models stay on your computer.

*(If you open `index.html` with VS Code Live Server on port 5500, it will automatically take you to `http://127.0.0.1:5000`.)*

## How to Use

1. **Upload a CSV file** (up to 200 MB). The app shows total rows, columns, missing values, duplicates, and target choices.
2. **Pick a target column and row limit** (`label` is preferred if your file has it; `attack_cat` also works).
3. **Click Train & evaluate models**. The app splits the data (80% train, 20% test) and tunes **Logistic Regression**, **Decision Tree**, and **Random Forest** using up to 5-fold cross-validation.
4. **Check the results**. Models are ranked by attack F1 score, and you can view accuracy, precision, recall, and confusion matrices.
5. **Test a new record**. Fill in the prediction form to check if a network record looks normal or malicious.

### Notes on Data
- For UNSW-NB15 datasets, `0` / `Normal` means normal traffic, and `1` or other attack labels mean malicious traffic.
- Target columns (`label`, `attack_cat`, `target`, `class`, `is_attack`) and ID/IP columns (`id`, `flow_id`, `srcip`, `dstip`, `source_ip`, `destination_ip`) are automatically excluded from training features.
- The default sample limit is **10,000 rows** (you can choose between 100 and 50,000 rows). Each class needs at least 3 rows.

## Saved Files

After training, these files are saved in the `artifacts/` folder:
- `best_model.joblib` — The best trained model pipeline.
- `model_bundle.joblib` — All 3 trained models plus the best model and feature info.
- `training_report.json` — Scores, best settings, and feature details.
