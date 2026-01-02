import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.sender_email = os.getenv('EMAIL_USER')
        self.sender_password = os.getenv('EMAIL_PASSWORD')
        
    def send_aqi_alert(self, to_email, city_name, current_aqi, threshold_aqi):
        """Send AQI alert email"""
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = f"AQI Predictor <{self.sender_email}>"
            msg['To'] = to_email
            msg['Subject'] = f"🚨 AQI Alert for {city_name} - {current_aqi} AQI"
            
            # Email body
            body = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .alert {{ color: #d63031; font-weight: bold; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background-color: #ff7675; color: white; padding: 15px; text-align: center; }}
                    .content {{ padding: 20px; background-color: #f9f9f9; }}
                    .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h2>🚨 AIR QUALITY ALERT</h2>
                    </div>
                    <div class="content">
                        <p>Hello,</p>
                        <p>The Air Quality Index (AQI) in <strong>{city_name}</strong> has exceeded your alert threshold.</p>
                        
                        <div style="background-color: #ffeaa7; padding: 15px; border-radius: 5px; margin: 20px 0;">
                            <h3>📊 Current Status:</h3>
                            <p><strong>Current AQI:</strong> <span class="alert">{current_aqi}</span></p>
                            <p><strong>Your Threshold:</strong> {threshold_aqi}</p>
                            <p><strong>Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                        </div>
                        
                        <h3>🛡️ Health Recommendations:</h3>
                        <ul>
                            <li>Avoid outdoor activities</li>
                            <li>Close windows and doors</li>
                            <li>Use air purifiers indoors</li>
                            <li>Wear N95 mask if going outside</li>
                        </ul>
                        
                        <p>Stay safe and monitor air quality regularly.</p>
                    </div>
                    <div class="footer">
                        <p>This is an automated alert from AQI Predictor System.</p>
                        <p>To change alert settings, visit our website.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            # Connect to SMTP server and send
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            print(f"Alert email sent to {to_email}")
            return True
            
        except Exception as e:
            print(f"Error sending email: {e}")
            return False
    
    def send_welcome_email(self, to_email, name):
        """Send welcome email after subscription"""
        try:
            msg = MIMEMultipart()
            msg['From'] = f"AQI Predictor <{self.sender_email}>"
            msg['To'] = to_email
            msg['Subject'] = "✅ Subscribed to AQI Alerts"
            
            body = f"""
            <html>
            <body>
                <h2>Welcome to AQI Predictor Alerts!</h2>
                <p>Hi {name},</p>
                <p>You have successfully subscribed to air quality alerts.</p>
                <p>We'll notify you when the AQI exceeds your set threshold.</p>
                <br>
                <p>Stay informed, stay safe!</p>
                <p><strong>AQI Predictor Team</strong></p>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(body, 'html'))
            
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)
            server.quit()
            
            return True
            
        except Exception as e:
            print(f"Error sending welcome email: {e}")
            return False