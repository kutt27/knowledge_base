**Objective:**
- You are able to tranform your project into a docker image.
- Run it as a docker container
- Inspect the container
- Run some telemetry
- Publish it to Docker Hub with proper tags and production versioning

## Things you should know

Almost everything in Docker comes down to four objects. 

1. Docker image
2. Docker container
3. Docker volume
4. Docker networking

### Images

An image is a read-only template that bundles an app together with everything it needs to run. At first you rarely build one by hand; you pull it from a registry like Docker Hub. The `docker pull` command fetches an image, `docker images` lists what you have locally, and `docker rmi` removes one you no longer need:

```bash
docker pull nginx
docker images
docker rmi nginx
```

Images are built from layers, and each layer is cached. When two images share a base, Docker stores that base once and reuses it. It is also why a change near the top of a Dockerfile can rebuild almost nothing while a change near the bottom rebuilds a lot.

### Containers

A container is a running instance of an image, with a thin writable layer on top. The image itself stays untouched; anything written during the container's life goes into that disposable layer. This is the lifecycle you will type over and over:

```bash
docker run -d -p 8080:80 --name web nginx
docker ps
docker logs web
docker exec -it web sh
docker stop web
docker start web
docker rm web
```

Detached mode with `-d` runs the container in the background so your terminal stays free. `docker ps` shows what is currently running, and adding `-a` includes the stopped ones. `docker exec` drops you inside a running container, which is the fastest way to poke around when something misbehaves. And `docker rm` deletes the container for good, which is exactly why its writable layer cannot be trusted with anything important.

### Volumes

Because a container's own storage disappears with it, anything worth keeping has to live outside. A volume is storage on the host that Docker manages and mounts into a container, so the data survives even when the container is replaced. Create one, then attach it at the path where the app expects to write:

```bash
docker volume create pgdata
docker run -d --name db \
  -e POSTGRES_PASSWORD=secret \
  -v pgdata:/var/lib/postgresql/data \
  postgres
```

There is a second option called a bind mount, which maps a folder from your own machine straight into the container. Use a named volume as above for data that must persist, like a database, and use a bind mount when you want live code edits to show up instantly during development:

```bash
docker run -d -p 3000:3000 -v $(pwd):/app my-api
```

`docker volume ls` lists volumes and `docker volume rm` removes them. 

> Containers are meant to be thrown away, therefore, if anything that needs persistence, we should keep that in volume or bind it to our own vm/host device.

### Networking

Every container gets a network interface. By default it lands on Docker's bridge network, where it can reach the outside world but cannot reach other containers by name. Port mapping is how the outside reaches in:

```bash
docker run -d -p 8080:80 nginx
```

That maps host port 8080 to container port 80. The host side is what you open in the browser; the container side is what the app is actually listening on, and the two numbers do not have to match. Keep this in mind, because the practice project uses exactly that split.

When containers need to talk to each other, put them on the same user-defined network. Docker runs a small DNS service on that network, so every container answers to its own name instead of an IP address:

```bash
docker network create app-net
docker run -d --name db --network app-net postgres
docker run -d --name api --network app-net my-api
```

Now the API can connect to `db:5432` directly. This is the same trick Compose performs for you later, and it is the most common source of confusion, so it is worth doing once by hand before Compose hides it.

```mermaid
graph LR
    api["api container<br/>172.18.0.3"] -- "postgres://db:5432" --> dns["Embedded DNS<br/>127.0.0.11"]
    dns -- "db → 172.18.0.2" --> api
    api -- "172.18.0.2:5432" --> db["db container<br/>172.18.0.2"]
    api -.-> br["app-net bridge<br/>(Linux bridge)"]
    db -.-> br
```

## Dockerfile

Every Dockerfile have the same structure how big or small it is. 

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

`FROM` picks the base image everything else is built on. `WORKDIR` sets the folder inside the image where the following commands run. `COPY` brings files from your project into the image, and the first one copies only the dependency list. `RUN` executes a command while building, which is where dependencies get installed. The second `COPY` brings in the rest of your source. `EXPOSE` documents the port the app listens on, and `CMD` is the command that actually starts when the container runs.

The one subtlety is why the dependencies get their own `COPY` line before the source. Docker caches each step, so as long as `requirements.txt` has not changed, it reuses the installed-dependency layer and only redoes the steps below it. When you edit your source code, the install step is skipped entirely and rebuilds stay fast. Reorder those two lines and every code change reinstalls everything.

## Practice

