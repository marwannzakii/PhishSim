from flask import Blueprint, request, send_file, render_template
from models.models import db, CampaignTarget, CapturedCredential, EventLog
from datetime import datetime
import io

tracking_bp = Blueprint('tracking', __name__)

# 1x1 transparent GIF pixel
TRACKING_PIXEL = (
    b'\x47\x49\x46\x38\x39\x61\x01\x00\x01\x00\x80\x00\x00'
    b'\xff\xff\xff\x00\x00\x00\x21\xf9\x04\x00\x00\x00\x00'
    b'\x00\x2c\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02'
    b'\x44\x01\x00\x3b'
)


@tracking_bp.route('/track/open/<tracking_id>')
def track_open(tracking_id):
    """Track email opens via invisible tracking pixel."""
    ct = CampaignTarget.query.filter_by(tracking_id=tracking_id).first()
    
    if ct and not ct.email_opened_at:
        ct.email_opened_at = datetime.utcnow()
        
        event = EventLog(
            campaign_target_id=ct.id,
            event_type='email_opened',
            details=f'IP: {request.remote_addr}, UA: {request.user_agent.string}'
        )
        db.session.add(event)
        db.session.commit()
    
    return send_file(
        io.BytesIO(TRACKING_PIXEL),
        mimetype='image/gif',
        download_name='pixel.gif'
    )


@tracking_bp.route('/track/click/<tracking_id>')
def track_click(tracking_id):
    """Track link clicks and serve the landing page."""
    ct = CampaignTarget.query.filter_by(tracking_id=tracking_id).first()
    
    if not ct:
        return 'Page not found', 404
    
    if not ct.link_clicked_at:
        ct.link_clicked_at = datetime.utcnow()
        
        event = EventLog(
            campaign_target_id=ct.id,
            event_type='link_clicked',
            details=f'IP: {request.remote_addr}, UA: {request.user_agent.string}'
        )
        db.session.add(event)
        db.session.commit()
    
    # Serve the landing page
    campaign = ct.campaign
    if campaign.landing_page:
        html = campaign.landing_page.html_content
        # Inject the form action to point to our credential capture endpoint
        html = html.replace('{{submit_url}}', f'/track/submit/{tracking_id}')
        return html
    
    return 'Page not found', 404


@tracking_bp.route('/track/submit/<tracking_id>', methods=['POST'])
def track_submit(tracking_id):
    """Capture submitted credentials and show awareness page."""
    ct = CampaignTarget.query.filter_by(tracking_id=tracking_id).first()
    
    if not ct:
        return 'Page not found', 404
    
    if not ct.credentials_submitted_at:
        ct.credentials_submitted_at = datetime.utcnow()
    
    # Capture credentials
    credential = CapturedCredential(
        campaign_target_id=ct.id,
        username=request.form.get('username', request.form.get('email', '')),
        password=request.form.get('password', ''),
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string
    )
    db.session.add(credential)
    
    event = EventLog(
        campaign_target_id=ct.id,
        event_type='credentials_submitted',
        details=f'IP: {request.remote_addr}, UA: {request.user_agent.string}'
    )
    db.session.add(event)
    db.session.commit()
    
    # Check if landing page has a redirect URL
    campaign = ct.campaign
    if campaign.landing_page and campaign.landing_page.redirect_url:
        from flask import redirect
        return redirect(campaign.landing_page.redirect_url)
    
    # Show awareness page
    return render_template('awareness.html')
