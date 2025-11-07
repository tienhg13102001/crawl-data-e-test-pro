"""
Script để merge tất cả các file JSON thành một file
"""
import sys
sys.dont_write_bytecode = True

import json
import os
from pathlib import Path

def merge_category_level(category, level):
    """Không cần merge vì main_crawler.py đã lưu trực tiếp"""
    filename = f"data/{category.lower()}_{level.lower()}.json"

    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)

        print(f"✅ {category} - {level}: {data['total_tests']} tests")
        return data
    else:
        print(f"⚠️  {category} - {level}: Chưa có dữ liệu")
        return None

def merge_all():
    """Merge tất cả dữ liệu"""
    categories = {
        'Grammar': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Listening': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Reading': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Writing': ['A1', 'A2', 'B1', 'B2', 'C1']
    }

    all_data = []

    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║                                                                  ║")
    print("║     MERGE TẤT CẢ DỮ LIỆU                                        ║")
    print("║                                                                  ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print()

    for category, levels in categories.items():
        for level in levels:
            data = merge_category_level(category, level)
            if data:
                all_data.append(data)
            print()

    if all_data:
        # Lưu tất cả vào file tổng hợp
        print("💾 Đang lưu tất cả vào file tổng hợp...")
        with open('data/all_tests.json', 'w', encoding='utf-8') as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)

        print(f"✅ Đã lưu vào data/all_tests.json")

        # Thống kê tổng
        print()
        print("╔══════════════════════════════════════════════════════════════════╗")
        print("║                                                                  ║")
        print("║     THỐNG KÊ TỔNG KẾT                                           ║")
        print("║                                                                  ║")
        print("╚══════════════════════════════════════════════════════════════════╝")

        total_tests = sum(d['total_tests'] for d in all_data)
        total_questions = sum(
            sum(test['total_questions'] for test in d['tests'])
            for d in all_data
        )

        print(f"Tổng số levels: {len(all_data)}")
        print(f"Tổng số tests: {total_tests}")
        print(f"Tổng số câu hỏi: {total_questions}")
        print()

        for d in all_data:
            print(f"  {d['category']} - {d['level']}: {d['total_tests']} tests")

if __name__ == "__main__":
    merge_all()

