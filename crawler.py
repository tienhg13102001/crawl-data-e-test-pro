import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from config import CHROME_OPTIONS, WAIT_TIME, BASE_URL, CATEGORIES, DEFAULT_OUTPUT_FILE, SELECTORS

class EnglishPracticeTestCrawler:
    def __init__(self, headless=None):
        chrome_options = Options()

        # Sử dụng config hoặc tham số truyền vào
        is_headless = headless if headless is not None else CHROME_OPTIONS['headless']

        if is_headless:
            chrome_options.add_argument('--headless')
        if CHROME_OPTIONS['no_sandbox']:
            chrome_options.add_argument('--no-sandbox')
        if CHROME_OPTIONS['disable_dev_shm_usage']:
            chrome_options.add_argument('--disable-dev-shm-usage')

        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)

        # Selenium 4.6+ tự động quản lý driver, không cần webdriver-manager
        self.driver = webdriver.Chrome(options=chrome_options)
        self.driver.implicitly_wait(WAIT_TIME['implicit_wait'])
        self.base_url = BASE_URL
        self.categories = CATEGORIES
        self.selectors = SELECTORS

    def get_test_links_from_level_page(self, url):
        """Lấy danh sách link các test từ trang level (A1, A2, ...)"""
        print(f"Đang truy cập: {url}")
        self.driver.get(url)
        time.sleep(WAIT_TIME['page_load'])

        test_links = []
        try:
            # Tìm tất cả các button test trong phần Multiple-choice
            test_buttons = self.driver.find_elements(By.CSS_SELECTOR, self.selectors['test_buttons'])

            for button in test_buttons:
                link = button.get_attribute('href')
                text = button.text.strip()
                if link and 'test' in link.lower():
                    test_links.append({
                        'title': text,
                        'url': link
                    })

            print(f"Tìm thấy {len(test_links)} tests")
        except Exception as e:
            print(f"Lỗi khi lấy danh sách test: {e}")

        return test_links

    def crawl_test_detail(self, test_url, test_title):
        """Crawl chi tiết một test"""
        print(f"Đang crawl test: {test_title}")
        print(f"URL: {test_url}")

        try:
            self.driver.get(test_url)
            print(f"⏳ Đang đợi trang load...")

            # Đợi lâu hơn để JavaScript load nội dung
            time.sleep(5)

            # Scroll xuống để trigger lazy loading
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            self.driver.execute_script("window.scrollTo(0, 0);")
            time.sleep(2)

            # Click vào button "Answer" để hiển thị đáp án
            try:
                # Tìm element có class et_pb_toggle_title và text "Answer"
                answer_buttons = self.driver.find_elements(By.CSS_SELECTOR, ".et_pb_toggle_title")
                answer_button = None
                for btn in answer_buttons:
                    if 'answer' in btn.text.lower():
                        answer_button = btn
                        break

                if answer_button:
                    print(f"🔍 Tìm thấy button Answer, đang click...")
                    # Sử dụng JavaScript để click để tránh lỗi "element click intercepted"
                    self.driver.execute_script("arguments[0].click();", answer_button)
                    time.sleep(2)
                    print(f"✅ Đã click vào button Answer")
                else:
                    print(f"⚠️  Không tìm thấy button Answer")
            except Exception as e:
                print(f"⚠️  Lỗi khi click Answer button: {e}")

            print(f"✅ Đã load trang thành công")
        except Exception as e:
            print(f"❌ Lỗi khi load trang: {e}")
            return []

        questions = []

        try:
            # Phương pháp 1: Tìm các câu hỏi trong các section riêng biệt
            question_sections = self.driver.find_elements(By.CSS_SELECTOR, self.selectors['question_sections'])
            print(f"Tìm thấy {len(question_sections)} sections")

            for section in question_sections:
                text = section.text.strip()

                # Bỏ qua các section không phải câu hỏi
                if not text or len(text) < 5:
                    continue

                # Kiểm tra xem có phải là câu hỏi không (bắt đầu bằng số)
                if text[0].isdigit() and '.' in text[:5]:
                    question_data = self._parse_question_section(text)
                    if question_data:
                        questions.append(question_data)

            # Nếu không tìm thấy câu hỏi, thử phương pháp 2
            if not questions:
                print("⚠️  Phương pháp 1 không tìm thấy câu hỏi, thử phương pháp 2...")
                questions = self._parse_questions_alternative()

            # Tìm đáp án
            if questions:
                print(f"Đang tìm đáp án cho {len(questions)} câu hỏi...")
                self._find_answers(questions)

            print(f"✅ Đã crawl {len(questions)} câu hỏi")

        except Exception as e:
            print(f"❌ Lỗi khi crawl test detail: {e}")
            import traceback
            traceback.print_exc()

        return questions

    def _parse_question_section(self, text):
        """Parse một section chứa câu hỏi và options"""
        lines = text.split('\n')
        if not lines:
            return None

        question_text = lines[0].strip()
        options = []

        for line in lines[1:]:
            line = line.strip()
            if line and len(line) > 2 and line[1] in ['.', ')']:
                option_letter = line[0].upper()
                option_text = line[2:].strip()
                if option_letter in ['A', 'B', 'C', 'D']:
                    options.append({
                        'label': option_letter,
                        'text': option_text
                    })

        if options:
            return {
                'question': question_text,
                'options': options,
                'correct_answer': None
            }
        return None

    def _parse_questions_alternative(self):
        """Phương pháp thay thế để parse câu hỏi từ body text"""
        questions = []
        try:
            # Lấy toàn bộ text từ body
            body_text = self.driver.find_element(By.TAG_NAME, 'body').text
            lines = body_text.split('\n')

            current_question = None
            current_options = []

            for line in lines:
                line = line.strip()
                if not line:
                    continue

                # Kiểm tra câu hỏi mới (bắt đầu bằng số + khoảng trắng)
                # Format: "1     They … so beautifully."
                if len(line) > 0 and line[0].isdigit():
                    # Kiểm tra xem có phải là câu hỏi không
                    parts = line.split(None, 1)  # Split by whitespace
                    if len(parts) == 2:
                        try:
                            q_num = int(parts[0])
                            # Đây là câu hỏi mới
                            if current_question and current_options:
                                current_question['options'] = current_options
                                questions.append(current_question)

                            current_question = {
                                'question': line,
                                'options': [],
                                'correct_answer': None
                            }
                            current_options = []
                        except ValueError:
                            pass

                # Kiểm tra options (format: "a) text", "b) text", etc.)
                elif current_question and len(line) >= 3 and line[1] == ')':
                    option_letter = line[0].lower()
                    if option_letter in ['a', 'b', 'c', 'd']:
                        option_text = line[2:].strip()
                        current_options.append({
                            'label': option_letter.upper(),
                            'text': option_text
                        })

            # Thêm câu hỏi cuối cùng
            if current_question and current_options:
                current_question['options'] = current_options
                questions.append(current_question)

        except Exception as e:
            print(f"Lỗi trong phương pháp alternative: {e}")
            import traceback
            traceback.print_exc()

        return questions

    def _parse_options(self, text, question):
        """Parse các options từ text"""
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if line and len(line) > 2 and line[1] in ['.', ')']:
                option_letter = line[0].upper()
                option_text = line[2:].strip()
                if option_letter in ['A', 'B', 'C', 'D']:
                    question['options'].append({
                        'label': option_letter,
                        'text': option_text
                    })

    def _find_answers(self, questions):
        """Tìm đáp án đúng cho các câu hỏi"""
        try:
            # Lấy toàn bộ text từ body sau khi đã click Answer button
            body_text = self.driver.find_element(By.TAG_NAME, 'body').text

            # Tìm dòng chứa đáp án
            # Format: "1 b  2 c  3 b  4 a  5 b  6 b  7 c  8 b  9 c  10 a"
            lines = body_text.split('\n')

            for line in lines:
                line = line.strip()
                # Kiểm tra xem dòng này có phải là dòng đáp án không
                # Dòng đáp án có format: số + chữ cái + số + chữ cái...
                if line and len(line) > 5:
                    # Thử parse dòng này
                    parts = line.split()

                    # Kiểm tra xem có phải format "1 b 2 c 3 b..." hoặc "1a 2b 3c..." không
                    # Đơn giản hơn: chỉ cần kiểm tra 3-4 parts đầu tiên
                    is_answer_line = False
                    if len(parts) >= 4:
                        # Đếm số parts có format "số" hoặc "sốchữ" hoặc "chữ"
                        valid_count = 0
                        for part in parts[:8]:  # Kiểm tra 8 parts đầu tiên
                            # Là số
                            if part.isdigit():
                                valid_count += 1
                            # Là chữ cái đơn
                            elif len(part) == 1 and part.lower() in ['a', 'b', 'c', 'd']:
                                valid_count += 1
                            # Là "sốchữ" như "14a"
                            elif len(part) >= 2 and part[:-1].isdigit() and part[-1].lower() in ['a', 'b', 'c', 'd']:
                                valid_count += 1

                        # Nếu >= 6 parts hợp lệ trong 8 parts đầu => đây là dòng đáp án
                        if valid_count >= 6:
                            is_answer_line = True

                    if is_answer_line and len(parts) >= 4:
                        print(f"📝 Tìm thấy dòng đáp án: {line[:100]}...")
                        # Parse đáp án
                        i = 0
                        while i < len(parts):
                            try:
                                part = parts[i]
                                # Xử lý cả "9 c" và "9c"
                                if part.isdigit() and i+1 < len(parts):
                                    # Trường hợp "9 c"
                                    q_num = int(part)
                                    answer = parts[i+1].upper()
                                    if 0 < q_num <= len(questions) and answer in ['A', 'B', 'C', 'D']:
                                        questions[q_num - 1]['correct_answer'] = answer
                                    i += 2
                                elif len(part) >= 2 and part[:-1].isdigit() and part[-1].lower() in ['a', 'b', 'c', 'd']:
                                    # Trường hợp "9c"
                                    q_num = int(part[:-1])
                                    answer = part[-1].upper()
                                    if 0 < q_num <= len(questions) and answer in ['A', 'B', 'C', 'D']:
                                        questions[q_num - 1]['correct_answer'] = answer
                                    i += 1
                                else:
                                    i += 1
                            except (ValueError, IndexError):
                                i += 1
                        # KHÔNG break ở đây, tiếp tục tìm các dòng đáp án khác

        except Exception as e:
            print(f"Lỗi khi tìm đáp án: {e}")
            import traceback
            traceback.print_exc()

    def generate_test_urls(self, category, level, max_tests=60):
        """
        Tạo danh sách URLs dựa trên pattern
        Pattern: https://englishpracticetest.net/{level}-english-{category}-test-multiple-choice-test-{number}/
        """
        test_urls = []
        category_lower = category.lower()
        level_lower = level.lower()

        for i in range(1, max_tests + 1):
            url = f"https://englishpracticetest.net/{level_lower}-english-{category_lower}-test-multiple-choice-test-{i}/"
            test_urls.append({
                'title': f'Test {i}',
                'url': url
            })

        return test_urls

    def crawl_category_level(self, category, level, url, max_tests=60, batch_size=10):
        """Crawl tất cả tests của một category và level theo batch"""
        print(f"\n{'='*60}")
        print(f"Đang crawl: {category} - {level}")
        print(f"{'='*60}")

        all_tests_data = []

        # Chia thành các batch
        for batch_start in range(1, max_tests + 1, batch_size):
            batch_end = min(batch_start + batch_size - 1, max_tests)

            print(f"\n{'─'*60}")
            print(f"📦 BATCH: Tests {batch_start}-{batch_end}")
            print(f"{'─'*60}")

            # Tạo URLs cho batch này
            batch_tests = []
            for i in range(batch_start, batch_end + 1):
                url = f"https://englishpracticetest.net/{level.lower()}-english-{category.lower()}-test-multiple-choice-test-{i}/"
                batch_tests.append({
                    'title': f'Test {i}',
                    'url': url
                })

            # Crawl batch này
            for idx, test_info in enumerate(batch_tests, batch_start):
                print(f"\nTest {idx}/{max_tests}: {test_info['title']}")

                try:
                    questions = self.crawl_test_detail(test_info['url'], test_info['title'])

                    if questions:
                        all_tests_data.append({
                            'test_title': test_info['title'],
                            'test_url': test_info['url'],
                            'total_questions': len(questions),
                            'questions': questions
                        })
                    else:
                        print(f"⚠️  Test {idx} không có câu hỏi, có thể không tồn tại")
                        # Nếu 3 tests đầu tiên không có dữ liệu, dừng lại
                        if idx <= 3 and len(all_tests_data) == 0:
                            print(f"❌ 3 tests đầu tiên đều không có dữ liệu, dừng crawl level này")
                            return {
                                'category': category,
                                'level': level,
                                'total_tests': 0,
                                'tests': []
                            }
                except Exception as e:
                    print(f"❌ Lỗi khi crawl test {idx}: {e}")

                # Delay để tránh bị block
                time.sleep(WAIT_TIME['between_tests'])

            # Restart browser sau mỗi batch để giải phóng memory
            if batch_end < max_tests:
                print(f"\n🔄 Restarting browser để giải phóng memory...")
                try:
                    self.driver.quit()
                    time.sleep(2)
                    self._init_driver()
                    print(f"✅ Browser đã restart")
                except Exception as e:
                    print(f"⚠️  Lỗi khi restart browser: {e}")
                    # Thử init lại
                    self._init_driver()

        return {
            'category': category,
            'level': level,
            'total_tests': len(all_tests_data),
            'tests': all_tests_data
        }

    def crawl_all(self, output_file=None):
        """Crawl tất cả dữ liệu"""
        if output_file is None:
            output_file = DEFAULT_OUTPUT_FILE

        all_data = []

        for category, levels in self.categories.items():
            for level, url in levels.items():
                try:
                    level_data = self.crawl_category_level(category, level, url)
                    all_data.append(level_data)

                    # Lưu dữ liệu sau mỗi level để tránh mất dữ liệu
                    self._save_data(all_data, output_file)

                except Exception as e:
                    print(f"Lỗi khi crawl {category} - {level}: {e}")
                    continue

        print(f"\n{'='*60}")
        print(f"Hoàn thành! Dữ liệu đã được lưu vào {output_file}")
        print(f"{'='*60}")

        return all_data

    def _save_data(self, data, filename):
        """Lưu dữ liệu vào file JSON"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def close(self):
        """Đóng browser"""
        self.driver.quit()

def main():
    crawler = EnglishPracticeTestCrawler()

    try:
        # Crawl tất cả dữ liệu
        crawler.crawl_all('english_practice_tests.json')
    finally:
        crawler.close()

if __name__ == "__main__":
    main()

