from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required
from models.models import db, LandingPage
from services.url_cloner import clone_url

landing_bp = Blueprint('landing', __name__)


@landing_bp.route('/landing-pages')
@login_required
def list_pages():
    pages = LandingPage.query.order_by(LandingPage.created_at.desc()).all()
    return render_template('landing_pages/list.html', pages=pages)


@landing_bp.route('/landing-pages/clone', methods=['POST'])
@login_required
def clone_page():
    """Clone a web page from a URL to create a landing page."""
    target_url = request.form.get('clone_url', '').strip()
    
    if not target_url:
        flash('Please enter a URL to clone.', 'danger')
        return redirect(url_for('landing.list_pages'))
    
    if not target_url.startswith(('http://', 'https://')):
        target_url = 'https://' + target_url
    
    success, result = clone_url(target_url)
    
    if success:
        # Create a new landing page with the cloned content
        page = LandingPage(
            name=f'Cloned: {target_url[:60]}',
            html_content=result,
            capture_credentials=True,
            redirect_url=target_url
        )
        db.session.add(page)
        db.session.commit()
        flash(f'✅ Successfully cloned "{target_url}"! Edit the page to customize it.', 'success')
        return redirect(url_for('landing.edit_page', page_id=page.id))
    else:
        flash(f'❌ {result}', 'danger')
        return redirect(url_for('landing.list_pages'))


@landing_bp.route('/landing-pages/create', methods=['GET', 'POST'])
@login_required
def create_page():
    if request.method == 'POST':
        page = LandingPage(
            name=request.form.get('name', 'Untitled Page'),
            html_content=request.form.get('html_content', ''),
            capture_credentials=bool(request.form.get('capture_credentials')),
            redirect_url=request.form.get('redirect_url', '')
        )
        db.session.add(page)
        db.session.commit()
        flash(f'Landing page "{page.name}" created!', 'success')
        return redirect(url_for('landing.list_pages'))
    
    return render_template('landing_pages/editor.html', page=None)


@landing_bp.route('/landing-pages/<int:page_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_page(page_id):
    page = LandingPage.query.get_or_404(page_id)
    
    if request.method == 'POST':
        page.name = request.form.get('name', page.name)
        page.html_content = request.form.get('html_content', page.html_content)
        page.capture_credentials = bool(request.form.get('capture_credentials'))
        page.redirect_url = request.form.get('redirect_url', '')
        db.session.commit()
        flash(f'Landing page "{page.name}" updated!', 'success')
        return redirect(url_for('landing.list_pages'))
    
    return render_template('landing_pages/editor.html', page=page)


@landing_bp.route('/landing-pages/<int:page_id>/delete', methods=['POST'])
@login_required
def delete_page(page_id):
    page = LandingPage.query.get_or_404(page_id)
    db.session.delete(page)
    db.session.commit()
    flash('Landing page deleted.', 'info')
    return redirect(url_for('landing.list_pages'))
