# lab-ia

Configuraciones Docker para armar un laboratorio local de IA en casa con Ollama, Open WebUI, ChromaDB, una UI simple para administrar memoria RAG, SearXNG y un ejemplo experimental de llama.cpp sobre AMD/Vulkan.

This repository is documented in Spanish because it supports Spanish-language content. Third-party images and models keep their own licenses and terms.

El objetivo del repo es servir como base clonable y adaptable. No incluye modelos, datos persistentes ni imagenes custom privadas.

## Requisitos

- Linux recomendado para uso con GPU.
- Docker Engine y Docker Compose v2.
- Para NVIDIA: drivers NVIDIA y NVIDIA Container Toolkit.
- Para AMD/Vulkan: drivers Mesa/Vulkan funcionales y acceso a `/dev/dri`.
- Espacio en disco suficiente para modelos. Los modelos pueden ocupar varios GB.

## Estructura

```text
compose/                    Archivos Docker Compose principales
compose/experimental/       Setups locales/opcionales no reproducibles aun
dockerfiles/                Dockerfiles propios del proyecto
rag/                        App FastAPI simple para administrar documentos en ChromaDB
data/                       Datos locales, ignorados por git
```

## Uso Rapido

Ejecuta los comandos desde la raiz del repo. Asi Compose encuentra `.env` y las rutas relativas de los volumenes apuntan al directorio `data/` del proyecto.

Copiar variables de ejemplo si queres personalizar valores:

```bash
cp .env.example .env
```

Levantar Ollama con NVIDIA:

```bash
docker compose -f compose/nvidia-ollama.yml up -d
```

Descargar un modelo dentro del contenedor de Ollama:

```bash
docker compose -f compose/nvidia-ollama.yml exec ollama-nvidia ollama pull llama3.2
docker compose -f compose/nvidia-ollama.yml exec ollama-nvidia ollama list
```

Levantar Open WebUI, que se conecta a Ollama por la red Docker `lab-ia`:

```bash
docker compose -f compose/open-webui.yml up -d
```

Abrir:

```text
http://localhost:3000
```

Levantar ChromaDB + RAG Admin:

```bash
docker compose -f compose/rag-admin.yml up -d --build
```

Abrir:

```text
http://localhost:8081
```

## Red Docker

Los Compose principales usan una red compartida llamada `lab-ia`.

Desde el host se accede con `localhost:PUERTO_PUBLICADO`. Entre contenedores se usan nombres de servicio y puertos internos, por ejemplo:

```text
open-webui -> http://ollama-nvidia:11434
rag-admin  -> chroma:8000
```

No se usan redes externas obligatorias. Compose crea la red si no existe.

Si ejecutas Compose desde otra carpeta o queres forzar siempre el mismo nombre de proyecto, agrega `-p lab-ia` a los comandos.

## Variables

El archivo `.env.example` documenta los valores editables. Copialo a `.env` si queres modificar defaults.

Variables principales:

```env
WEBUI_SECRET_KEY=change-me
SEARXNG_BASE_URL=http://localhost:8080/
CHROMA_COLLECTION=lab_benchmarks
GGML_VK_VISIBLE_DEVICES=0
AMD_MODEL=/models/qwen2.5-coder-3b-instruct-q4_k_m.gguf
```

## Modelos

Los modelos no se versionan en este repo.

### Ollama

Los modelos de Ollama se descargan con `ollama pull` y quedan persistidos en `data/ollama`, montado dentro del contenedor como `/root/.ollama`.

Ejemplo:

```bash
docker compose -f compose/nvidia-ollama.yml up -d
docker compose -f compose/nvidia-ollama.yml exec ollama-nvidia ollama pull llama3.2
```

Tambien podes usar la CLI local de Ollama contra el puerto publicado:

```bash
OLLAMA_HOST=http://localhost:13070 ollama pull llama3.2
```

Cada usuario debe revisar la licencia y terminos de uso de los modelos que descarga.

### llama.cpp / GGUF

El Compose AMD/Vulkan usa archivos GGUF. Deben descargarse manualmente y colocarse en:

```text
data/amd_models/
```

El path por defecto es:

```text
/models/qwen2.5-coder-3b-instruct-q4_k_m.gguf
```

Se puede cambiar con `AMD_MODEL` en `.env`.

## Servicios Principales

### Ollama NVIDIA

Archivo:

```text
compose/nvidia-ollama.yml
```

Usa la imagen `ollama/ollama:0.15.0`, publica Ollama en `localhost:13070` y monta los modelos en `data/ollama`.

Por defecto usa la GPU NVIDIA con ID `0`:

```yaml
device_ids: ["0"]
```

Para ver las placas disponibles:

```bash
nvidia-smi
```

Si tu GPU no es la `0`, edita `device_ids` en el Compose.

### Open WebUI

Archivo:

```text
compose/open-webui.yml
```

Se conecta por defecto a:

```text
http://ollama-nvidia:11434
```

Esto requiere que Ollama y Open WebUI esten en la red `lab-ia`.

La UI queda disponible en:

```text
http://localhost:3000
```

Para un entorno real, cambia `WEBUI_SECRET_KEY` en `.env`.

### ChromaDB y RAG Admin

Archivo:

```text
compose/rag-admin.yml
```

Levanta ChromaDB y una UI FastAPI simple para agregar, borrar, listar y buscar documentos.

Datos persistentes:

```text
data/chroma
```

RAG Admin queda disponible en:

```text
http://localhost:8081
```

