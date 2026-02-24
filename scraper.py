from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
import time

class JobScraper:
    def __init__(self, linkedin_email=None, linkedin_password=None):
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        self.driver = webdriver.Chrome(options=chrome_options)
        self.linkedin_logged_in = False
        self.linkedin_email = linkedin_email
        self.linkedin_password = linkedin_password
    
    def scrape_linkedin(self, job_title, location, max_jobs=10):
        """Scrape LinkedIn jobs with updated selectors"""
        jobs = []
        
        # Login to LinkedIn if not already logged in
        if not self.linkedin_logged_in and self.linkedin_email and self.linkedin_password:
            try:
                self.driver.get("https://www.linkedin.com/login")
                time.sleep(2)
                
                email_field = self.driver.find_element(By.ID, "username")
                email_field.send_keys(self.linkedin_email)
                
                password_field = self.driver.find_element(By.ID, "password")
                password_field.send_keys(self.linkedin_password)
                
                login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                login_button.click()
                time.sleep(4)
                
                self.linkedin_logged_in = True
                print("LinkedIn login successful")
            except Exception as e:
                print(f"LinkedIn login failed: {e}")
                return []
        
        search_url = f"https://www.linkedin.com/jobs/search/?keywords={job_title.replace(' ', '%20')}&location={location.replace(' ', '%20')}"
        
        try:
            self.driver.get(search_url)
            time.sleep(4)
            
            # Scroll to load more jobs
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            # Try multiple selectors for job cards
            job_cards = []
            selectors = [
                "li.jobs-search-results__list-item",
                "div.job-search-card",
                "div.base-card",
                "li.result-card"
            ]
            
            for selector in selectors:
                try:
                    job_cards = self.driver.find_elements(By.CSS_SELECTOR, selector)[:max_jobs]
                    if job_cards:
                        break
                except:
                    continue
            
            for card in job_cards:
                try:
                    # Try multiple ways to extract title
                    title = ""
                    try:
                        title = card.find_element(By.CSS_SELECTOR, "h3.base-search-card__title").text
                    except:
                        try:
                            title = card.find_element(By.CSS_SELECTOR, "a.job-card-list__title").text
                        except:
                            try:
                                title = card.find_element(By.CSS_SELECTOR, "span.job-card-container__primary-description").text
                            except:
                                title = "Job Title Not Found"
                    
                    # Try multiple ways to extract company
                    company = ""
                    try:
                        company = card.find_element(By.CSS_SELECTOR, "h4.base-search-card__subtitle").text
                    except:
                        try:
                            company = card.find_element(By.CSS_SELECTOR, "a.job-card-container__company-name").text
                        except:
                            company = "Company Not Found"
                    
                    # Try to extract location
                    loc = location
                    try:
                        loc = card.find_element(By.CSS_SELECTOR, "span.job-search-card__location").text
                    except:
                        pass
                    
                    # Try to extract URL
                    url = ""
                    try:
                        url = card.find_element(By.TAG_NAME, "a").get_attribute("href")
                    except:
                        url = search_url
                    
                    # Create description from available info
                    description = f"{title} at {company} in {loc}. Required skills: {job_title}"
                    
                    if title and title != "Job Title Not Found":
                        jobs.append({
                            "title": title.strip(),
                            "company": company.strip(),
                            "location": loc,
                            "description": description,
                            "url": url,
                            "source": "LinkedIn"
                        })
                except Exception as e:
                    continue
            
            return jobs
        
        except Exception as e:
            print(f"Error scraping LinkedIn: {e}")
            return []
    
    def scrape_indeed(self, job_title, location, max_jobs=10):
        """Scrape Indeed jobs with updated selectors"""
        jobs = []
        search_url = f"https://in.indeed.com/jobs?q={job_title.replace(' ', '+')}&l={location.replace(' ', '+')}"
        
        try:
            self.driver.get(search_url)
            time.sleep(4)
            
            # Try multiple selectors
            job_cards = []
            selectors = [
                "div.job_seen_beacon",
                "div.jobsearch-SerpJobCard",
                "td.resultContent",
                "div.slider_container div.job_seen_beacon"
            ]
            
            for selector in selectors:
                try:
                    job_cards = self.driver.find_elements(By.CSS_SELECTOR, selector)[:max_jobs]
                    if job_cards:
                        break
                except:
                    continue
            
            for card in job_cards:
                try:
                    # Extract title
                    title = ""
                    try:
                        title = card.find_element(By.CSS_SELECTOR, "h2.jobTitle span").text
                    except:
                        try:
                            title = card.find_element(By.CSS_SELECTOR, "a.jcs-JobTitle").text
                        except:
                            try:
                                title = card.find_element(By.CSS_SELECTOR, "h2 a span").text
                            except:
                                title = "Job Title Not Found"
                    
                    # Extract company
                    company = ""
                    try:
                        company = card.find_element(By.CSS_SELECTOR, "span.companyName").text
                    except:
                        try:
                            company = card.find_element(By.CSS_SELECTOR, "span[data-testid='company-name']").text
                        except:
                            company = "Company Not Found"
                    
                    # Extract location
                    loc = location
                    try:
                        loc = card.find_element(By.CSS_SELECTOR, "div.companyLocation").text
                    except:
                        pass
                    
                    # Extract URL
                    url = ""
                    try:
                        url = card.find_element(By.CSS_SELECTOR, "h2.jobTitle a").get_attribute("href")
                    except:
                        url = search_url
                    
                    # Extract snippet/description
                    snippet = ""
                    try:
                        snippet = card.find_element(By.CSS_SELECTOR, "div.job-snippet").text
                    except:
                        snippet = f"Looking for {job_title}"
                    
                    description = f"{title} at {company} in {loc}. {snippet}"
                    
                    if title and title != "Job Title Not Found":
                        jobs.append({
                            "title": title.strip(),
                            "company": company.strip(),
                            "location": loc,
                            "description": description,
                            "url": url,
                            "source": "Indeed"
                        })
                except Exception as e:
                    continue
            
            return jobs
        
        except Exception as e:
            print(f"Error scraping Indeed: {e}")
            return []
    
    def scrape_naukri(self, job_title, location, max_jobs=10):
        """Scrape Naukri.com jobs"""
        jobs = []
        search_url = f"https://www.naukri.com/{job_title.replace(' ', '-')}-jobs-in-{location.replace(' ', '-')}"
        
        try:
            self.driver.get(search_url)
            time.sleep(4)
            
            # Scroll to load jobs
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
            # Try multiple selectors
            job_cards = []
            selectors = [
                "article.jobTuple",
                "div.srp-jobtuple-wrapper",
                "div.jobTuple"
            ]
            
            for selector in selectors:
                try:
                    job_cards = self.driver.find_elements(By.CSS_SELECTOR, selector)[:max_jobs]
                    if job_cards:
                        break
                except:
                    continue
            
            for card in job_cards:
                try:
                    # Extract title
                    title = ""
                    try:
                        title = card.find_element(By.CSS_SELECTOR, "a.title").text
                    except:
                        try:
                            title = card.find_element(By.CSS_SELECTOR, ".jobTuple-title").text
                        except:
                            title = "Job Title Not Found"
                    
                    # Extract company
                    company = ""
                    try:
                        company = card.find_element(By.CSS_SELECTOR, "a.subTitle").text
                    except:
                        try:
                            company = card.find_element(By.CSS_SELECTOR, ".companyInfo").text
                        except:
                            company = "Company Not Found"
                    
                    # Extract location
                    loc = location
                    try:
                        loc = card.find_element(By.CSS_SELECTOR, ".location").text
                    except:
                        pass
                    
                    # Extract URL
                    url = ""
                    try:
                        url = card.find_element(By.CSS_SELECTOR, "a.title").get_attribute("href")
                    except:
                        url = search_url
                    
                    # Extract description
                    snippet = ""
                    try:
                        snippet = card.find_element(By.CSS_SELECTOR, ".job-description").text
                    except:
                        snippet = f"Looking for {job_title}"
                    
                    description = f"{title} at {company} in {loc}. {snippet}"
                    
                    if title and title != "Job Title Not Found":
                        jobs.append({
                            "title": title.strip(),
                            "company": company.strip(),
                            "location": loc,
                            "description": description,
                            "url": url,
                            "source": "Naukri"
                        })
                except Exception as e:
                    continue
            
            return jobs
        
        except Exception as e:
            print(f"Error scraping Naukri: {e}")
            return []
    
    def close(self):
        self.driver.quit()
