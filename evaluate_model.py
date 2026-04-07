import tensorflow as tf
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from sklearn.metrics import classification_report, confusion_matrix
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input
import os

# =========================
# SETUP
# =========================
os.makedirs("outputs", exist_ok=True)
IMG_SIZE = 224

# =========================
# DATA LOADING
# =========================
test_datagen = ImageDataGenerator(preprocessing_function=preprocess_input)

test_gen = test_datagen.flow_from_directory(
    "split_dataset/test",
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=32,
    class_mode='categorical',
    shuffle=False
)

class_names = list(test_gen.class_indices.keys())

# =========================
# LOAD MODEL
# =========================
model = tf.keras.models.load_model("hair_type_model.h5")

# =========================
# PREDICTIONS
# =========================
predictions = model.predict(test_gen)
y_pred = np.argmax(predictions, axis=1)
y_true = test_gen.classes

# =========================
# ACCURACY
# =========================
accuracy = np.sum(y_pred == y_true) / len(y_true)
print(f"\n✅ Accuracy: {accuracy*100:.2f}%")

with open("outputs/accuracy.txt", "w") as f:
    f.write(f"Accuracy: {accuracy*100:.2f}%")

# =========================
# CLASSIFICATION REPORT
# =========================
report = classification_report(
    y_true,
    y_pred,
    target_names=class_names
)

print("\n📊 Classification Report:\n")
print(report)

with open("outputs/classification_report.txt", "w") as f:
    f.write(report)

# =========================
# CONFUSION MATRIX
# =========================
cm = confusion_matrix(y_true, y_pred)

plt.figure(figsize=(6,6))
sns.heatmap(cm, annot=True, fmt='d',
            xticklabels=class_names,
            yticklabels=class_names)

plt.title("Confusion Matrix")
plt.xlabel("Predicted")
plt.ylabel("Actual")

plt.savefig("outputs/confusion_matrix.png")
plt.show()

print("\n✅ Evaluation Complete (Saved in 'outputs' folder)")