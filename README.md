# Hack Infra Futuro 2026

Proyecto del equipo para Hack Infra Futuro 2026.

**Track 01 · Sociedad, Ciudades y Territorio (CChC)**

## El problema

(por definir)

## Qué hace

(por definir)

## Fuentes de datos

(por definir)

## Estructura

```
data/raw/          archivos originales (no se suben al repo)
data/processed/    tablas limpias en parquet
notebooks/         exploración
src/proyecto/      lógica principal y servidor MCP
app/               pantalla Streamlit para la demo
```

## Cómo correrlo

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run app/app.py
fastmcp dev src/proyecto/server.py
```

En Windows (PowerShell), activa el entorno con `.venv\Scripts\Activate.ps1` y copia el archivo de entorno con `copy .env.example .env`.

## Equipo

(agregar nombres)
