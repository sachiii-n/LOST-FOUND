import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class NotificationSystem:
    def __init__(self, smtp_server="://gmail.com", port=587):
        self.server = smtp_server
        self.port = port
        # Note: In a real app, use .env for these (as per Page 3 of PDF)
        self.sender_email = "your-email@gmail.com" 
        self.password = "your-app-password" 

    def send_match_notification(self, receiver_email, item_name):
        """Sends an email when a potential match is found."""
        message = MIMEMultipart()
        message["From"] = self.sender_email
        message["To"] = receiver_email
        message["Subject"] = "Match Found! - Lost & Found Portal"

        body = f"Good news! A potential match for your lost item '{item_name}' has been found in our system. Please log in to check the details."
        message.attach(MIMEText(body, "plain"))

        try:
            with smtplib.SMTP(self.server, self.port) as server:
                server.starttls()
                server.login(self.sender_email, self.password)
                server.sendmail(self.sender_email, receiver_email, message.as_string())
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False
