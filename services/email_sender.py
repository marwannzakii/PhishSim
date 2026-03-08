import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from models.models import db, EventLog
from datetime import datetime
from config import Config


def send_campaign_emails(campaign):
    """Send phishing emails to all targets in a campaign."""
    
    if not campaign.email_template:
        return False, 'No email template assigned.'
    
    if not campaign.campaign_targets:
        return False, 'No targets in campaign.'
    
    template = campaign.email_template
    base_url = Config.BASE_URL
    sent_count = 0
    errors = []
    
    try:
        # Connect to SMTP
        if campaign.smtp_port == 465:
            server = smtplib.SMTP_SSL(campaign.smtp_host, campaign.smtp_port, timeout=30)
        else:
            server = smtplib.SMTP(campaign.smtp_host, campaign.smtp_port, timeout=30)
            server.starttls()
        
        if campaign.smtp_username and campaign.smtp_password:
            server.login(campaign.smtp_username, campaign.smtp_password)
        
        for ct in campaign.campaign_targets:
            try:
                target = ct.target
                
                # Personalize the email content
                html_content = template.html_content
                html_content = html_content.replace('{{first_name}}', target.first_name or '')
                html_content = html_content.replace('{{last_name}}', target.last_name or '')
                html_content = html_content.replace('{{email}}', target.email or '')
                html_content = html_content.replace('{{phishing_url}}', f'{base_url}/track/click/{ct.tracking_id}')
                
                # Inject tracking pixel
                tracking_pixel = f'<img src="{base_url}/track/open/{ct.tracking_id}" width="1" height="1" style="display:none;" />'
                if '</body>' in html_content:
                    html_content = html_content.replace('</body>', f'{tracking_pixel}</body>')
                else:
                    html_content += tracking_pixel
                
                # Build email
                msg = MIMEMultipart('alternative')
                msg['Subject'] = template.subject.replace('{{first_name}}', target.first_name or '').replace('{{last_name}}', target.last_name or '')
                msg['From'] = f'{campaign.from_name} <{campaign.from_email}>' if campaign.from_name else campaign.from_email
                msg['To'] = target.email
                
                if template.text_content:
                    text_content = template.text_content
                    text_content = text_content.replace('{{first_name}}', target.first_name or '')
                    text_content = text_content.replace('{{last_name}}', target.last_name or '')
                    text_content = text_content.replace('{{email}}', target.email or '')
                    text_content = text_content.replace('{{phishing_url}}', f'{base_url}/track/click/{ct.tracking_id}')
                    msg.attach(MIMEText(text_content, 'plain'))
                
                msg.attach(MIMEText(html_content, 'html'))
                
                # Send
                server.sendmail(campaign.from_email, target.email, msg.as_string())
                
                # Record
                ct.email_sent_at = datetime.utcnow()
                event = EventLog(
                    campaign_target_id=ct.id,
                    event_type='email_sent',
                    details=f'Email sent to {target.email}'
                )
                db.session.add(event)
                sent_count += 1
                
            except Exception as e:
                errors.append(f'{target.email}: {str(e)}')
        
        server.quit()
        db.session.commit()
        
        msg = f'{sent_count} emails sent successfully.'
        if errors:
            msg += f' {len(errors)} failed: {"; ".join(errors)}'
        return True, msg
        
    except Exception as e:
        return False, f'SMTP error: {str(e)}'
