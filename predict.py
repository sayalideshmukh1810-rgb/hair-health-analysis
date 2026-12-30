import tensorflow as tf
import numpy as np
from PIL import Image
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
import sys
import os

from rules_engine.questionnaire import run_questionnaire
from rules_engine.porosity import analyze_porosity
from rules_engine.damage import analyze_damage
from rules_engine.recommendation import (
    damage_to_level,
    display_full_recommendation,
    porosity_to_level,
)

MODEL_PATH = "hair_type_model.h5"
IMG_SIZE = 224

CLASS_NAMES = ['coily', 'curly', 'straight', 'wavy']

try:
    model = tf.keras.models.load_model(MODEL_PATH)
except Exception as e:
    print("❌ Error loading model:", e)
    exit()


def predict_hair(image_path):

    if not os.path.exists(image_path):
        print(f"❌ File not found: {image_path}")
        return

    try:
        img = Image.open(image_path).convert('RGB')
        img = img.resize((IMG_SIZE, IMG_SIZE))

        # Same scaling as in training. Dividing by 255 here gave the model inputs it never saw.
        img_array = preprocess_input(np.array(img, dtype=np.float32))
        img_array = np.expand_dims(img_array, axis=0)

        predictions = model.predict(img_array, verbose=0)
        predicted_idx = np.argmax(predictions[0])
        confidence = predictions[0][predicted_idx] * 100

        hair_type = CLASS_NAMES[predicted_idx]

        print("\n" + "="*60)
        print(f"🔍 Image        : {image_path}")
        print(f"✅ Hair Type     : {hair_type.upper()}")
        print(f"📊 Confidence    : {confidence:.2f}%")
        print("="*60)

        print("\n📈 Class Probabilities:\n")
        for i, name in enumerate(CLASS_NAMES):
            prob = predictions[0][i] * 100
            bar = "█" * int(prob / 3)
            print(f"{name.upper():10s}: {prob:6.2f}%  {bar}")

        # ── QUESTIONNAIRE ─────────────────────────────────────────
        answers = run_questionnaire()

        porosity = analyze_porosity(answers)
        damage = analyze_damage(answers)

        # ── FULL REPORT + LIVE PRODUCT SCRAPING ───────────────────
        display_full_recommendation(
            hair_type, damage_to_level(damage), porosity_to_level(porosity)
        )

    except Exception as e:
        print("❌ Error during prediction:", e)


if len(sys.argv) > 1:
    predict_hair(sys.argv[1])
else:
    path = input("Enter image path: ")
    predict_hair(path)