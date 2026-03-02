🔨 Build Commands
1️⃣ Build Base Image (RARE)

Only required when ML / Torch / OCR libs change.

DOCKER_BUILDKIT=1 docker build -f Dockerfile.base -t bookkeepai-base .

2️⃣ Build App Image (COMMON)

Uses Dockerfile and the base image.

docker compose build


Force rebuild:

docker compose build --no-cache

▶️ Run the Application
Normal run:
docker compose up

Rebuild + run:
docker compose up --build

Detached mode: Run this to start the project
docker compose up -d

🧪 Debugging Commands
List running containers:
docker compose ps

Check logs:
docker compose logs -f backend

Enter backend container:
docker exec -it bookkeepai-backend bash

Check installed library inside container:
docker run --rm bookkeepai-backend pip show torch

🧹 Cleanup Commands
Remove unused Docker objects:
docker system prune -f

recommended
Remove unused images:
docker image prune -f


Remove everything (⚠️ destructive):
docker system prune -a -f --volumes