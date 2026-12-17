# Счётчик нажатий: начальная версия (ручной деплой)

Нужны Docker, minikube и kubectl.

## Первый запуск

    minikube start --driver=docker
    docker build -t api:v1 ./api
    docker build -t web:v1 ./web
    minikube image load api:v1
    minikube image load web:v1
    kubectl apply -f k8s/
    kubectl rollout status deployment/api-deployment
    kubectl rollout status deployment/web-deployment
    minikube service web-service --url

## Новый релиз

1. Собрать образ с новым тегом (v2) и загрузить его в minikube.
2. Изменить тег в k8s/*-deployment.yaml.
3. Выполнить kubectl apply -f k8s/ и kubectl rollout status.

Откат: kubectl rollout undo deployment/<имя>.
