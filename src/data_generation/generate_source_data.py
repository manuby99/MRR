"""Generate fictitious 2026 source data for MRR Data Services.

Writes monthly income CSVs, monthly cost JSON (one object per line) and an
Apex script for Salesforce. A fixed seed makes every run identical.
"""
import csv
import json
import random
from datetime import date
from pathlib import Path

OUT = Path(__file__).parent / "output"
random.seed(2026)

CLIENTS = [
    ("CL001", "Kauri Freight"), ("CL002", "Tui Health Group"),
    ("CL003", "Harbourview Foods"), ("CL004", "Southern Peak Energy"),
    ("CL005", "Pohutukawa Retail"), ("CL006", "Rimu Insurance"),
    ("CL007", "Aoraki Manufacturing"), ("CL008", "Fantail Media"),
]
INCOME_CATEGORIES = [("CONS", "Consulting"), ("MNGD", "Managed Services"), ("TRNG", "Training")]
OVERHEADS = [("SOFT", "Software", 3500), ("CLOUD", "Cloud Hosting", 2800),
             ("RENT", "Office Rent", 4500), ("TRAV", "Travel", 1200)]
# id, name, job title, annual salary, client (None = internal)
EMPLOYEES = [
    ("E001", "Aroha Ngata", "Data Engineer", 118000, "CL001"),
    ("E002", "Liam Carter", "Senior Data Engineer", 142000, "CL002"),
    ("E003", "Priya Nair", "BI Developer", 105000, "CL003"),
    ("E004", "Tom Fraser", "Data Analyst", 88000, "CL004"),
    ("E005", "Mei Chen", "Solution Architect", 165000, "CL005"),
    ("E006", "Sione Taufa", "Data Engineer", 112000, "CL006"),
    ("E007", "Emma Walsh", "Project Manager", 125000, "CL007"),
    ("E008", "Noah Reid", "Office Manager", 82000, None),
]
STAGES = ["Prospecting", "Qualification", "Proposal/Price Quote",
          "Negotiation/Review", "Closed Won", "Closed Lost"]


def write_income(month):
    rows = []
    for client_id, client_name in CLIENTS:
        for code, name in random.sample(INCOME_CATEGORIES, 2):
            rows.append({
                "income_id": f"INC-2026{month:02d}-{len(rows) + 1:03d}",
                "income_date": date(2026, month, 20).isoformat(),
                "client_id": client_id,
                "client_name": client_name,
                "income_category_code": code,
                "income_category_name": name,
                "amount_nzd": random.randrange(5000, 12001, 250),
            })
    path = OUT / "income" / f"income_2026_{month:02d}.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def write_costs(month):
    rows = []

    def add(code, name, client_id=None, employee=(None, None, None),
            salary=None, non_salary=None):
        rows.append({
            "cost_id": f"CST-2026{month:02d}-{len(rows) + 1:03d}",
            "cost_date": date(2026, month, 25).isoformat(),
            "cost_category_code": code,
            "cost_category_name": name,
            "client_id": client_id,
            "employee_id": employee[0],
            "employee_name": employee[1],
            "job_title": employee[2],
            "salary_amount": salary,
            "non_salary_amount": non_salary,
        })

    for emp_id, emp_name, title, annual, client_id in EMPLOYEES:
        # One promotion from July, so dim_employee has an SCD2 change.
        if emp_id == "E001" and month >= 7:
            title, annual = "Senior Data Engineer", 134000
        add("SAL", "Salaries", client_id, (emp_id, emp_name, title),
            salary=round(annual / 12, 2))
    for code, name, base in OVERHEADS:
        add(code, name, non_salary=round(base * random.uniform(0.85, 1.15), 2))

    path = OUT / "costs" / f"costs_2026_{month:02d}.json"
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def write_apex():
    lines = [
        "// Run in Developer Console > Debug > Open Execute Anonymous Window",
        "System.assertEquals(0, [SELECT COUNT() FROM Account "
        "WHERE AccountNumber LIKE 'CL0%'], 'Data already loaded');",
        "List<Account> accounts = new List<Account>();",
    ]
    for client_id, name in CLIENTS:
        lines.append(f"accounts.add(new Account(Name='{name}', AccountNumber='{client_id}'));")
    lines += ["insert accounts;", "List<Opportunity> opps = new List<Opportunity>();"]
    for i in range(48):
        client = i % len(CLIENTS)
        month = i % 12 + 1
        # Earlier months are decided; the last quarter is still open.
        stage = random.choice(STAGES[4:] if month <= 9 else STAGES[:4])
        service = random.choice(INCOME_CATEGORIES)[1]
        lines.append(
            f"opps.add(new Opportunity(Name='{CLIENTS[client][1]} - {service} {i + 1:02d}', "
            f"AccountId=accounts[{client}].Id, StageName='{stage}', "
            f"Amount={random.randrange(10000, 80001, 1000)}, "
            f"CloseDate=Date.newInstance(2026, {month}, {random.randint(1, 28)})));"
        )
    lines.append("insert opps;")
    (OUT / "salesforce_load.apex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    (OUT / "income").mkdir(parents=True, exist_ok=True)
    (OUT / "costs").mkdir(parents=True, exist_ok=True)
    for month in range(1, 13):
        write_income(month)
        write_costs(month)
    write_apex()
    print(f"Done. Files written to {OUT}")


if __name__ == "__main__":
    main()