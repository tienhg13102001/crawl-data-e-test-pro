"""
Script kiểm tra tiến độ crawl
"""
import sys
sys.dont_write_bytecode = True

import json
import os
from pathlib import Path

def check_progress():
    """Kiểm tra tiến độ crawl"""

    categories = {
        'Grammar': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Listening': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Reading': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Writing': ['A1', 'A2', 'B1', 'B2', 'C1']
    }

    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║                                                                  ║")
    print("║     TIẾN ĐỘ CRAWL                                               ║")
    print("║                                                                  ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print()

    total_levels = 0
    completed_levels = 0
    total_tests = 0
    total_questions = 0

    for category, levels in categories.items():
        print(f"\n📚 {category}:")

        for level in levels:
            total_levels += 1

            # Kiểm tra file trong folder data
            merged_file = f"data/{category.lower()}_{level.lower()}.json"

            if os.path.exists(merged_file):
                with open(merged_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    num_tests = data['total_tests']
                    num_questions = sum(test['total_questions'] for test in data['tests'])

                    total_tests += num_tests
                    total_questions += num_questions
                    completed_levels += 1

                    print(f"  ✅ {level}: {num_tests} tests, {num_questions} câu hỏi")
            else:
                print(f"  ⏳ {level}: Chưa bắt đầu")

    print()
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║                                                                  ║")
    print("║     TỔNG KẾT                                                    ║")
    print("║                                                                  ║")
    print("╚══════════════════════════════════════════════════════════════════╝")
    print()
    print(f"📊 Levels hoàn thành: {completed_levels}/{total_levels}")
    print(f"📊 Tổng tests: {total_tests}")
    print(f"📊 Tổng câu hỏi: {total_questions}")

    if completed_levels > 0:
        progress = (completed_levels / total_levels) * 100
        print(f"📊 Tiến độ: {progress:.1f}%")

    # Kiểm tra file tổng hợp
    if os.path.exists('data/all_tests.json'):
        print()
        print("✅ File tổng hợp: data/all_tests.json")

        with open('data/all_tests.json', 'r', encoding='utf-8') as f:
            all_data = json.load(f)
            total_in_file = sum(d['total_tests'] for d in all_data)
            print(f"   Chứa {len(all_data)} levels, {total_in_file} tests")

if __name__ == "__main__":
    check_progress()

