# Security Policy

Este proyecto esta pensado para laboratorio local o red domestica.

No expongas directamente a internet servicios como Ollama, ChromaDB, RAG Admin, Open WebUI, SearXNG o llama.cpp sin autenticacion, reverse proxy y firewall.

## Datos Sensibles

El directorio `data/` puede contener modelos, documentos, embeddings, conversaciones, bases SQLite y metricas. No lo subas a git ni lo compartas sin revisar su contenido.

## Secretos

No publiques `.env`. Usa `.env.example` como plantilla y cambia valores como `WEBUI_SECRET_KEY` en entornos reales.

## Modelos

Los modelos no estan incluidos en este repo. Cada usuario debe descargar sus modelos y revisar sus licencias, restricciones y terminos de uso.

## Reportes

Si publicas este repo y queres recibir reportes de seguridad, agrega en esta seccion el canal de contacto que prefieras.
