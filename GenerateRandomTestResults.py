import csv
import random
from datetime import datetime, timedelta

suites = ["Login Tests", "Checkout Flow", "Search", "User Profile", "Payment", "Product Details"]
browsers = ["Chrome", "Firefox", "Edge", "Safari"]
statuses = ["PASS", "FAIL"]
errors = [
    "", 
    "TimeoutError: waiting for selector ...",
    "Error: expect(...).toBeVisible()",
    "Error: element not interactable",
    "NetworkError: Failed to fetch",
    "AssertionError: expected 200 but got 401",
    "Error: upload file failed - 413 Payload Too Large"
]

with open("automation-results-random.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["test_id", "timestamp", "test_suite", "test_name", "test_file", 
                     "browser", "environment", "status", "duration_ms", "error_message", 
                     "attempts", "build_id", "device"])
    
    start_date = datetime(2025, 2, 10)
    
    for i in range(1, 151):  # 150 rows
        dt = start_date + timedelta(minutes=random.randint(5, 1440 * 5))
        suite = random.choice(suites)
        test_status = random.choices(statuses, weights=[78, 22])[0]  # ~78% pass rate
        
        row = [
            f"TC-{i:03d}",
            dt.isoformat() + "Z",
            suite,
            f"TC-{suite.split()[0]}-{random.randint(1,30):02d}",
            f"tests/{suite.lower().replace(' ','_')}.spec.ts",
            random.choice(browsers),
            random.choice(["Staging", "Production", "QA"]),
            test_status,
            random.randint(800, 14500),
            random.choice(errors) if test_status == "FAIL" else "",
            random.randint(1, 4),
            f"build-{random.randint(4500,4700)}",
            random.choice(["Desktop", "iPhone 14", "iPad", "Galaxy S23"])
        ]
        writer.writerow(row)

print("Generated automation-results-random.csv")