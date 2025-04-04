from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import json
import requests
import time
from request_payload import create_query
from models import NewsResponse
from typing import Optional
from core.settings import USERNAME, PASSWORD

class NewsStreamClient:
    def __init__(self):
        chrome_options = Options()
        chrome_options.add_argument('--start-maximized')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        
        self.driver = webdriver.Chrome(options=chrome_options)
        self.headers = None
        self._login()
    
    def _wait_for_element(self, by, value, wait_type='presence', timeout=20):
        """Helper method to wait for an element with better error handling"""
        wait = WebDriverWait(self.driver, timeout)
        try:
            if wait_type == 'clickable':
                return wait.until(EC.element_to_be_clickable((by, value)))
            else:
                return wait.until(EC.presence_of_element_located((by, value)))
        except TimeoutException:
            print(f"Timeout waiting for element: {value}")
            print(f"Current URL: {self.driver.current_url}")
            print("Page source:")
            print(self.driver.page_source[:500] + '...')
            raise
    
    def _retry_with_timeout(self, action, max_retries=3, timeout=30):
        """Helper to retry an action with timeout"""
        for attempt in range(max_retries):
            try:
                return action()
            except TimeoutException as e:
                if attempt == max_retries - 1:
                    raise e
                print(f"Timeout on attempt {attempt + 1}, retrying...")
                time.sleep(2)
    
    def _login(self):
        try:
            # Navigate to login page and wait for it to load
            print("Navigating to login page...")
            self.driver.get('https://id.icis.com/Account/Login')
            time.sleep(3)  # Wait for initial page load
            
            def fill_login_form():
                # Wait for and fill username
                print("Filling login form...")
                username = self._wait_for_element(By.ID, 'username-input', timeout=10)
                username.clear()
                username.send_keys(USERNAME)
                
                # Wait for and fill password
                password = self._wait_for_element(By.ID, 'password-input', timeout=10)
                password.clear()
                password.send_keys(PASSWORD)
                
                # Wait for and click login button
                print("Clicking login button...")
                login_button = self._wait_for_element(By.ID, 'login-button', 'clickable', timeout=10)
                login_button.click()
                return True
            
            # Try to fill login form with retries
            self._retry_with_timeout(fill_login_form)
            
            # Wait for login to complete
            print("Waiting for login to complete...")
            time.sleep(5)
            
            # Navigate to newsstream
            print("Navigating to newsstream...")
            self.driver.get('https://subscriber.icis.com/news/newsstream')
            time.sleep(3)  # Wait for initial page load
            
            def check_newsstream_loaded():
                # Wait for newsstream page to load
                print("Checking if newsstream page loaded...")
                self._wait_for_element(By.ID, 'subMenu-navItem-user', timeout=10)
                return True
            
            # Try to verify newsstream page with retries
            self._retry_with_timeout(check_newsstream_loaded)
            
            # Get cookies from selenium
            cookies = self.driver.get_cookies()
            cookie_dict = {cookie['name']: cookie['value'] for cookie in cookies}
            cookie_string = '; '.join([f"{name}={value}" for name, value in cookie_dict.items()])
            
            # Set headers for future requests
            self.headers = {
                'Cookie': cookie_string,
                'Content-Type': 'application/json',
                'Accept': 'application/json',
            }
        except Exception as e:
            self.close()
            raise e
    
    def fetch_articles(self, after: Optional[str] = None) -> NewsResponse:
        """Fetch articles with optional pagination cursor"""
        response = requests.post(
            'https://subscriber.icis.com/api/news/v1/graphql',
            json=create_query(after),
            headers=self.headers
        )
        return NewsResponse(response.json())
    
    def close(self):
        """Logout and close the browser session"""
        if self.driver:
            try:
                print("Starting logout process...")
                # Navigate to newsstream page if not already there
                if 'newsstream' not in self.driver.current_url:
                    print("Navigating back to newsstream...")
                    self.driver.get('https://subscriber.icis.com/news/newsstream')
                    self._wait_for_element(By.ID, 'subMenu-navItem-user', timeout=30)
                
                # Wait for and click user menu
                print("Opening user menu...")
                user_menu = self._wait_for_element(By.ID, 'subMenu-navItem-user', 'clickable', timeout=30)
                user_menu.click()
                time.sleep(1)  # Wait for menu animation
                
                # Wait for and click logout button
                print("Clicking logout...")
                logout_button = self._wait_for_element(By.ID, 'subMenu-navItem-user-Logout', 'clickable', timeout=30)
                logout_button.find_element(By.TAG_NAME, 'button').click()
                
                # Wait for logout to complete
                print("Waiting for logout to complete...")
                time.sleep(5)
            except Exception as e:
                print(f"Warning: Error during logout: {e}")
                if isinstance(e, TimeoutException):
                    print("Timeout during logout - this is expected sometimes")
            finally:
                print("Closing browser...")
                self.driver.quit()

