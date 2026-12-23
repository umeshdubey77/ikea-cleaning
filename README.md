# IKEA Gifting Customer Analytics

Raw transactions -> cleaning -> RFM segmentation -> Power BI dashboard.
Based on the original project by Darsh Choudhary (Online Retail II data, UCI).

## One-click run (Windows)
1. Install **Python 3.11 or newer** from python.org. Tick **Add python.exe to PATH**.
2. Right-click the downloaded zip > **Extract All**.
3. Double-click **run.bat**. The first run needs internet and takes a few minutes.
4. Power BI opens the dashboard (if Power BI Desktop is installed).

## Run in VS Code
1. Install VS Code and its **Python** extension (by Microsoft).
2. **File > Open Folder** and pick this folder.
3. **Terminal > New Terminal**, then paste:

       py -m venv .venv
       .venv\Scripts\python -m pip install -r requirements.txt
       .venv\Scripts\python pipeline.py

   Or press **Ctrl+Shift+P > Python: Select Interpreter > .venv**, then **F5**.

Mac/Linux: use `python3` and `.venv/bin/python`. Power BI Desktop is Windows only.

## SQL (optional, needs MySQL 8.0)
`run.bat` already does the same cleaning in Python. To show the SQL version:
1. Extract `data/Online_Retail_Raw_Data.zip` into a new folder `data/raw`.
2. In the VS Code terminal (Command Prompt, with `mysql` on PATH):

       mysql --local-infile=1 -u root -p -e "source sql/ikea_cleaning.sql"

See the comments at the top of the SQL file for Workbench.

## Files
| File | Part |
|---|---|
| `pipeline.py` | Cleaning, RFM scoring, segments, churn, Excel export |
| `sql/ikea_cleaning.sql` | SQL version of the cleaning |
| `powerbi/` | Dashboard, DAX measures, steps, PDF preview |
| `output/` | Created when you run the project |

## Expected results
1,033,036 clean rows, 5,881 customers, 17.4M revenue, 50.86% churned, 779,495 rows in Excel.
