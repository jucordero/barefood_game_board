import pandas as pd

gsheetkey = "1cA6IjyOxc6vfsD-oi3uU_OQUYDd4ofqXLI3Gsqg8pSU"
sheet_name = 'crises FSA'
url=f'https://docs.google.com/spreadsheet/ccc?key={gsheetkey}&output=xlsx'
df = pd.read_excel(url,sheet_name=sheet_name)

df.to_csv("crises_FSA.csv", index=False)

sheet_name = 'interventions FSA'
url=f'https://docs.google.com/spreadsheet/ccc?key={gsheetkey}&output=xlsx'
df = pd.read_excel(url,sheet_name=sheet_name)

df.to_csv("interventions_FSA.csv", index=False)

sheet_name = 'scenarios FSA'
url=f'https://docs.google.com/spreadsheet/ccc?key={gsheetkey}&output=xlsx'
df = pd.read_excel(url,sheet_name=sheet_name)

df.to_csv("scenarios_FSA.csv", index=False)
