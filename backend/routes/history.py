from flask import Blueprint, jsonify, request
from models import Scan
from extensions import db

history_bp = Blueprint('history', __name__, url_prefix='/api')

@history_bp.route('/history', methods=['GET'])
def get_history():
    page     = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search   = request.args.get('search', '', type=str)

    query = Scan.query
    if search:
        query = query.filter(Scan.patient_name.ilike(f'%{search}%'))

    pagination = query.order_by(Scan.scan_date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return jsonify({
        'scans':      [s.to_dict() for s in pagination.items],
        'total':      pagination.total,
        'pages':      pagination.pages,
        'current_page': page,
    })

@history_bp.route('/history/<int:scan_id>', methods=['GET'])
def get_scan(scan_id):
    scan = Scan.query.get_or_404(scan_id)
    return jsonify(scan.to_dict())

@history_bp.route('/history/<int:scan_id>', methods=['DELETE'])
def delete_scan(scan_id):
    scan = Scan.query.get_or_404(scan_id)
    db.session.delete(scan)
    db.session.commit()
    return jsonify({'message': 'Scan deleted successfully'})