No expongas esta UI directamente a internet. No tiene autenticacion.

### ChromaDB Standalone

Archivo:

```text
compose/chroma.yml
```

Sirve si queres levantar solo ChromaDB sin RAG Admin. Si usas `rag-admin.yml`, no hace falta levantar este archivo aparte.

### SearXNG

Archivo:

```text
compose/searxng.yml
```

Default:

```text
http://localhost:8080/
```

Este Compose usa la configuracion default de la imagen oficial para evitar depender de archivos locales no incluidos en el repo.

Si queres acceder desde otros equipos de tu LAN, cambia `SEARXNG_BASE_URL` en `.env`, por ejemplo:

```env
SEARXNG_BASE_URL=http://192.168.1.50:8080/
```

### AMD / Vulkan / llama.cpp

Archivo:

```text
compose/amd-llamacpp.yml
```

Compila `llama.cpp` con backend Vulkan y ejecuta `llama-server` usando un modelo GGUF montado desde `data/amd_models`.

El contenedor necesita acceso a:

```text
/dev/dri
/usr/share/vulkan
/etc/vulkan
```

El dispositivo Vulkan visible se controla con:

```env
GGML_VK_VISIBLE_DEVICES=0
```

Para listar GPUs Vulkan en el host:

```bash
vulkaninfo --summary
```

Si tenes problemas de permisos con `/dev/dri`, revisa los grupos del host:

```bash
getent group video
getent group render
```

Los IDs numericos de esos grupos pueden variar segun distro. Ajusta `group_add` en el Compose si hace falta.

## Servicios Experimentales

Los archivos en `compose/experimental/` representan el setup local original para comparar GPUs mediante proxies, etiquetar metricas con `GPU_LABEL` y guardar resultados en SQLite.

No forman parte del flujo principal porque dependen de imagenes custom no incluidas en este repo:

```text
ollama-benchmark-proxy:latest
ollama-benchmark-proxy-rag:latest
ollama-benchmark-dashboard:latest
```

Tambien contienen nombres de placas, puertos y endpoints propios de un laboratorio especifico. Para publicarlos como funcionalidad general habria que agregar el codigo fuente, Dockerfiles y un Compose parametrizable.

Los proxies experimentales montan `data/sqlite` como `/data` y usan:

```text
DB_PATH=/data/ollama_metrics.db
```

En el setup original, las imagenes custom inicializan la base SQLite y crean las tablas si no existen. No hace falta versionar `ollama_metrics.db`.

Si vas a usar estos servicios y tu Docker no crea automaticamente el directorio del bind mount, crealo antes:

```bash
mkdir -p data/sqlite
```

## Puertos

| Servicio | Host | Contenedor |
| --- | ---: | ---: |
| Ollama NVIDIA | 13070 | 11434 |
| Open WebUI | 3000 | 8080 |
| RAG Admin | 8081 | 8080 |
| ChromaDB en `rag-admin.yml` | 8011 | 8000 |
| ChromaDB standalone | 8000 | 8000 |
| SearXNG | 8080 | 8080 |
| llama.cpp AMD/Vulkan | 8085 | 8080 |

Si un puerto esta ocupado, cambia el lado izquierdo del mapeo en el Compose.

## Datos Persistentes

Los datos locales viven bajo `data/` y no se suben a git.

Docker suele crear los directorios de bind mount si no existen. Si queres evitar problemas de permisos, podes crearlos antes:

```bash
mkdir -p data/ollama data/openwebui data/chroma data/amd_models data/sqlite
```

Ejemplos:

```text
data/ollama       Modelos descargados por Ollama
data/openwebui    Base local de Open WebUI
data/chroma       Datos de ChromaDB
data/amd_models   Modelos GGUF para llama.cpp
data/sqlite       Metricas de los servicios experimentales
```

## Seguridad

Este repo esta pensado para laboratorio local o red domestica. No expongas Ollama, ChromaDB, RAG Admin, Open WebUI o SearXNG directamente a internet sin autenticacion, reverse proxy y firewall.

Los datos en `data/` pueden contener documentos, embeddings, conversaciones, metricas y modelos. Tratalos como informacion sensible.

## Licencia

Este repo se publica bajo licencia MIT. Las imagenes, modelos y proyectos de terceros mantienen sus propias licencias. Los modelos no estan incluidos: cada usuario debe descargarlos y validar sus terminos de uso.

## Troubleshooting

### Open WebUI no ve Ollama

Verifica que Ollama este levantado y que ambos Compose usen la red `lab-ia`:

```bash
docker compose -f compose/nvidia-ollama.yml up -d
docker compose -f compose/open-webui.yml up -d
```

### Ollama no ve la GPU NVIDIA

Verifica drivers, NVIDIA Container Toolkit y el ID de GPU:

```bash
nvidia-smi
```

### llama.cpp no ve la GPU AMD/Vulkan

Verifica Vulkan y permisos de `/dev/dri`:

```bash
vulkaninfo --summary
getent group video
getent group render
```

### ChromaDB no persiste datos

Verifica que exista el directorio local o que Docker pueda crearlo:

```text
data/chroma
```

## Checklist Para Publicar

- No subir `.env`.
- No subir `data/`.
- No subir modelos `.gguf`.
- Revisar puertos publicados.
- Cambiar `WEBUI_SECRET_KEY` si se usa fuera de pruebas.
- Revisar IDs de GPU NVIDIA y Vulkan segun cada host.
- Revisar licencias de modelos descargados.
