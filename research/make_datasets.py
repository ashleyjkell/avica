"""Generates spec/datasets.json for Avica Public Tech (fictional). Run: python research/make_datasets.py

Design notes
- Every customer is a seed row (partial: generated columns fill the rest) so names are curated fictional twins.
- Tables whose ids must run in date order (tickets, incidents, bids, work items) derive their date from the row's
  sequence number through a cumulative-weight lookup instead of sort_by.
- Named key records (Harrowfield, Lindenshire, Northbridge, Westmere...) are pinned with small override dicts.
"""
import json
import random
import re
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "spec" / "datasets.json"
AS_OF = date(2026, 11, 30)
ISO = ".date().isoformat()"
R = random.Random(2003)


def col(name, gen, **kw):
    return {"name": name, "gen": gen, **kw}


def ex(name, expr, **kw):
    return {"name": name, "gen": "expr", "expr": expr, **kw}


def slug(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def cum_weights(start, end, weight_fn, digits=6):
    days = (end - start).days + 1
    w = [weight_fn(start + timedelta(days=i)) for i in range(days)]
    tot = sum(w)
    out, acc = [], 0.0
    for x in w:
        acc += x
        out.append(round(acc / tot, digits))
    out[-1] = 1.0
    return out


def qdate(cum, start, n_expr, total):
    """expr: date string for row n (0-based) of total, monotonic in n."""
    return (f"(d('{start.isoformat()}') + timedelta(days=__import__('bisect').bisect_left({cum}, "
            f"min(0.999999, (({n_expr}) + rnd.random()) / {total})))){ISO}")


# =====================================================================================================
# products
# =====================================================================================================
PRODUCTS = [
    # code, name, family, description, hosting, pricing basis, owner, release, base fee, impl days, impl duration
    ("RWB", "Avica Ratewise", "Revenues & Payments", "Revenues and benefits: council tax, business rates, Housing Benefit, Council Tax Reduction and sundry debt.", "Avica Cloud (Azure UK South/West)", "Per chargeable dwelling band", "P021", "26.3", 265000, 260, 270),
    ("RWC", "Avica Ratewise Classic", "Revenues & Payments", "On-premise predecessor of Ratewise. Supported until 30/09/2028; customers are migrating to Ratewise.", "On-premise (customer data centre)", "Annual support and maintenance", "P021", "19.8 LTS", 150000, 0, 0),
    ("PAY", "Avica Paylane", "Revenues & Payments", "Payments and income management: online, telephone, kiosk and direct debit. PCI DSS Level 1 service provider.", "Avica Cloud (Azure UK South/West)", "Platform fee plus transaction bands", "P021", "8.4", 92000, 55, 120),
    ("FDR", "Avica Frontdoor", "Digital & Citizen", "Citizen self-service portal, online forms, resident accounts and customer contact.", "Avica Cloud (Azure UK South/West)", "Per resident account band", "P021", "5.2", 78000, 70, 120),
    ("KEY", "Avica Keyhold", "Housing & Care", "Housing management: rents, tenancies, repairs, lettings and estates.", "Avica Cloud (Azure UK South/West)", "Per home managed", "P045", "12.1", 290000, 320, 330),
    ("KIN", "Avica Kindred", "Housing & Care", "Adult and children's social care case management, assessments and care finance.", "Avica Cloud (Azure UK South/West)", "Per named user band", "P045", "7.6", 385000, 450, 420),
    ("CSF", "Avica Casefile", "Housing & Care", "Workflow, document management and regulatory case management (licensing, environmental health, FOI).", "Avica Cloud (Azure UK South/West)", "Per named user band", "P045", "4.9", 98000, 110, 160),
    ("PTH", "Avica Pathway", "Housing & Care", "Occupational health and clinical pathways for NHS trusts.", "Avica Cloud (Azure UK South/West)", "Per employee covered", "P045", "3.7", 195000, 160, 200),
    ("MRB", "Managed Revenues & Benefits Service", "Managed Services", "Avica's Leeds team processes the council's revenues and benefits work in the council's own systems.", "Delivered from Leeds processing centre", "Fixed monthly fee plus volume bands", "P012", "n/a", 1720000, 90, 150),
    ("AIA", "Ratewise Assist (pilot)", "Lighthouse Lab", "AI summarisation of benefit claim evidence for assessors. Human decides. Pilot only.", "Avica Cloud (Azure UK South) with Azure OpenAI", "Pilot fee", "P024", "0.9 beta", 26000, 40, 120),
]
products = {
    "name": "products", "title": "Product Catalogue", "department": "product", "system": "Pipewell CRM",
    "description": "Avica's products and services with list fees, owners and typical implementation effort.",
    "columns": ["product_code", "product_name", "family", "description", "hosting", "pricing_basis", "product_owner_id",
                "current_release", "base_annual_fee_gbp", "implementation_days", "typical_duration_days"],
    "data": [list(p) for p in PRODUCTS],
}
P = {p[0]: p for p in PRODUCTS}

# =====================================================================================================
# employees
# =====================================================================================================
TITLES = {
    "managed": ["Benefits Processor"] * 7 + ["Senior Benefits Processor"] * 2 + ["Council Tax Processor"] * 3 +
               ["Business Rates Officer", "Recovery Officer", "Quality Checker", "Quality Checker", "Contact Centre Adviser",
                "Contact Centre Adviser", "Processing Team Leader", "Workforce Planner"],
    "support": ["Customer Support Analyst"] * 5 + ["Senior Support Analyst"] * 2 +
               ["Product Support Specialist (Ratewise)", "Product Support Specialist (Ratewise)", "Product Support Specialist (Paylane)",
                "Product Support Specialist (Keyhold)", "Product Support Specialist (Kindred)", "Problem Manager", "Customer Success Manager",
                "Support Team Leader", "Knowledge Manager"],
    "delivery": ["Implementation Consultant"] * 4 + ["Senior Implementation Consultant"] * 2 + ["Project Manager"] * 3 +
                ["Data Migration Consultant", "Data Migration Consultant", "Technical Consultant", "Technical Consultant", "Trainer",
                 "Project Coordinator", "Solution Architect"],
    "product": ["Software Engineer"] * 5 + ["Senior Software Engineer"] * 3 +
               ["QA Engineer", "QA Engineer", "Cloud Engineer", "Cloud Engineer", "Product Manager", "Product Owner", "UX Designer",
                "Data Engineer", "Release Manager", "Engineering Manager", "Site Reliability Engineer", "Data Scientist"],
    "bids": ["Account Manager, Local Government"] * 3 + ["Account Manager, Health & Housing", "Bid Writer", "Bid Writer", "Bid Manager",
             "Bid Coordinator", "Sales Operations Analyst", "Pre-sales Consultant", "Pre-sales Consultant", "Marketing Executive"],
    "finance": ["Accounts Assistant", "Credit Controller", "Billing Analyst", "Management Accountant", "Payroll Officer",
                "Procurement Officer", "Revenue Accountant"],
    "people": ["HR Advisor", "HR Administrator", "Recruitment Coordinator", "L&D Specialist", "Reward Analyst"],
    "trust": ["Security Analyst", "GRC Analyst", "Privacy Analyst", "Paralegal", "Contracts Administrator", "Security Engineer"],
    "exec": ["Strategy Analyst", "Corporate Development Manager", "Executive Assistant"],
    "hub": ["Internal Communications Officer", "Content Designer", "Brand Designer", "Events Coordinator"],
}
MGR_RULES = [  # (department, title keyword, manager)
    ("managed", "Quality Checker", "P035"), ("managed", "Benefits Processor", "P034"), ("managed", "", "P033"),
    ("support", "Customer Support Analyst", "P029"), ("support", "Senior Support Analyst", "P029"),
    ("support", "Problem Manager", "P030"), ("support", "", "P011"),
    ("delivery", "Project", "P025"), ("delivery", "Data Migration", "P027"), ("delivery", "", "P010"),
    ("product", "Product Manager", "P021"), ("product", "Product Owner", "P045"), ("product", "UX", "P045"),
    ("product", "Data Scientist", "P024"), ("product", "", "P022"),
    ("bids", "Local Government", "P019"), ("bids", "Health & Housing", "P020"), ("bids", "Bid", "P017"), ("bids", "", "P003"),
    ("finance", "Management Accountant", "P014"), ("finance", "Revenue Accountant", "P015"), ("finance", "", "P014"),
    ("people", "", "P039"), ("trust", "Privacy", "P036"), ("trust", "Paralegal", "P038"), ("trust", "Contracts", "P038"),
    ("trust", "", "P037"), ("exec", "", "P007"), ("hub", "", "P009"),
]
LOC = {
    "managed": (["Leeds", "Home-based"], [86, 14]), "support": (["Altrincham", "Home-based"], [82, 18]),
    "delivery": (["Home-based", "Bristol", "Altrincham", "Leeds"], [48, 24, 16, 12]),
    "product": (["Belfast", "Bristol", "Home-based"], [46, 42, 12]),
    "bids": (["London", "Bristol", "Leeds", "Home-based"], [38, 30, 16, 16]),
    "finance": (["London", "Leeds"], [60, 40]), "people": (["Leeds", "London", "Altrincham"], [45, 35, 20]),
    "trust": (["London", "Belfast"], [55, 45]), "exec": (["London"], [1]), "hub": (["London", "Bristol"], [70, 30]),
}
SAL = [  # (keyword, grade, min, max) first match wins
    ("Chair", "Non-executive", 70000, 70000), ("Chief", "L1 Executive", 165000, 230000),
    ("Account Director", "L3 Head of", 85000, 100000), ("Managing Director", "L2 Director", 140000, 155000),
    ("Director", "L2 Director", 115000, 140000), ("General Counsel", "L2 Director", 130000, 145000),
    ("Head of", "L3 Head of", 82000, 105000), ("Protection Officer", "L4 Manager", 68000, 78000),
    ("Processor", "L7 Associate", 24500, 29500), ("Adviser", "L7 Associate", 23500, 26500), ("Checker", "L6 Specialist", 28000, 31500),
    ("Lead", "L4 Manager", 62000, 78000), ("Manager", "L4 Manager", 52000, 72000), ("Architect", "L4 Manager", 72000, 85000),
    ("Senior", "L5 Senior specialist", 45000, 62000), ("Engineer", "L6 Specialist", 42000, 60000),
    ("Data Scientist", "L5 Senior specialist", 58000, 72000), ("Consultant", "L6 Specialist", 40000, 52000),
    ("Specialist", "L6 Specialist", 34000, 44000), ("Analyst", "L6 Specialist", 29000, 38000), ("Designer", "L6 Specialist", 36000, 48000),
    ("Writer", "L6 Specialist", 34000, 42000), ("Partner", "L5 Senior specialist", 48000, 60000), ("Officer", "L6 Specialist", 27000, 35000),
    ("Assistant", "L7 Associate", 26000, 32000), ("", "L6 Specialist", 30000, 40000),
]
employees = {
    "name": "employees", "title": "Employee Directory", "department": "people", "system": "Talentry HR",
    "description": "Everyone employed by Avica at 30/11/2026, with reporting line, grade, salary, probation and 2026 appraisal rating. Confidential HR data.",
    "rows": 595, "seed_from_company": "people",
    "map": {"employee_id": "id", "full_name": "name", "job_title": "title", "department": "department", "manager_id": "manager",
            "location": "location", "start_date": "start_date", "email": "email"},
    "columns": [
        col("employee_id", "seq", prefix="E", start=10001),
        ex("full_name", "fake.first_name() + ' ' + fake.last_name()"),
        col("department", "choice", values=["managed", "support", "delivery", "product", "bids", "finance", "people", "trust", "exec", "hub"],
            weights=[150, 95, 105, 150, 32, 20, 15, 14, 4, 10]),
        ex("job_title", f"choice({TITLES}[department])"),
        ex("manager_id", f"next(m for dp, kw, m in {MGR_RULES} if dp == department and kw in job_title)"),
        ex("location", f"rnd.choices(*{LOC}[department])[0]"),
        ex("start_date", f"(as_of - timedelta(days=int(rnd.random() ** 1.5 * 6200) + 3)){ISO}"),
        ex("email", "full_name.lower().replace(' ', '.').replace(\"'\", '') + '@avica-publictech.co.uk'"),
        ex("contract_type", "'Non-executive' if 'Chair' in job_title else rnd.choices(['Permanent', 'Fixed term'], [80, 20] if department == 'managed' else [95, 5])[0]"),
        ex("fte", "rnd.choices([1.0, 0.8, 0.6], [84, 11, 5])[0]"),
        ex("grade", f"next(g for k, g, a, b in {SAL} if k in job_title)"),
        ex("salary_gbp", f"next(int(round(rnd.randint(a, b) / 250.0) * 250) for k, g, a, b in {SAL} if k in job_title)"),
        col("status", "const", value="Active"),
        ex("probation_end", f"(d(start_date) + timedelta(days=182)){ISO}"),
        ex("probation_status", "'In probation' if d(probation_end) > as_of else ('Passed' if (as_of - d(probation_end)).days > 200 else rnd.choices(['Passed', 'Extended', 'Not passed', 'Review overdue'], [78, 12, 4, 6])[0])"),
        ex("probation_review_date", f"None if probation_status in ('In probation', 'Review overdue') else (d(probation_end) - timedelta(days=rnd.randint(0, 9))){ISO}"),
        ex("rating_2026", "'Too new to rate' if start_date > '2026-04-01' else ('Not rated' if 'Chair' in job_title else rnd.choices(['Exceeds', 'Meets', 'Partially meets'], [21, 68, 11])[0])"),
    ],
}

# =====================================================================================================
# customers (every row is a seed so names are curated fictional twins)
# =====================================================================================================
TYPE_SUFFIX = {"D": ("District council", "{} District Council"), "B": ("Borough council", "{} Borough Council"),
               "U": ("Unitary authority", "{} Council"), "M": ("Metropolitan borough", "{} Metropolitan Borough Council"),
               "L": ("London borough", "London Borough of {}"), "S": ("Scottish council", "{} Council"),
               "W": ("Welsh council", "{} County Borough Council")}
COUNCILS = [
    ("Ashcombe", "D", "South West"), ("Fernmoor", "D", "North West"), ("Marlowe Vale", "D", "South East"),
    ("Wexcombe", "B", "South West"), ("Thistlebury", "D", "East Midlands"), ("Corriemoor", "U", "North East"),
    ("Dunmere", "D", "Yorkshire & Humber"), ("Elmsworth", "B", "West Midlands"), ("Foxhollow", "D", "East of England"),
    ("Hollinsford", "M", "North West"), ("Kelderby", "D", "Yorkshire & Humber"), ("Langmere", "B", "East of England"),
    ("Millhaven", "U", "South West"), ("Nethercombe", "D", "South West"), ("Orrisford", "B", "South East"),
    ("Pelham Vale", "D", "East of England"), ("Quenbury", "D", "South East"), ("Radleigh", "B", "West Midlands"),
    ("Stannerley", "M", "Yorkshire & Humber"), ("Tarnside", "D", "North West"), ("Ulverdale", "B", "North West"),
    ("Vennick", "S", "Scotland"), ("Wilderby", "D", "East Midlands"), ("Yardleigh", "B", "South East"),
    ("Amberleigh", "U", "East Midlands"), ("Eastmarsh", "D", "East of England"), ("Gorsemoor", "D", "South West"),
    ("Highfold", "M", "West Midlands"), ("Ironmere", "B", "North East"), ("Juniper Vale", "D", "South East"),
    ("Kingsmoor", "U", "Yorkshire & Humber"), ("Larkhaven", "D", "South East"), ("Moorbeck", "D", "North East"),
    ("Newhallow", "L", "London"), ("Oakhallow", "B", "East Midlands"), ("Pendlebrook", "M", "North West"),
    ("Ravensmere", "W", "Wales"), ("Silverbeck", "D", "Yorkshire & Humber"), ("Thornmere", "B", "South East"),
    ("Upperfold", "D", "West Midlands"), ("Wychmere", "U", "South East"), ("Brightwater", "L", "London"),
    ("Copperdale", "W", "Wales"), ("Draycombe", "D", "South West"), ("Easterleigh", "B", "East Midlands"),
    ("Fallowmere", "D", "East of England"), ("Grangeford", "M", "North East"), ("Heronmere", "L", "London"),
    ("Kilnworth", "B", "West Midlands"), ("Lowmarsh", "D", "East of England"), ("Merriton", "U", "North West"),
    ("Netherfold", "S", "Scotland"), ("Rookhaven", "L", "London"), ("Sedgemere", "D", "South West"),
    ("Alderhaven", "B", "South East"), ("Bramblemoor", "D", "North West"), ("Cresswater", "U", "West Midlands"),
    ("Dovecombe", "D", "South West"), ("Eldermoor", "W", "Wales"), ("Fenmere", "D", "East of England"),
    ("Glassbrook", "M", "Yorkshire & Humber"), ("Hawkmere", "B", "East Midlands"), ("Ivyhallow", "D", "South East"),
    ("Lanterndale", "S", "Scotland"), ("Mossmere", "D", "North West"), ("Nightingale Vale", "D", "East of England"),
    ("Otterhallow", "U", "South West"), ("Pinemoor", "B", "South East"), ("Quarrymere", "M", "West Midlands"),
    ("Redwater", "B", "North East"), ("Stonemere", "L", "London"), ("Tidewell", "D", "South West"),
    ("Underbeck", "D", "North West"), ("Wolfstead", "B", "East of England"), ("Yewmere", "D", "Yorkshire & Humber"),
]
COUNTIES = [("Wexshire County Council", "East of England"), ("Brantshire County Council", "South West"),
            ("Fernshire County Council", "North West")]
HAS = [("Brightwater Homes", "London"), ("Larkhaven Housing Trust", "South East"), ("Moorbeck Homes", "North East"),
       ("Harbourline Housing", "South West"), ("Northlight Homes", "Yorkshire & Humber"), ("Kingfisher Vale Housing", "East Midlands"),
       ("Stonemere Community Homes", "London"), ("Alder & Ash Housing Association", "West Midlands"), ("Peakview Homes", "East Midlands"),
       ("Riverbend Housing Group", "North West"), ("Willowmere Housing Trust", "East of England"), ("Seaholme Housing", "South West"),
       ("Valewood Homes", "Wales"), ("Orchardway Housing", "South East"), ("Heathermoor Homes", "North West"), ("Linkwell Housing Association", "West Midlands")]
NHS = [("Lindenshire Community Health NHS Trust", "East Midlands"), ("Westmere and Kelderby Hospitals NHS Trust", "North West"),
       ("Marlowe Vale Mental Health NHS Foundation Trust", "South East"), ("Corriemoor Hospitals NHS Foundation Trust", "North East"),
       ("Highfold and Grangeford NHS Foundation Trust", "West Midlands"), ("Stannerley Teaching Hospitals NHS Trust", "Yorkshire & Humber"),
       ("Wychmere Healthcare NHS Trust", "South East"), ("Easterleigh Ambulance Service NHS Trust", "East Midlands"),
       ("Millhaven Community and Mental Health NHS Trust", "South West")]
CG = [("National Grants Agency", "London"), ("Coastal Assets Agency", "South West"), ("Public Lending Commission", "London"),
      ("Charitable Trusts Registry", "Wales"), ("Inland Waters Licensing Authority", "North West")]

SEED_CUSTOMERS = [
    # id, name, org_type, sector, region, tier, size, dwellings, since, products, AM, contact, title, rag, nps, domain
    ("CUS1001", "Westmere Borough Council", "Unitary authority", "Local government", "North West", "Strategic", "Large", 118400, "2008-04-01",
     "RWB,PAY,FDR,MRB,AIA", "P019", "Diane Holroyd", "Head of Revenues & Benefits", "Amber", 7, "westmere-council.org.uk"),
    ("CUS1002", "Lindenshire County Council", "County council", "Local government", "East Midlands", "Strategic", "Very large", None, "2011-07-01",
     "KIN,PAY,CSF,FDR", "P019", "Martin Selby", "Assistant Director, Adult Social Care", "Red", 3, "lindenshire-council.org.uk"),
    ("CUS1003", "Northbridge City Council", "Metropolitan borough", "Local government", "Yorkshire & Humber", "Strategic", "Very large", 214600, "2006-10-02",
     "RWB,PAY,FDR,CSF,AIA", "P019", "Priya Lal", "Chief Digital Officer", "Green", 8, "northbridge-council.org.uk"),
    ("CUS1004", "Harrowfield District Council", "District council", "Local government", "South East", "Key", "Medium", 61200, "2010-04-01",
     "RWB,PAY,FDR", "P019", "Graham Teague", "Revenues & Benefits Manager", "Red", 2, "harrowfield-council.org.uk"),
    ("CUS1005", "Kestrel Vale District Council", "District council", "Local government", "East of England", "Key", "Medium", 58900, "2013-01-14",
     "RWB,PAY,MRB,AIA", "P019", "Sarah Whitlock", "Head of Customer & Revenues", "Amber", 6, "kestrelvale-council.org.uk"),
    ("CUS1006", "Brackenfold Metropolitan Borough Council", "Metropolitan borough", "Local government", "North East", "Key", "Large", 132700, "2015-04-01",
     "KEY,RWB,PAY,KIN,FDR", "P019", "Owen Prothero", "ICT Client Manager", "Green", 8, "brackenfold-council.org.uk"),
    ("CUS1007", "Greywater Housing Group", "Housing association", "Housing", "South West", "Key", "Medium", None, "2017-02-01",
     "KEY,PAY,FDR", "P020", "Abigail Strand", "Director of Housing Services", "Green", 9, "greywaterhousing.org.uk"),
    ("CUS1008", "Northbridge Teaching Hospitals NHS Foundation Trust", "NHS trust", "Health", "Yorkshire & Humber", "Key", "Large", None, "2020-06-01",
     "PTH,CSF", "P020", "Dr Neil Okoro", "Head of Occupational Health", "Amber", 6, "northbridgeteaching-hospitals.org.uk"),
    ("CUS1009", "Office for Licensing Standards", "Central government body", "Central government", "London", "Key", "Medium", None, "2022-09-01",
     "CSF,PAY,FDR", "P020", "Helena Marsh", "Head of Licensing Operations", "Green", 8, "licensingstandards-office.org.uk"),
    ("CUS1010", "Saltmarsh District Council", "District council", "Local government", "East of England", "Standard", "Small", 44100, "2012-04-02",
     "RWC,PAY", "P019", "Keith Arundel", "Revenues Manager", "Amber", 5, "saltmarsh-council.org.uk"),
    ("CUS1011", "Calderbrook Borough Council", "Borough council", "Local government", "North West", "Key", "Medium", 66300, "2014-04-01",
     "RWB,PAY,MRB", "P019", "Joanne Fairley", "Head of Revenues & Benefits", "Green", 8, "calderbrook-council.org.uk"),
    ("CUS1012", "Penhallow District Council", "District council", "Local government", "South West", "Key", "Small", 47800, "2016-04-01",
     "RWB,PAY,MRB", "P019", "Tom Rowe", "Customer Services & Revenues Manager", "Green", 9, "penhallow-council.org.uk"),
    ("CUS1013", "Oxendale Borough Council", "Borough council", "Local government", "West Midlands", "Key", "Medium", 71500, "2018-10-01",
     "RWB,PAY,FDR,MRB", "P019", "Farah Siddiqui", "Head of Revenues", "Green", 7, "oxendale-council.org.uk"),
]
SEED_COLS = ["customer_id", "customer_name", "org_type", "sector", "region", "tier", "size_band", "dwellings", "customer_since",
             "products_held", "account_manager_id", "contact_name", "contact_title", "csm_health_rag", "nps_score", "email_domain"]
cust_seeds = [dict(zip(SEED_COLS, s)) for s in SEED_CUSTOMERS]
n = 1014
for place, t, reg in COUNCILS:
    ot, fmt = TYPE_SUFFIX[t]
    cust_seeds.append({"customer_id": f"CUS{n}", "customer_name": fmt.format(place), "org_type": ot, "sector": "Local government",
                       "region": reg, "email_domain": slug(place) + "-council.org.uk"})
    n += 1
for nm, reg in COUNTIES:
    cust_seeds.append({"customer_id": f"CUS{n}", "customer_name": nm, "org_type": "County council", "sector": "Local government",
                       "region": reg, "email_domain": slug(nm.split(" County")[0]) + "-county.org.uk"})
    n += 1
for nm, reg in HAS:
    cust_seeds.append({"customer_id": f"CUS{n}", "customer_name": nm, "org_type": "Housing association", "sector": "Housing",
                       "region": reg, "email_domain": slug(nm.replace("Housing Association", "").replace("Housing", "").replace("Homes", "")
                                                          .replace("Group", "").replace("Trust", "").replace("Community", "")) + "homes.org.uk"})
    n += 1
for nm, reg in NHS:
    cust_seeds.append({"customer_id": f"CUS{n}", "customer_name": nm, "org_type": "NHS trust", "sector": "Health",
                       "region": reg, "email_domain": slug(nm.split(" NHS")[0].replace(" and ", "")) + ".org.uk"})
    n += 1
for nm, reg in CG:
    cust_seeds.append({"customer_id": f"CUS{n}", "customer_name": nm, "org_type": "Central government body", "sector": "Central government",
                       "region": reg, "email_domain": slug(nm) + ".org.uk"})
    n += 1
N_CUST = len(cust_seeds)
CUST_BY = {c["customer_id"]: c for c in cust_seeds}
CUST_IDX = {c["customer_name"]: c for c in cust_seeds}

BILLING = "org_type in ('District council', 'Borough council', 'Unitary authority', 'Metropolitan borough', 'London borough', 'Scottish council', 'Welsh council')"
CARE = "org_type in ('Unitary authority', 'Metropolitan borough', 'London borough', 'Scottish council', 'Welsh council', 'County council')"
PRODUCTS_HELD = (
    "(lambda r: ','.join([p for p, ok in ["
    f"('RWB', {BILLING} and r < 0.54), ('RWC', {BILLING} and 0.54 <= r < 0.70), ('KEY', org_type == 'Housing association' or ({BILLING} and rnd.random() < 0.14)),"
    f"('KIN', ({CARE}) and rnd.random() < (0.62 if org_type == 'County council' else 0.30)), ('PTH', org_type == 'NHS trust'),"
    "('PAY', rnd.random() < (0.66 if sector == 'Local government' else 0.45 if sector != 'Health' else 0.0)),"
    "('FDR', rnd.random() < (0.34 if sector != 'Health' else 0.0)),"
    "('CSF', rnd.random() < (0.85 if sector == 'Central government' else 0.30 if sector == 'Health' else 0.22))] if ok])"
    " or ('PAY' if sector != 'Health' else 'PTH'))(rnd.random())"
)
customers = {
    "name": "customers", "title": "Customer Accounts", "department": "bids", "system": "Pipewell CRM",
    "description": "Every public body Avica has a live contract with: type, region, tier, products, account manager, main contact and the CSM's health rating.",
    "rows": 0, "seed_rows": cust_seeds,
    "columns": [
        col("customer_id", "const"), col("customer_name", "const"), col("org_type", "const"), col("sector", "const"), col("region", "const"),
        ex("tier", "rnd.choices(['Key', 'Standard'], [45, 55] if org_type in ('Metropolitan borough', 'County council', 'Unitary authority', 'London borough') else [12, 88])[0]"),
        ex("size_band", "{'District council': rnd.choices(['Small', 'Medium'], [55, 45])[0], 'Borough council': rnd.choices(['Small', 'Medium', 'Large'], [20, 65, 15])[0], "
                        "'Unitary authority': rnd.choices(['Medium', 'Large'], [30, 70])[0], 'Metropolitan borough': rnd.choices(['Large', 'Very large'], [55, 45])[0], "
                        "'London borough': 'Large', 'County council': 'Very large', 'Scottish council': 'Medium', 'Welsh council': 'Medium', "
                        "'Housing association': rnd.choices(['Small', 'Medium', 'Large'], [35, 45, 20])[0], 'NHS trust': rnd.choices(['Medium', 'Large'], [40, 60])[0], "
                        "'Central government body': 'Medium'}[org_type]"),
        ex("dwellings", f"(int(round({{'Small': rnd.randint(38000, 55000), 'Medium': rnd.randint(55000, 82000), 'Large': rnd.randint(88000, 150000), 'Very large': rnd.randint(150000, 260000)}}[size_band], -2))) if {BILLING} else None"),
        ex("customer_since", f"(d('2004-04-01') + timedelta(days=int(rnd.random() ** 0.8 * 7700))){ISO}"),
        ex("products_held", PRODUCTS_HELD),
        ex("account_manager_id", "'P019' if tier == 'Strategic' else ('P020' if sector != 'Local government' and tier == 'Key' else "
                                 "choice([e['employee_id'] for e in tables['employees'] if e['job_title'] == ('Account Manager, Local Government' if sector == 'Local government' else 'Account Manager, Health & Housing')] or ['P020']))"),
        ex("contact_name", "fake.first_name() + ' ' + fake.last_name()"),
        ex("contact_title", "choice({'Local government': ['Head of Revenues & Benefits', 'Revenues & Benefits Manager', 'ICT Client Manager', 'Head of Digital Services', 'Head of Customer Services'] + (['Assistant Director, Adult Social Care', \"Head of Children's Services Systems\"] if 'KIN' in products_held else []), "
                                "'Housing': ['Director of Housing Services', 'Head of Housing Systems', 'Head of Income'], 'Health': ['Head of Occupational Health', 'Digital Programme Manager'], "
                                "'Central government': ['Head of Licensing Operations', 'Digital Services Lead', 'Head of Finance Operations']}[sector])"),
        col("email_domain", "const"),
        ex("contact_email", "contact_name.lower().replace('dr ', '').replace(' ', '.').replace(\"'\", '') + '@' + email_domain"),
        ex("csm_health_rag", "rnd.choices(['Green', 'Amber', 'Red'], [72, 22, 6])[0]"),
        ex("nps_score", "max(0, min(10, int(round(rnd.gauss({'Green': 8.4, 'Amber': 6.4, 'Red': 3.8}[csm_health_rag], 1.2)))))"),
        col("status", "const", value="Active"),
    ],
}

# =====================================================================================================
# contracts (one per customer x product)
# =====================================================================================================
C_OVR = {  # customer:product -> pinned values
    "CUS1001:RWB": {"start": "2023-04-01", "kind": "Renewal", "term": 5, "route": "Open procedure (PCR 2015)"},
    "CUS1001:MRB": {"start": "2024-04-01", "kind": "Renewal", "term": 5, "route": "Open procedure (PCR 2015)"},
    "CUS1001:AIA": {"start": "2026-03-02", "kind": "Pilot", "term": 1, "route": "Pilot agreement"},
    "CUS1003:AIA": {"start": "2026-03-02", "kind": "Pilot", "term": 1, "route": "Pilot agreement"},
    "CUS1005:AIA": {"start": "2026-03-02", "kind": "Pilot", "term": 1, "route": "Pilot agreement"},
    "CUS1002:KIN": {"start": "2025-06-02", "kind": "Cross-sell", "term": 7, "route": "Open procedure (Procurement Act 2023)"},
    "CUS1003:RWB": {"start": "2026-04-01", "kind": "Migration (Classic to Cloud)", "term": 4, "route": "G-Cloud 15 call-off"},
    "CUS1004:RWB": {"start": "2022-04-01", "kind": "Renewal", "term": 5, "route": "Framework direct award"},
    "CUS1004:PAY": {"start": "2023-04-01", "kind": "Renewal", "term": 4, "route": "G-Cloud 13 call-off"},
    "CUS1005:MRB": {"start": "2022-10-01", "kind": "Renewal", "term": 5, "route": "Open procedure (PCR 2015)"},
    "CUS1006:KEY": {"start": "2025-11-03", "kind": "Cross-sell", "term": 7, "route": "Competitive flexible procedure (Procurement Act 2023)"},
    "CUS1006:FDR": {"start": "2026-07-20", "kind": "Cross-sell", "term": 4, "route": "Competitive flexible procedure (Procurement Act 2023)"},
    "CUS1008:CSF": {"start": "2026-07-01", "kind": "Cross-sell", "term": 3, "route": "G-Cloud 15 call-off"},
    "CUS1010:RWC": {"start": "2021-04-01", "kind": "Renewal", "term": 5, "route": "Framework direct award"},
    "CUS1011:MRB": {"start": "2025-10-01", "kind": "Cross-sell", "term": 5, "route": "Open procedure (Procurement Act 2023)"},
    "CUS1012:MRB": {"start": "2021-04-01", "kind": "Renewal", "term": 7, "route": "Open procedure (PCR 2015)"},
    "CUS1013:MRB": {"start": "2024-07-01", "kind": "Cross-sell", "term": 5, "route": "Open procedure (PCR 2015)"},
}
FEE = {p[0]: p[8] for p in PRODUCTS}
SIZE_F = {"Small": 0.7, "Medium": 1.0, "Large": 1.5, "Very large": 2.2}
KEY_ = "(base['customer_id'] + ':' + item)"
contracts = {
    "name": "contracts", "title": "Contracts Register", "department": "bids", "system": "Pipewell CRM",
    "description": "Every live customer contract (one per customer and product): route to market, current term, annual value, billing and renewal status.",
    "from_table": "customers", "explode": "products_held.split(',')",
    "columns": [
        col("contract_id", "seq", prefix="CON-", start=20001),
        col("customer_id", "base"), col("customer_name", "base"), col("sector", "base"), col("tier", "base"),
        ex("product_code", "item"),
        ex("product_name", f"{ {k: v[1] for k, v in P.items()} }[product_code]"),
        ex("start_date", f"{C_OVR}.get({KEY_}, {{}}).get('start', max(d(base['customer_since']), as_of - timedelta(days=rnd.randint(25, 1250))){ISO})"),
        ex("contract_kind", f"{C_OVR}.get({KEY_}, {{}}).get('kind', 'Renewal' if product_code == 'RWC' else ('New logo' if (d(start_date) - d(base['customer_since'])).days < 120 else "
                            "('Migration (Classic to Cloud)' if product_code == 'RWB' and start_date >= '2023-06-01' and rnd.random() < 0.22 else rnd.choices(['Renewal', 'Cross-sell'], [70, 30])[0])))"),
        ex("route", f"{C_OVR}.get({KEY_}, {{}}).get('route', (('G-Cloud 12 call-off' if start_date < '2022-11-01' else 'G-Cloud 13 call-off' if start_date < '2024-11-12' else 'G-Cloud 14 call-off' if start_date < '2026-01-20' else 'G-Cloud 15 call-off') "
                    "if (rnd.random() < 0.6 and product_code != 'MRB') else (rnd.choices(['Open procedure (PCR 2015)', 'Framework direct award', 'Framework further competition'], [45, 30, 25])[0] if start_date < '2025-02-24' "
                    "else rnd.choices(['Open procedure (Procurement Act 2023)', 'Competitive flexible procedure (Procurement Act 2023)', 'Framework further competition', 'Framework direct award'], [35, 25, 25, 15])[0])))"),
        ex("term_years", f"{C_OVR}.get({KEY_}, {{}}).get('term', choice([3, 4, 4]) if 'G-Cloud' in route else choice([5, 5, 7]) if 'Open' in route or 'flexible' in route else choice([3, 4, 5]))"),
        ex("end_date", f"(d(start_date) + timedelta(days=int(term_years * 365.25) - 1)){ISO}"),
        ex("list_price_gbp", f"int(round({FEE}[product_code] * {SIZE_F}[base['size_band']] * rnd.uniform(0.92, 1.12), -2))"),
        ex("discount_pct", "0 if product_code in ('AIA',) else round(rnd.choice([0, 0, 5, 7.5, 10, 12.5, 15] + ([17.5, 20, 25] if tier == 'Strategic' else [])), 1)"),
        ex("annual_value_gbp", "int(round(list_price_gbp * (1 - discount_pct / 100.0), -2))"),
        ex("billing_frequency", "'Monthly in arrears' if product_code == 'MRB' else ('Annual in advance' if product_code == 'AIA' else rnd.choices(['Annual in advance', 'Quarterly in advance'], [72, 28])[0])"),
        ex("hosting", f"{ {k: v[4] for k, v in P.items()} }[product_code]"),
        ex("sla_schedule", "'Enhanced (24x7 P1 cover)' if product_code in ('PAY', 'MRB') or tier == 'Strategic' else 'Standard (business hours)'"),
        ex("service_credit_cap_pct", "15 if sla_schedule.startswith('Enhanced') else 10"),
        ex("notice_period_months", "3 if 'G-Cloud' in route else 6"),
        ex("status", "('Expired - holding over' if end_date < as_of.date().isoformat() else 'Renewal due' if (d(end_date) - as_of).days <= 180 else 'Active')"),
        ex("account_manager_id", "base['account_manager_id']"),
        ex("ticket_weight", f"0.000000001 if product_code in ('MRB', 'AIA') else round({{'RWB': 1.0, 'RWC': 1.5, 'PAY': 0.9, 'FDR': 0.6, 'KEY': 1.2, 'KIN': 1.4, 'CSF': 0.5, 'PTH': 0.7}}[product_code] * {SIZE_F}[base['size_band']] * (2.6 if customer_id == 'CUS1004' else 1.0), 2)"),
    ],
}

# =====================================================================================================
# implementation projects
# =====================================================================================================
DUR = {p[0]: p[10] for p in PRODUCTS}
IMPL = {p[0]: p[9] for p in PRODUCTS}
PJ_OVR = {
    "CON:CUS1002:KIN": {"slip": 222, "burn": 1.42},
    "CON:CUS1003:RWB": {"slip": 0, "burn": 1.12, "pm": "P026", "start": "2026-04-15", "dur": 299, "status": "Data migration", "pct": 62},
    "CON:CUS1001:AIA": {"dur": 266, "slip": 21, "burn": 1.05, "pm": "P026"},
    "CON:CUS1003:AIA": {"dur": 266, "slip": 21, "burn": 0.98, "pm": "P026"},
    "CON:CUS1005:AIA": {"dur": 266, "slip": 21, "burn": 1.0, "pm": "P026"},
    "CON:CUS1011:MRB": {"slip": 0, "burn": 0.96, "pm": "P026"},
    "CON:CUS1006:KEY": {"slip": 18, "burn": 1.06},
    "CON:CUS1006:FDR": {"slip": 0, "burn": 0.9},
    "CON:CUS1008:CSF": {"slip": 45, "burn": 1.18},
}
PK = "('CON:' + customer_id + ':' + product_code)"
PHASES = "('Initiation' if f < 0.12 else 'Design & build' if f < 0.42 else 'Data migration' if f < 0.66 else 'Testing (UAT)' if f < 0.88 else 'Cutover planning')"
projects = {
    "name": "implementation_projects", "title": "Implementation Projects", "department": "delivery", "system": "Projectory PSA",
    "description": "Implementation, migration and transition projects for contracts signed since September 2024: dates, phase, RAG, budget and burn.",
    "from_table": "contracts",
    "where": "(contract_kind != 'Renewal' and start_date >= '2024-09-01') or (contract_kind == 'Renewal' and start_date >= '2025-08-01' and product_code in ('RWB', 'KEY', 'KIN', 'CSF', 'PTH', 'PAY') and rnd.random() < 0.6)",
    "columns": [
        col("project_id", "seq", prefix="PRJ-", start=3001),
        col("contract_id", "base"), col("customer_id", "base"), col("customer_name", "base"), col("sector", "base"),
        col("product_code", "base"), col("product_name", "base"), col("contract_kind", "base"),
        ex("project_type", "{'Renewal': 'Upgrade & re-implementation', 'Migration (Classic to Cloud)': 'Cloud migration', 'Pilot': 'Pilot', 'New logo': 'New implementation', 'Cross-sell': 'New implementation'}[contract_kind]"),
        ex("project_name", "customer_name + ' - ' + {'Migration (Classic to Cloud)': product_name + ' Cloud migration', 'Pilot': product_name, 'New logo': product_name + ' implementation', 'Cross-sell': product_name + ' implementation', 'Renewal': product_name + ' upgrade and re-implementation'}[contract_kind].replace('Managed Revenues & Benefits Service implementation', 'Managed service transition')"),
        ex("project_manager_id", f"{PJ_OVR}.get({PK}, {{}}).get('pm', choice([e['employee_id'] for e in tables['employees'] if e['job_title'] == 'Project Manager'] + ['P026']))"),
        ex("customer_sponsor", "fake.first_name() + ' ' + fake.last_name()"),
        ex("start_date", f"{PJ_OVR}.get({PK}, {{}}).get('start', min(d(base['start_date']) + timedelta(days=rnd.randint(7, 28)), as_of - timedelta(days=3)){ISO})"),
        ex("planned_go_live", f"(d(start_date) + timedelta(days={PJ_OVR}.get({PK}, {{}}).get('dur', int({DUR}[product_code] * (1.1 if contract_kind.startswith('Migration') else 0.5 if contract_kind == 'Renewal' else 1.0) * rnd.uniform(0.9, 1.15))))){ISO}"),
        ex("slip_days", f"{PJ_OVR}.get({PK}, {{}}).get('slip', rnd.choices([0, rnd.randint(5, 30), rnd.randint(31, 75), rnd.randint(76, 150)], [46, 28, 17, 9])[0])"),
        ex("forecast_go_live", f"(d(planned_go_live) + timedelta(days=slip_days)){ISO}"),
        ex("actual_go_live", "forecast_go_live if forecast_go_live <= (as_of - timedelta(days=3)).date().isoformat() else None"),
        ex("status", f"{PJ_OVR}.get({PK}, {{}}).get('status', ('Hypercare' if (as_of - d(actual_go_live)).days <= 45 else 'Closed') if actual_go_live else ('Pilot evaluation' if product_code == 'AIA' else (lambda f: {PHASES})((as_of - d(start_date)).days / max(1, (d(forecast_go_live) - d(start_date)).days))))"),
        ex("pct_complete", f"{PJ_OVR}.get({PK}, {{}}).get('pct', 100 if status == 'Closed' else 96 if status == 'Hypercare' else min(94, max(3, int(100 * (as_of - d(start_date)).days / max(1, (d(forecast_go_live) - d(start_date)).days) * rnd.uniform(0.88, 1.0)))))"),
        ex("budget_days", f"int(round({IMPL}[product_code] * {{'Small': 0.8, 'Medium': 1.0, 'Large': 1.25, 'Very large': 1.45}}[next(c['size_band'] for c in tables['customers'] if c['customer_id'] == customer_id)] * (0.85 if contract_kind.startswith('Migration') else 0.4 if contract_kind == 'Renewal' else 1.0) / 5.0) * 5)"),
        ex("burn_factor", f"{PJ_OVR}.get({PK}, {{}}).get('burn', round(rnd.uniform(0.86, 1.08) + (0.12 if slip_days > 30 else 0) + (0.14 if slip_days > 75 else 0), 2))"),
        ex("days_used", "int(round(budget_days * pct_complete / 100.0 * burn_factor))"),
        ex("budget_gbp", "budget_days * 975"),
        ex("cost_to_date_gbp", "days_used * 975"),
        ex("rag", "None if status == 'Closed' else ('Red' if slip_days > 75 or burn_factor > 1.3 else 'Amber' if slip_days > 30 or burn_factor > 1.1 else 'Green')"),
        ex("next_milestone", "{'Initiation': 'Project initiation document signed off', 'Design & build': 'Configuration workshops complete', 'Data migration': 'Trial data load 2 reconciled', 'Testing (UAT)': 'UAT exit report signed', 'Cutover planning': 'Go/no-go decision', 'Pilot evaluation': 'Pilot evaluation report to council', 'Hypercare': 'Hypercare exit and handover to support', 'Closed': None}[status]"),
        ex("key_risk", "None if status == 'Closed' else choice({'RWB': ['Data quality in legacy council tax accounts', 'Council staff availability for UAT during annual billing', 'DWP interface certification lead time', 'Reconciliation differences on arrears balances'], "
                       "'PAY': ['Bank and acquirer onboarding lead time', 'Direct debit mandate migration', 'Customer PCI scope confirmation'], 'FDR': ['Integration with council CRM', 'Accessibility audit findings', 'Content sign-off by service teams'], "
                       "'KEY': ['Rent account migration accuracy', 'Repairs contractor interface', 'Housing officer training capacity'], 'KIN': ['Case note migration volume', 'Care finance configuration complexity', 'Social worker training release', \"Children's services workflow sign-off\"], "
                       "'CSF': ['Document migration volumes', 'Workflow sign-off by service leads'], 'PTH': ['Clinical safety (DCB0129/0160) sign-off', 'ESR employee data feed'], 'MRB': ['TUPE transfer of council staff', 'Backlog on transfer day', 'System access provisioning by the council'], "
                       "'AIA': ['Evaluation of summary accuracy', 'DPIA conditions on special category data', 'Assessor adoption']}[product_code])"),
        ex("last_report_date", "None if status == 'Closed' else '2026-11-27'"),
    ],
}

# =====================================================================================================
# change requests
# =====================================================================================================
CR_TITLES = {
    "RWB": ["Additional council tax discount type configuration", "Extra recovery letter templates", "Single person discount review interface", "Business rates relief scheme setup (retail, hospitality & leisure)",
            "Additional trial data load", "Bespoke arrears report for finance", "Extend parallel run by one billing cycle"],
    "PAY": ["Additional payment fund codes", "Kiosk payment integration", "Recurring card payments for garden waste", "Extra reconciliation file format"],
    "FDR": ["Additional online forms (garden waste, bulky waste)", "Single sign-on with council identity provider", "Welsh language versions of forms", "Extra accessibility remediation"],
    "KEY": ["Repairs contractor schedule of rates import", "Additional rent arrears letter set", "Service charge apportionment rules", "Extra data cleanse of tenancy records"],
    "KIN": ["Additional assessment forms (carers)", "Care finance charging rule changes", "Children's services workflow redesign", "Extra social worker training days", "Migration of archived case notes"],
    "CSF": ["Additional licence types", "Extra document migration batch", "FOI workflow changes"],
    "PTH": ["ESR interface field changes", "Additional health surveillance programmes", "Extra clinical safety review"],
    "MRB": ["Additional processing of discretionary housing payments", "Extended contact centre hours during annual billing", "Backlog clearance sprint"],
    "AIA": ["Extend pilot to change of circumstances", "Additional evaluation sample", "Welsh language summaries"],
}
change_requests = {
    "name": "change_requests", "title": "Change Requests", "department": "delivery", "system": "Projectory PSA",
    "description": "Formal changes to implementation scope, timeline or cost, with impact, charge and decision.",
    "sharepoint_list": True, "list_title": "Change Requests",
    "from_table": "implementation_projects",
    "explode": "list(range(rnd.choices([0, 1, 2, 3, 4, 5], [4, 12, 24, 26, 20, 14] if rag == 'Red' else [10, 22, 26, 22, 13, 7] if rag == 'Amber' else [26, 32, 24, 11, 5, 2])[0]))",
    "columns": [
        col("cr_id", "seq", prefix="CR-", start=5001),
        col("project_id", "base"), col("customer_name", "base"), col("product_code", "base"), col("project_manager_id", "base"),
        ex("cr_number", "item + 1"),
        ex("raised_date", f"(lambda a, b: (a + timedelta(days=int(((item + rnd.random()) / 5.0) * max(1, (b - a).days)))){ISO})(d(base['start_date']) + timedelta(days=14), min(d(base['actual_go_live']) if base['actual_go_live'] else as_of, as_of))"),
        ex("title", f"choice({CR_TITLES}[product_code])"),
        ex("category", "choice(['Scope', 'Scope', 'Configuration', 'Integration', 'Data migration', 'Training', 'Timeline'])"),
        ex("requested_by", "rnd.choices(['Customer', 'Avica'], [68, 32])[0]"),
        ex("impact_days", "rnd.choices([rnd.randint(1, 4), rnd.randint(5, 12), rnd.randint(13, 30)], [40, 42, 18])[0]"),
        ex("schedule_impact_days", "0 if rnd.random() < 0.55 else rnd.randint(5, 35)"),
        ex("chargeable", "requested_by == 'Customer' and rnd.random() < 0.85"),
        ex("cost_gbp", "impact_days * 975 if chargeable else 0"),
        ex("status", "('Proposed' if rnd.random() < 0.5 else 'Under assessment') if (as_of - d(raised_date)).days < 15 else rnd.choices(['Approved', 'Implemented', 'Rejected'], [40, 46, 14] if (as_of - d(raised_date)).days > 45 else [78, 0, 22])[0]"),
        ex("decision_date", f"None if status in ('Proposed', 'Under assessment') else min(d(raised_date) + timedelta(days=rnd.randint(4, 24)), as_of){ISO}"),
        ex("approver_id", "None if status in ('Proposed', 'Under assessment') else ('P010' if cost_gbp > 10000 else project_manager_id)"),
        ex("customer_approver", "None if status in ('Proposed', 'Under assessment') else fake.first_name() + ' ' + fake.last_name()"),
        ex("invoiced", "bool(chargeable and status in ('Approved', 'Implemented') and rnd.random() < 0.68)"),
    ],
}

# =====================================================================================================
# DPIA support assessments
# =====================================================================================================
DPIA_SUMMARY = {
    "RWB": "Council tax, business rates, Housing Benefit and Council Tax Reduction records for residents and ratepayers, including income, household and disability premium details.",
    "PAY": "Payment transactions and payer details for council income; card data tokenised by the PCI DSS Level 1 payment service.",
    "FDR": "Resident accounts, online form submissions and contact history for council services.",
    "KEY": "Tenant and household records, rent accounts, repairs and tenancy case notes, including vulnerability information.",
    "KIN": "Adult and children's social care records: assessments, case notes, safeguarding, health and care finance.",
    "CSF": "Case and document records for licensing, environmental health and information requests.",
    "PTH": "Employee occupational health records, referrals, health surveillance and clinical notes.",
    "MRB": "Avica processors access the council's revenues and benefits system to process claims and accounts on the council's instructions.",
    "AIA": "Claim evidence documents are summarised by an AI model hosted in Azure UK South to assist benefit assessors; no automated decisions.",
}
dpias = {
    "name": "dpias", "title": "DPIA Support Assessments", "department": "trust", "system": "PrivacyDesk",
    "description": "Avica's DPIA support assessment for each implementation: what data is processed, the risk factors, the DPO review and the customer's (controller's) sign-off.",
    "from_table": "implementation_projects", "where": "start_date >= '2025-03-01'",
    "columns": [
        col("dpia_id", "seq", prefix="DPIA-", start=7001),
        col("project_id", "base"), col("customer_name", "base"), col("product_code", "base"), col("sector", "base"),
        ex("controller", "customer_name"), col("processor", "const", value="Avica Public Technology Ltd"),
        ex("processing_summary", f"{DPIA_SUMMARY}[product_code]"),
        ex("data_subjects", "{'RWB': 'Residents, council taxpayers, ratepayers, benefit claimants and household members', 'PAY': 'Payers', 'FDR': 'Residents and service users', 'KEY': 'Tenants, household members and applicants', 'KIN': 'Adults and children receiving care, carers and family members', 'CSF': 'Licence holders, complainants and requesters', 'PTH': 'NHS employees', 'MRB': 'Residents, benefit claimants and household members', 'AIA': 'Benefit claimants and household members'}[product_code]"),
        ex("special_category_data", "product_code in ('RWB', 'KIN', 'PTH', 'MRB', 'AIA', 'KEY')"),
        ex("childrens_data", "product_code in ('RWB', 'KIN', 'KEY', 'MRB', 'AIA')"),
        ex("offshore_access_proposed", "product_code in ('RWB', 'KEY', 'FDR') and rnd.random() < 0.16"),
        ex("ai_processing", "product_code == 'AIA'"),
        ex("high_risk_factors", "'; '.join([x for x, ok in [('Special category data', special_category_data), (\"Children's data\", childrens_data), ('Vulnerable people', product_code in ('KIN', 'KEY', 'MRB')), ('Large scale', next(c['size_band'] for c in tables['customers'] if c['customer_name'] == customer_name) in ('Large', 'Very large')), ('Offshore support access (IDTA needed)', offshore_access_proposed), ('Innovative technology (AI)', ai_processing), ('Data migration from legacy system', True)] if ok])"),
        ex("residual_risk", "'High' if (ai_processing or (offshore_access_proposed and special_category_data)) else ('Medium' if special_category_data or childrens_data else 'Low')"),
        ex("assessor_id", "choice([e['employee_id'] for e in tables['employees'] if e['job_title'] == 'Privacy Analyst'] + ['P036'])"),
        ex("status", "'Draft' if base['status'] == 'Initiation' else ('With DPO' if offshore_access_proposed and base['status'] not in ('Closed', 'Hypercare') else rnd.choices(['Approved', 'Approved with conditions', 'Awaiting customer sign-off', 'With DPO'], [40, 25, 20, 15] if base['status'] not in ('Closed', 'Hypercare') else [60, 40, 0, 0])[0])"),
        ex("dpo_review_date", f"None if status in ('Draft', 'With DPO') else min(d(base['start_date']) + timedelta(days=rnd.randint(20, 60)), as_of){ISO}"),
        ex("customer_signoff_date", f"(min(d(dpo_review_date) + timedelta(days=rnd.randint(5, 30)), as_of)){ISO} if status in ('Approved', 'Approved with conditions') else None"),
        ex("conditions", "None if status != 'Approved with conditions' else choice(['Pseudonymise data in test environments', 'Role-based access review before go-live', 'Retention rules configured before migration', 'Human review of every AI summary; quarterly accuracy evaluation', 'Remove archived case notes older than retention period before load'])"),
        ex("next_review_date", f"(d(customer_signoff_date) + timedelta(days=365)){ISO} if customer_signoff_date else None"),
    ],
}

# =====================================================================================================
# support tickets (ids in date order via cumulative weights)
# =====================================================================================================
T_START, T_END, N_T = date(2024, 12, 1), date(2026, 11, 29), 4300
MONTH_F = {1: 1.05, 2: 1.25, 3: 1.6, 4: 1.35, 5: 1.0, 6: 1.0, 7: 0.95, 8: 0.85, 9: 1.0, 10: 1.05, 11: 1.05, 12: 0.8}


def t_weight(dd):
    w = (1.0 if dd.weekday() < 5 else 0.08) * MONTH_F[dd.month] * (1 + 0.16 * (dd - T_START).days / 730)
    if date(2026, 4, 13) <= dd <= date(2026, 4, 24):
        w *= 1.5  # Ratewise 26.2 release regressions
    if date(2026, 6, 1) <= dd <= date(2026, 6, 3):
        w *= 2.2  # Paylane outage
    if dd in (date(2025, 12, 25), date(2025, 12, 26), date(2026, 1, 1), date(2025, 1, 1), date(2024, 12, 25), date(2024, 12, 26)):
        w *= 0.1
    return w


T_CUM = cum_weights(T_START, T_END, t_weight)
CATS = {
    "RWB": ["Annual billing", "Batch job failure", "Benefit calculation query", "Recovery & enforcement", "Direct debit file", "Reports", "DWP interface (ATLAS/VEP)", "User access", "Performance", "Year-end"],
    "RWC": ["Batch job failure", "Patch installation", "Reports", "User access", "Server performance", "Annual billing", "Year-end"],
    "PAY": ["Payment not reconciled", "Direct debit run", "Card payment failure", "Refund request", "Fund code change", "User access", "Reports"],
    "FDR": ["Form not submitting", "Resident account locked", "Content change", "Integration error", "Accessibility issue", "User access"],
    "KEY": ["Rent run", "Repairs interface", "Tenancy record correction", "Reports", "User access", "Performance"],
    "KIN": ["Assessment form error", "Care finance calculation", "Case note access", "Reports", "User access", "Performance", "Safeguarding workflow"],
    "CSF": ["Workflow stuck", "Document upload", "Licence renewal letters", "User access", "Reports"],
    "PTH": ["Appointment booking", "ESR interface", "Clinical letter template", "User access", "Reports"],
}
TEAM = "{'RWB': 'Product Support - Revenues & Payments', 'RWC': 'Product Support - Revenues & Payments', 'PAY': 'Product Support - Revenues & Payments', 'FDR': 'Product Support - Revenues & Payments', 'KEY': 'Product Support - Housing & Care', 'KIN': 'Product Support - Housing & Care', 'CSF': 'Product Support - Housing & Care', 'PTH': 'Product Support - Housing & Care'}[product_code]"
support_tickets = {
    "name": "support_tickets", "title": "Support Tickets", "department": "support", "system": "Helmsman ITSM",
    "description": "Every customer support ticket from 01/12/2024 to 29/11/2026: product, priority, team, resolution time against SLA, escalation and CSAT.",
    "rows": N_T,
    "columns": [
        col("ticket_id", "seq", prefix="SD-", start=240001),
        ex("opened_at", f"{qdate(T_CUM, T_START, 'int(ticket_id[3:]) - 240001', N_T)} + 'T' + ('%02d:%02d:00' % (rnd.choices([rnd.randint(8, 17), rnd.randint(18, 23), rnd.randint(0, 7)], [93, 5, 2])[0], rnd.randint(0, 59)))"),
        col("contract_id", "fk", table="contracts", column="contract_id", weight_col="ticket_weight",
            carry={"customer_id": "customer_id", "customer_name": "customer_name", "product_code": "product_code"}),
        col("customer_id", "carried"), col("customer_name", "carried"), col("product_code", "carried"),
        ex("priority", "rnd.choices(['P1', 'P2', 'P3', 'P4'], [2.6, 14, 52, 31.4] if customer_id == 'CUS1004' or product_code == 'RWC' else [1.0, 7, 50, 42])[0]"),
        ex("category", f"choice({CATS}[product_code])"),
        ex("channel", "rnd.choices(['Portal', 'Email', 'Phone'], [62, 23, 15] if priority in ('P3', 'P4') else [30, 20, 50])[0]"),
        ex("assigned_team", f"(rnd.choices(['Cloud Operations', 'Engineering (L3)', {TEAM}], [40, 30, 30])[0]) if priority == 'P1' else rnd.choices(['Service Desk (L1)', {TEAM}, 'Engineering (L3)'], [44, 46, 10])[0]"),
        ex("known_defect_ref", "('DEF-' + str(rnd.randint(8800, 9450))) if priority in ('P3', 'P4') and rnd.random() < 0.06 else None"),
        ex("sla_target_hours", "{'P1': 4, 'P2': 8, 'P3': 40, 'P4': 80}[priority]"),
        ex("resolution_hours", "round(rnd.lognormvariate(*{'P1': (0.866, 0.5), 'P2': (1.374, 0.6), 'P3': (2.508, 0.8), 'P4': (3.066, 0.8)}[priority]) * (1.55 if customer_id == 'CUS1004' else 1.0) * (1.3 if product_code == 'RWC' else 1.0) * (1.25 if opened_at[5:7] == '03' and priority in ('P3', 'P4') else 1.0), 1)"),
        ex("resolved_at", "None if known_defect_ref and (as_of - d(opened_at)).days < 110 else (lambda r: r.isoformat()[:19] if r <= as_of + timedelta(hours=9) else None)(d(opened_at) + timedelta(hours=(resolution_hours if not known_defect_ref else resolution_hours * 6) * (1 if priority in ('P1', 'P2') else 2.7)))"),
        ex("status", "('Closed' if (as_of - d(resolved_at)).days > 5 else 'Resolved') if resolved_at else ('On hold - awaiting fix' if known_defect_ref else rnd.choices(['Open', 'In progress', 'Awaiting customer'], [30, 45, 25])[0])"),
        ex("sla_met", "((resolution_hours if not known_defect_ref else resolution_hours * 6) <= sla_target_hours) if resolved_at else None"),
        ex("escalated", "opened_at >= '2025-01-15' and rnd.random() < ({'P1': 0.13, 'P2': 0.045, 'P3': 0.005, 'P4': 0.003}[priority] * (6.0 if customer_id == 'CUS1004' else 1.0) * (1.8 if sla_met is False else 1.0))"),
        ex("csat", "None if not resolved_at or rnd.random() > 0.34 else rnd.choices([5, 4, 3, 2, 1], [55, 30, 9, 4, 2] if sla_met else [18, 24, 26, 18, 14])[0]"),
    ],
}

escalations = {
    "name": "escalations", "title": "Customer Escalations", "department": "support", "system": "Helmsman ITSM",
    "description": "Tickets a customer formally escalated: level, reason, owner, action plan and any service credit.",
    "sharepoint_list": True, "list_title": "Customer Escalations",
    "from_table": "support_tickets", "where": "escalated",
    "columns": [
        col("escalation_id", "seq", prefix="ESC-", start=801),
        col("ticket_id", "base"), col("customer_id", "base"), col("customer_name", "base"), col("product_code", "base"), col("priority", "base"),
        ex("raised_date", f"min(d(base['opened_at']) + timedelta(days=rnd.randint(1, 6)), as_of){ISO}"),
        ex("raised_by", "next(c['contact_name'] + ' (' + c['contact_title'] + ')' for c in tables['customers'] if c['customer_id'] == customer_id)"),
        ex("level", "rnd.choices(['Level 1 - Customer Success', 'Level 2 - Director', 'Level 3 - Executive'], [25, 45, 30] if priority == 'P1' or customer_id == 'CUS1004' else [62, 32, 6])[0]"),
        ex("reason", "choice(['Repeated incidents', 'Slow resolution', 'Poor communication during outage', 'Defect blocking a statutory deadline', 'Data issue affecting residents', 'Release regression', 'Workaround not acceptable'])"),
        ex("customer_impact", "{'RWB': 'Bills, benefit awards or recovery action delayed', 'RWC': 'Bills, benefit awards or recovery action delayed', 'PAY': 'Residents unable to pay or payments not reconciled', 'FDR': 'Residents unable to use online services', 'KEY': 'Rent or repairs processing disrupted', 'KIN': 'Social workers unable to record or view case information', 'CSF': 'Licences or cases delayed', 'PTH': 'Occupational health appointments disrupted'}[product_code]"),
        ex("owner_id", "'P032' if customer_id in ('CUS1001', 'CUS1002', 'CUS1003', 'CUS1004', 'CUS1005') else choice([e['employee_id'] for e in tables['employees'] if e['job_title'] == 'Customer Success Manager'] + ['P032'])"),
        ex("exec_sponsor_id", "'P006' if level.startswith('Level 3') else ('P011' if level.startswith('Level 2') else None)"),
        ex("status", "rnd.choices(['Open', 'Action plan agreed'], [55, 45])[0] if (as_of - d(raised_date)).days < 21 else (rnd.choices(['Action plan agreed', 'Monitoring', 'Closed'], [25, 35, 40])[0] if (as_of - d(raised_date)).days < 60 else rnd.choices(['Monitoring', 'Closed'], [8, 92])[0])"),
        ex("action_plan_due", f"(d(raised_date) + timedelta(days=5)){ISO}"),
        ex("closed_date", f"min(d(raised_date) + timedelta(days=rnd.randint(14, 55)), as_of){ISO} if status == 'Closed' else None"),
        ex("root_cause_theme", "choice(['Release defect', 'Configuration error', 'Infrastructure / hosting', 'Third-party interface', 'Data quality', 'Knowledge gap on service desk', 'Capacity during peak'])"),
        ex("service_credit_gbp", "rnd.choice([0, 0, 0, 1500, 2500, 4000, 6000]) if priority in ('P1', 'P2') else 0"),
    ],
}

# =====================================================================================================
# major incidents
# =====================================================================================================
MI_START, MI_SPAN, N_MI = date(2024, 12, 5), 720, 28
MI_OVR = {
    13: {"product_code": "PAY", "start_at": "2025-11-17T00:05:00", "title": "Paylane online payments failing - expired TLS certificate on payment gateway", "severity": "Sev 1", "duration_minutes": 212, "customers_affected": 61, "root_cause_category": "Certificate expiry", "change_related": False},
    18: {"product_code": "RWB", "start_at": "2026-03-16T09:20:00", "title": "Ratewise Cloud slow running during annual billing print runs", "severity": "Sev 2", "duration_minutes": 395, "customers_affected": 44, "root_cause_category": "Capacity", "change_related": False},
    21: {"product_code": "PAY", "start_at": "2026-06-01T06:10:00", "title": "Paylane direct debit collection run failed for 1 June instalments", "severity": "Sev 1", "duration_minutes": 468, "customers_affected": 58, "root_cause_category": "Change / release", "change_related": True},
    26: {"product_code": "RWB", "start_at": "2026-10-12T02:30:00", "title": "Ratewise overnight batch failure - recovery notices not generated", "severity": "Sev 2", "duration_minutes": 290, "customers_affected": 9, "root_cause_category": "Change / release", "change_related": True},
    27: {"product_code": "FDR", "start_at": "2026-11-03T07:45:00", "title": "Frontdoor resident sign-in unavailable - identity certificate expired", "severity": "Sev 1", "duration_minutes": 165, "customers_affected": 37, "root_cause_category": "Certificate expiry", "change_related": False},
}
MI_TITLES = {
    "PAY": ["Paylane card payments intermittently declined", "Paylane telephone payments unavailable", "Paylane reconciliation files delayed"],
    "RWB": ["Ratewise Cloud unavailable for some customers", "Ratewise DWP interface messages not processing", "Ratewise reports timing out"],
    "FDR": ["Frontdoor online forms not submitting", "Frontdoor portal slow to load"],
    "KEY": ["Keyhold rent run failed", "Keyhold mobile repairs app not syncing"],
    "KIN": ["Kindred unavailable for social care users", "Kindred case notes not saving"],
    "CSF": ["Casefile document uploads failing"],
    "PTH": ["Pathway appointment booking unavailable"],
}
N_MI_EXPR = "int(mi_id[3:]) - 101"
MO = f"{MI_OVR}.get({N_MI_EXPR}, {{}})"
major_incidents = {
    "name": "major_incidents", "title": "Major Incidents", "department": "support", "system": "Helmsman ITSM",
    "description": "Major incidents (Sev 1 and Sev 2) from December 2024: impact, duration, root cause category, PIR status and service credits.",
    "rows": N_MI,
    "columns": [
        col("mi_id", "seq", prefix="MI-", start=101),
        ex("product_code", f"{MO}.get('product_code', rnd.choices(['PAY', 'RWB', 'FDR', 'KEY', 'KIN', 'CSF', 'PTH'], [24, 26, 15, 11, 12, 6, 6])[0])"),
        ex("title", f"{MO}.get('title', choice({MI_TITLES}[product_code]))"),
        ex("start_at", f"{MO}.get('start_at', (d('{MI_START.isoformat()}') + timedelta(days=int(({N_MI_EXPR} + 0.1 + rnd.random() * 0.8) / {N_MI} * {MI_SPAN}), hours=rnd.randint(6, 20), minutes=rnd.choice([0, 15, 30, 45]))).isoformat()[:19])"),
        ex("severity", f"{MO}.get('severity', rnd.choices(['Sev 1', 'Sev 2'], [35, 65])[0])"),
        ex("detected_by", "choice(['Monitoring alert', 'Monitoring alert', 'Customer report', 'Service desk trend'])"),
        ex("duration_minutes", f"{MO}.get('duration_minutes', rnd.randint(55, 300) if severity == 'Sev 1' else rnd.randint(30, 240))"),
        ex("resolved_at", "(d(start_at) + timedelta(minutes=duration_minutes)).isoformat()[:19]"),
        ex("customers_affected", f"{MO}.get('customers_affected', rnd.randint(3, {{'PAY': 70, 'RWB': 60, 'FDR': 40, 'KEY': 22, 'KIN': 18, 'CSF': 25, 'PTH': 9}}[product_code]))"),
        ex("service_impact", "{'PAY': 'Residents unable to make payments or payments delayed', 'RWB': 'Council revenues and benefits staff unable to work normally', 'FDR': 'Residents unable to use online services', 'KEY': 'Housing staff unable to process rents or repairs', 'KIN': 'Social care staff unable to access case records', 'CSF': 'Licensing and case work delayed', 'PTH': 'NHS staff unable to book occupational health appointments'}[product_code]"),
        ex("root_cause_category", f"{MO}.get('root_cause_category', choice(['Change / release', 'Change / release', 'Infrastructure (Azure)', 'Third-party service', 'Database', 'Capacity', 'Configuration error', 'Certificate expiry']))"),
        ex("change_related", f"{MO}.get('change_related', root_cause_category in ('Change / release', 'Configuration error'))"),
        ex("incident_manager_id", "'P030' if start_at >= '2025-01-01' and rnd.random() < 0.8 else choice([e['employee_id'] for e in tables['employees'] if e['job_title'] in ('Problem Manager', 'Support Team Leader')] or ['P029'])"),
        ex("pir_due", f"(d(start_at) + timedelta(days=14)){ISO}"),
        ex("pir_status", "('In progress' if (as_of - d(start_at)).days < 14 else 'Overdue') if (as_of - d(start_at)).days < 40 else 'Complete'"),
        ex("pir_completed_date", f"None if pir_status != 'Complete' else (d(start_at) + timedelta(days=rnd.randint(8, 19))){ISO}"),
        ex("actions_raised", "rnd.randint(3, 8)"),
        ex("actions_open", "actions_raised if pir_status != 'Complete' else (rnd.randint(0, 3) if (as_of - d(start_at)).days < 200 else rnd.choice([0, 0, 0, 1]))"),
        ex("service_credits_gbp", "int(round(customers_affected * rnd.uniform(150, 420) / 50.0) * 50) if severity == 'Sev 1' else int(round(customers_affected * rnd.uniform(0, 90) / 50.0) * 50)"),
        ex("problem_ref", "'PRB-' + str(4100 + int(mi_id[3:]))"),
    ],
}

# =====================================================================================================
# bids
# =====================================================================================================
B_START, B_SPAN, N_B = date(2025, 1, 6), 690, 66
PROSPECTS = [("Ambersley District Council", "Local government"), ("Birchmere Borough Council", "Local government"), ("Castlemoor Council", "Local government"),
             ("Embervale District Council", "Local government"), ("Fordwater Borough Council", "Local government"), ("Gullhaven District Council", "Local government"),
             ("Inchmoor Council", "Local government"), ("Kettlemere Borough Council", "Local government"), ("Marshfold District Council", "Local government"),
             ("Nettlemere District Council", "Local government"), ("Oakbeck Borough Council", "Local government"), ("Pebblecombe District Council", "Local government"),
             ("Rushwater Borough Council", "Local government"), ("Shingleton District Council", "Local government"), ("Tollhaven Metropolitan Borough Council", "Local government"),
             ("Wrenmere Council", "Local government"), ("Brookhallow Housing", "Housing"), ("Cinderford Vale Homes", "Housing"), ("Eastwold Healthcare NHS Trust", "Health"),
             ("National Heritage Grants Office", "Central government")]
B_OVR = {
    62: {"buyer_name": "Harrowfield District Council", "existing_customer": True, "buyer_sector": "Local government", "product_code": "RWB", "procurement_route": "Competitive flexible procedure (Procurement Act 2023)",
         "notice_published": "2026-10-23", "submission_deadline": "2026-12-11", "term_years": 7, "tcv_gbp": 1650000},
    58: {"buyer_name": "Saltmarsh District Council", "existing_customer": True, "buyer_sector": "Local government", "product_code": "RWB", "procurement_route": "G-Cloud call-off (search and shortlist)",
         "notice_published": "2026-09-11", "submission_deadline": "2026-10-02", "term_years": 4, "tcv_gbp": 520000, "status": "Submitted - awaiting outcome"},
    44: {"buyer_name": "Brackenfold Metropolitan Borough Council", "existing_customer": True, "buyer_sector": "Local government", "product_code": "FDR", "procurement_route": "Competitive flexible procedure (Procurement Act 2023)",
         "notice_published": "2026-03-25", "submission_deadline": "2026-05-01", "term_years": 4, "tcv_gbp": 410000, "status": "Won"},
}
BN = "int(bid_id[4:]) - 2401"
BO = f"{B_OVR}.get({BN}, {{}})"
OPP = {"RWB": "Revenues and Benefits System", "PAY": "Income Management and Payments Service", "FDR": "Digital Customer Platform", "KEY": "Housing Management System",
       "KIN": "Adult and Children's Social Care Case Management System", "CSF": "Regulatory Services Case Management", "PTH": "Occupational Health System",
       "MRB": "Revenues and Benefits Processing Support Service"}
bids = {
    "name": "bids", "title": "Bids & Tenders", "department": "bids", "system": "TenderTrack",
    "description": "Every tender Avica qualified from January 2025: buyer, route, deadlines, value, bid/no-bid decision, outcome and scores.",
    "rows": N_B,
    "columns": [
        col("bid_id", "seq", prefix="BID-", start=2401),
        ex("existing_customer", f"{BO}.get('existing_customer', rnd.random() < 0.5)"),
        ex("buyer_name", f"{BO}.get('buyer_name', choice([c['customer_name'] for c in tables['customers'] if c['customer_id'] not in ('CUS1004', 'CUS1010')]) if existing_customer else choice({[p[0] for p in PROSPECTS]}))"),
        ex("buyer_sector", f"{BO}.get('buyer_sector', next((c['sector'] for c in tables['customers'] if c['customer_name'] == buyer_name), None) or {dict(PROSPECTS)}.get(buyer_name, 'Local government'))"),
        ex("product_code", f"{BO}.get('product_code', choice({{'Local government': ['RWB', 'RWB', 'RWB', 'PAY', 'PAY', 'FDR', 'FDR', 'CSF', 'KIN', 'KEY', 'MRB', 'MRB'], 'Housing': ['KEY', 'KEY', 'PAY', 'FDR'], 'Health': ['PTH', 'PTH', 'CSF'], 'Central government': ['CSF', 'PAY', 'FDR']}}[buyer_sector]))"),
        ex("opportunity_title", f"{OPP}[product_code] + (' Replacement' if rnd.random() < 0.4 and product_code != 'MRB' else '')"),
        ex("notice_published", f"{BO}.get('notice_published', (d('{B_START.isoformat()}') + timedelta(days=int(({BN} + rnd.random()) / {N_B} * {B_SPAN}))){ISO})"),
        ex("procurement_route", f"{BO}.get('procurement_route', ('G-Cloud call-off (search and shortlist)' if rnd.random() < 0.3 and product_code != 'MRB' else rnd.choices(['Open procedure (Procurement Act 2023)', 'Competitive flexible procedure (Procurement Act 2023)', 'Framework further competition'], [45, 25, 30])[0]) if notice_published >= '2025-02-24' else rnd.choices(['Open procedure (PCR 2015)', 'Framework further competition', 'G-Cloud call-off (search and shortlist)'], [50, 30, 20])[0])"),
        ex("clarification_deadline", f"(d(notice_published) + timedelta(days=rnd.randint(10, 18))){ISO}"),
        ex("submission_deadline", f"{BO}.get('submission_deadline', (d(notice_published) + timedelta(days=rnd.randint(21, 30) if 'G-Cloud' in procurement_route else rnd.randint(30, 48))){ISO})"),
        ex("term_years", f"{BO}.get('term_years', choice([3, 4]) if 'G-Cloud' in procurement_route else choice([5, 5, 7]))"),
        ex("tcv_gbp", f"{BO}.get('tcv_gbp', int(round({FEE}[product_code] * rnd.uniform(0.6, 1.6) * term_years + {IMPL}[product_code] * 975 * rnd.uniform(0.8, 1.2), -3)))"),
        ex("bid_manager_id", "'P018' if rnd.random() < 0.36 else choice([e['employee_id'] for e in tables['employees'] if e['job_title'] == 'Bid Manager'] + ['P017'])"),
        ex("sales_lead_id", "next((c['account_manager_id'] for c in tables['customers'] if c['customer_name'] == buyer_name), None) or ('P020' if buyer_sector != 'Local government' else 'P003')"),
        ex("bid_decision", "'Bid' if existing_customer or rnd.random() < 0.78 else 'No bid'"),
        ex("no_bid_reason", "None if bid_decision == 'Bid' else choice(['Functional fit below 80%', 'Unrealistic timescale', 'Incumbent strongly favoured', 'Price ceiling below cost to deliver', 'Unlimited liability requested'])"),
        ex("outcome_date", f"None if bid_decision == 'No bid' else (d(submission_deadline) + timedelta(days=rnd.randint(25, 70))){ISO}"),
        ex("status", f"{BO}.get('status', 'No bid' if bid_decision == 'No bid' else ('Qualifying' if (as_of - d(notice_published)).days < 7 else 'Writing' if submission_deadline > as_of.date().isoformat() else 'Submitted - awaiting outcome' if outcome_date > as_of.date().isoformat() else ('Won' if rnd.random() < (0.66 if existing_customer else 0.3) else 'Lost')))"),
        ex("quality_score_pct", "None if status not in ('Won', 'Lost') else round(rnd.uniform(74, 92) if status == 'Won' else rnd.uniform(58, 86), 1)"),
        ex("price_score_pct", "None if status not in ('Won', 'Lost') else round(rnd.uniform(78, 100) if status == 'Won' else rnd.uniform(55, 95), 1)"),
        ex("rank", "None if status not in ('Won', 'Lost') else (1 if status == 'Won' else rnd.choice([2, 2, 3, 4]))"),
        ex("winning_supplier", "None if status not in ('Won', 'Lost') else ('Avica Public Technology Ltd' if status == 'Won' else choice(['Corvid Systems', 'Brightgate GovTech', 'Meridian Public Software', 'Capstone Civic Solutions', 'Halberd Digital']))"),
        ex("loss_reason", "None if status != 'Lost' else choice(['Price', 'Price', 'Implementation approach scored lower', 'Social value', 'Incumbent retained', 'Functionality gap (AI and automation)'])"),
        ex("effort_days", "None if bid_decision == 'No bid' else rnd.randint(6, 14) if 'G-Cloud' in procurement_route else rnd.randint(15, 42)"),
    ],
}

# =====================================================================================================
# invoices (one per billing period per contract)
# =====================================================================================================
W0 = "2024-12-01"
INV_EXPLODE = (
    "(lambda s, e, f, am: ["
    "{'ps': ps.isoformat(), 'pe': pe.isoformat(), 'inv': inv.isoformat()} for (ps, pe, inv) in "
    "([(am(s, 12 * k), am(s, 12 * (k + 1)) - timedelta(days=1), am(s, 12 * k) - timedelta(days=14)) for k in range(12)] if f == 'Annual in advance' else "
    "[(am(s, 3 * k), am(s, 3 * (k + 1)) - timedelta(days=1), am(s, 3 * k) - timedelta(days=14)) for k in range(48)] if f == 'Quarterly in advance' else "
    "[(am(s.replace(day=1), k), am(s.replace(day=1), k + 1) - timedelta(days=1), am(s.replace(day=1), k + 1) + timedelta(days=2)) for k in range(160)])"
    f" if '{W0}' <= inv.isoformat() <= as_of.date().isoformat() and ps <= e])"
    "(d(start_date).date(), (d(end_date).date() if not status.startswith('Expired') else date(2099, 1, 1)), billing_frequency, "
    "(lambda b, m: date(b.year + (b.month - 1 + m) // 12, (b.month - 1 + m) % 12 + 1, min(b.day, 28))))"
)
invoices = {
    "name": "invoices", "title": "Customer Invoices", "department": "finance", "system": "Corvus Finance Cloud",
    "description": "Customer invoices raised from 01/12/2024 for subscriptions, support and managed services, with payment status at 30/11/2026.",
    "from_table": "contracts", "explode": INV_EXPLODE,
    "columns": [
        ex("invoice_no", "'INV-' + item['inv'][2:4] + item['inv'][5:7] + '-' + base['contract_id'][4:]"),
        col("contract_id", "base"), col("customer_id", "base"), col("customer_name", "base"), col("product_code", "base"),
        ex("invoice_date", "item['inv']"), ex("period_start", "item['ps']"), ex("period_end", "item['pe']"),
        ex("description", "(base['product_name'] + ' - ' + {'Annual in advance': 'annual subscription and support', 'Quarterly in advance': 'quarterly subscription and support', 'Monthly in arrears': 'monthly service charge'}[base['billing_frequency']] + ' ' + d(period_start).strftime('%d/%m/%Y') + ' to ' + d(period_end).strftime('%d/%m/%Y'))"),
        ex("po_number", "None if rnd.random() < (0.12 if customer_id == 'CUS1004' else 0.05) else 'PO' + str(rnd.randint(4100000, 4999999))"),
        ex("net_gbp", "round(base['annual_value_gbp'] * {'Annual in advance': 1.0, 'Quarterly in advance': 0.25, 'Monthly in arrears': 1 / 12.0}[base['billing_frequency']] * (rnd.uniform(0.94, 1.08) if base['billing_frequency'] == 'Monthly in arrears' else 1.0) * (1.038 if period_start >= '2026-04-01' and base['billing_frequency'] != 'Monthly in arrears' and base['start_date'] < '2025-04-01' else 1.0), 2)"),
        ex("vat_gbp", "round(net_gbp * 0.2, 2)"),
        ex("gross_gbp", "round(net_gbp + vat_gbp, 2)"),
        ex("due_date", f"(d(invoice_date) + timedelta(days=30)){ISO}"),
        ex("dispute_reason", "(choice(['No purchase order number', 'Service credit not applied', 'CPI uplift disputed']) if customer_id == 'CUS1004' and invoice_date >= '2026-06-01' and rnd.random() < 0.6 else ('No purchase order number' if po_number is None and rnd.random() < 0.5 else (choice(['Wrong billing period', 'Service credit not applied', 'Duplicate invoice query']) if rnd.random() < 0.02 else None))) if invoice_date >= '2026-05-01' else None"),
        ex("paid_date", f"None if dispute_reason else (lambda p: p{ISO} if p <= as_of else None)(d(invoice_date) + timedelta(days=rnd.choices([rnd.randint(9, 30), rnd.randint(31, 45), rnd.randint(46, 95)], [60, 28, 12] if base['sector'] != 'Health' else [35, 40, 25])[0] + (25 if po_number is None else 0)))"),
        ex("status", "'Paid' if paid_date else ('Disputed' if dispute_reason else ('Overdue' if due_date < as_of.date().isoformat() else 'Not yet due'))"),
        ex("days_overdue", "(as_of - d(due_date)).days if status in ('Overdue', 'Disputed') and due_date < as_of.date().isoformat() else 0"),
        ex("credit_controller_id", "'P016'"),
    ],
    "sort_by": "invoice_date",
}

# =====================================================================================================
# expense claims (receipt series)
# =====================================================================================================
expense_claims = {
    "name": "expense_claims", "title": "Expense Claims", "department": "finance", "system": "Claimly",
    "description": "Expense claims for meals and hotels while visiting customers, October-November 2026, with receipt total and amount claimed.",
    "rows": 36, "sharepoint_list": True, "list_title": "Expense Claims", "sort_by": "expense_date",
    "columns": [
        col("claim_id", "seq", prefix="EXP-26-", start=611),
        ex("claimant_id", "choice(['P028', 'P026', 'P032', 'P019'] + [e['employee_id'] for e in tables['employees'] if e['job_title'] in ('Implementation Consultant', 'Senior Implementation Consultant', 'Project Manager', 'Account Manager, Local Government', 'Data Migration Consultant', 'Trainer')][:16])"),
        ex("claimant_name", "next(e['full_name'] for e in tables['employees'] if e['employee_id'] == claimant_id)"),
        ex("cost_centre", "next(e['department'] for e in tables['employees'] if e['employee_id'] == claimant_id)"),
        ex("approver_id", "next(e['manager_id'] for e in tables['employees'] if e['employee_id'] == claimant_id)"),
        ex("customer_visited", "choice(['Westmere Borough Council', 'Northbridge City Council', 'Lindenshire County Council', 'Brackenfold Metropolitan Borough Council', 'Calderbrook Borough Council', 'Harrowfield District Council', 'Kestrel Vale District Council', 'Oxendale Borough Council'])"),
        ex("city", "{'Westmere Borough Council': 'Manchester', 'Northbridge City Council': 'Leeds', 'Lindenshire County Council': 'Nottingham', 'Brackenfold Metropolitan Borough Council': 'Newcastle upon Tyne', 'Calderbrook Borough Council': 'Preston', 'Harrowfield District Council': 'Maidstone', 'Kestrel Vale District Council': 'Cambridge', 'Oxendale Borough Council': 'Birmingham'}[customer_visited]"),
        ex("expense_date", f"'2026-08-21' if claim_id == 'EXP-26-641' else (lambda n, x: (x + timedelta(days=(5 - x.weekday()) % 7) if n == 21 else x - timedelta(days=max(0, x.weekday() - 4))))(int(claim_id[-3:]) - 611, d('2026-10-05') + timedelta(days=int((int(claim_id[-3:]) - 611) * 1.45))){ISO}"),
        ex("category", "'Hotel' if int(claim_id[-3:]) % 5 == 0 else ('Lunch' if int(claim_id[-3:]) in (617, 630) else 'Evening meal' if int(claim_id[-3:]) in (613, 633, 639) else rnd.choices(['Evening meal', 'Lunch', 'Breakfast'], [45, 40, 15])[0])"),
        ex("purpose", "choice(['Configuration workshop', 'Go-live support', 'UAT support', 'Data migration reconciliation', 'Customer service review', 'Training delivery', 'Escalation meeting'])"),
        ex("merchant", "choice({'Hotel': ['The Wharfside Hotel', 'Station Lodge', 'The Linden Arms Hotel', 'Quayside Suites'], 'Breakfast': ['Early Doors Cafe', 'The Morning Grind', 'Platform Coffee House'], 'Lunch': ['Brick Lane Deli', 'The Green Pantry', 'Station Kitchen', 'The Daily Crust'], 'Evening meal': ['The Copper Kettle', 'Saffron House', 'The Anchor & Oak', 'Bellini Trattoria', 'The Rusty Lantern']}[category])"),
        ex("merchant_address", "str(rnd.randint(2, 140)) + ' ' + choice(['High Street', 'Station Road', 'Market Street', 'Quay Street', 'Bridge Street']) + ', ' + city"),
        ex("merchant_vat_no", "None if int(claim_id[-3:]) == 633 else 'GB ' + str(rnd.randint(100, 999)) + ' ' + str(rnd.randint(1000, 9999)) + ' ' + str(rnd.randint(10, 99))"),
        ex("receipt_time", "{'Hotel': '08:', 'Breakfast': '07:', 'Lunch': choice(['12:', '13:']), 'Evening meal': choice(['19:', '20:'])}[category] + str(rnd.randint(0, 59)).zfill(2)"),
        ex("lines", "str((lambda a: {'Hotel': ([['Room - 1 night (B&B)', 1, 149.00]] if a == 3 else [['Room - 1 night (B&B)', 1, choice([89.00, 95.00, 104.00, 112.00, 118.00])]]), "
                    "'Breakfast': choice([[['Full English', 1, 8.95], ['Latte', 1, 3.40]], [['Bacon roll', 1, 4.20], ['Americano', 1, 2.90]], [['Porridge', 1, 3.95], ['Pot of tea', 1, 1.90]]]), "
                    "'Lunch': ([['Fish and chips', 1, 9.50], ['Pint of lager', 1, 5.60]] if a == 6 else choice([[['Chicken caesar wrap', 1, 5.95], ['Flat white', 1, 3.40]], [['Soup of the day', 1, 5.50], ['Sparkling water', 1, 1.80]], [['Meal deal', 1, 6.50]], [['Jacket potato', 1, 6.75], ['Diet cola', 1, 1.95]]])), "
                    "'Evening meal': ([['Pasta carbonara', 1, 13.95], ['Glass of house red', 2, 7.50], ['Sparkling water', 1, 2.40]] if a == 2 else [['Ribeye steak', 1, 29.50], ['Side salad', 1, 4.50], ['Cheesecake', 1, 6.95], ['Sparkling water', 1, 2.40]] if a == 9 else choice([[['Chicken curry', 1, 14.50], ['Garlic naan', 1, 3.20], ['Soft drink', 1, 2.80]], [['Burger and fries', 1, 15.95], ['Lemonade', 1, 3.20]], [['Mushroom risotto', 1, 16.50], ['Sparkling water', 1, 2.40]], [['Thai green curry', 1, 13.95], ['Jasmine rice', 1, 3.25]]]))}[category])(int(claim_id[-3:]) % 13))"),
        ex("receipt_total", "round(sum(q * p for _, q, p in eval(lines)), 2)"),
        ex("claimed_amount", "round(receipt_total + choice([6.0, 10.0]), 2) if int(claim_id[-3:]) in (619, 637) else receipt_total"),
        ex("payment", "choice(['VISA CONTACTLESS ****4417', 'MASTERCARD ****0932', 'VISA DEBIT ****7781', 'AMEX ****1006'])"),
        ex("submitted_date", f"'2026-11-20' if claim_id == 'EXP-26-641' else min(d(expense_date) + timedelta(days=rnd.randint(1, 9)), as_of){ISO}"),
        ex("status", "'Submitted' if (as_of - d(submitted_date)).days < 6 else rnd.choices(['Approved', 'Paid', 'Queried'], [35, 55, 10])[0]"),
    ],
}

# =====================================================================================================
# managed services work items (ids in date order)
# =====================================================================================================
W_START, W_END, N_W = date(2026, 6, 1), date(2026, 11, 27), 3600
W_CUM = cum_weights(W_START, W_END, lambda dd: (1.0 if dd.weekday() < 5 else 0.0) * (1.25 if dd.month in (9, 10) else 1.0))
MRB_CLIENTS = [("CUS1001", "Westmere Borough Council", 30), ("CUS1005", "Kestrel Vale District Council", 22), ("CUS1011", "Calderbrook Borough Council", 14),
               ("CUS1012", "Penhallow District Council", 17), ("CUS1013", "Oxendale Borough Council", 17)]
WN = "int(item_id[3:]) - 600001"
mbs = {
    "name": "mbs_work_items", "title": "Managed Services Work Items", "department": "managed", "system": "QueueWise",
    "description": "New benefit claims, council tax discount applications and business rates relief applications processed for Managed Services clients, June-November 2026.",
    "rows": N_W,
    "columns": [
        col("item_id", "seq", prefix="WI-", start=600001),
        ex("received_date", qdate(W_CUM, W_START, WN, N_W)),
        ex("customer_id", f"rnd.choices({[c[0] for c in MRB_CLIENTS]}, {[c[2] for c in MRB_CLIENTS]})[0]"),
        ex("customer_name", f"{ {c[0]: c[1] for c in MRB_CLIENTS} }[customer_id]"),
        ex("work_type", "rnd.choices(['New Housing Benefit claim', 'New Council Tax Reduction claim', 'Council tax discount or exemption', 'Business rates relief application', 'Discretionary Housing Payment application'], [16, 42, 24, 8, 10])[0]"),
        ex("channel", "rnd.choices(['Online form (Frontdoor)', 'DWP Universal Credit data share', 'Paper form', 'Phone'], [52, 30, 10, 8] if work_type == 'New Council Tax Reduction claim' else [72, 0, 18, 10])[0]"),
        ex("target_days", "{'New Housing Benefit claim': 14, 'New Council Tax Reduction claim': 14, 'Council tax discount or exemption': 10, 'Business rates relief application': 20, 'Discretionary Housing Payment application': 10}[work_type]"),
        ex("evidence_days", "0 if channel == 'DWP Universal Credit data share' else rnd.choices([0, rnd.randint(1, 6), rnd.randint(7, 21)], [45, 40, 15])[0]"),
        ex("days_to_process", "max(1, int(round(rnd.gauss(target_days * 0.62, target_days * 0.22) * (1.0 + (0.55 if customer_id == 'CUS1001' and received_date >= '2026-09-01' else 0.25 if customer_id == 'CUS1001' and received_date >= '2026-08-01' else 0.0) + (0.12 if received_date[5:7] in ('09', '10') else 0.0)) + evidence_days * 0.6)))"),
        ex("completed_date", f"(lambda c: c{ISO} if c <= as_of else None)(d(received_date) + timedelta(days=days_to_process))"),
        ex("status", "'Completed' if completed_date else ('Awaiting evidence' if evidence_days > 6 else 'In progress')"),
        ex("within_target", "(days_to_process <= target_days) if completed_date else None"),
        ex("processor_id", "choice([e['employee_id'] for e in tables['employees'] if e['job_title'] in (('Benefits Processor', 'Senior Benefits Processor') if 'Benefit' in work_type or 'Reduction' in work_type or 'Housing Payment' in work_type else ('Council Tax Processor', 'Business Rates Officer', 'Senior Benefits Processor'))] or ['P034'])"),
        ex("weekly_award_gbp", "round(rnd.uniform(4, 38) if 'Reduction' in work_type else rnd.uniform(35, 190), 2) if completed_date and work_type in ('New Housing Benefit claim', 'New Council Tax Reduction claim') and rnd.random() < 0.82 else None"),
        ex("qc_checked", "bool(completed_date) and rnd.random() < 0.12"),
        ex("qc_result", "None if not qc_checked else rnd.choices(['Pass', 'Fail - financial error', 'Fail - procedural'], [84, 9, 7] if customer_id == 'CUS1005' else [95, 2.5, 2.5])[0]"),
    ],
}

# =====================================================================================================
# risk register
# =====================================================================================================
RISKS = [
    ("R01", "Major outage of a payments or revenues service at a peak date (annual billing, direct debit runs)", "Operational", "P004", 20, 12, "Rising", "Low", "Release freeze around peak dates; Resilient Payments programme; 24x7 major incident cover", "2026-11-10"),
    ("R02", "Loss of a strategic or key customer at renewal (Harrowfield tender December 2026)", "Commercial", "P003", 16, 12, "Rising", "Medium", "Account recovery plan; executive sponsor; service improvement plan", "2026-11-10"),
    ("R03", "Cyber attack or ransomware affecting hosted customer data", "Security", "P013", 25, 10, "Stable", "Low", "ISO 27001 ISMS; 24x7 SOC; immutable backups; CE+; annual penetration tests", "2026-10-20"),
    ("R04", "Personal data breach by staff or a sub-processor (UK GDPR)", "Compliance", "P008", 20, 8, "Stable", "Low", "Mandatory training; DLP; sub-processor due diligence; breach procedure", "2026-10-20"),
    ("R05", "Implementation delays and cost overruns on large projects (Kindred at Lindenshire)", "Delivery", "P010", 16, 12, "Rising", "Medium", "Stage gates; PMO assurance; CR discipline; monthly portfolio review", "2026-11-10"),
    ("R06", "Managed Services misses processing SLAs because of vacancies and seasonal peaks", "Operational", "P012", 16, 12, "Rising", "Medium", "Workforce plan; overtime; seasonal recruitment; cross-skilling", "2026-11-10"),
    ("R07", "Ratewise Classic customers not migrated before end of support (30/09/2028)", "Strategic", "P021", 12, 9, "Stable", "Medium", "Migration programme; commercial incentives; migration factory", "2026-09-15"),
    ("R08", "Use of AI produces inaccurate or unfair outputs affecting residents", "Compliance", "P024", 16, 8, "New", "Low", "Human in the loop; evaluation framework; DPIA; AI governance board", "2026-11-10"),
    ("R09", "Staff overshare confidential data through Microsoft 365 Copilot and SharePoint permissions", "Security", "P013", 15, 9, "New", "Low", "Permissions review; sensitivity labels; Copilot training; restricted sites", "2026-11-10"),
    ("R10", "Aged debt and disputed invoices reduce cash", "Financial", "P002", 12, 8, "Rising", "Medium", "Credit control cadence; PO checks before invoicing; dispute log", "2026-10-20"),
    ("R11", "Loss of key engineering staff in Belfast to competitors", "People", "P005", 12, 8, "Stable", "Medium", "Pay benchmarking; career framework; retention awards", "2026-09-15"),
    ("R12", "Non-compliance with the Procurement Act 2023 bid requirements (e.g. conflicts, debarment declarations)", "Compliance", "P017", 9, 4, "Stable", "Low", "Bid compliance checklist; training; legal review", "2026-09-15"),
    ("R13", "Failure of a critical third-party supplier (payment acquirer, print and post partner)", "Operational", "P002", 15, 9, "Stable", "Low", "Supplier assurance; exit plans; dual-supplier for print", "2026-10-20"),
    ("R14", "PCI DSS Level 1 certification lapses or a finding prevents attestation", "Compliance", "P013", 15, 6, "Stable", "Low", "Quarterly control testing; QSA pre-assessment; change control", "2026-10-20"),
    ("R15", "Offshore support access proposal breaches customer contracts or UK GDPR transfer rules", "Compliance", "P036", 12, 9, "New", "Low", "DPO review; IDTA; customer consent before any change", "2026-11-10"),
]
risk_register = {
    "name": "risk_register", "title": "Corporate Risk Register", "department": "exec", "system": "SharePoint list",
    "description": "Top corporate risks with owner, inherent and residual scores (1-25), trend, appetite and key controls. Reviewed by the Risk Committee.",
    "sharepoint_list": True, "list_title": "Corporate Risk Register",
    "columns": ["risk_id", "risk", "category", "owner_id", "inherent_score", "residual_score", "trend", "appetite", "key_controls", "last_reviewed"],
    "data": [list(r) for r in RISKS],
}

# =====================================================================================================
# service desk mailbox queries (drives the email series)
# =====================================================================================================
from mailbox_rows import MAILBOX_ROWS  # noqa: E402  (hand-written rows in research/mailbox_rows.py)

HELD = {c["customer_id"]: c.get("products_held") for c in cust_seeds}
for r_ in MAILBOX_ROWS:
    local = r_.pop("_local")
    c_ = CUST_IDX.get(r_["customer_name"]) if r_["customer_name"] else None
    if r_["customer_name"] and not c_:
        raise SystemExit("mailbox row names unknown customer " + r_["customer_name"])
    r_["customer_id"] = c_["customer_id"] if c_ else None
    if not r_["from_email"]:
        r_["from_email"] = local + "@" + c_["email_domain"]

mailbox_queries = {
    "name": "mailbox_queries", "title": "Service Desk Mailbox (week of 23/11/2026)", "department": "support", "system": "Outlook shared mailbox",
    "description": "Emails that arrived in servicedesk@ between 23/11/2026 and 30/11/2026, with triage ground truth (category, priority, route, SLA, flags). Trainer use: drives the inbox-triage exercises.",
    "rows": 0, "seed_rows": MAILBOX_ROWS,
    "columns": [col(c, "const") for c in ["query_id", "received_at", "from_name", "from_email", "customer_id", "customer_name", "product_code",
                                          "subject", "body", "category", "priority", "route_to", "sla", "flags", "action", "notes"]],
}

# =====================================================================================================
DERIVED = [
    {"name": "project_status_reports", "title": "Project Status Report Log", "department": "delivery",
     "description": "Month-end status snapshot for every project in flight (September-November 2026): phase, RAG, % complete, forecast go-live, effort used and open change requests.",
     "sql": "WITH m(report_date, period) AS (VALUES ('2026-09-25', 'September 2026'), ('2026-10-30', 'October 2026'), ('2026-11-27', 'November 2026')), "
            "b AS (SELECT p.*, m.report_date, m.period, (julianday(m.report_date) - julianday(p.start_date)) / MAX(1, julianday(p.forecast_go_live) - julianday(p.start_date)) AS f "
            "FROM implementation_projects p, m WHERE p.start_date <= date(m.report_date, '-7 day') AND (p.actual_go_live IS NULL OR p.actual_go_live >= date(m.report_date, '-40 day'))) "
            "SELECT 'PSR-' || substr(project_id, 5) || '-' || substr(report_date, 6, 2) AS report_id, project_id, project_name, customer_name, product_code, project_type, project_manager_id, "
            "report_date, period, "
            "CASE WHEN report_date = '2026-11-27' THEN status WHEN actual_go_live IS NOT NULL AND actual_go_live <= report_date THEN 'Hypercare' WHEN product_code = 'AIA' THEN 'Pilot evaluation' "
            "WHEN f < 0.12 THEN 'Initiation' WHEN f < 0.42 THEN 'Design & build' WHEN f < 0.66 THEN 'Data migration' WHEN f < 0.88 THEN 'Testing (UAT)' ELSE 'Cutover planning' END AS phase, "
            "CASE WHEN report_date = '2026-11-27' OR rag IS NULL OR (rag = 'Red' AND slip_days > 150) THEN COALESCE(rag, 'Green') "
            "WHEN report_date = '2026-10-30' THEN (CASE rag WHEN 'Red' THEN 'Amber' ELSE rag END) ELSE (CASE rag WHEN 'Green' THEN 'Green' ELSE (CASE WHEN slip_days > 60 THEN 'Amber' ELSE 'Green' END) END) END AS rag, "
            "CASE WHEN report_date = '2026-11-27' THEN pct_complete WHEN actual_go_live IS NOT NULL AND actual_go_live <= report_date THEN 96 ELSE CAST(MIN(94, MAX(3, 100 * f * 0.95)) AS INTEGER) END AS pct_complete, "
            "planned_go_live, "
            "CASE WHEN report_date = '2026-11-27' THEN forecast_go_live WHEN report_date = '2026-10-30' THEN date(planned_go_live, '+' || CAST(slip_days * 0.7 AS INTEGER) || ' day') ELSE date(planned_go_live, '+' || CAST(slip_days * 0.4 AS INTEGER) || ' day') END AS forecast_go_live, "
            "budget_days, "
            "CAST(budget_days * (CASE WHEN report_date = '2026-11-27' THEN pct_complete ELSE MIN(94, MAX(3, 100 * f * 0.95)) END) / 100.0 * burn_factor AS INTEGER) AS days_used, "
            "(SELECT COUNT(*) FROM change_requests c WHERE c.project_id = b.project_id AND c.raised_date <= b.report_date AND (c.decision_date IS NULL OR c.decision_date > b.report_date)) AS open_crs, "
            "(SELECT COALESCE(SUM(cost_gbp), 0) FROM change_requests c WHERE c.project_id = b.project_id AND c.status IN ('Approved', 'Implemented') AND c.decision_date <= b.report_date) AS approved_cr_value_gbp, "
            "key_risk FROM b ORDER BY report_date, project_id"},
    {"name": "monthly_support", "title": "Monthly Support Summary", "department": "support",
     "description": "Tickets opened and resolved per month, P1/P2 counts, SLA performance, CSAT and escalations.",
     "sql": "SELECT substr(opened_at, 1, 7) AS month, COUNT(*) AS tickets_opened, SUM(priority = 'P1') AS p1, SUM(priority = 'P2') AS p2, "
            "SUM(resolved_at IS NOT NULL) AS resolved, ROUND(100.0 * AVG(CASE WHEN sla_met IS NOT NULL THEN sla_met END), 1) AS sla_met_pct, "
            "ROUND(AVG(csat), 2) AS avg_csat, SUM(escalated) AS escalations FROM support_tickets GROUP BY 1 ORDER BY 1"},
    {"name": "monthly_processing", "title": "Managed Services Monthly Performance", "department": "managed",
     "description": "Per client and month: items received and completed, average days to process, % within target and QC failure rate.",
     "sql": "SELECT substr(received_date, 1, 7) AS month, customer_name, COUNT(*) AS received, SUM(status = 'Completed') AS completed, "
            "ROUND(AVG(CASE WHEN status = 'Completed' AND work_type IN ('New Housing Benefit claim', 'New Council Tax Reduction claim') THEN days_to_process END), 1) AS avg_days_new_claims, "
            "ROUND(100.0 * AVG(CASE WHEN within_target IS NOT NULL THEN within_target END), 1) AS pct_within_target, SUM(qc_checked) AS qc_checked, "
            "ROUND(100.0 * SUM(qc_result LIKE 'Fail%') / NULLIF(SUM(qc_checked), 0), 1) AS qc_fail_pct FROM mbs_work_items GROUP BY 1, 2 ORDER BY 1, 2"},
    {"name": "monthly_invoicing", "title": "Monthly Invoicing", "department": "finance",
     "description": "Invoices raised per month, value, and how many are paid, overdue or disputed at 30/11/2026.",
     "sql": "SELECT substr(invoice_date, 1, 7) AS month, COUNT(*) AS invoices, ROUND(SUM(net_gbp), 2) AS net_invoiced_gbp, ROUND(SUM(gross_gbp), 2) AS gross_invoiced_gbp, "
            "SUM(status = 'Paid') AS paid, SUM(status = 'Overdue') AS overdue, SUM(status = 'Disputed') AS disputed, "
            "ROUND(AVG(CASE WHEN paid_date IS NOT NULL THEN julianday(paid_date) - julianday(invoice_date) END), 1) AS avg_days_to_pay FROM invoices GROUP BY 1 ORDER BY 1"},
    {"name": "arr_by_product", "title": "ARR by Product", "department": "finance",
     "description": "Annual recurring revenue by product from the contracts register.",
     "sql": "SELECT c.product_code, p.product_name, COUNT(*) AS contracts, COUNT(DISTINCT c.customer_id) AS customers, SUM(c.annual_value_gbp) AS arr_gbp, "
            "SUM(c.status = 'Renewal due') AS renewals_due_180d FROM contracts c JOIN products p USING (product_code) GROUP BY 1, 2 ORDER BY arr_gbp DESC"},
    {"name": "customer_health", "title": "Customer Health Summary", "department": "support",
     "description": "One row per customer: ARR, tickets and SLA in the last 12 months, open escalations, red projects, overdue invoices and the CSM's RAG.",
     "sql": "SELECT cu.customer_id, cu.customer_name, cu.tier, cu.account_manager_id, cu.csm_health_rag, "
            "(SELECT SUM(annual_value_gbp) FROM contracts c WHERE c.customer_id = cu.customer_id) AS arr_gbp, "
            "(SELECT MIN(end_date) FROM contracts c WHERE c.customer_id = cu.customer_id) AS next_contract_end, "
            "(SELECT COUNT(*) FROM support_tickets t WHERE t.customer_id = cu.customer_id AND t.opened_at >= '2025-12-01') AS tickets_12m, "
            "(SELECT COUNT(*) FROM support_tickets t WHERE t.customer_id = cu.customer_id AND t.opened_at >= '2025-12-01' AND t.priority IN ('P1', 'P2')) AS p1_p2_12m, "
            "(SELECT ROUND(100.0 * AVG(sla_met), 1) FROM support_tickets t WHERE t.customer_id = cu.customer_id AND t.opened_at >= '2025-12-01' AND sla_met IS NOT NULL) AS sla_met_pct_12m, "
            "(SELECT COUNT(*) FROM escalations e WHERE e.customer_id = cu.customer_id AND e.status != 'Closed') AS open_escalations, "
            "(SELECT COUNT(*) FROM implementation_projects p WHERE p.customer_id = cu.customer_id AND p.rag = 'Red') AS red_projects, "
            "(SELECT ROUND(COALESCE(SUM(gross_gbp), 0), 2) FROM invoices i WHERE i.customer_id = cu.customer_id AND i.status IN ('Overdue', 'Disputed')) AS overdue_gbp "
            "FROM customers cu ORDER BY arr_gbp DESC"},
]

POST_SQL = [
    # planted duplicate: EXP-26-644 re-claims the receipt already claimed on EXP-26-628 (same claimant)
    "UPDATE expense_claims SET (claimant_id, claimant_name, cost_centre, approver_id, customer_visited, city, expense_date, category, purpose, merchant, merchant_address, merchant_vat_no, receipt_time, lines, receipt_total, claimed_amount, payment) = "
    "(SELECT claimant_id, claimant_name, cost_centre, approver_id, customer_visited, city, expense_date, category, purpose, merchant, merchant_address, merchant_vat_no, receipt_time, lines, receipt_total, claimed_amount, payment FROM expense_claims WHERE claim_id = 'EXP-26-628') WHERE claim_id = 'EXP-26-644'",
    # Harrowfield: the RWB contract is flagged at risk in the register
    "UPDATE contracts SET status = 'Renewal due - at risk' WHERE customer_id = 'CUS1004' AND product_code = 'RWB'",
    # Lindenshire Kindred project is red and its DPIA is with the DPO because of migrated archive notes
    "UPDATE implementation_projects SET key_risk = 'Case note migration volume and care finance configuration; go-live moved twice' WHERE customer_id = 'CUS1002' AND product_code = 'KIN'",
    "UPDATE implementation_projects SET key_risk = 'Reconciliation differences on arrears balances after trial load 2', next_milestone = 'Trial data load 3 reconciled (11/12/2026)' WHERE customer_id = 'CUS1003' AND product_code = 'RWB'",
]

spec = {
    "seed": 2003, "locale": "en_GB",
    "tables": [products, employees, customers, contracts, projects, change_requests, dpias, support_tickets, escalations,
               major_incidents, bids, invoices, expense_claims, mbs, risk_register, mailbox_queries],
    "derived": DERIVED,
    "post_sql": POST_SQL,
}
OUT.write_text(json.dumps(spec, indent=1, ensure_ascii=False), encoding="utf-8")
print("wrote", OUT, "customers:", N_CUST)
