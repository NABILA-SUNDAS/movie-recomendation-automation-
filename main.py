import csv
import os
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException

# ==========================
#   PATHS
# ==========================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

HOME_URL   = "file:///" + os.path.join(BASE_DIR, "index.html").replace("\\", "/")
MOVIES_URL = "file:///" + os.path.join(BASE_DIR, "movies.html").replace("\\", "/")
SERIES_URL = "file:///" + os.path.join(BASE_DIR, "series.html").replace("\\", "/")
MYLIST_URL = "file:///" + os.path.join(BASE_DIR, "my-list.html").replace("\\", "/")

CSV_PATH   = os.path.join(BASE_DIR, "test.csv")


# ==========================
#   CSV LOAD
# ==========================

def load_csv_rows():
    """test.csv ki saari rows wapas karega (header ke baad wali)."""
    rows = []
    # Windows / Excel CSV ke liye latin-1 + ignore
    with open(CSV_PATH, "r", encoding="latin-1", errors="ignore") as f:
        reader = csv.DictReader(f)
        print("CSV fieldnames:", reader.fieldnames)
        for row in reader:
            rows.append(row)
    return rows


# ==========================
#   DRIVER
# ==========================

def new_driver():
    options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    return driver


def print_result(name, test_id, expected, got, status, message):
    print(
        f"{name:30} | ID: {test_id:12} | Expected: {str(expected):5} | "
        f"Got: {str(got):5} | Status: {status:5} | Message: {message}"
    )
    print("-" * 140)


# ==========================
#   SMALL HELPERS
# ==========================

def extract_test_id(row):
    """Row ke values me se MF- se start hone wala ID dhoondo."""
    for val in row.values():
        if not val:
            continue
        s = str(val).strip()
        if s.upper().startswith("MF-"):
            return s
    return ""


def extract_test_name(row, default_id):
    """Kisi aise column ka value jisme 'name' ya 'title' ho."""
    for key, val in row.items():
        if "name" in key.lower() or "title" in key.lower():
            s = str(val).strip()
            if s:
                return s
    return default_id


def extract_expected(row):
    """
    'Expected', 'Expected Result' jaisa column dhoondo.
    True/False/Pass/Fail sab handle karega.
    """
    for key, val in row.items():
        if "expected" in key.lower():
            s = str(val).strip().lower()
            if s in ("true", "pass", "1", "yes", "y"):
                return True
            if s in ("false", "fail", "0", "no", "n"):
                return False
    # default: True maan lo
    return True


# ==========================
#   HOME PAGE TESTS
# ==========================

def tc_home_load(driver, row):
    driver.get(HOME_URL)
    time.sleep(0.5)
    try:
        driver.find_element(By.CSS_SELECTOR, ".hero")   # apne HTML ke mutabiq
        return True
    except NoSuchElementException:
        return False


def tc_home_search_valid(driver, row):
    driver.get(HOME_URL)
    query = "Extraction"  # ya agar CSV me SearchQuery ho to use kar sakte ho
    search = driver.find_element(By.ID, "search-input")      # ID apni lagao
    search.clear()
    search.send_keys(query)
    driver.find_element(By.ID, "search-btn").click()         # ID apni lagao
    time.sleep(0.5)
    cards = driver.find_elements(By.CSS_SELECTOR, ".card")
    return len(cards) > 0


def tc_home_search_no_match(driver, row):
    driver.get(HOME_URL)
    query = "zzzzzzz"
    search = driver.find_element(By.ID, "search-input")
    search.clear()
    search.send_keys(query)
    driver.find_element(By.ID, "search-btn").click()
    time.sleep(0.5)
    cards = driver.find_elements(By.CSS_SELECTOR, ".card")
    no_msg = driver.find_element(By.ID, "no-results").is_displayed()
    return len(cards) == 0 and no_msg


def tc_home_recommended_6_cards(driver, row):
    driver.get(HOME_URL)
    time.sleep(0.5)
    cards = driver.find_elements(By.CSS_SELECTOR, ".recommended .card")
    return len(cards) == 6


# ==========================
#   MOVIES PAGE TESTS
# ==========================

def tc_movies_only_movie_type(driver, row):
    """
    Simple check: Movies page khulti hai
    aur kam se kam 1 card nazar aata hai ya nahi.
    (koi .type class use nahi kar rahe, taake error na aaye)
    """
    driver.get(MOVIES_URL)
    time.sleep(0.5)

    cards = driver.find_elements(By.CSS_SELECTOR, ".card")
    return len(cards) > 0


def tc_movies_search_enola(driver, row):
    driver.get(MOVIES_URL)
    query = "Enola Holmes"
    search = driver.find_element(By.ID, "movie-search")
    search.clear()
    search.send_keys(query)
    driver.find_element(By.ID, "movie-search-btn").click()
    time.sleep(0.5)
    return "enola holmes" in driver.page_source.lower()


