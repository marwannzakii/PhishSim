from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import uuid

db = SQLAlchemy()


class User(UserMixin, db.Model):
    """Admin user for the dashboard."""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Campaign(db.Model):
    """A phishing simulation campaign."""
    __tablename__ = 'campaigns'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), default='draft')  # draft, active, completed, paused
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    launched_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    
    # SMTP Configuration
    smtp_host = db.Column(db.String(200), default='smtp.gmail.com')
    smtp_port = db.Column(db.Integer, default=587)
    smtp_username = db.Column(db.String(200), nullable=True)
    smtp_password = db.Column(db.String(200), nullable=True)
    from_email = db.Column(db.String(200), nullable=True)
    from_name = db.Column(db.String(200), nullable=True)
    
    # Foreign keys
    email_template_id = db.Column(db.Integer, db.ForeignKey('email_templates.id'), nullable=True)
    landing_page_id = db.Column(db.Integer, db.ForeignKey('landing_pages.id'), nullable=True)
    target_group_id = db.Column(db.Integer, db.ForeignKey('target_groups.id'), nullable=True)
    
    # Relationships
    email_template = db.relationship('EmailTemplate', backref='campaigns')
    landing_page = db.relationship('LandingPage', backref='campaigns')
    target_group = db.relationship('TargetGroup', backref='campaigns')
    campaign_targets = db.relationship('CampaignTarget', backref='campaign', cascade='all, delete-orphan')
    
    @property
    def stats(self):
        targets = self.campaign_targets
        total = len(targets)
        sent = sum(1 for t in targets if t.email_sent_at)
        opened = sum(1 for t in targets if t.email_opened_at)
        clicked = sum(1 for t in targets if t.link_clicked_at)
        submitted = sum(1 for t in targets if t.credentials_submitted_at)
        return {
            'total': total,
            'sent': sent,
            'opened': opened,
            'clicked': clicked,
            'submitted': submitted
        }


class EmailTemplate(db.Model):
    """Phishing email template."""
    __tablename__ = 'email_templates'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(500), nullable=False)
    html_content = db.Column(db.Text, nullable=False)
    text_content = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class LandingPage(db.Model):
    """Phishing landing page (fake login, etc.)."""
    __tablename__ = 'landing_pages'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    html_content = db.Column(db.Text, nullable=False)
    capture_credentials = db.Column(db.Boolean, default=True)
    redirect_url = db.Column(db.String(500), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class TargetGroup(db.Model):
    """Group of phishing targets."""
    __tablename__ = 'target_groups'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    targets = db.relationship('Target', backref='group', cascade='all, delete-orphan')


class Target(db.Model):
    """Individual phishing target."""
    __tablename__ = 'targets'
    
    id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('target_groups.id'), nullable=False)
    email = db.Column(db.String(200), nullable=False)
    first_name = db.Column(db.String(100), default='')
    last_name = db.Column(db.String(100), default='')


class CampaignTarget(db.Model):
    """Links a campaign to a target with tracking data."""
    __tablename__ = 'campaign_targets'
    
    id = db.Column(db.Integer, primary_key=True)
    campaign_id = db.Column(db.Integer, db.ForeignKey('campaigns.id'), nullable=False)
    target_id = db.Column(db.Integer, db.ForeignKey('targets.id'), nullable=False)
    tracking_id = db.Column(db.String(36), default=lambda: str(uuid.uuid4()), unique=True)
    
    # Tracking timestamps
    email_sent_at = db.Column(db.DateTime, nullable=True)
    email_opened_at = db.Column(db.DateTime, nullable=True)
    link_clicked_at = db.Column(db.DateTime, nullable=True)
    credentials_submitted_at = db.Column(db.DateTime, nullable=True)
    
    # Relationships
    target = db.relationship('Target', backref='campaign_entries')
    credentials = db.relationship('CapturedCredential', backref='campaign_target', cascade='all, delete-orphan')
    events = db.relationship('EventLog', backref='campaign_target', cascade='all, delete-orphan')


class CapturedCredential(db.Model):
    """Credentials captured from a phishing landing page."""
    __tablename__ = 'captured_credentials'
    
    id = db.Column(db.Integer, primary_key=True)
    campaign_target_id = db.Column(db.Integer, db.ForeignKey('campaign_targets.id'), nullable=False)
    username = db.Column(db.String(200), default='')
    password = db.Column(db.String(200), default='')
    ip_address = db.Column(db.String(45), default='')
    user_agent = db.Column(db.String(500), default='')
    captured_at = db.Column(db.DateTime, default=datetime.utcnow)


class EventLog(db.Model):
    """Detailed event log for campaign tracking."""
    __tablename__ = 'event_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    campaign_target_id = db.Column(db.Integer, db.ForeignKey('campaign_targets.id'), nullable=False)
    event_type = db.Column(db.String(50), nullable=False)  # email_sent, email_opened, link_clicked, credentials_submitted
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    details = db.Column(db.Text, default='')
