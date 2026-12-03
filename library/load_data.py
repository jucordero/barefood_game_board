import pandas as pd
from utils.cards import ShockCard
from utils.scenarios import ScenarioCard

def load_shock_list(file_path, shock_type):
    df = pd.read_csv(file_path)
    shock_list = []
    for _, row in df.iterrows():
        shock = ShockCard(
            title=row['title'],
            affordability=row['Food Affordability'],
            availability=row['Food Availability'],
            sufficiency=row['Self-Sufficiency'],
            resilience=row['Infrastructure Resilience'],
            trust=row['Trust'],
            shock_type=shock_type,
            description=row['effects summary']
        )

        if shock_type == "intervention":
            shock.financial_cost = row['financial support']
            shock.political_cost = row['political support']
        shock_list.append(shock)
    return shock_list

def load_scenarios(file_path):
    df = pd.read_csv(file_path)
    scenario_list = []
    for _, row in df.iterrows():
        scenario = ScenarioCard(
            title=row['years'],
            headlines=[row[f'headline{i}'] for i in range(1, 5)],
            summaries=[row[f'summary{i}'] for i in range(1, 5)]
        )
        scenario_list.append(scenario)
    return scenario_list