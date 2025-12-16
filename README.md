# 🕸️ Code Dependency Analyzer (MVP)

Un backend robusto y escalable para analizar repositorios de código, generar grafos de dependencias y calcular métricas de calidad de software (Fan-in, Fan-out, etc.).

Construido con una arquitectura orientada a microservicios utilizando **FastAPI** para la API y **RQ (Redis Queue)** para el procesamiento asíncrono en background.

## 🚀 Features

*   **Multilenguaje**: Soporte nativo para **JavaScript** y **TypeScript** (extensible a C#, Python, etc. mediante Tree-sitter).
*   **Análisis de Grafos**: Genera un grafo dirigido de dependencias y detecta ciclos.
*   **Métricas**: Calcula métricas clave por archivo:
    *   **Fan-in/Fan-out**: Grado de acoplamiento.
    *   **Instability**: Medida de estabilidad basada en dependencias.
*   **Arquitectura Escalable**:
    *   API asíncrona (FastAPI).
    *   Cola de trabajos distribuida (Redis + RQ).
    *   Persistencia relacional (PostgreSQL).

## 🛠️ Stack Tecnológico

*   **Lenguajes**: Python 3.11+
*   **Framework Web**: FastAPI
*   **Database**: PostgreSQL 15
*   **Queue/Cache**: Redis 7
*   **Parsing**: Tree-sitter (Bindings de Python)
*   **Containerization**: Docker & Docker Compose

## ⚡ Quick Start

### Prerrequisitos
*   Docker
*   Docker Compose

### Pasos para levantar

1.  **Clonar el repositorio**:
    ```bash
    git clone <tu-repo-url>
    cd code-dependency-analyzer
    ```

2.  **Iniciar los servicios**:
    Construye las imágenes y levanta los contenedores en segundo plano.
    ```bash
    docker-compose up -d --build
    ```

3.  **Inicializar la Base de Datos**:
    Ejecuta las migraciones de Alembic para crear las tablas.
    ```bash
    docker-compose run --rm api alembic upgrade head
    ```

4.  **¡Listo!**
    *   API Docs: `http://localhost:8000/docs`
    *   Health Check: `http://localhost:8000/api/health`

## 🔑 Autenticación

El API está protegida por una API Key simple.
*   **Header**: `X-API-Key`
*   **Valor Default**: `dev-secret-key` (Configurable en `.env` o `docker-compose.yml`)

## 📖 Uso Básico (API)

### 1. Crear un Proyecto
```http
POST /api/v1/projects/
{ "name": "Mi Proyecto" }
```

### 2. Subir un ZIP para análisis
```http
POST /api/v1/projects/{project_id}/analyses
Content-Type: multipart/form-data
file: @source_code.zip
```

### 3. Obtener Resultados (Grafo y Métricas)
```http
GET /api/v1/projects/{project_id}/analyses/{analysis_id}/graph
```

## 📂 Estructura del Proyecto

```
.
├── app/
│   ├── api/            # Endpoints y Rutas
│   ├── core/           # Configuración, DB, Seguridad
│   ├── models/         # Modelos SQLAlchemy
│   ├── parsers/        # Lógica de Tree-sitter (JS/TS)
│   ├── services/       # Storage, Archive, Queue utils
│   ├── worker_jobs/    # Lógica del Pipeline de Análisis
│   ├── main.py         # Entrypoint API
│   └── worker.py       # Entrypoint Worker
├── alembic/            # Migraciones de DB
├── docker-compose.yml  # Orquestación
└── Dockerfile          # Definición de contenedor
```

---
*Hecho con ❤️ y Python.*
