# HW3 Load Test Report

## Environment

- Deployment target: Minikube namespace `ml-service`
- Monitoring stack: VictoriaMetrics + Grafana + Loki + Promtail
- API under test: REST API `http://localhost:8000`
- Metrics endpoint: `http://localhost:8000/metrics`
- Grafana dashboard: `ML Service Observability`

## Executed Scenarios

- `make loadtest-smoke`
- `make loadtest-baseline`
- `make loadtest-stress`

## Collected Artifacts

- Grafana screenshot: `docs/hw3/grafana-dashboard.png`
  - В текущем коммите это placeholder PNG; для финальной сдачи лучше заменить на живой скрин из Grafana во время baseline или stress прогона.
- Locust HTML reports:
  - `docs/hw3/locust-smoke.html`
  - `docs/hw3/locust-baseline.html`
  - `docs/hw3/locust-stress.html`
- Locust CSV reports:
  - `docs/hw3/locust-smoke_*`
  - `docs/hw3/locust-baseline_*`
  - `docs/hw3/locust-stress_*`

## Results Summary

- Smoke (`5 users`, `2 min`)
  - Aggregated: `292` requests, `0` failures, `2.45 req/s`
  - Aggregated latency: `p50=11 ms`, `p95=34 ms`, `p99=77 ms`, `max=100 ms`
  - Predict endpoint: `127` requests, `avg=17.51 ms`, `p50=15 ms`, `p95=36 ms`, `p99=63 ms`
- Baseline (`20 users`, `5 min`)
  - Aggregated: `2954` requests, `0` failures, `9.88 req/s`
  - Aggregated latency: `p50=8 ms`, `p95=27 ms`, `p99=69 ms`, `max=260 ms`
  - Predict endpoint: `1128` requests, `avg=14.18 ms`, `p50=11 ms`, `p95=31 ms`, `p99=80 ms`
- Stress (`50 users`, `5 min`)
  - Aggregated: `7341` requests, `0` failures, `24.57 req/s`
  - Aggregated latency: `p50=6 ms`, `p95=22 ms`, `p99=52 ms`, `max=110 ms`
  - Predict endpoint: `2793` requests, `avg=11.67 ms`, `p50=8 ms`, `p95=26 ms`, `p99=57 ms`

По итогам всех трёх прогонов REST API сохранил `0.00%` error rate и не показал деградации на уровне application endpoints.

## Observations and Bottlenecks

- Самым тяжёлым endpoint во всех прогонах оставался `POST /api/v1/models/{id}/predict`, что ожидаемо из-за загрузки модели и самого инференса.
- Даже на stress-профиле error rate не вырос и не появились 5xx ответы; контролируемые `404` на невалидный `model_id` отрабатывали штатно.
- Max latency на baseline была выше (`260 ms`), чем на stress (`110 ms`), что похоже на разовые холодные обращения и джиттер окружения, а не на saturation сервиса.
- По логам приложения и итогам прогонов явных узких мест в MinIO, DVC или загрузке модели не проявилось; основная задержка оставалась внутри predict path.
- Предупреждения Docker про `linux/amd64` на `arm64` связаны с тем, что образы ClearML запускаются под эмуляцией на Apple Silicon. Это не ломает HW3, но может слегка замедлять вспомогательные ClearML контейнеры.

## Conclusions

- Сервис стабильно выдержал smoke, baseline и stress профили без ошибок и без деградации пользовательских REST endpoint.
- Основная задержка ожидаемо приходилась на `predict`, но даже на stress нагрузке она осталась в комфортных пределах: `p95=26 ms`, `p99=57 ms`.
- Собранный стек VictoriaMetrics + Grafana + Loki покрывает RPS, latency, error rate, inference latency и логи, поэтому поведение сервиса под нагрузкой наблюдаемо и объяснимо.
