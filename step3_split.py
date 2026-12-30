"""Split the augmented dataset into train, validation and test sets.

Every augmented copy stays in the same split as the photo it came from. Splitting file by file
puts near-copies of training photos in the test set, which makes accuracy look better than it is.
"""
import os
import random
import re
import shutil
from collections import defaultdict

SOURCE = "dataset_augmented"
DESTINATION = "split_dataset"
RATIOS = (0.70, 0.15)  # train, validation; the rest is test
SEED = 42

# augment_dataset.py names files original_<id>.jpg and <class>_aug_<id>_<copy>.jpg
PHOTO_ID = re.compile(r"^(?:original|.+_aug)_(\d+)(?:_\d+)?\.jpg$")


def group_by_photo(files):
    groups = defaultdict(list)
    for name in files:
        match = PHOTO_ID.match(name)
        if match is None:
            raise ValueError(f"Unexpected file name: {name}")
        groups[match.group(1)].append(name)
    return groups


def split_photos(files, seed=SEED):
    groups = group_by_photo(files)
    ids = sorted(groups, key=int)
    random.Random(seed).shuffle(ids)
    train_end = int(RATIOS[0] * len(ids))
    val_end = train_end + int(RATIOS[1] * len(ids))
    parts = {"train": ids[:train_end], "val": ids[train_end:val_end], "test": ids[val_end:]}
    return {split: [f for i in chosen for f in groups[i]] for split, chosen in parts.items()}


def main():
    if os.path.exists(DESTINATION):
        raise SystemExit(f"'{DESTINATION}' already exists. Rename or delete it first, so old files don't mix in.")
    for class_name in sorted(os.listdir(SOURCE)):
        class_dir = os.path.join(SOURCE, class_name)
        if not os.path.isdir(class_dir):
            continue
        for split, files in split_photos(os.listdir(class_dir)).items():
            target = os.path.join(DESTINATION, split, class_name)
            os.makedirs(target, exist_ok=True)
            for name in files:
                shutil.copy(os.path.join(class_dir, name), os.path.join(target, name))
            print(f"{class_name:10} {split:6} {len(files)} images")


if __name__ == "__main__":
    main()
