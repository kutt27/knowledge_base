# mlops-example

A small, self-contained machine learning container for teaching. It trains an
Iris classifier **during the image build**, then serves predictions over HTTP.
No database, no external downloads, no cloud account — just Docker.

The point is not the model (it is deliberately tiny). The point is that a
container freezes the whole environment — Python version, library versions,
the trained artifact — into one image that runs the same way on every machine.
That is the core lesson of MLOps.

## Why containers for ML

| Problem | What the container does |
| --- | --- |
| "It worked on my machine" | Pinned `requirements.txt` locks every library version |
| Retraining gives different results | `random_state=42` + fixed data makes training reproducible |
| Model and code drift apart | The artifact is trained and baked in at build time, never out of sync |
| Deploy means rebuilding the environment | One `docker run` reproduces the exact setup |

## Project layout

```
mlops/
├── Dockerfile          # build: install deps, train, bake the model in
├── requirements.txt    # pinned versions = reproducible environment
├── sample.json         # one example prediction payload
└── app/
    ├── train.py        # trains the model, writes model/model.joblib
    └── main.py         # loads that artifact and serves it with FastAPI
```

## Build and run

```bash
cd mlops
docker build -t kutt/iris-mlops:1.0.0 .
docker run -d --name iris -p 8000:8000 kutt/iris-mlops:1.0.0
```

Open the interactive API docs at <http://127.0.0.1:8000/docs>.

## Use it

Health check — confirms which model and library version this image ships:

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok","model":"RandomForestClassifier","version":"1.4.2"}
```

The metadata written at build time — this is your provenance record:

```bash
curl http://127.0.0.1:8000/metadata
```

Predict from the sample payload:

```bash
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d @sample.json
# {"species":"setosa","confidence":1.0}
```

## What to notice

**Training runs in the build, not at startup.** The `RUN python -m app.train`
line in the Dockerfile runs once, while the image is built. Starting the
container then only loads the artifact — startup is fast and the served model
is exactly the one that was tested. If you change the training data or
hyperparameters, you rebuild the image; that is intentional, it keeps the model
and the code versioned together.

**The model is a build artifact, not source.** `model/` is in `.dockerignore`,
so a locally trained model never leaks into the image. Every build trains fresh
inside the locked environment.

**Pinned versions are the reproducibility guarantee.** `scikit-learn==1.4.2`
means the bytes that produced the model are the bytes that load it. Loosen the
pins and a future rebuild can silently produce a different model.

**The whole environment travels in the image.** Like the FastAPI example, the
deployed host needs no `requirements.txt` and no source folder — pull the image
and run it.

## Exercises

1. Change `n_estimators` in `train.py`, rebuild, and compare `/health`. Why does
   the old container keep running until you rebuild?
2. Remove `random_state=42`, rebuild twice, and watch `/metadata` change. This
   is *why* reproducibility is a property of the environment, not luck.
3. Add a `/predict/batch` endpoint that accepts a list of measurements.
4. Push the image with a version tag and a git-sha tag, then pull it on another
   machine — the same model answers.

## Clean up

```bash
docker stop iris && docker rm iris
docker rmi kutt/iris-mlops:1.0.0
```
