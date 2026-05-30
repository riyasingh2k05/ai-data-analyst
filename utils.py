import pandas as pd

def load_dataframe(uploaded_file):
    name = uploaded_file.name
    if name.endswith(".csv"):
        return pd.read_csv(uploaded_file)
    elif name.endswith((".xlsx", ".xls")):
        return pd.read_excel(uploaded_file)

def get_data_summary(df):
    return {
        "rows": len(df),
        "cols": len(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "nulls": df.isnull().sum().to_dict(),
    }

# This is the missing piece that app.py is looking for!
def suggest_questions(df):
    return ["What are the trends?", "Summarize this data."]