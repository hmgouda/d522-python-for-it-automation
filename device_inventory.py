import csv

CSV_FILE = "network_devices.csv"

with open(CSV_FILE, newline="") as file:
    reader = csv.DictReader(file)
    for row in reader:
        print (row["Device Name"], row["Device Address"], row["Location"])