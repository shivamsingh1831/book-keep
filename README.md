# Dev
docker compose -f compose.dev.yaml build
docker compose -f compose.dev.yaml up -d

# Prod
docker compose -f compose.prod.yaml build
docker compose -f compose.prod.yaml up -d

docker compose logs -f backend

Just restart the container if they are only python specific changes:
docker-compose restart backend