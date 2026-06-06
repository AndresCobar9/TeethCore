# 🦷 TeethCore Backend — Guía de inicio rápido

## Requisitos previos

- Python 3.13+
- Acceso a la instancia de Cloud SQL (`146.148.54.128`)

---

## Levantar el servidor

```bash
# 1. Ir al directorio del backend
cd Projects/TeethCore/backend

# 2. Activar el entorno virtual
source env/bin/activate

# 3. Instalar dependencias (solo la primera vez o si cambian)
pip install -r requirements.txt

# 4. Arrancar el servidor en modo desarrollo
uvicorn app.main:app --reload --port 8000
```

El servidor queda disponible en `http://localhost:8000`

---

## URLs útiles

| URL | Descripción |
|-----|-------------|
| `http://localhost:8000/docs` | Swagger UI (probar endpoints) |
| `http://localhost:8000/redoc` | Documentación ReDoc |
| `http://localhost:8000/health` | Health check |

---

## Migraciones (cuando cambies modelos)

```bash
# Generar migración automática
alembic revision --autogenerate -m "descripcion_del_cambio"

# Aplicar migraciones pendientes
alembic upgrade head

# Ver revisión actual
alembic current
```

---

## Variables de entorno

El archivo `.env` ya está configurado con las credenciales de Cloud SQL. Si necesitas recrearlo:

```bash
cp .env.example .env
# Editar .env con las credenciales reales
```
