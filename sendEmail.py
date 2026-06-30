import smtplib
from email.mime.text import MIMEText

EMAIL = "aryabhingarde9@gmail.com"
APP_PASSWORD = "bblv mipy qsqy zevo".replace(" ", "")

TO_EMAIL = "aryabhingarde38@gmail.com"

# Create the email
msg = MIMEText("""
Hello,

This is my first email sent from Python using Gmail SMTP.

Everything is working perfectly! 🎉

Regards,
Arya
""")

msg["Subject"] = "Python SMTP Test"
msg["From"] = EMAIL
msg["To"] = TO_EMAIL

try:
    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.ehlo()
    server.starttls()
    server.ehlo()

    server.login(EMAIL, APP_PASSWORD)

    server.send_message(msg)

    server.quit()

    print("✅ Email sent successfully!")

except Exception as e:
    print(e)