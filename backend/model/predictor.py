"""
Model Predictor with Grad-CAM — ResNet50 compatible
Grad-CAM approach: build grad_model from ResNet50's OWN inputs,
not the outer model's inputs. ResNet50 is a nested sub-model so
its conv layers are only reachable via its own input tensor.
"""
import os, json
import numpy as np
import tensorflow as tf
from tensorflow import keras
import cv2

MODEL_PATH     = os.path.join(os.path.dirname(__file__),'..', 'trained_model', 'pneumonia_model.h5')
THRESHOLD_PATH = os.path.join(os.path.dirname(__file__),'..', 'trained_model', 'threshold.json')
IMG_SIZE       = (224, 224)
_model         = None
_threshold     = 0.5
_grad_model    = None   # cached


def load_model():
    global _model, _threshold
    if _model is None:
        if not os.path.exists(MODEL_PATH):
            raise FileNotFoundError(f"Model not found: {MODEL_PATH}")
        _model = keras.models.load_model(MODEL_PATH)
        if os.path.exists(THRESHOLD_PATH):
            with open(THRESHOLD_PATH) as f:
                info = json.load(f)
            _threshold = info.get('threshold', 0.5)
            print(f"✅ Model loaded | threshold={_threshold:.2f}")
        else:
            print("✅ Model loaded | threshold=0.50 (default)")
    return _model


def preprocess_image(image_path):
    img = cv2.imread(image_path)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img_resized = cv2.resize(img, IMG_SIZE)
    img_array   = img_resized.astype(np.float32) / 255.0
    return img_array, img


def predict(image_path):
    model      = load_model()
    img_arr, _ = preprocess_image(image_path)
    batch      = np.expand_dims(img_arr, axis=0)
    raw_pred   = float(model.predict(batch, verbose=0)[0][0])

    pneumonia_prob = raw_pred * 100
    normal_prob    = 100.0 - pneumonia_prob
    is_pneumonia   = raw_pred >= _threshold
    label          = 'PNEUMONIA' if is_pneumonia else 'NORMAL'
    confidence     = pneumonia_prob if is_pneumonia else normal_prob

    return {
        'prediction':     label,
        'confidence':     round(confidence, 2),
        'normal_prob':    round(normal_prob, 2),
        'pneumonia_prob': round(pneumonia_prob, 2),
        'ai_summary':     _generate_summary(label, confidence),
    }


def _get_grad_model(model):
    """
    Build and cache a gradient model.

    Architecture:
        outer model input
            └─► ResNet50 sub-model
                    └─► last Conv2D  (we want this output)
                    └─► ... rest of ResNet50
            └─► GAP → Dense → sigmoid  (final prediction)

    Strategy:
        1. Get ResNet50 sub-model layer from outer model.
        2. Find last Conv2D inside ResNet50.
        3. Build resnet_grad_model: resnet_input → [last_conv_out, resnet_out]
        4. Wrap into outer_grad_model: outer_input → [last_conv_out, final_pred]
           by chaining manually in the tape.
    """
    global _grad_model
    if _grad_model is not None:
        return _grad_model

    # Step 1: find ResNet50 sub-model
    resnet = None
    for layer in model.layers:
        if isinstance(layer, tf.keras.Model) and 'resnet' in layer.name.lower():
            resnet = layer
            break
    if resnet is None:
        # fallback: any nested Model
        for layer in model.layers:
            if isinstance(layer, tf.keras.Model):
                resnet = layer
                break
    if resnet is None:
        return None

    # Step 2: find last Conv2D inside ResNet50
    last_conv = None
    for layer in reversed(resnet.layers):
        if isinstance(layer, tf.keras.layers.Conv2D):
            last_conv = layer
            break
    if last_conv is None:
        return None

    print(f"Grad-CAM: sub-model='{resnet.name}' | conv='{last_conv.name}'")

    # Step 3: build resnet_grad_model using ResNet50's OWN inputs
    resnet_grad = tf.keras.Model(
        inputs=resnet.inputs,
        outputs=[last_conv.output, resnet.output],
        name="resnet_grad"
    )

    _grad_model = (resnet_grad, model, resnet)
    return _grad_model


def generate_gradcam(image_path, save_path):
    try:
        model      = load_model()
        img_arr, orig_img = preprocess_image(image_path)
        batch      = tf.cast(np.expand_dims(img_arr, 0), tf.float32)

        result = _get_grad_model(model)
        if result is None:
            print("Grad-CAM: could not build grad model"); return None

        resnet_grad, outer_model, resnet_layer = result

        # Find layers AFTER resnet in outer model (GAP, Dense, etc.)
        after_resnet = []
        found = False
        for layer in outer_model.layers:
            if found:
                after_resnet.append(layer)
            if layer is resnet_layer:
                found = True

        with tf.GradientTape() as tape:
            # Run resnet_grad: get conv_out and resnet_out
            conv_out, resnet_out = resnet_grad(batch, training=False)
            tape.watch(conv_out)

            # Run remaining layers manually
            x = resnet_out
            for layer in after_resnet:
                x = layer(x, training=False)
            final_pred = x
            loss = final_pred[:, 0]

        grads = tape.gradient(loss, conv_out)

        if grads is None:
            print("Grad-CAM: gradients None"); return None

        # Heatmap
        pooled  = tf.reduce_mean(grads, axis=(0, 1, 2))
        heatmap = conv_out[0] @ pooled[..., tf.newaxis]
        heatmap = tf.squeeze(heatmap)
        heatmap = tf.maximum(heatmap, 0)
        maxv    = tf.reduce_max(heatmap)
        if float(maxv) == 0:
            print("Grad-CAM: zero heatmap"); return None
        heatmap = (heatmap / maxv).numpy()

        # Overlay
        h, w   = orig_img.shape[:2]
        hm_r   = cv2.resize(heatmap, (w, h))
        hm_c   = cv2.applyColorMap(np.uint8(255 * hm_r), cv2.COLORMAP_JET)
        orig_b = cv2.cvtColor(orig_img, cv2.COLOR_RGB2BGR)
        result_img = cv2.addWeighted(orig_b, 0.6, hm_c, 0.4, 0)
        cv2.imwrite(save_path, result_img)
        print(f"Grad-CAM: saved → {save_path}")
        return save_path

    except Exception as e:
        import traceback; traceback.print_exc()
        print(f"Grad-CAM error: {e}"); return None


def _generate_summary(label, confidence):
    if label == 'PNEUMONIA':
        if confidence >= 90:
            return ("High confidence detection of Pneumonia in the chest X-ray. "
                    "Significant opacities and consolidation patterns are evident. "
                    "Immediate consultation with a pulmonologist is strongly recommended.")
        elif confidence >= 70:
            return ("Pneumonia indicators detected with moderate-to-high confidence. "
                    "Possible infiltrates or haziness observed in lung fields. "
                    "Please consult a healthcare professional for clinical correlation.")
        else:
            return ("Mild Pneumonia indicators detected. Results are inconclusive. "
                    "Clinical examination and additional imaging may be required.")
    else:
        if confidence >= 90:
            return ("Chest X-ray appears Normal with high confidence. "
                    "No significant opacities, consolidations, or infiltrates detected. "
                    "Lung fields appear clear. Regular checkups are advised.")
        else:
            return ("Chest X-ray appears Normal. No definitive signs of Pneumonia detected. "
                    "Consult a physician if symptoms persist.")