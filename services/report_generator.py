import csv
import io
from models.models import Campaign, CampaignTarget


def export_campaign_csv(campaign):
    """Export campaign results as CSV."""
    output = io.StringIO()
    writer = csv.writer(output)
    
    writer.writerow([
        'Email', 'First Name', 'Last Name',
        'Email Sent', 'Email Opened', 'Link Clicked', 'Credentials Submitted',
        'Submitted Username', 'Submitted Password',
        'IP Address', 'User Agent'
    ])
    
    for ct in campaign.campaign_targets:
        # Get the latest credential if any
        cred = ct.credentials[-1] if ct.credentials else None
        
        writer.writerow([
            ct.target.email,
            ct.target.first_name,
            ct.target.last_name,
            ct.email_sent_at.strftime('%Y-%m-%d %H:%M:%S') if ct.email_sent_at else '',
            ct.email_opened_at.strftime('%Y-%m-%d %H:%M:%S') if ct.email_opened_at else '',
            ct.link_clicked_at.strftime('%Y-%m-%d %H:%M:%S') if ct.link_clicked_at else '',
            ct.credentials_submitted_at.strftime('%Y-%m-%d %H:%M:%S') if ct.credentials_submitted_at else '',
            cred.username if cred else '',
            cred.password if cred else '',
            cred.ip_address if cred else '',
            cred.user_agent if cred else ''
        ])
    
    return output.getvalue()
