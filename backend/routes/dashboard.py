from flask import Blueprint, jsonify
from models import Scan
from sqlalchemy import func
from extensions import db

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/api')

@dashboard_bp.route('/dashboard', methods=['GET'])
def get_dashboard():
    total_scans      = Scan.query.count()
    pneumonia_cases  = Scan.query.filter_by(prediction='PNEUMONIA').count()
    normal_cases     = Scan.query.filter_by(prediction='NORMAL').count()
    avg_confidence   = db.session.query(func.avg(Scan.confidence)).scalar() or 0

    # Last 7 scans for recent activity
    recent = Scan.query.order_by(Scan.scan_date.desc()).limit(7).all()

    # Monthly trend (last 6 months)
    from datetime import datetime, timedelta
    from sqlalchemy import extract
    monthly_data = []
    for i in range(5, -1, -1):
        d = datetime.utcnow() - timedelta(days=30*i)
        count = Scan.query.filter(
            extract('month', Scan.scan_date) == d.month,
            extract('year',  Scan.scan_date) == d.year
        ).count()
        monthly_data.append({
            'month': d.strftime('%b %Y'),
            'count': count
        })

    return jsonify({
        'total_scans':     total_scans,
        'pneumonia_cases': pneumonia_cases,
        'normal_cases':    normal_cases,
        'avg_confidence':  round(avg_confidence, 2),
        'recent_scans':    [s.to_dict() for s in recent],
        'monthly_trend':   monthly_data,
    })
