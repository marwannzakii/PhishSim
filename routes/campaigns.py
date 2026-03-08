from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify, Response
from flask_login import login_required
from models.models import db, Campaign, EmailTemplate, LandingPage, TargetGroup, CampaignTarget, Target
from services.email_sender import send_campaign_emails
from services.report_generator import export_campaign_csv
from datetime import datetime

campaigns_bp = Blueprint('campaigns', __name__)


@campaigns_bp.route('/')
@login_required
def dashboard():
    campaigns = Campaign.query.order_by(Campaign.created_at.desc()).all()
    
    total_campaigns = len(campaigns)
    active_campaigns = sum(1 for c in campaigns if c.status == 'active')
    total_sent = 0
    total_opened = 0
    total_clicked = 0
    total_submitted = 0
    
    for c in campaigns:
        stats = c.stats
        total_sent += stats['sent']
        total_opened += stats['opened']
        total_clicked += stats['clicked']
        total_submitted += stats['submitted']
    
    return render_template('dashboard.html',
                           campaigns=campaigns,
                           total_campaigns=total_campaigns,
                           active_campaigns=active_campaigns,
                           total_sent=total_sent,
                           total_opened=total_opened,
                           total_clicked=total_clicked,
                           total_submitted=total_submitted)


@campaigns_bp.route('/campaigns')
@login_required
def list_campaigns():
    campaigns = Campaign.query.order_by(Campaign.created_at.desc()).all()
    return render_template('campaigns/list.html', campaigns=campaigns)


@campaigns_bp.route('/campaigns/create', methods=['GET', 'POST'])
@login_required
def create_campaign():
    if request.method == 'POST':
        campaign = Campaign(
            name=request.form.get('name', 'Untitled Campaign'),
            smtp_host=request.form.get('smtp_host', 'smtp.gmail.com'),
            smtp_port=int(request.form.get('smtp_port', 587)),
            smtp_username=request.form.get('smtp_username', ''),
            smtp_password=request.form.get('smtp_password', ''),
            from_email=request.form.get('from_email', ''),
            from_name=request.form.get('from_name', ''),
            email_template_id=int(request.form.get('email_template_id')) if request.form.get('email_template_id') else None,
            landing_page_id=int(request.form.get('landing_page_id')) if request.form.get('landing_page_id') else None,
            target_group_id=int(request.form.get('target_group_id')) if request.form.get('target_group_id') else None,
            status='draft'
        )
        db.session.add(campaign)
        db.session.commit()
        
        # Create campaign targets from the group
        if campaign.target_group_id:
            group = TargetGroup.query.get(campaign.target_group_id)
            if group:
                for target in group.targets:
                    ct = CampaignTarget(campaign_id=campaign.id, target_id=target.id)
                    db.session.add(ct)
                db.session.commit()
        
        flash(f'Campaign "{campaign.name}" created successfully!', 'success')
        return redirect(url_for('campaigns.view_campaign', campaign_id=campaign.id))
    
    templates = EmailTemplate.query.all()
    landing_pages = LandingPage.query.all()
    groups = TargetGroup.query.all()
    return render_template('campaigns/create.html',
                           templates=templates,
                           landing_pages=landing_pages,
                           groups=groups)


@campaigns_bp.route('/campaigns/<int:campaign_id>')
@login_required
def view_campaign(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    return render_template('campaigns/results.html', campaign=campaign)


@campaigns_bp.route('/campaigns/<int:campaign_id>/launch', methods=['POST'])
@login_required
def launch_campaign(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    
    if not campaign.email_template_id:
        flash('Please assign an email template before launching.', 'danger')
        return redirect(url_for('campaigns.view_campaign', campaign_id=campaign_id))
    
    if not campaign.landing_page_id:
        flash('Please assign a landing page before launching.', 'danger')
        return redirect(url_for('campaigns.view_campaign', campaign_id=campaign_id))
    
    if not campaign.campaign_targets:
        flash('No targets assigned to this campaign.', 'danger')
        return redirect(url_for('campaigns.view_campaign', campaign_id=campaign_id))
    
    # Launch the campaign
    success, message = send_campaign_emails(campaign)
    
    if success:
        campaign.status = 'active'
        campaign.launched_at = datetime.utcnow()
        db.session.commit()
        flash(f'Campaign launched! {message}', 'success')
    else:
        flash(f'Failed to launch campaign: {message}', 'danger')
    
    return redirect(url_for('campaigns.view_campaign', campaign_id=campaign_id))


@campaigns_bp.route('/campaigns/<int:campaign_id>/complete', methods=['POST'])
@login_required
def complete_campaign(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    campaign.status = 'completed'
    campaign.completed_at = datetime.utcnow()
    db.session.commit()
    flash('Campaign marked as completed.', 'info')
    return redirect(url_for('campaigns.view_campaign', campaign_id=campaign_id))


@campaigns_bp.route('/campaigns/<int:campaign_id>/delete', methods=['POST'])
@login_required
def delete_campaign(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    db.session.delete(campaign)
    db.session.commit()
    flash('Campaign deleted.', 'info')
    return redirect(url_for('campaigns.list_campaigns'))


@campaigns_bp.route('/api/campaigns/<int:campaign_id>/stats')
@login_required
def campaign_stats_api(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    stats = campaign.stats
    
    events = []
    for ct in campaign.campaign_targets:
        for event in ct.events:
            events.append({
                'type': event.event_type,
                'timestamp': event.timestamp.isoformat(),
                'target': ct.target.email,
                'details': event.details
            })
    
    events.sort(key=lambda x: x['timestamp'])
    
    return jsonify({
        'stats': stats,
        'events': events,
        'targets': [{
            'email': ct.target.email,
            'first_name': ct.target.first_name,
            'last_name': ct.target.last_name,
            'email_sent': ct.email_sent_at.isoformat() if ct.email_sent_at else None,
            'email_opened': ct.email_opened_at.isoformat() if ct.email_opened_at else None,
            'link_clicked': ct.link_clicked_at.isoformat() if ct.link_clicked_at else None,
            'credentials_submitted': ct.credentials_submitted_at.isoformat() if ct.credentials_submitted_at else None
        } for ct in campaign.campaign_targets]
    })


@campaigns_bp.route('/campaigns/<int:campaign_id>/export-csv')
@login_required
def export_csv(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    csv_data = export_campaign_csv(campaign)
    
    return Response(
        csv_data,
        mimetype='text/csv',
        headers={'Content-Disposition': f'attachment; filename={campaign.name.replace(" ", "_")}_results.csv'}
    )
