import csv
import sys

# Generate complete field index for core dictionary
f = open(r'd:\work\work space\sql-generator-skill\.data\dictionary\核心征管系统常用数据字典.csv', 'r', encoding='utf-8')
reader = csv.reader(f)
next(reader)

fields = {}
for row in reader:
    if len(row) < 5:
        continue
    key = row[0] + '.' + row[1]
    if key not in fields:
        fields[key] = []
    fields[key].append({'name': row[3], 'comment': row[4], 'type': row[7] if len(row) > 7 else row[6]})

f.close()

# Output all tables with their fields
tables_list = sorted(fields.keys())
print("Total tables:", len(tables_list))
print("\n" + "="*80 + "\n")

for t in tables_list:
    print('## Table:', t)
    print('Fields count:', len(fields[t]))
    print('---')
    for i, f_item in enumerate(fields[t]):
        print(f_item['name'], ',', f_item['comment'], ',', f_item['type'])
    print("\n" + "="*80 + "\n")
