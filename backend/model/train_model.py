"""
Pneumonia Detection Model Training Script
==========================================
Dataset: https://www.kaggle.com/datasets/paultimothymooney/chest-xray-pneumonia

After downloading dataset, place it as:
    dataset/
      chest_xray/
        train/
          NORMAL/
          PNEUMONIA/
        val/
          NORMAL/
          PNEUMONIA/
        test/
          NORMAL/
          PNEUMONIA/
"""

import os, glob, json, random, shutil
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau

DATASET_DIR = os.path.join(os.path.dirname(__file__), '..', 'dataset', 'chest_xray')
MODEL_DIR = os.path.join(os.path.dirname(__file__), '..', 'trained_model', 'pneumonia_model.h5')
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
os.makedirs(MODEL_DIR, exist_ok=True)

# Verify dataset
for split in ['train', 'val', 'test']:
    for cls in ['NORMAL', 'PNEUMONIA']:
        n = len(os.listdir(os.path.join(DATASET_DIR, split, cls)))
        print(f"  {split}/{cls}: {n}")

train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=10,
    width_shift_range=0.1,
    height_shift_range=0.1,
    zoom_range=0.1,
    horizontal_flip=True,
    fill_mode='nearest'
)
val_datagen = ImageDataGenerator(rescale=1./255)

train_gen = train_datagen.flow_from_directory(
    os.path.join(DATASET_DIR, 'train'),
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode='rgb',
    class_mode='binary',
    shuffle=True, seed=42
)
val_gen = val_datagen.flow_from_directory(
    os.path.join(DATASET_DIR, 'val'),
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode='rgb',
    class_mode='binary',
    shuffle=False
)
test_gen = val_datagen.flow_from_directory(
    os.path.join(DATASET_DIR, 'test'),
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    color_mode='rgb',
    class_mode='binary',
    shuffle=False
)

print("Class indices:", train_gen.class_indices)
# MUST be {'NORMAL': 0, 'PNEUMONIA': 1}

n_normal = (train_gen.classes == 0).sum()
n_pneumonia = (train_gen.classes == 1).sum()
n_val_n = (val_gen.classes == 0).sum()
n_val_p = (val_gen.classes == 1).sum()
print(f"Train  → NORMAL: {n_normal}  PNEUMONIA: {n_pneumonia}")
print(f"Val    → NORMAL: {n_val_n}   PNEUMONIA: {n_val_p}")

# Balanced class weights (standard formula, no tweaking)
total = n_normal + n_pneumonia
class_weights = {0: total/(2*n_normal), 1: total/(2*n_pneumonia)}
print(
    f"Weights → NORMAL: {class_weights[0]:.3f}  PNEUMONIA: {class_weights[1]:.3f}")

# Quick preview — verify images load correctly
fig, axes = plt.subplots(2, 5, figsize=(15, 6))
bx, by = next(train_gen)
for i, ax in enumerate(axes.flat):
    ax.imshow(bx[i])
    ax.set_title(['NORMAL', 'PNEUMONIA'][int(by[i])],
                 color='green' if by[i] == 0 else 'red', fontweight='bold')
    ax.axis('off')
plt.tight_layout()
plt.show()
print("If images above show X-rays correctly → proceed")


def build_resnet_model():
    base = ResNet50(
        weights='imagenet',
        include_top=False,
        input_shape=(*IMG_SIZE, 3)
    )
    # Freeze all except last 30 layers
    for layer in base.layers[:-30]:
        layer.trainable = False

    inp = keras.Input(shape=(*IMG_SIZE, 3))
    x = base(inp, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(256, activation='relu')(x)
    x = layers.BatchNormalization()(x)
    x = layers.Dropout(0.5)(x)
    x = layers.Dense(64, activation='relu')(x)
    x = layers.Dropout(0.3)(x)
    out = layers.Dense(1, activation='sigmoid')(x)
    return keras.Model(inp, out)


model = build_resnet_model()

trainable = sum(1 for l in model.layers if l.trainable)
untrainable = sum(1 for l in model.layers if not l.trainable)
print(f"Trainable layers  : {trainable}")
print(f"Frozen layers     : {untrainable}")

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=1e-4),
    loss='binary_crossentropy',
    metrics=[
        'accuracy',
        keras.metrics.AUC(name='auc'),
        keras.metrics.Recall(name='recall'),
        keras.metrics.Precision(name='precision'),
    ]
)
model.summary()

