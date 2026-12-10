# Pill identifier model

MEDILENS identifies pills with a small MobileNetV2 model that runs offline through ONNX Runtime. The model file is not included in the project because it has to be trained on pill photos. Until it is installed, the Pill photo button still works but only reads printed text, and the screen says "Model not installed".

## What you need

- A folder of pill photos, one sub-folder per medicine, named after the brand:

```
pill_photos/
  Panadol/
    001.jpg
    002.jpg
  Voltaren/
    001.jpg
  Zestril/
    001.jpg
```

- At least 30 photos per medicine is best. With 5 to 8 photos the script still trains, but treat the result as a small test, not proof. Photos of the box, the strip front and the strip back are fine. The model then recognises the pack, and the text reader adds the printed name. Use different angles and light, and photos from more than one source.
- A folder name may include the strength, for example `Amaryl 2mg` or `Nexum 40mg Capsule`. The script removes the strength and form from the saved label, so the label is the brand name.
- A computer with Python. A graphics card is not required, but it is faster.

## Train it

```
cd backend
python -m venv .venv-train
.venv-train\Scripts\activate
pip install -r requirements-train.txt
python ml/train_pill_model.py --data ../pill_photos --out models
```

On Mac or Linux use `source .venv-train/bin/activate`.

The script prints the validation accuracy after every round and saves two files into `backend/models`:

- `pill_mobilenet.onnx`
- `pill_labels.json`

## Use it

Restart the app. Docker already mounts `backend/models` into the container, so no change is needed.

```
docker compose up --build
```

Open My Medicines, press Pill photo, and choose a photo. The screen shows the top three guesses with a percentage. If the best guess is below 60 percent sure, the app says "Not sure about this result. Please confirm before adding."

To change the 60 percent limit, set `MEDILENS_PILL_MIN_CONFIDENCE`, for example `0.7`.

## Report in the final project

Write down the validation accuracy printed by the script, the number of medicines and the number of photos used. Do not claim accuracy on medicines the model has not seen.
