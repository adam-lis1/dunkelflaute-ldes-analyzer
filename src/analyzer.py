import os
import pandas as pd
import sys

DATA_PATH = os.path.join("data", "pse_raw_15min.csv")
WINDOWS_HOURS = [24, 72, 96]
STORAGE_TECHS: dict[str, dict] = {
    "Li-ion (LFP)": {
        "rte": 0.85,  
        "capex_power_usd_per_kw": 260,  
        "capex_energy_usd_per_kwh": 260,  
        "max_duration_h": 4,  
        "trl": "TRL 9",
        "notes": "Commercial SDES baseline; high RTE, prohibitively expensive for multi-day volume",
    },
    "Vanadium Flow (VRFB)": {
        "rte": 0.70,  
        "capex_power_usd_per_kw": 800,  
        "capex_energy_usd_per_kwh": 305,  
        "max_duration_h": 24,  
        "trl": "TRL 8-9",
        "notes": "Decoupled power/energy scaling, >15k cycles; limited by vanadium cost & low energy density",
    },
    "Iron-Air (LDES - NOAK)": {
        "rte": 0.45,  
        "capex_power_usd_per_kw": 850,  
        "capex_energy_usd_per_kwh": 20,  
        "max_duration_h": 100,  
        "trl": "TRL 7-8 (FOAK)",
        "notes": "Lowest multi-day CAPEX (~28.5 USD/kWh at 100h); low RTE requires large RES charging surplus",}}

def main():
    load_and_agg_hourly()

def load_and_agg_hourly(filepath:str)-> pd.DataFrame:
    """loads data, convert 15min interval => 1h interval"""
    try:
        df = pd.read_csv(filepath)
    except FileNotFoundError:
        sys.exit("File not found")
    df["dtime_utc"] = pd.to_datetime(df["dtime_utc"])
    df = df.set_index("dtime_utc").sort_index()
    hourly_df=df[["demand", "wi", "pv"]].resample("1h").mean() #zamienia z 15 min interwalow na 1h interwaly z pandas
    if hourly_df.isna().any().any():
        sys.exit("Missing data") #jak gdzieś brakuje danych to konczy program, zeby nie liczyło z błedami                
    hourly_df["oze_mwh"] = hourly_df["wi"] + hourly_df["pv"]
    hourly_df["oze_share"] = hourly_df["oze_mwh"] / hourly_df["demand"] #nowe kolumny w tabeli
    return hourly_df

if __name__ == "__main__":
    main()