"""
MAIN CRAWLER - Crawl toàn bộ dữ liệu từ englishpracticetest.net

Crawl tất cả:
- Grammar: A1, A2, B1, B2, C1
- Listening: A1, A2, B1, B2, C1
- Reading: A1, A2, B1, B2, C1
- Writing: A1, A2, B1, B2, C1

Mỗi level có 60 tests, mỗi test có 30 câu hỏi.
Dữ liệu được lưu vào folder data/
"""
import sys
sys.dont_write_bytecode = True

from crawler import EnglishPracticeTestCrawler
import time
import json
import os
from pathlib import Path

def ensure_data_folder():
    """Tạo folder data nếu chưa có"""
    Path("data").mkdir(exist_ok=True)

def save_progress(category, level, all_tests):
    """Lưu tiến độ vào file ngay lập tức"""
    if not all_tests:
        return

    data = {
        'category': category,
        'level': level,
        'total_tests': len(all_tests),
        'tests': all_tests
    }

    output_file = f"data/{category.lower()}_{level.lower()}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def crawl_batch(crawler, category, level, start_test, end_test, all_tests_data):
    """Crawl một batch tests và lưu sau mỗi test"""
    print(f"\n{'='*70}")
    print(f"📦 BATCH: {category} {level} - Tests {start_test}-{end_test}")
    print(f"{'='*70}")

    # Tìm test number đã có trong all_tests_data
    existing_test_numbers = set()
    for test in all_tests_data:
        # Extract test number from title "Test 1", "Test 2", etc.
        try:
            test_num = int(test['test_title'].split()[-1])
            existing_test_numbers.add(test_num)
        except:
            pass

    for test_num in range(start_test, end_test + 1):
        # Skip nếu test này đã crawl rồi
        if test_num in existing_test_numbers:
            print(f"\n[{test_num}/{end_test}] Test {test_num} ⏭️  Đã có, bỏ qua")
            continue

        url = f"https://englishpracticetest.net/{level.lower()}-english-{category.lower()}-test-multiple-choice-test-{test_num}/"
        test_title = f"Test {test_num}"

        print(f"\n[{test_num}/{end_test}] {test_title}", end=" ")

        try:
            questions = crawler.crawl_test_detail(url, test_title)

            if questions:
                test_data = {
                    'test_title': test_title,
                    'test_url': url,
                    'total_questions': len(questions),
                    'questions': questions
                }
                all_tests_data.append(test_data)

                # Lưu ngay sau mỗi test
                save_progress(category, level, all_tests_data)

                print(f"✅ {len(questions)} câu 💾")
            else:
                print(f"⚠️  Không có dữ liệu")

        except Exception as e:
            print(f"❌ Lỗi: {str(e)[:50]}")

        time.sleep(2)

    return all_tests_data

def crawl_level(category, level, max_tests=60, batch_size=20):
    """Crawl toàn bộ tests của một level"""
    print(f"\n{'#'*70}")
    print(f"# {category.upper()} - {level.upper()}")
    print(f"{'#'*70}")

    # Kiểm tra file đã tồn tại và load dữ liệu cũ
    output_file = f"data/{category.lower()}_{level.lower()}.json"
    all_tests = []

    if os.path.exists(output_file):
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
                all_tests = existing_data.get('tests', [])
                print(f"📂 Đã load {len(all_tests)} tests từ file cũ")
        except:
            pass

    # Chia thành các batch
    for batch_start in range(1, max_tests + 1, batch_size):
        batch_end = min(batch_start + batch_size - 1, max_tests)

        print(f"\n--- Batch {batch_start}-{batch_end} ---")

        # Tạo crawler mới cho mỗi batch
        crawler = EnglishPracticeTestCrawler()

        try:
            all_tests = crawl_batch(crawler, category, level, batch_start, batch_end, all_tests)
        except Exception as e:
            print(f"\n❌ Lỗi batch {batch_start}-{batch_end}: {e}")
        finally:
            # Đóng crawler sau mỗi batch
            try:
                crawler.close()
            except:
                pass

        print(f"✅ Đã hoàn thành batch {batch_start}-{batch_end}")
        print(f"📊 Tổng đã crawl: {len(all_tests)}/{max_tests} tests")
        time.sleep(2)

    # Kiểm tra xem đã crawl đủ chưa
    if len(all_tests) < max_tests:
        print(f"\n⚠️  CẢNH BÁO: Chỉ crawl được {len(all_tests)}/{max_tests} tests!")
        print(f"⚠️  Thiếu {max_tests - len(all_tests)} tests")
    else:
        print(f"\n✅ Đã crawl đủ {len(all_tests)}/{max_tests} tests!")

    # Tạo dữ liệu cuối cùng
    if all_tests:
        data = {
            'category': category,
            'level': level,
            'total_tests': len(all_tests),
            'tests': all_tests
        }

        total_questions = sum(test['total_questions'] for test in all_tests)
        with_answer = sum(
            sum(1 for q in test['questions'] if q.get('correct_answer'))
            for test in all_tests
        )

        print(f"\n💾 File: {output_file}")
        print(f"📊 {len(all_tests)} tests, {total_questions} câu hỏi, {with_answer} có đáp án")

        return data

    return None

