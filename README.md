# Hair Health Analysis and Product Recommendation

Classifies hair type from a photo, estimates porosity and heat or breakage damage from a short questionnaire, then
suggests a care routine and products to match.

## How it works

```mermaid
flowchart LR
    P[Photo] --> M[MobileNetV2 classifier] --> T[Hair type]
    Q[10-question form] --> R[Rule engine] --> D[Porosity and damage]
    T --> A[Care advice]
    D --> A
    A --> S[Product suggestions]
```

- **Classifier:** MobileNetV2 pretrained on ImageNet, with a new classification head. The head is trained first,
  then the top layers are fine-tuned. Classes are straight, wavy, curly and coily.
- **Rule engine:** scores the answers into low, medium or high porosity and four damage levels. It is plain,
  readable Python, so every result can be explained.
- **Recommendations:** what to avoid, how to care for the hair, and product searches on Amazon.in and Flipkart.
  If live results aren't available, it gives search links instead.

## Results

| Test set | Accuracy | Macro F1 |
|---|---|---|
| 180 images, file-level split | 96.7% | 0.967 |

**This figure is too high.** The dataset holds 1,200 images: original photos plus augmented copies. This split was
made file by file, so copies of every test photo also appear in the training set. `step3_split.py` now keeps all
copies of a photo in one split. The model needs retraining on the new split before a fair accuracy can be reported.

<details>
<summary>Training curve and confusion matrix from that run</summary>

![Training curve](docs/accuracy_plot.png)
![Confusion matrix](docs/confusion_matrix.png)

</details>

## Run it

The pinned TensorFlow 2.10 needs **Python 3.10**.

```bash
python -m venv venv
source venv/bin/activate        # Windows: .\venv\Scripts\Activate.ps1
pip install -r requirements.txt

python train_model.py           # creates hair_type_model.h5
python predict.py sample/p2.jpeg
```

The trained model isn't stored in the repo, so run `train_model.py` first. It uses the images in `split_dataset/`.

To build the dataset again from your own photos, put them in `dataset/<class>/`, rename the existing
`split_dataset` folder, then run:

```bash
python step1_clean.py           # deletes unreadable files from dataset/
python step2_preprocess.py
python augment_dataset.py
python step3_split.py
```

## Tests

```bash
pip install pytest
pytest
```

They check the questionnaire scoring, that every result has matching advice and products, and that no photo ends up
in two splits.

## Project layout

| Path | Purpose |
|---|---|
| `train_model.py`, `evaluate_model.py` | Train and evaluate the classifier |
| `predict.py` | Full run: photo, questionnaire, advice, products |
| `rules_engine/` | Questionnaire, scoring, advice and product lookup |
| `step1_clean.py` to `step3_split.py`, `augment_dataset.py` | Dataset preparation |

## Team

This is a team project from KIIT, guided by Dr. Soumya Ranjan Mishra. Sayali Deshmukh was responsible for the
literature survey and dataset construction.
