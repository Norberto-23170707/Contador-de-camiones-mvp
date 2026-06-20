# Conteo Dashboard

Sistema web para recibir eventos de conteo de pasajeros desde Raspberry Pi instaladas en camiones y mostrar un dashboard para operadores de flota.

**Stack:** Python, FastAPI, PostgreSQL, SQLAlchemy, Jinja2, Bootstrap 5, Chart.js, Uvicorn.

**Arquitectura:** Raspberry Pi → POST HTTPS → FastAPI → PostgreSQL/Supabase → Dashboard web.

---

## Requisitos

- Python 3.11+
- PostgreSQL 14+ (local, Supabase o Railway)

---

## Instalación local

### 1. Clonar o entrar al proyecto

```bash
cd conteo-dashboard
```

### 2. Crear entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate   # macOS / Linux
# venv\Scripts\activate    # Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Copia el archivo de ejemplo y edítalo:

```bash
cp .env.example .env
```

Variables:

| Variable       | Descripción                                      |
|----------------|--------------------------------------------------|
| `DATABASE_URL` | URL de conexión PostgreSQL                       |
| `APP_NAME`     | Nombre mostrado en el dashboard                  |
| `SEED_DATA`    | `true` para crear cliente y camión de prueba     |

Ejemplo local:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/conteo
APP_NAME=Conteo Pasajeros
SEED_DATA=true
```

> **Supabase:** usa la connection string del panel (modo *Session* o *Transaction*). Railway y Supabase entregan URLs con `postgres://`; la app las convierte automáticamente a `postgresql://`.

### 5. Crear base de datos (local)

```bash
createdb conteo
```

Las tablas se crean automáticamente al iniciar la aplicación.

### 6. Ejecutar localmente

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Abre [http://localhost:8000](http://localhost:8000).

---

## Datos de prueba (seed)

Con `SEED_DATA=true`, al arrancar se crea:

| Recurso   | Valor                          |
|-----------|--------------------------------|
| Cliente   | Transportes Demo SA de CV      |
| Camión    | Camión 01 — placa ABC-1234     |
| API Key   | `demo-api-key-camion-01`       |
| Ruta      | Centro - Norte                 |

Para desactivar el seed en producción: `SEED_DATA=false`.

---

## API — Enviar evento de conteo

### Endpoint

```
POST /api/conteo
```

### Headers

```
Content-Type: application/json
X-API-Key: demo-api-key-camion-01
```

### Body (JSON)

```json
{
  "evento_uid": "evt-20250619-001",
  "timestamp": "2025-06-19T14:30:00-06:00",
  "evento": "subio",
  "track_id": 42,
  "total_subieron": 15,
  "total_bajaron": 3,
  "dentro": 12
}
```

### Respuestas

| Caso              | HTTP | Body                                      |
|-------------------|------|-------------------------------------------|
| Evento guardado   | 200  | `{"status": "ok", "evento_id": 1}`        |
| Duplicado (reenvío)| 200 | `{"status": "duplicado_ignorado"}`        |
| API key inválida  | 401  | `{"detail": "API key inválida"}`          |

### Ejemplo con curl

```bash
curl -X POST http://localhost:8000/api/conteo \
  -H "Content-Type: application/json" \
  -H "X-API-Key: demo-api-key-camion-01" \
  -d '{
    "evento_uid": "evt-20250619-001",
    "timestamp": "2025-06-19T14:30:00-06:00",
    "evento": "subio",
    "track_id": 42,
    "total_subieron": 15,
    "total_bajaron": 3,
    "dentro": 12
  }'
```

Reenviar el mismo `evento_uid` devuelve `duplicado_ignorado` (idempotencia para Raspberry Pi sin conexión estable).

### Endpoints JSON para gráficas

```
GET /api/resumen
GET /api/camiones/{id}/serie
```

---

## Dashboard web

| Ruta              | Descripción                          |
|-------------------|--------------------------------------|
| `/`               | Resumen del día y gráfica por hora   |
| `/camiones`       | Listado de flota                     |
| `/camiones/{id}`  | Detalle, gráfica y eventos recientes |
| `/reportes`       | Reportes filtrables por fecha/camión |
| `/health`         | Health check                         |

---

## Despliegue en Railway

1. Crea un proyecto en [Railway](https://railway.app).
2. Agrega un servicio **PostgreSQL**.
3. Agrega un servicio desde este repositorio (GitHub o `railway up`).
4. En el servicio web, configura variables:

   ```
   DATABASE_URL=${{Postgres.DATABASE_URL}}
   APP_NAME=Conteo Pasajeros
   SEED_DATA=false
   ```

5. Railway detecta `Procfile` y `railway.json`. El comando de inicio es:

   ```
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```

6. Genera un dominio público en **Settings → Networking**.

---

## Estructura del proyecto

```
conteo-dashboard/
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   ├── auth.py
│   ├── routes/
│   │   ├── api.py
│   │   └── dashboard.py
│   ├── templates/
│   └── static/
├── requirements.txt
├── Procfile
├── railway.json
├── .env.example
└── README.md
```

---

## Modelo de datos

- **clientes** — empresas de transporte
- **camiones** — unidades con `api_key` para autenticación
- **eventos_conteo** — eventos únicos por `evento_uid` (índice único)

Zona horaria del dashboard: **América/Ciudad de México**.
