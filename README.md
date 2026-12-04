# ⚡ AWS Serverless Order Processor (Lambda + SQS)

> **ES:** Procesador de órdenes **Serverless** y orientado a eventos en **AWS** (**Lambda + SQS + Dead-Letter Queue + AWS SAM**). Implementa idempotencia, manejo de fallos parciales por lote (`ReportBatchItemFailures`), cálculo de IVA (19%) y logs estructurados en JSON para CloudWatch.  
> **EN:** Event-driven **AWS Serverless** order processor (**Lambda + SQS + Dead-Letter Queue + AWS SAM**) featuring idempotency checks, partial batch failure reporting (`ReportBatchItemFailures`), tax calculation, and structured JSON logging for CloudWatch.

![AWS Lambda](https://img.shields.io/badge/AWS-Lambda-FF9900?style=for-the-badge&logo=awslambda&logoColor=white)
![AWS SQS](https://img.shields.io/badge/AWS-SQS%20%2B%20DLQ-FF4F8B?style=for-the-badge&logo=amazonwebservices&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-CI-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

---

## 🏗️ Arquitectura Serverless / Serverless Architecture

```mermaid
flowchart LR
    P["Order Producer / API"] --> Q["Amazon SQS\n(OrdersQueue)"]
    Q --> L["AWS Lambda\n(lambda_handler.py)"]
    L -->|Success| CW["CloudWatch JSON Logs\n& Downstream Store"]
    L -->|Partial Batch Failure| Q
    Q -->|Max Retries Exceeded| DLQ["Amazon SQS DLQ\n(OrdersDLQ)"]
```

## ✨ Características / Features

- **Partial Batch Failure:** Retorna `batchItemFailures` para que AWS SQS reintente solo los mensajes fallidos sin reprocesar los exitosos.
- **Idempotencia:** Evita procesar dos veces el mismo `order_id` dentro de un flujo de reintentos.
- **Observabilidad:** Logs estructurados en JSON listos para consultas con **Amazon CloudWatch Logs Insights**.
- **Infraestructura como Código:** Incluye `template.yaml` de **AWS SAM** con cola SQS, Dead-Letter Queue (`maxReceiveCount: 3`) y función Lambda Python 3.12.

---

## 🚀 Inicio Rápido / Quickstart

```bash
# Simular localmente un evento batch de AWS SQS
python lambda_handler.py sample_sqs_event.json

# Ejecutar pruebas unitarias
python -m unittest discover -v

# Desplegar en AWS con SAM CLI (opcional)
sam build && sam deploy --guided
```

---

## 📂 Estructura / Project Structure

```text
aws-serverless-order-processor/
├── lambda_handler.py        # AWS Lambda SQS handler, idempotency & JSON logger
├── template.yaml            # AWS SAM IaC template (SQS + DLQ + Lambda)
├── sample_sqs_event.json    # Sample SQS batch event with valid & malformed messages
├── test_lambda_handler.py   # Unit tests for batch processing, idempotency & failures
└── .github/workflows/ci.yml # Automated CI tests
```

---

## 👤 Autor / Author

**Federico Moza** — Junior Developer · Cloud Engineer · AI Engineer · Data Engineer  
🌐 [federicomoza.github.io](https://federicomoza.github.io) · 🐙 [@federicomoza](https://github.com/federicomoza)