For practice, we use a small FastAPI application backed by a Postgres database. Go to [github.com/marciovrl/fastapi](https://github.com/marciovrl/fastapi). Clone ig.

```bash
git clone https://github.com/marciovrl/fastapi.git
cd fastapi
docker compose up -d --build
```

Once it is running, open its interactive API documentation in the browser:

```
http://127.0.0.1:8002/docs
```

Notice the port. Compose maps host port 8002 to container port 8000, and the app itself listens on 8000, which is the exact host-versus-container split from the networking section. You reach it on 8002; the container knows nothing about that number. 

```bash
docker compose ps
docker compose logs -f app
docker compose down
```

Read the Dockerfile for this application.

```dockerfile
FROM python:3.8.1-alpine

WORKDIR /src

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

COPY ./requirements.txt /src/requirements.txt

RUN set -eux \
    && apk add --no-cache --virtual .build-deps build-base \
    libressl-dev libffi-dev gcc musl-dev python3-dev \
    postgresql-dev \
    && pip install --upgrade pip setuptools wheel \
    && pip install -r /src/requirements.txt \
    && rm -rf /root/.cache/pip

COPY . /src/
```

The Compose file defines the two services and how they connect:

```yaml
version: "3.7"

services:
  app:
    build: .
    container_name: app
    command: uvicorn app.main:app --reload --workers 1 --host 0.0.0.0 --port 8000
    volumes:
      - ./:/src/
    ports:
      - 8002:8000
    environment:
      - DATABASE_URL=postgresql://fastapi:fastapi@db/fastapi

  db:
    image: postgres:12.1-alpine
    container_name: db
    volumes:
      - postgres_data:/var/lib/postgresql/data/
    environment:
      - POSTGRES_USER=fastapi
      - POSTGRES_PASSWORD=fastapi
      - POSTGRES_DB=fastapi

volumes:
  postgres_data:
```

There is a lot worth noticing here. The `app` service builds from the Dockerfile in the same folder, while the `db` service just pulls the official Postgres image. The `- ./:/src/` line is a bind mount, so live edits to the code appear inside the container instantly. The `DATABASE_URL` points at the hostname `db`, not `localhost`, which is the user-defined network doing its job: Compose puts both services on one network and lets the app find the database by service name. And the named volume `postgres_data` holds the database files outside the container, so the data survives a restart. Run the tests to see the two services talking:

```bash
docker compose exec app pytest test/test.py
```

## Machine learning example (MLOps)

The same packaging ideas apply to machine learning, with one extra twist: the model itself is a build artifact. The [`mlops`](./mlops) folder contains a small container that trains an Iris classifier **during the image build**, bakes the artifact in, and serves predictions over HTTP with FastAPI. It is a teaching-sized example of reproducible ML environments — pinned versions, a fixed `random_state`, and a model versioned together with the code that produced it.

```bash
cd mlops
docker build -t kutt/iris-mlops:1.0.0 .
docker run -d --name iris -p 8000:8000 kutt/iris-mlops:1.0.0
curl http://127.0.0.1:8000/health
```

See [`mlops/README.md`](./mlops/README.md) for the full walkthrough and exercises.

## Keeping builds lean

A build sends a context to the daemon, and by default that means everything in your folder. Add a `.dockerignore` so the waste never leaves your machine:

```gitignore
__pycache__
*.pyc
.git
.env
.venv
```

This keeps dependency folders, secrets, and build output out of the image. The result is a faster, smaller, safer build, and it also stops leaking a local `.env` into an image you might share.

## Publishing to Docker Hub

An image that only lives on your laptop is not deployed, it is just built. Getting it to a **registry** is what turns it into something a server, a teammate, or a CI runner can pull by name. We will use the same FastAPI app from the practice section so the commands match a real project.

### The image name is the address

Before pushing anything, understand that an image name is not a filename, it is a full address:

```
registry/namespace/repository:tag
```

For Docker Hub the registry part is implicit, so what you actually type is `username/repository:tag`:

```bash
# build and name it at the same time
docker build -t kutt/fastapi-demo:1.0.0 .

# what you now have locally
docker images kutt/fastapi-demo
```

`kutt` is the Docker Hub namespace, `fastapi-demo` is the repository, and `1.0.0` is the tag. If you leave the tag off, Docker silently applies `latest`, which is a convenience, not a version.

### Logging in

`docker push` has no idea who you are until you authenticate once. The CLI stores a token in `~/.docker/config.json`, so you rarely repeat this:

```bash
docker login
# or non-interactive in CI, reading the token from an env var
echo "$DOCKERHUB_TOKEN" | docker login -u "$DOCKERHUB_USERNAME" --password-stdin
```

Use a **personal access token** from Docker Hub, never your account password, and always pipe it with `--password-stdin` so the secret does not end up in your shell history or a CI log.

### Tagging: one build, many names

Here is the mental model that makes tagging click: a tag is just a movable label pointing at an image **digest**. You can stick as many labels on the same digest as you want, and pushing them uploads nothing twice:

```bash
# tag the build we already made with several meaningful labels
docker tag kutt/fastapi-demo:1.0.0 kutt/fastapi-demo:1.0
docker tag kutt/fastapi-demo:1.0.0 kutt/fastapi-demo:1.0.0
docker tag kutt/fastapi-demo:1.0.0 kutt/fastapi-demo:latest
docker tag kutt/fastapi-demo:1.0.0 kutt/fastapi-demo:$(git rev-parse --short HEAD)

# push every label at once
docker push --all-tags kutt/fastapi-demo
```

That publish leaves you with a production version, a minor version that will follow patches, a latest pointer, and an immutable git-sha tag that says exactly which commit produced the image.

A practical tagging scheme for production:

| Tag | Purpose | Safe to overwrite? |
| --- | --- | --- |
| `1.0.0` | immutable release | never |
| `1.0` | moves with patch releases | yes |
| `1` | moves with minor releases | yes |
| `latest` | newest, for humans trying it out | yes |
| `sha-a1b2c3d` | exact commit, for deploys and rollbacks | never |

The rule that saves you in an incident: **deploy by immutable tag or digest, never by `latest`.** `latest` is a moving target, so two servers pulling it at different times can run different code while both claiming to be "the latest".

### Pushing

```bash
docker push kutt/fastapi-demo:1.0.0
docker push kutt/fastapi-demo:1.0
docker push kutt/fastapi-demo:latest
docker push kutt/fastapi-demo:sha-a1b2c3d
```

Each push prints the layers it uploads and the ones the registry already had. Only the layers that changed go over the wire, which is the same layer caching from earlier, now working across the network.

### Verify what actually landed

Never assume the push did what you meant. Check the registry, not your local copy:

```bash
# what tags exist remotely
docker manifest inspect kutt/fastapi-demo:1.0.0 | grep -i tag

# the digest this tag points to right now
docker inspect --format='{{index .RepoDigests 0}}' kutt/fastapi-demo:1.0.0
```

That digest, `kutt/fastapi-demo@sha256:...`, is the only truly immutable reference. Pin it in your deployment manifests when you need a guarantee that the same bytes run everywhere.

### Pulling it down like production would

On any other machine, the whole build never has to happen:

```bash
docker pull kutt/fastapi-demo:1.0.0
docker run -d --name fastapi-demo -p 8002:8000 kutt/fastapi-demo:1.0.0
```

Notice the image no longer needs the Compose file or the source folder, it carries all of it. And if the repository is private, the machine runs `docker login` first, exactly as you did on your laptop.

### Building for the servers you actually deploy to

A laptop with Apple Silicon or a modern AMD chip builds `linux/amd64`, but production hosts are often `amd64` too, and sometimes `arm64`. If your image only exists for one architecture, the other host fails at pull time with "no matching manifest". Build both from one command:

```bash
docker buildx create --use
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t kutt/fastapi-demo:1.0.0 \
  -t kutt/fastapi-demo:latest \
  --push .
```

`buildx` produces a **multi-arch manifest**, a single tag that resolves to the correct image per CPU architecture. That is the difference between "works on my machine" and "works on the machine we deploy to", which is the entire promise Docker made at the start of these notes.

### The release loop, end to end

Put the whole thing together and a release is five steps:

```bash
# 1. build once, tagged with the version
docker build -t kutt/fastapi-demo:1.0.0 .

# 2. smoke-test that exact image before it leaves your machine
docker run --rm -p 8002:8000 kutt/fastapi-demo:1.0.0

# 3. add the aliases and the traceable sha
docker tag kutt/fastapi-demo:1.0.0 kutt/fastapi-demo:1.0
docker tag kutt/fastapi-demo:1.0.0 kutt/fastapi-demo:latest
docker tag kutt/fastapi-demo:1.0.0 kutt/fastapi-demo:sha-$(git rev-parse --short HEAD)

# 4. publish
docker push --all-tags kutt/fastapi-demo

# 5. roll forward or back by changing one tag, nothing else
```

The important habit is step 2. A tag you pushed is a tag the world can pull, so test the image you just built, not a rebuild of it. And when something breaks in production, rolling back means deploying the previous immutable tag or digest, not retracing your steps and hoping the rebuild matches. 