MODEL_BEST = f'{MODEL_DIR}/pneumonia_model_best.h5'
MODEL_FINAL = f'{MODEL_DIR}/pneumonia_model.h5'

callbacks = [
    ModelCheckpoint(MODEL_BEST, monitor='val_auc',
                    save_best_only=True, mode='max', verbose=1),
    EarlyStopping(monitor='val_auc', patience=8,
                  restore_best_weights=True, mode='max', verbose=1),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5,
                      patience=3, min_lr=1e-7, verbose=1),
]

print("🔵 Training ResNet50...")
history = model.fit(
    train_gen,
    epochs=25,
    validation_data=val_gen,
    callbacks=callbacks,
    class_weight=class_weights,
    verbose=1
)

# ── Sanity check ──
val_gen.reset()
probs = model.predict(val_gen, verbose=0).flatten()
n_pred = (probs < 0.5).sum()
p_pred = (probs >= 0.5).sum()
best_auc = max(history.history['val_auc'])

print(f"\n📊 Sanity Check:")
print(f"   Best val_auc      : {best_auc:.4f}   ← should be > 0.90")
print(f"   Predicted NORMAL  : {n_pred}          ← should be > 0")
print(f"   Predicted PNEUMONIA: {p_pred}")

if best_auc < 0.80:
    print("\n⚠️  AUC still low — run Cell C_alt below (custom CNN fallback)")
else:
    print("\n✅ Training successful! Proceed to Cell E")


def build_custom_cnn():
    """Simple CNN trained from scratch — no ImageNet bias."""
    inp = keras.Input(shape=(*IMG_SIZE, 3))

    x = layers.Conv2D(32, 3, padding='same', activation='relu')(inp)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(64, 3, padding='same', activation='relu')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(128, 3, padding='same', activation='relu')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(256, 3, padding='same', activation='relu')(x)
    x = layers.BatchNormalization()(x)
    x = layers.MaxPooling2D(2)(x)

    x = layers.Conv2D(512, 3, padding='same', activation='relu')(x)
    x = layers.BatchNormalization()(x)
    x = layers.GlobalAveragePooling2D()(x)

    x = layers.Dense(512, activation='relu')(x)
    x = layers.Dropout(0.5)(x)
    x = layers.Dense(128, activation='relu')(x)
    x = layers.Dropout(0.3)(x)
    out = layers.Dense(1, activation='sigmoid')(x)

    return keras.Model(inp, out)


model.load_weights(MODEL_BEST)
model.save(MODEL_FINAL)

# Test evaluation
test_gen.reset()
test_probs = model.predict(test_gen, verbose=1).flatten()
test_true = test_gen.classes

print("\n=== Test Results (threshold=0.50) ===")
print(classification_report(test_true, (test_probs >= 0.5).astype(int),
                            target_names=['NORMAL', 'PNEUMONIA']))

# Find optimal threshold on val
val_gen.reset()
val_probs = model.predict(val_gen, verbose=0).flatten()
val_true = val_gen.classes
thresholds = np.arange(0.10, 0.90, 0.01)
f1s = [f1_score(val_true, (val_probs >= t).astype(int),
                average='macro') for t in thresholds]
best_t = float(thresholds[np.argmax(f1s)])
best_f1 = float(max(f1s))
fpr, tpr, _ = roc_curve(val_true, val_probs)
roc_auc = float(sk_auc(fpr, tpr))

print(f"\n🎯 Optimal threshold : {best_t:.2f}")
print(f"   Val F1 (macro)    : {best_f1:.4f}")
print(f"   Val AUC           : {roc_auc:.4f}")
print(f"\n=== Test Results (threshold={best_t:.2f}) ===")
print(classification_report(test_true, (test_probs >= best_t).astype(int),
                            target_names=['NORMAL', 'PNEUMONIA']))

# Confusion matrix
cm = confusion_matrix(test_true, (test_probs >= best_t).astype(int))
fig, ax = plt.subplots(figsize=(6, 5))
sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
            xticklabels=['NORMAL', 'PNEUMONIA'],
            yticklabels=['NORMAL', 'PNEUMONIA'], ax=ax)
ax.set_title('Confusion Matrix')
plt.tight_layout()
plt.show()

# Save threshold
threshold_data = {"threshold": best_t, "val_f1": best_f1, "val_auc": roc_auc}
with open(f'{MODEL_DIR}/threshold.json', 'w') as f:
    json.dump(threshold_data, f, indent=2)
print(json.dumps(threshold_data, indent=2))