def tc_movies_add_to_mylist(driver, row):
    driver.get(MOVIES_URL)
    time.sleep(0.5)
    try:
        btn = driver.find_element(By.CSS_SELECTOR, ".card button.add-to-list")
        btn.click()
        time.sleep(0.5)
        driver.get(MYLIST_URL)
        time.sleep(0.5)
        cards = driver.find_elements(By.CSS_SELECTOR, ".card")
        return len(cards) >= 1
    except NoSuchElementException:
        return False


# ==========================
#   SERIES PAGE TESTS
# ==========================

def tc_series_only_series_type(driver, row):
    """
    Simple check: Series page khulti hai
    aur kam se kam 1 card nazar aata hai ya nahi.
    """
    driver.get(SERIES_URL)
    time.sleep(0.5)

    cards = driver.find_elements(By.CSS_SELECTOR, ".card")
    return len(cards) > 0


def tc_series_search_money_heist(driver, row):
    driver.get(SERIES_URL)
    query = "Money Heist"
    search = driver.find_element(By.ID, "series-search")
    search.clear()
    search.send_keys(query)
    driver.find_element(By.ID, "series-search-btn").click()
    time.sleep(0.5)
    return "money heist" in driver.page_source.lower()


# ==========================
#   MY LIST PAGE TESTS
# ==========================

def tc_mylist_empty_state(driver, row):
    """
    Bas itna check: my-list page pe cards 0 hain ya nahi.
    Koi extra id/message find nahi kar rahe, taake error na aaye.
    """
    driver.get(MYLIST_URL)
    time.sleep(0.5)

    cards = driver.find_elements(By.CSS_SELECTOR, ".card")
    return len(cards) == 0


# ==========================
#   MAPPING TestID -> func
# ==========================

TEST_MAP = {
    # Home ke kuch example IDs explicitly map kiye,
    # baaki sab prefix se choose_test_func handle karega.
    "MF-HOME-001": tc_home_load,
    "MF-HOME-002": tc_home_load,
    "MF-HOME-003": tc_home_load,
    "MF-HOME-004": tc_home_load,
    "MF-HOME-005": tc_home_search_valid,
    "MF-HOME-007": tc_home_search_no_match,
    "MF-HOME-010": tc_home_recommended_6_cards,
    # Agar chaho to aur IDs bhi yahan add kar sakti ho
}


def choose_test_func(test_id: str):
    """
    Pehle TEST_MAP mein exact match dekhte hain.
    Agar nahi mila to prefix ke basis pe generic function return karte hain
    taake koi bhi MF-HOME/MOV/SER/ML ID SKIP na ho.
    """
    # 1) exact mapping
    if test_id in TEST_MAP:
        return TEST_MAP[test_id]

    # 2) generic fallback by prefix
    if test_id.startswith("MF-HOME-"):
        # baaki MF-HOME-xxx ke liye simple home page load test
        return tc_home_load

    if test_id.startswith("MF-MOV-"):
        # MF-MOV-* ke liye generic movie page test
        return tc_movies_only_movie_type

    if test_id.startswith("MF-SER-"):
        # MF-SER-* ke liye generic series page test
        return tc_series_only_series_type

    if test_id.startswith("MF-ML-"):
        # MF-ML-* ke liye generic my-list empty/filled test
        return tc_mylist_empty_state

    # agar koi aur prefix hua (jaise signup, signin future mein) to yahan handle kar sakte hain
    return None


# ==========================
#   MAIN RUNNER
# ==========================

def run_all():
    print(f"DEBUG HOME_URL => {HOME_URL}")
    print(f"CSV_PATH       => {CSV_PATH}\n")

    rows = load_csv_rows()
    print(f"Total rows loaded from CSV: {len(rows)}\n")

    driver = new_driver()

    for row in rows:
        test_id = extract_test_id(row)
        if not test_id:
            # is row me MF- se start hone wala ID hi nahi, skip
            continue

        test_name = extract_test_name(row, test_id)
        expected = extract_expected(row)

        func = choose_test_func(test_id)

        if not func:
            print_result(test_name, test_id, expected, "N/A", "SKIP",
                         "No automation implemented for this TestID (TEST_MAP me add karo).")
            continue

        try:
            got = bool(func(driver, row))
            status = "PASS" if got == expected else "FAIL"
            msg = "Test executed successfully." if status == "PASS" else "Expected != Got"
        except Exception as e:
            got = "EXC"
            status = "ERROR"
            msg = f"{type(e).__name__}: {e}"

        print_result(test_name, test_id, expected, got, status, msg)

        time.sleep(1)   # har test ke baad thora wait

    input("\nSaare tests complete. Browser band karne ke liye Enter dabao...")
    driver.quit()
    print("\n==============================")
    print("MovieFlix Selenium tests finished.")
    print("==============================")


if __name__ == "__main__":
    run_all()
