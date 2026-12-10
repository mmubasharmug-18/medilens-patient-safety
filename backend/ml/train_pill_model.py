import argparse
import hashlib
import json
import random
import re
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms

MEAN = [0.485, 0.456, 0.406]
STD = [0.229, 0.224, 0.225]


def clean_label(name):
    name = re.sub(r"\s+(tablets?|capsules?|syrup)$", "", name.strip(), flags=re.IGNORECASE)
    return re.sub(r"\s+\d[\d.,]*\s*(mg|mcg|g|ml|iu)?$", "", name, flags=re.IGNORECASE).strip()


def build_loaders(folder, batch_size, val_share, repeat=12):
    train_tf = transforms.Compose(
        [
            transforms.RandomResizedCrop(224, scale=(0.6, 1.0)),
            transforms.RandomPerspective(0.25, p=0.5),
            transforms.RandomRotation(20),
            transforms.ColorJitter(0.4, 0.4, 0.4, 0.05),
            transforms.RandomApply([transforms.GaussianBlur(5, (0.1, 2.0))], p=0.4),
            transforms.RandomGrayscale(0.1),
            transforms.ToTensor(),
            transforms.Normalize(MEAN, STD),
        ]
    )
    val_tf = transforms.Compose(
        [
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(MEAN, STD),
        ]
    )
    full = datasets.ImageFolder(folder)
    per_class = {}
    seen = set()
    for index, (path, label) in enumerate(full.samples):
        digest = hashlib.md5(Path(path).read_bytes()).hexdigest()
        if digest in seen:
            print(f"skipped a duplicate photo: {path}")
            continue
        seen.add(digest)
        per_class.setdefault(label, []).append(index)
    generator = random.Random(7)
    val_index, train_index = [], []
    for label, indexes in per_class.items():
        generator.shuffle(indexes)
        take = max(1, round(len(indexes) * val_share)) if len(indexes) > 3 else 0
        val_index.extend(indexes[:take])
        train_index.extend(indexes[take:])
    if not val_index:
        val_index = train_index[:]
    train_full = datasets.ImageFolder(folder, transform=train_tf)
    val_full = datasets.ImageFolder(folder, transform=val_tf)
    train_set = torch.utils.data.Subset(train_full, train_index * repeat)
    val_set = torch.utils.data.Subset(val_full, val_index)
    print(f"{len(full.classes)} medicines, {len(seen)} different photos, {len(train_index)} for training, {len(val_index)} for checking")
    return (
        DataLoader(train_set, batch_size=batch_size, shuffle=True, num_workers=2),
        DataLoader(val_set, batch_size=batch_size, num_workers=2),
        full.classes,
    )


def accuracy(model, loader, device):
    model.eval()
    correct = total = 0
    with torch.no_grad():
        for images, labels in loader:
            predicted = model(images.to(device)).argmax(1).cpu()
            correct += (predicted == labels).sum().item()
            total += labels.numel()
    return correct / max(1, total)


def main():
    parser = argparse.ArgumentParser(description="Train the MEDILENS pill identifier")
    parser.add_argument("--data", required=True, help="Folder with one sub-folder per pill, named after the brand")
    parser.add_argument("--out", default="models", help="Where to save pill_mobilenet.onnx and pill_labels.json")
    parser.add_argument("--epochs", type=int, default=24)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--lr", type=float, default=1e-3)
    parser.add_argument("--val", type=float, default=0.2)
    args = parser.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_loader, val_loader, classes = build_loaders(args.data, args.batch, args.val)

    model = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)
    for parameter in model.features.parameters():
        parameter.requires_grad = False
    model.classifier[1] = nn.Linear(model.last_channel, len(classes))
    model.to(device)

    loss_fn = nn.CrossEntropyLoss(label_smoothing=0.1)
    best = 0.0
    best_state = None
    head_epochs = max(1, args.epochs // 3)
    optimiser = torch.optim.Adam(model.classifier.parameters(), lr=args.lr)

    for epoch in range(args.epochs):
        if epoch == head_epochs:
            for block in model.features[10:]:
                for parameter in block.parameters():
                    parameter.requires_grad = True
            optimiser = torch.optim.Adam(
                [
                    {"params": model.classifier.parameters(), "lr": args.lr / 5},
                    {"params": model.features[10:].parameters(), "lr": args.lr / 20},
                ]
            )
        model.train()
        if epoch < head_epochs:
            model.features.eval()
        else:
            model.features[:10].eval()
        for images, labels in train_loader:
            optimiser.zero_grad()
            loss = loss_fn(model(images.to(device)), labels.to(device))
            loss.backward()
            optimiser.step()
        score = accuracy(model, val_loader, device)
        print(f"epoch {epoch + 1}/{args.epochs}  validation accuracy {score:.3f}")
        if score >= best:
            best = score
            best_state = {key: value.cpu().clone() for key, value in model.state_dict().items()}

    model.load_state_dict(best_state)
    model.eval().cpu()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    export_args = dict(input_names=["input"], output_names=["logits"], opset_version=17)
    target = str(out / "pill_mobilenet.onnx")
    try:
        torch.onnx.export(model, torch.randn(1, 3, 224, 224), target, dynamo=False, **export_args)
    except TypeError:
        torch.onnx.export(model, torch.randn(1, 3, 224, 224), target, **export_args)
    (out / "pill_labels.json").write_text(json.dumps([clean_label(name) for name in classes], ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"best validation accuracy {best:.3f}")
    print(f"saved to {out}")


if __name__ == "__main__":
    main()
