# 🚀 English Practice Test Crawler

Crawler tự động crawl toàn bộ dữ liệu từ [englishpracticetest.net](https://englishpracticetest.net)

## 📋 Tính năng

- ✅ Crawl 4 categories: Grammar, Listening, Reading, Writing
- ✅ Crawl 5 levels mỗi category: A1, A2, B1, B2, C1
- ✅ Mỗi level: 60 tests, mỗi test: 30 câu hỏi
- ✅ Tự động lấy đáp án đúng
- ✅ Lưu sau mỗi test (an toàn nếu bị gián đoạn)
- ✅ Tự động resume nếu bị dừng
- ✅ Lưu dữ liệu JSON (UTF-8)

## 📊 Tổng quan

- **4 Categories** × **5 Levels** × **60 Tests** = **1,200 Tests**
- **1,200 Tests** × **30 Questions** = **36,000 Questions**

## 🚀 Cài đặt và Sử dụng

### 1. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 2. Chạy crawler

```bash
python3 main_crawler.py
```

Nhập `y` để bắt đầu crawl.

**Hoặc chạy tự động (không cần xác nhận):**

```bash
python3 main_crawler.py --auto
```

### 3. Kiểm tra tiến độ (terminal khác)

```bash
python3 check_progress.py
```

### 4. Dừng crawler

Nhấn `Ctrl+C` trong terminal đang chạy crawler.

### 5. Tiếp tục crawl (nếu bị gián đoạn)

Chỉ cần chạy lại:

```bash
python3 main_crawler.py
```

Crawler sẽ tự động:
- Load dữ liệu đã crawl
- Skip các tests đã có
- Tiếp tục từ test chưa crawl

## ⏱️ Thời gian ước tính

- **1 test**: ~30 giây
- **1 batch (20 tests)**: ~10 phút
- **1 level (60 tests)**: ~30 phút
- **Tổng (20 levels)**: ~10 giờ

## 📁 Cấu trúc dữ liệu

Sau khi crawl xong, dữ liệu sẽ được lưu trong folder `data/`:

```
data/
├── grammar_a1.json      (60 tests, 1,800 câu)
├── grammar_a2.json      (60 tests, 1,800 câu)
├── grammar_b1.json      (60 tests, 1,800 câu)
├── grammar_b2.json      (60 tests, 1,800 câu)
├── grammar_c1.json      (60 tests, 1,800 câu)
├── listening_a1.json    (60 tests, 1,800 câu)
├── listening_a2.json    (60 tests, 1,800 câu)
├── listening_b1.json    (60 tests, 1,800 câu)
├── listening_b2.json    (60 tests, 1,800 câu)
├── listening_c1.json    (60 tests, 1,800 câu)
├── reading_a1.json      (60 tests, 1,800 câu)
├── reading_a2.json      (60 tests, 1,800 câu)
├── reading_b1.json      (60 tests, 1,800 câu)
├── reading_b2.json      (60 tests, 1,800 câu)
├── reading_c1.json      (60 tests, 1,800 câu)
├── writing_a1.json      (60 tests, 1,800 câu)
├── writing_a2.json      (60 tests, 1,800 câu)
├── writing_b1.json      (60 tests, 1,800 câu)
├── writing_b2.json      (60 tests, 1,800 câu)
├── writing_c1.json      (60 tests, 1,800 câu)
└── all_tests.json       (1,200 tests, 36,000 câu) ⭐
```

## 📊 Import vào MongoDB

```bash
mongoimport --db english_practice --collection tests --file data/all_tests.json --jsonArray
```

## ⚠️ Lưu ý quan trọng

1. **KHÔNG tắt máy** - Crawler chạy ~10 giờ
2. **KHÔNG đóng terminal** - Sẽ dừng crawler
3. **KHÔNG để máy sleep** - Vào System Preferences → Energy Saver → Tắt sleep
4. **Cắm sạc** - Đảm bảo máy không hết pin
5. **Chạy qua đêm** - Khuyến nghị chạy vào tối, sáng kiểm tra kết quả

## � Files chính

- `main_crawler.py` - File chính để chạy crawler
- `crawler.py` - Class crawler core
- `config.py` - Cấu hình
- `check_progress.py` - Kiểm tra tiến độ
- `merge_data.py` - Merge dữ liệu (nếu cần)

## 🎯 Ví dụ sử dụng

### Crawl toàn bộ dữ liệu

```bash
python3 main_crawler.py --auto
```

### Kiểm tra tiến độ

```bash
python3 check_progress.py
```

### Merge các file JSON thành 1 file

```bash
python3 merge_data.py
```

## 📄 License

MIT
