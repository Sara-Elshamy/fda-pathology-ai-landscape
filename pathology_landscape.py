"""Digital pathology in the FDA AI-enabled device list: how much exists, who clears it, and by which pathway."""
import pandas as pd, json, urllib.request, time
df = pd.read_csv("data/fda_ai_enabled_devices.csv", encoding="latin1")
df["date"] = pd.to_datetime(df["Date of Final Decision"]); df["year"] = df.date.dt.year
df["pathway"] = df["Submission Number"].str.extract(r"^(K|DEN|P)")[0].map({"K": "510(k)", "DEN": "De Novo", "P": "PMA"})
print("All AI-enabled devices:", len(df), "| through", df.date.max().date())
print((df["Panel (Lead)"].value_counts(normalize=True).head(8) * 100).round(1).to_string())
path = df[df["Panel (Lead)"].str.contains("Pathology", case=False, na=False)].sort_values("date")
print("\nPathology-panel AI devices:", len(path), f"({len(path)/len(df):.1%} of list)")
print(path[["Date of Final Decision", "Submission Number", "pathway", "Device", "Company", "Primary Product Code"]].to_string(index=False))
print("\nPathway mix, pathology vs all:\n", pd.concat([path.pathway.value_counts(normalize=True).rename("pathology"), df.pathway.value_counts(normalize=True).rename("all")], axis=1).round(3).to_string())
codes = path["Primary Product Code"].unique().tolist(); info = {}
for c in codes:
    try:
        r = json.load(urllib.request.urlopen(f"https://api.fda.gov/device/classification.json?search=product_code:{c}", timeout=30))["results"][0]
        info[c] = (r.get("device_name"), r.get("device_class"), r.get("regulation_number"))
    except Exception as e: info[c] = ("?", "?", "?")
    time.sleep(0.4)
print("\nProduct codes:")
for c in codes: print(" ", c, info[c], "| devices:", (path["Primary Product Code"] == c).sum())
yr = df.groupby("year").size(); py = path.groupby("year").size()
print("\nPer year (all / pathology):\n", pd.concat([yr.rename("all"), py.rename("pathology")], axis=1).fillna(0).astype(int).tail(10).to_string())
path.to_csv("pathology_ai_devices.csv", index=False)
