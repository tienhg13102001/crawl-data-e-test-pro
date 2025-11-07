"""
File cấu hình cho crawler
"""

# Cấu hình Chrome
CHROME_OPTIONS = {
    'headless': True,  # Chạy ẩn browser (True) hoặc hiển thị (False)
    'no_sandbox': True,
    'disable_dev_shm_usage': True,
}

# Thời gian chờ (giây)
WAIT_TIME = {
    'implicit_wait': 10,  # Thời gian chờ mặc định cho các element
    'page_load': 2,       # Thời gian chờ sau khi load trang
    'between_tests': 1,   # Delay giữa các test
}

# URL base
BASE_URL = "https://englishpracticetest.net"

# Mapping categories và levels
CATEGORIES = {
    "Grammar": {
        "A1": f"{BASE_URL}/practice-english-grammar-tests-for-a1-with-answer/",
        "A2": f"{BASE_URL}/practice-english-grammar-tests-for-a2-with-answer/",
        "B1": f"{BASE_URL}/practice-english-grammar-tests-for-b1-with-answer/",
        "B2": f"{BASE_URL}/practice-english-grammar-tests-for-b2-with-answer/",
        "C1": f"{BASE_URL}/practice-english-grammar-tests-for-c1-with-answer/"
    },
    "Listening": {
        "A1": f"{BASE_URL}/practice-english-listening-tests-for-a1-with-answer/",
        "A2": f"{BASE_URL}/practice-english-listening-tests-for-a2-with-answer/",
        "B1": f"{BASE_URL}/practice-english-listening-tests-for-b1-with-answer/",
        "B2": f"{BASE_URL}/practice-english-listening-tests-for-b2-with-answer/",
        "C1": f"{BASE_URL}/practice-english-listening-tests-for-c1-with-answer/"
    },
    "Reading": {
        "A1": f"{BASE_URL}/practice-english-reading-tests-for-a1-with-answer/",
        "A2": f"{BASE_URL}/practice-english-reading-tests-for-a2-with-answer/",
        "B1": f"{BASE_URL}/practice-english-reading-tests-for-b1-with-answer/",
        "B2": f"{BASE_URL}/practice-english-reading-tests-for-b2-with-answer/",
        "C1": f"{BASE_URL}/practice-english-reading-tests-for-c1-with-answer/"
    }
}

# File output mặc định
DEFAULT_OUTPUT_FILE = "english_practice_tests.json"

# CSS Selectors
SELECTORS = {
    'test_buttons': 'a.et_pb_button',
    'question_sections': '.et_pb_module.et_pb_text',
    'text_inner': '.et_pb_text_inner',
}

