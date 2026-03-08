from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required
from models.models import db, EmailTemplate, LandingPage
from services.template_library import TEMPLATE_LIBRARY

templates_bp = Blueprint('email_templates', __name__)


@templates_bp.route('/templates')
@login_required
def list_templates():
    templates = EmailTemplate.query.order_by(EmailTemplate.created_at.desc()).all()
    return render_template('email_templates/list.html', templates=templates)


@templates_bp.route('/templates/library')
@login_required
def template_library():
    """Browse pre-built phishing templates."""
    return render_template('email_templates/library.html', library=TEMPLATE_LIBRARY)


@templates_bp.route('/templates/use-preset/<preset_id>', methods=['POST'])
@login_required
def use_preset(preset_id):
    """Create email template + landing page from a pre-built preset."""
    preset = None
    for t in TEMPLATE_LIBRARY:
        if t['id'] == preset_id:
            preset = t
            break
    
    if not preset:
        flash('Template not found.', 'danger')
        return redirect(url_for('email_templates.template_library'))
    
    # Create the email template
    email_template = EmailTemplate(
        name=preset['email']['name'],
        subject=preset['email']['subject'],
        html_content=preset['email']['html_content'],
        text_content=preset['email'].get('text_content', '')
    )
    db.session.add(email_template)
    
    # Create the matching landing page
    landing_page = LandingPage(
        name=preset['landing_page']['name'],
        html_content=preset['landing_page']['html_content'],
        capture_credentials=True,
        redirect_url=preset['landing_page'].get('redirect_url', '')
    )
    db.session.add(landing_page)
    
    db.session.commit()
    
    flash(f'✅ Created email template "{email_template.name}" and matching landing page "{landing_page.name}"!', 'success')
    return redirect(url_for('email_templates.list_templates'))


@templates_bp.route('/templates/create', methods=['GET', 'POST'])
@login_required
def create_template():
    if request.method == 'POST':
        template = EmailTemplate(
            name=request.form.get('name', 'Untitled Template'),
            subject=request.form.get('subject', ''),
            html_content=request.form.get('html_content', ''),
            text_content=request.form.get('text_content', '')
        )
        db.session.add(template)
        db.session.commit()
        flash(f'Template "{template.name}" created!', 'success')
        return redirect(url_for('email_templates.list_templates'))
    
    return render_template('email_templates/editor.html', template=None)


@templates_bp.route('/templates/<int:template_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_template(template_id):
    template = EmailTemplate.query.get_or_404(template_id)
    
    if request.method == 'POST':
        template.name = request.form.get('name', template.name)
        template.subject = request.form.get('subject', template.subject)
        template.html_content = request.form.get('html_content', template.html_content)
        template.text_content = request.form.get('text_content', template.text_content)
        db.session.commit()
        flash(f'Template "{template.name}" updated!', 'success')
        return redirect(url_for('email_templates.list_templates'))
    
    return render_template('email_templates/editor.html', template=template)


@templates_bp.route('/templates/<int:template_id>/delete', methods=['POST'])
@login_required
def delete_template(template_id):
    template = EmailTemplate.query.get_or_404(template_id)
    db.session.delete(template)
    db.session.commit()
    flash('Template deleted.', 'info')
    return redirect(url_for('email_templates.list_templates'))
