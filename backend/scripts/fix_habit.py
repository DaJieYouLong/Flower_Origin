#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json

with open('e:/code/CURSOR/Flower_Origin/backend/scripts/seed_50_flowers_dataset.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# 找到 danzhu (淡竹) 并改回 "其他"
for a in data['articles']:
    if a['slug'] == 'danzhu':
        a['morphology']['plant_habit'] = '其他'
        print(f"修改 {a['title_zh']} ({a['slug']}) 的 plant_habit 为 '其他'")
        break

# 找到 tiankui (天葵) 并改为 "不确定"
for a in data['articles']:
    if a['slug'] == 'tiankui':
        a['morphology']['plant_habit'] = '不确定'
        print(f"修改 {a['title_zh']} ({a['slug']}) 的 plant_habit 为 '不确定'")
        break

with open('e:/code/CURSOR/Flower_Origin/backend/scripts/seed_50_flowers_dataset.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("修改完成")