def main(max_pages: Optional[int] = None):
    import threading
    from contextlib import contextmanager
    
    @contextmanager
    def timeout(seconds):
        timer = threading.Timer(seconds, lambda: threading.current_thread().raise_exception(TimeoutException("Operation timed out")))
        timer.start()
        try:
            yield
        finally:
            timer.cancel()
    
    def _thread_raise(self, exc):
        import ctypes
        import inspect
        tid = ctypes.c_long(self.ident)
        exc = ctypes.py_object(exc)
        res = ctypes.pythonapi.PyThreadState_SetAsyncExc(tid, exc)
        if res == 0:
            raise ValueError("Invalid thread id")
        elif res != 1:
            ctypes.pythonapi.PyThreadState_SetAsyncExc(tid, None)
            raise SystemError("PyThreadState_SetAsyncExc failed")
    
    # Add the raise_exception method to Thread class
    threading.Thread.raise_exception = _thread_raise
    
    client = None
    try:
        # Set a 3-minute timeout for the entire operation
        with timeout(180):
            client = NewsStreamClient()
            
            # Initialize list to store all articles
            all_articles = []
            cursor = None
            page = 1
            
            while True:
                print(f"\nFetching page {page}...")
                response = client.fetch_articles(cursor)
                
                # Add articles to our collection
                articles_this_page = []
                for article in response.articles:
                    article_data = {
                        'headline': article.headline,
                        'published_datetime': article.published_datetime.isoformat(),
                        'snippet': article.snippet,
                        'url': article.url,
                        'article_id': article.article_id
                    }
                    articles_this_page.append(article_data)
                    print(f"\nHeadline: {article.headline}")
                    print(f"Published: {article.published_datetime}")
                    print(f"Snippet: {article.snippet}")
                
                all_articles.extend(articles_this_page)
                print(f"Found {len(articles_this_page)} articles (Total: {len(all_articles)})")
                
                if not response.has_next_page:
                    print("\nNo more articles available.")
                    break
                
                if max_pages and page >= max_pages:
                    print(f"\nReached maximum number of pages ({max_pages})")
                    break
                
                cursor = response.next_cursor
                page += 1
                
                # # Optional: ask user if they want to continue
                # if input("\nFetch next page? (y/n): ").lower() != 'y':
                #     break
            
            # Save all articles to JSON file
            output_file = 'news.json'
            print(f"\nSaving {len(all_articles)} articles to {output_file}...")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'articles': all_articles,
                    'total_articles': len(all_articles),
                    'pages_fetched': page,
                    'timestamp': datetime.datetime.now().isoformat()
                }, f, indent=2, ensure_ascii=False)
            print("Save complete!")
    
    except TimeoutException:
        print("\nOperation timed out after 3 minutes. Closing browser...")
    except KeyboardInterrupt:
        print("\nOperation cancelled by user. Closing browser...")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Closing browser...")
    finally:
        if client:
            try:
                client.close()
            except Exception as e:
                print(f"Error during cleanup: {e}")

if __name__ == '__main__':
    # Change this number to set the maximum number of pages to fetch
    max_pages = 3  # For example, fetch up to 3 pages
    main(max_pages)