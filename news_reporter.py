import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, timedelta
from dotenv import load_dotenv
import schedule
import time
import requests
import pytz

# Load environment variables
load_dotenv()

# Configuration
EMAIL = os.getenv("EMAIL")
APP_PASSWORD = os.getenv("APP_PASSWORD")
TO_EMAIL = os.getenv("TO_EMAIL")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

def fetch_technology_news():
    """Fetch technology news from the past 2 days using NewsAPI.org"""
    try:
        # Calculate date range (past 2 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=2)
        
        # NewsAPI.org endpoint
        url = "https://newsapi.org/v2/everything"
        
        params = {
            'q': 'technology OR tech OR AI OR software OR hardware OR startup OR cybersecurity',
            'from': start_date.strftime('%Y-%m-%d'),
            'to': end_date.strftime('%Y-%m-%d'),
            'language': 'en',
            'sortBy': 'publishedAt',
            'pageSize': 15,
            'apiKey': NEWS_API_KEY
        }
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        data = response.json()
        
        if data['status'] != 'ok':
            print(f"NewsAPI error: {data.get('message', 'Unknown error')}")
            return None
        
        articles = data.get('articles', [])
        
        if not articles:
            print("No articles found")
            return None
        
        # Format articles for HTML
        formatted_news = ""
        for i, article in enumerate(articles, 1):
            title = article.get('title', 'No title')
            description = article.get('description', 'No description available')
            source = article.get('source', {}).get('name', 'Unknown')
            url = article.get('url', '#')
            published_at = article.get('publishedAt', '')
            
            # Format date
            if published_at:
                try:
                    pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                    pub_date_str = pub_date.strftime('%Y-%m-%d %H:%M')
                except:
                    pub_date_str = published_at
            else:
                pub_date_str = 'Unknown'
            
            formatted_news += f"""
            <div class="news-item">
                <h3>{i}. {title}</h3>
                <p>{description}</p>
                <p class="meta">
                    <span class="badge">Source: {source}</span>
                    <span class="badge">Published: {pub_date_str}</span>
                    <a href="{url}" style="color: #667eea; text-decoration: none;">Read more →</a>
                </p>
            </div>
            """
        
        return formatted_news
        
    except requests.exceptions.RequestException as e:
        print(f"Error fetching news from NewsAPI: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

def create_html_email(news_content):
    """Create HTML email with proper UI"""
    current_date = datetime.now().strftime("%B %d, %Y")
    
    html_template = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Tech News Report</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f4f4f4;
                margin: 0;
                padding: 20px;
                color: #333;
            }}
            .container {{
                max-width: 800px;
                margin: 0 auto;
                background-color: #ffffff;
                border-radius: 10px;
                overflow: hidden;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            .header h1 {{
                margin: 0;
                font-size: 28px;
                font-weight: 600;
            }}
            .header p {{
                margin: 10px 0 0 0;
                font-size: 14px;
                opacity: 0.9;
            }}
            .content {{
                padding: 30px;
            }}
            .news-item {{
                border-bottom: 1px solid #e0e0e0;
                padding: 20px 0;
            }}
            .news-item:last-child {{
                border-bottom: none;
            }}
            .news-item h3 {{
                color: #667eea;
                margin: 0 0 10px 0;
                font-size: 18px;
            }}
            .news-item p {{
                margin: 0 0 10px 0;
                line-height: 1.6;
                color: #555;
            }}
            .news-item .meta {{
                font-size: 12px;
                color: #888;
                font-style: italic;
            }}
            .footer {{
                background-color: #f8f9fa;
                padding: 20px;
                text-align: center;
                font-size: 12px;
                color: #666;
                border-top: 1px solid #e0e0e0;
            }}
            .badge {{
                display: inline-block;
                padding: 4px 8px;
                background-color: #667eea;
                color: white;
                border-radius: 4px;
                font-size: 11px;
                margin-right: 8px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚀 Technology News Report</h1>
                <p>Daily Tech Updates • {current_date}</p>
            </div>
            <div class="content">
                {news_content}
            </div>
            <div class="footer">
                <p>This email was automatically generated by AI News Reporter Agent</p>
                <p>For queries, contact: {EMAIL}</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html_template

def format_news_for_html(news_text):
    """Format the news content from OpenAI into HTML"""
    # Split by newlines and process
    lines = news_text.split('\n')
    html_content = ""
    
    current_item = ""
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        # Check if it's a headline (numbered or starts with -)
        if line[0].isdigit() and '.' in line[:5]:
            if current_item:
                html_content += current_item
            current_item = f'<div class="news-item"><h3>{line}</h3>'
        elif line.startswith('-') or line.startswith('•'):
            if current_item:
                html_content += current_item
            current_item = f'<div class="news-item"><h3>{line[1:].strip()}</h3>'
        elif line.lower().startswith(('source:', 'category:', 'summary:')):
            if 'summary:' in line.lower():
                current_item += f'<p>{line.replace("Summary:", "").replace("summary:", "").strip()}</p>'
            else:
                current_item += f'<p class="meta"><span class="badge">{line}</span></p>'
        else:
            if len(line) > 50:  # Likely a summary paragraph
                current_item += f'<p>{line}</p>'
    
    if current_item:
        html_content += current_item + '</div>'
    
    # If parsing failed, just wrap in paragraphs
    if not html_content:
        paragraphs = news_text.split('\n\n')
        for para in paragraphs:
            if para.strip():
                html_content += f'<div class="news-item"><p>{para.strip()}</p></div>'
    
    return html_content

def send_email(news_content):
    """Send email with news content using Gmail SMTP"""
    try:
        # Create HTML email (news_content is already formatted HTML from NewsAPI)
        html_email = create_html_email(news_content)
        
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"🚀 Tech News Report - {datetime.now().strftime('%B %d, %Y')}"
        msg['From'] = EMAIL
        msg['To'] = TO_EMAIL
        
        # Attach HTML content
        html_part = MIMEText(html_email, 'html')
        msg.attach(html_part)
        
        # Send email
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.ehlo()
        server.starttls()
        server.ehlo()
        
        server.login(EMAIL, APP_PASSWORD)
        
        server.send_message(msg)
        server.quit()
        
        print(f"✅ Email sent successfully to {TO_EMAIL} at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        return True
        
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False

def job():
    """Scheduled job to fetch and send news"""
    print(f"🔄 Starting news fetch job at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Fetch news
    news_content = fetch_technology_news()
    
    if news_content:
        # Send email
        send_email(news_content)
    else:
        print("❌ Failed to fetch news content")

def test_run():
    """Test function to run the job immediately for debugging"""
    print("🧪 Running test job immediately...")
    job()

def main():
    """Main function to run the scheduler"""
    import sys
    
    # Check if test mode is requested
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        test_run()
        return
    
    print("🚀 AI News Reporter Agent Started")
    print(f"📧 Target Email: {TO_EMAIL}")
    print(f"⏰ Scheduled for 14:13 daily (2:13 PM in 24-hour format)")
    print(f"🌍 Current system time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)
    
    # Get IST timezone for display
    ist = pytz.timezone('Asia/Kolkata')
    ist_time = datetime.now(ist).strftime('%Y-%m-%d %H:%M:%S')
    print(f"🌏 Current IST time: {ist_time}")
    
    # Schedule at 2:13 PM IST (14:13 in 24-hour format)
    # Note: schedule library uses 24-hour format
    # 02:13 = 2:13 AM, 14:13 = 2:13 PM
    schedule.every().day.at("14:13").do(job)
    
    print("⏳ Waiting for scheduled time...")
    print("💡 Tip: Run 'python news_reporter.py --test' to test immediately")
    print("⚠️  Note: Schedule uses system local time. If not in IST, adjust the time in code.")
    
    # Keep the script running
    while True:
        schedule.run_pending()
        time.sleep(60)  # Check every minute

if __name__ == "__main__":
    # Check for required environment variables
    if not all([EMAIL, APP_PASSWORD, TO_EMAIL, NEWS_API_KEY]):
        print("❌ Error: Missing required environment variables")
        print("Please ensure .env file contains: EMAIL, APP_PASSWORD, TO_EMAIL, NEWS_API_KEY")
        exit(1)
    
    # Run the main scheduler
    main()
