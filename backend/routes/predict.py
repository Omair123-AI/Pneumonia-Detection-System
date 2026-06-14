import os
import uuid
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
from extensions import db
from models import Scan
from model.predictor import predict, generate_gradcam

predict_bp = Blueprint('predict', __name__, url_prefix='/api')

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@predict_bp.route('/predict', methods=['POST'])
def run_prediction():
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    file = request.files['image']
    patient_name = request.form.get('patient_name', 'Unknown')
    patient_age = request.form.get('patient_age', None)
    patient_gender = request.form.get('patient_gender', None)

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Use JPG, JPEG or PNG'}), 400

    try:
        # Save uploaded image
        filename = f"{uuid.uuid4().hex}_{secure_filename(file.filename)}"
        upload_dir = current_app.config['UPLOAD_FOLDER']
        image_path = os.path.join(upload_dir, filename)
        file.save(image_path)

        # Run prediction
        result = predict(image_path)

        # Generate Grad-CAM
        gradcam_filename = f"gradcam_{filename}"
        gradcam_path = os.path.join(upload_dir, gradcam_filename)
        gc_path = generate_gradcam(image_path, gradcam_path)

        # Save to DB
        scan = Scan(
            patient_name=patient_name,
            patient_age=int(patient_age) if patient_age else None,
            patient_gender=patient_gender,
            image_path=filename,
            prediction=result['prediction'],
            confidence=result['confidence'],
            normal_prob=result['normal_prob'],
            pneumonia_prob=result['pneumonia_prob'],
            gradcam_path=gradcam_filename if gc_path else None,
            ai_summary=result['ai_summary'],
        )
        db.session.add(scan)
        db.session.commit()

        return jsonify({
            'scan_id':        scan.id,
            'prediction':     result['prediction'],
            'confidence':     result['confidence'],
            'normal_prob':    result['normal_prob'],
            'pneumonia_prob': result['pneumonia_prob'],
            'ai_summary':     result['ai_summary'],
            'scan_date':      scan.scan_date.strftime('%d %B %Y, %I:%M %p'),
            'has_gradcam':    gc_path is not None,
            'image_path':     filename,
            'gradcam_path':   gradcam_filename if gc_path else None,
            'patient_name':   patient_name,
            'patient_age':    patient_age,
            'patient_gender': patient_gender,
        }), 200

    except FileNotFoundError as e:
        return jsonify({'error': str(e)}), 503
    except Exception as e:
        print(f"Prediction error: {e}")
        return jsonify({'error': 'Prediction failed. Please try again.'}), 500


@predict_bp.route('/image/<filename>')
def serve_image(filename):
    from flask import send_from_directory
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)
