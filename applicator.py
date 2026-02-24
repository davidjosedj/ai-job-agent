from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
import time
import os

class JobApplicator:
    def __init__(self, driver, linkedin_email, linkedin_password):
        self.driver = driver
        self.linkedin_email = linkedin_email
        self.linkedin_password = linkedin_password
        self.linkedin_logged_in = False
    
    def login_linkedin(self):
        """Login to LinkedIn"""
        if self.linkedin_logged_in:
            return True
        
        try:
            print("   🔐 Logging into LinkedIn...")
            self.driver.get("https://www.linkedin.com/login")
            time.sleep(3)
            
            # Enter email
            email_field = self.driver.find_element(By.ID, "username")
            email_field.send_keys(self.linkedin_email)
            
            # Enter password
            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.linkedin_password)
            
            # Click login
            password_field.send_keys(Keys.RETURN)
            time.sleep(5)
            
            # Check if login successful
            if "feed" in self.driver.current_url or "mynetwork" in self.driver.current_url:
                self.linkedin_logged_in = True
                print("   ✅ LinkedIn login successful")
                return True
            else:
                print("   ❌ LinkedIn login failed - may need verification")
                return False
        
        except Exception as e:
            print(f"   ❌ LinkedIn login error: {e}")
            return False
    
    def apply_to_linkedin_job(self, job_url, profile, cover_letter):
        """Apply to a LinkedIn job"""
        try:
            if not self.linkedin_logged_in:
                if not self.login_linkedin():
                    return False, "LinkedIn login failed"
            
            self.driver.get(job_url)
            time.sleep(3)
            
            # Click Easy Apply button
            try:
                easy_apply_btn = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button.jobs-apply-button"))
                )
                easy_apply_btn.click()
                time.sleep(2)
            except:
                return False, "Easy Apply button not found"
            
            # Fill application form
            max_steps = 5
            for step in range(max_steps):
                try:
                    # Fill phone number if asked
                    try:
                        phone_field = self.driver.find_element(By.CSS_SELECTOR, "input[type='tel']")
                        phone_field.clear()
                        phone_field.send_keys(profile['phone'])
                    except:
                        pass
                    
                    # Upload resume if asked
                    try:
                        upload_btn = self.driver.find_element(By.CSS_SELECTOR, "input[type='file']")
                        resume_path = os.path.abspath(profile['resume_path'])
                        upload_btn.send_keys(resume_path)
                        time.sleep(2)
                    except:
                        pass
                    
                    # Fill cover letter if asked
                    try:
                        cover_letter_field = self.driver.find_element(By.CSS_SELECTOR, "textarea")
                        cover_letter_field.clear()
                        cover_letter_field.send_keys(cover_letter)
                    except:
                        pass
                    
                    # Click Next or Submit
                    try:
                        next_btn = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Continue to next step']")
                        next_btn.click()
                        time.sleep(2)
                    except:
                        try:
                            submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label='Submit application']")
                            submit_btn.click()
                            time.sleep(3)
                            return True, "Application submitted successfully"
                        except:
                            break
                
                except Exception as e:
                    continue
            
            return False, "Could not complete application form"
        
        except Exception as e:
            return False, f"Application error: {str(e)}"
    
    def apply_to_indeed_job(self, job_url, profile, cover_letter):
        """Apply to an Indeed job (simplified - Indeed often requires external applications)"""
        try:
            self.driver.get(job_url)
            time.sleep(3)
            
            # Check if it's an Indeed Apply job
            try:
                apply_btn = self.driver.find_element(By.CSS_SELECTOR, "button.ia-IndeedApplyButton")
                apply_btn.click()
                time.sleep(2)
                
                # Fill basic info
                try:
                    name_field = self.driver.find_element(By.ID, "applicant.name")
                    name_field.send_keys(profile['name'])
                except:
                    pass
                
                try:
                    email_field = self.driver.find_element(By.ID, "applicant.email")
                    email_field.send_keys(profile['email'])
                except:
                    pass
                
                try:
                    phone_field = self.driver.find_element(By.ID, "applicant.phoneNumber")
                    phone_field.send_keys(profile['phone'])
                except:
                    pass
                
                # Upload resume
                try:
                    upload_btn = self.driver.find_element(By.CSS_SELECTOR, "input[type='file']")
                    resume_path = os.path.abspath(profile['resume_path'])
                    upload_btn.send_keys(resume_path)
                    time.sleep(2)
                except:
                    pass
                
                # Submit
                try:
                    submit_btn = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
                    submit_btn.click()
                    time.sleep(3)
                    return True, "Application submitted successfully"
                except:
                    return False, "Could not submit application"
            
            except:
                return False, "Not an Indeed Apply job - requires external application"
        
        except Exception as e:
            return False, f"Application error: {str(e)}"
    
    def apply_to_job(self, job, profile, cover_letter):
        """Apply to a job based on source"""
        source = job.get('source', 'Unknown')
        
        if source == 'LinkedIn':
            return self.apply_to_linkedin_job(job['url'], profile, cover_letter)
        elif source == 'Indeed':
            return self.apply_to_indeed_job(job['url'], profile, cover_letter)
        elif source == 'Naukri':
            return False, "Naukri auto-apply not yet implemented"
        else:
            return False, f"Unknown source: {source}"