def crawl_all():
    """Crawl toàn bộ dữ liệu"""

    # Tạo folder data
    ensure_data_folder()

    # Cấu hình
    categories = {
        'Grammar': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Listening': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Reading': ['A1', 'A2', 'B1', 'B2', 'C1'],
        'Writing': ['A1', 'A2', 'B1', 'B2', 'C1']
    }

    print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║     CRAWL TOÀN BỘ DỮ LIỆU - ENGLISHPRACTICETEST.NET            ║
║                                                                  ║
║     4 Categories × 5 Levels × 60 Tests = 1,200 Tests           ║
║     Ước tính: ~10 giờ                                           ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
    """)

    start_time = time.time()
    all_data = []
    total_levels = sum(len(levels) for levels in categories.values())
    completed_levels = 0

    # Crawl từng category và level
    for category, levels in categories.items():
        for level in levels:
            # Crawl level
            data = crawl_level(category, level, max_tests=60, batch_size=20)

            if data:
                all_data.append(data)

            completed_levels += 1

            # Thống kê tiến độ
            elapsed = time.time() - start_time
            avg_time = elapsed / completed_levels
            remaining = (total_levels - completed_levels) * avg_time

            print(f"\n{'='*70}")
            print(f"📊 TIẾN ĐỘ: {completed_levels}/{total_levels} levels")
            print(f"⏱️  Đã chạy: {int(elapsed/60)} phút")
            print(f"⏱️  Còn lại: {int(remaining/60)} phút")
            print(f"{'='*70}")

            # Delay giữa các levels
            time.sleep(5)

    # Lưu file tổng hợp
    print(f"\n{'='*70}")
    print(f"🎉 HOÀN THÀNH!")
    print(f"{'='*70}")

    if all_data:
        output_file = "data/all_tests.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(all_data, f, ensure_ascii=False, indent=2)

        total_tests = sum(d['total_tests'] for d in all_data)
        total_questions = sum(
            sum(test['total_questions'] for test in d['tests'])
            for d in all_data
        )

        print(f"\n💾 Đã lưu file tổng hợp: {output_file}")
        print(f"📊 Tổng: {len(all_data)} levels, {total_tests} tests, {total_questions} câu hỏi")

    # Thống kê thời gian
    end_time = time.time()
    total_time = end_time - start_time
    hours = int(total_time // 3600)
    minutes = int((total_time % 3600) // 60)

    print(f"⏱️  Tổng thời gian: {hours} giờ {minutes} phút")
    print(f"\n✅ Dữ liệu đã được lưu vào folder: data/")
    print(f"\nCác files:")
    for category in categories.keys():
        for level in categories[category]:
            filename = f"data/{category.lower()}_{level.lower()}.json"
            if os.path.exists(filename):
                size = os.path.getsize(filename) / 1024
                print(f"  ✅ {filename} ({size:.1f} KB)")

if __name__ == "__main__":
    import sys

    # Kiểm tra xem có argument --auto không
    auto_mode = '--auto' in sys.argv or '-y' in sys.argv

    if not auto_mode:
        print("\n⚠️  LƯU Ý:")
        print("  - Crawler sẽ chạy ~10 giờ")
        print("  - KHÔNG tắt máy hoặc đóng terminal")
        print("  - Đảm bảo máy không sleep")
        print("  - Cắm sạc để không hết pin")
        print()

        response = input("Bạn có muốn bắt đầu crawl? (y/n): ")

        if response.lower() != 'y':
            print("Đã hủy.")
            sys.exit(0)

    crawl_all()

