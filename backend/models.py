from extensions import db
from datetime import datetime

class Scan(db.Model):
    __tablename__ = 'scans'

    id = db.Column(db.Integer, primary_key=True)
    patient_name = db.Column(db.String(100), nullable=False)
    patient_age = db.Column(db.Integer, nullable=True)
    patient_gender = db.Column(db.String(10), nullable=True)
    image_path = db.Column(db.String(255), nullable=False)
    prediction = db.Column(db.String(20), nullable=False)   # 'NORMAL' or 'PNEUMONIA'
    confidence = db.Column(db.Float, nullable=False)
    normal_prob = db.Column(db.Float, nullable=True)
    pneumonia_prob = db.Column(db.Float, nullable=True)
    gradcam_path = db.Column(db.String(255), nullable=True)
    ai_summary = db.Column(db.Text, nullable=True)
    scan_date = db.Column(db.DateTime, default=datetime.utcnow)
    report_path = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'patient_name': self.patient_name,
            'patient_age': self.patient_age,
            'patient_gender': self.patient_gender,
            'prediction': self.prediction,
            'confidence': round(self.confidence, 2),
            'normal_prob': round(self.normal_prob or 0, 2),
            'pneumonia_prob': round(self.pneumonia_prob or 0, 2),
            'gradcam_path': self.gradcam_path,
            'ai_summary': self.ai_summary,
            'scan_date': self.scan_date.strftime('%d %B %Y, %I:%M %p'),
            'image_path': self.image_path,
            'report_path': self.report_path,
        }
