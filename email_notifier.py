import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

class EmailNotifier:
    def __init__(self, smtp_server, smtp_port, sender_email, sender_password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
    
    def send_application_confirmation(self, recipient_email, job, match_score, cover_letter):
        """Send email confirmation after successful application"""
        try:
            subject = f"✅ Application Submitted - {job['title']} at {job['company']}"
            
            body = f"""
Hi {job.get('applicant_name', 'Joseph')},

Your application has been successfully submitted!

🎯 JOB DETAILS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Position: {job['title']}
Company: {job['company']}
Location: {job['location']}
Source: 🌐 {job.get('source', 'Unknown')}
Match Score: {match_score}/100

📄 SUBMITTED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Resume: Uploaded
✅ Cover Letter: Generated & Submitted
✅ Application Form: Filled
✅ Status: Successfully Submitted

🔗 Job Link: {job['url']}

⏰ Applied on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}

📝 COVER LETTER USED
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
{cover_letter}

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Good luck! 🍀

Your AI Job Agent
Powered by Groq AI
"""
            
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            return True
        
        except Exception as e:
            print(f"   ❌ Email notification failed: {e}")
            return False
    
    def send_daily_summary(self, recipient_email, applications_today, failed_applications):
        """Send daily summary of all applications"""
        try:
            total = len(applications_today)
            failed = len(failed_applications)
            successful = total - failed
            
            subject = f"📊 Daily Job Application Summary - {successful} Applications Submitted"
            
            body = f"""
Hi Joseph,

Here's your daily job application summary:

📊 SUMMARY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ Successful Applications: {successful}
❌ Failed Applications: {failed}
📝 Total Attempts: {total}

✅ SUCCESSFUL APPLICATIONS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
            
            for i, app in enumerate(applications_today, 1):
                body += f"""
{i}. {app['title']} - {app['company']}
   📍 {app['location']} | 🌐 {app['source']} | ⭐ {app['match_score']}/100
   🔗 {app['url']}
"""
            
            if failed_applications:
                body += "\n\n❌ FAILED APPLICATIONS\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                for i, app in enumerate(failed_applications, 1):
                    body += f"{i}. {app['title']} - {app['company']} (Reason: {app['reason']})\n"
            
            body += f"""

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Date: {datetime.now().strftime('%B %d, %Y')}

Your AI Job Agent
"""
            
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            return True
        
        except Exception as e:
            print(f"   ❌ Daily summary email failed: {e}")
            return False
