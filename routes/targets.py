from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required
from models.models import db, TargetGroup, Target
import csv
import io

targets_bp = Blueprint('targets', __name__)


@targets_bp.route('/targets')
@login_required
def list_groups():
    groups = TargetGroup.query.order_by(TargetGroup.created_at.desc()).all()
    return render_template('targets/list.html', groups=groups)


@targets_bp.route('/targets/create-group', methods=['POST'])
@login_required
def create_group():
    name = request.form.get('name', 'Untitled Group')
    group = TargetGroup(name=name)
    db.session.add(group)
    db.session.commit()
    flash(f'Group "{name}" created!', 'success')
    return redirect(url_for('targets.view_group', group_id=group.id))


@targets_bp.route('/targets/group/<int:group_id>')
@login_required
def view_group(group_id):
    group = TargetGroup.query.get_or_404(group_id)
    return render_template('targets/view_group.html', group=group)


@targets_bp.route('/targets/group/<int:group_id>/add', methods=['POST'])
@login_required
def add_target(group_id):
    group = TargetGroup.query.get_or_404(group_id)
    
    target = Target(
        group_id=group.id,
        email=request.form.get('email', ''),
        first_name=request.form.get('first_name', ''),
        last_name=request.form.get('last_name', '')
    )
    db.session.add(target)
    db.session.commit()
    flash(f'Target "{target.email}" added!', 'success')
    return redirect(url_for('targets.view_group', group_id=group.id))


@targets_bp.route('/targets/group/<int:group_id>/import-csv', methods=['POST'])
@login_required
def import_csv(group_id):
    group = TargetGroup.query.get_or_404(group_id)
    
    csv_file = request.files.get('csv_file')
    if not csv_file:
        flash('No file uploaded.', 'danger')
        return redirect(url_for('targets.view_group', group_id=group.id))
    
    try:
        stream = io.StringIO(csv_file.stream.read().decode('utf-8'))
        reader = csv.DictReader(stream)
        count = 0
        for row in reader:
            email = row.get('email', row.get('Email', '')).strip()
            if email:
                target = Target(
                    group_id=group.id,
                    email=email,
                    first_name=row.get('first_name', row.get('First Name', '')).strip(),
                    last_name=row.get('last_name', row.get('Last Name', '')).strip()
                )
                db.session.add(target)
                count += 1
        
        db.session.commit()
        flash(f'Imported {count} targets from CSV!', 'success')
    except Exception as e:
        flash(f'Error importing CSV: {str(e)}', 'danger')
    
    return redirect(url_for('targets.view_group', group_id=group.id))


@targets_bp.route('/targets/group/<int:group_id>/delete-target/<int:target_id>', methods=['POST'])
@login_required
def delete_target(group_id, target_id):
    target = Target.query.get_or_404(target_id)
    db.session.delete(target)
    db.session.commit()
    flash('Target removed.', 'info')
    return redirect(url_for('targets.view_group', group_id=group_id))


@targets_bp.route('/targets/group/<int:group_id>/delete', methods=['POST'])
@login_required
def delete_group(group_id):
    group = TargetGroup.query.get_or_404(group_id)
    db.session.delete(group)
    db.session.commit()
    flash('Group deleted.', 'info')
    return redirect(url_for('targets.list_groups'))
