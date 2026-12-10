# 🕷️ Asistente E.V.

![Status: Core Completed](https://img.shields.io/badge/Status-Core_Completed-brightgreen)
![React](https://img.shields.io/badge/Frontend-React_+_Vite-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688)
![Docker](https://img.shields.io/badge/Infra-Docker_Compose-2496ED)
![PostgreSQL](https://img.shields.io/badge/DB-PostgreSQL_pgvector-336791)

[🇪🇸 Español](#-español) | [🇬🇧 English](#-english)

---

## 🇪🇸 Español

**E.V.** (inspirado en la asistente de Spider-Man en *Brand New Day*) es una aplicación web donde interactúas mediante voz con un sistema de agentes de IA que actúa como tu asistente personal. Este repositorio contiene la arquitectura full-stack completa del proyecto, dockerizada en tres servicios independientes (Frontend, Backend y Base de Datos) y orquestada en local con **Docker Compose**.

### 🚀 Estado Actual
El núcleo funcional del proyecto está **completado (Fases 1 a 5)**. E.V. ya permite interactuar por voz para gestionar **Google Workspace** (Calendar, Drive, Gmail), **GitHub**, **Spotify**, **Google Weather API** y un módulo propio de **Notas con memoria semántica** impulsado por `pgvector`.

### 🧠 Arquitectura de Agentes e IA
Cada dominio funcional cuenta con un agente especializado definido con prompts específicos en **LangChain** y ejecutado sobre **Groq**:
- **GPT-OSS-20B:** Encargado del enrutamiento inicial de intenciones (priorizando baja latencia) y de los agentes de respuesta rápida (Calendar, Gmail, GitHub, Spotify y Weather).
- **GPT-OSS-120B:** Reservado para el tratamiento de textos largos y mayor contexto en los agentes de **Google Drive** y **Notas**.
- **Voz en el cliente:** El reconocimiento y la síntesis de voz se delegan al navegador mediante la **Web Speech API** nativa en React para mantener el backend ligero y minimizar la latencia.

### 💻 Tecnologías Core
- **Frontend:** React con Vite y Web Speech API.
- **Backend:** FastAPI (Python), LangChain y `requests-oauthlib`.
- **Base de Datos:** PostgreSQL con la extensión `pgvector`.
- **Infraestructura:** Docker y Docker Compose (3 contenedores independientes).
- **IA & LLMs:** Groq (`GPT-OSS-20B` y `GPT-OSS-120B`).

### 🛠️ Instalación y Uso

1. **Requisitos previos:** Asegúrate de tener Docker y Docker Compose instalados en tu sistema.
2. **Clonar el repositorio:**
   ```bash
   git clone https://github.com/tu-usuario/asistente-ev.git
   cd asistente-ev
   ```
3. **Configurar Variables de Entorno:**
   Crea tu archivo local de configuración a partir de la plantilla:
   ```bash
   cp .env.example .env
   ```
   *Abre el archivo `.env` y rellena tus credenciales (ver sección "Configuración de Credenciales" más abajo).*
4. **Levantar servicios:**
   ```bash
   docker-compose up -d --build
   ```
5. **Accesos:**
   - **Backend (Swagger):** `http://127.0.0.1:8000/docs`
   - **Interfaz Gráfica (UI):** `http://127.0.0.1:3000`

### 🔑 Configuración de Credenciales
Para que E.V. pueda acceder a tus servicios, rellena el archivo `.env` con tus propias credenciales. Las **URL de redirección (Callback URI)** para los servicios OAuth deben configurarse estrictamente como: `http://127.0.0.1:8000/callback` (o la ruta específica que definas en FastAPI, como `/auth/google/callback`).

- **Google Workspace (Calendar / Drive / Gmail):**
  1. Ve a [Google Cloud Console](https://console.cloud.google.com/), crea un proyecto y habilita "Google Calendar API", "Google Drive API" y "Gmail API".
  2. Configura la "Pantalla de consentimiento de OAuth" (añade tu propio correo como usuario de prueba).
  3. En "Credenciales", crea un **ID de cliente de OAuth** (Tipo: *Aplicación web*).
  4. Añade `http://127.0.0.1:8000/callback` en "URI de redireccionamiento autorizados". Copia el *Client ID* y *Client Secret*.
- **Google Weather API:**
  1. En el mismo proyecto de [Google Cloud Console](https://console.cloud.google.com/), habilita la "Weather API".
  2. Ve a **Credenciales > Crear credenciales > Clave de API**.
  3. Copia la clave generada y pégala como `GOOGLE_WEATHER_API_KEY` en tu `.env`.
- **Spotify:**
  1. Ve a [Spotify for Developers](https://developer.spotify.com/dashboard) y crea una app.
  2. En *Redirect URIs*, añade `http://127.0.0.1:8000/callback` y pulsa "Add" y luego "Save". Copia el *Client ID* y *Client Secret*.
- **GitHub:**
  1. Ve a [GitHub Developer Settings > Personal access tokens > Fine-grained tokens](https://github.com/settings/personal-access-tokens) y haz clic en **Generate new token**.
  2. En **Repository access**, elige los repositorios que quieres que E.V. pueda consultar.
  3. En **Permissions > Repository permissions**, asigna:
     - **Issues:** `Read and write` (consultar y crear issues).
     - **Pull requests:** `Read-only` (listar y resumir PRs).
     - **Metadata:** `Read-only` (se marca automáticamente).
  4. Genera el token (empieza por `github_pat_`) y pégalo en tu `.env` como `GITHUB_TOKEN=github_pat_...`.
- **Groq (LLM):**
  Crea una cuenta en [Groq Console](https://console.groq.com/) y genera una API Key para habilitar los agentes del asistente.

### 🎨 Diseño y Accesibilidad (UX/UI)
- **Contraste Simbionte:** Diseño agresivo y minimalista en *Dark Mode* extremo (negro puro y detalles en rojo intenso), inspirado en la paleta de Venom y Miles Morales.
- **Accesibilidad:** Integración de atributos `aria-live="polite"` para lectores de pantalla, navegación nativa por teclado (`<button>`) y alertas visuales independientes del color (animaciones CSS como *pulse*) para usuarios con daltonismo.
- **Control de Voz:** Incorpora mecánicas de interrupción (botón *Stop*) y confirmación de transcripción exacta antes de procesar el input.

### 🗺️ Roadmap

- [x] **Fase 1: Arquitectura Base.** Contenedores Docker (Frontend, Backend, BD) orquestados con Docker Compose, FastAPI, PostgreSQL (`pgvector`) y UI en React.
- [x] **Fase 2: Orquestación de IA.** Endpoints REST en FastAPI y sistema de agentes con LangChain y Groq.
- [x] **Fase 3: Integración de Sentidos.** Transcripción y síntesis de voz en el cliente usando la Web Speech API nativa en React.
- [x] **Fase 4: Function Calling.** Integración local segura mediante `.env` con Google Calendar, Drive, Gmail, GitHub, Spotify y Weather API.
- [x] **Fase 5: Persistencia y Memoria Semántica.** Historial relacional de chats y módulo de notas con búsqueda vectorial usando `pgvector`.
- [ ] **Próximos Pasos (v1.0):** Soporte multiidioma (`i18n`) para la comunidad inglesa, batería de pruebas automáticas y optimización de rendimiento, y ajustes finales de interfaz.

---

## 🇬🇧 English

**E.V.** (inspired by Spider-Man's assistant in *Brand New Day*) is a web application where you interact via voice with an AI multi-agent system acting as your personal assistant. This repository contains the complete full-stack project architecture, containerized into three independent services (Frontend, Backend, and Database) orchestrated locally with **Docker Compose**.

### 🚀 Current Status
The core functionality is **completed (Phases 1 to 5)**. E.V. supports voice-driven workflows across **Google Workspace** (Calendar, Drive, Gmail), **GitHub**, **Spotify**, **Google Weather API**, and a custom **Notes module with semantic memory** powered by `pgvector`.

### 🧠 AI & Multi-Agent Architecture
Each functional domain is handled by a specialized agent with tailored prompts in **LangChain**, powered by **Groq**:
- **GPT-OSS-20B:** Handles initial intent routing (prioritizing low latency) and fast-response agents (Calendar, Gmail, GitHub, Spotify, and Weather).
- **GPT-OSS-120B:** Reserved for long-context processing in the **Google Drive** and **Notes** agents.
- **Client-Side Voice:** Speech recognition and synthesis are offloaded to the browser using the native **Web Speech API** in React to keep the backend lightweight and minimize latency.

### 💻 Core Technologies
- **Frontend:** React with Vite & Web Speech API.
- **Backend:** FastAPI (Python), LangChain & `requests-oauthlib`.
- **Database:** PostgreSQL with the `pgvector` extension.
- **Infrastructure:** Docker & Docker Compose (3 independent containers).
- **AI & LLMs:** Groq (`GPT-OSS-20B` and `GPT-OSS-120B`).

### 🛠️ Getting Started

1. **Prerequisites:** Make sure you have Docker and Docker Compose installed on your system.
2. **Clone the repository:**
   ```bash
   git clone https://github.com/your-username/asistente-ev.git
   cd asistente-ev
   ```
3. **Environment Variables:**
   Create your local configuration file from the template:
   ```bash
   cp .env.example .env
   ```
   *Open the `.env` file and fill in your credentials (see the "Credentials Setup" section below).*
4. **Run services:**
   ```bash
   docker-compose up -d --build
   ```
5. **Access Points:**
   - **Backend (Swagger):** `http://127.0.0.1:8000/docs`
   - **Graphical Interface (UI):** `http://127.0.0.1:3000`

### 🔑 Credentials Setup
For E.V. to access your services, fill the `.env` file with your own credentials. The **Redirect URIs (Callback URI)** for OAuth services must be strictly set to: `http://127.0.0.1:8000/callback` (or the specific route you define in FastAPI, such as `/auth/google/callback`).

- **Google Workspace (Calendar / Drive / Gmail):**
  1. Go to [Google Cloud Console](https://console.cloud.google.com/), create a project, and enable "Google Calendar API", "Google Drive API", and "Gmail API".
  2. Configure the "OAuth consent screen" (add your email as a test user).
  3. Under "Credentials", create an **OAuth client ID** (Type: *Web application*).
  4. Add `http://127.0.0.1:8000/callback` under "Authorized redirect URIs". Copy the *Client ID* and *Client Secret*.
- **Google Weather API:**
  1. In the same [Google Cloud Console](https://console.cloud.google.com/) project, enable the "Weather API".
  2. Go to **Credentials > Create credentials > API key**.
  3. Copy the generated key and paste it as `GOOGLE_WEATHER_API_KEY` in your `.env`.
- **Spotify:**
  1. Go to [Spotify for Developers](https://developer.spotify.com/dashboard) and create an app.
  2. Under *Redirect URIs*, add `http://127.0.0.1:8000/callback` and click "Add" and then "Save". Copy the *Client ID* and *Client Secret*.
- **GitHub:**
  1. Go to [GitHub Developer Settings > Personal access tokens > Fine-grained tokens](https://github.com/settings/personal-access-tokens) and click **Generate new token**.
  2. Under **Repository access**, select the repositories E.V. can access.
  3. Under **Permissions > Repository permissions**, assign:
     - **Issues:** `Read and write` (read and create issues).
     - **Pull requests:** `Read-only` (list and summarize PRs).
     - **Metadata:** `Read-only` (selected automatically).
  4. Generate the token (starts with `github_pat_`) and paste it in your `.env` as `GITHUB_TOKEN=github_pat_...`.
- **Groq (LLM):**
  Create an account at [Groq Console](https://console.groq.com/) and generate an API Key to enable the assistant's agents.

### 🎨 Design & Accessibility (UX/UI)
- **Symbiote Contrast:** An aggressive, minimalist extreme Dark Mode (pure black backgrounds with vivid red accents), inspired by Venom and Miles Morales.
- **Accessibility:** Includes `aria-live="polite"` wrappers for screen readers, native keyboard navigation via `<button>` tags, and color-independent status indicators (e.g., CSS pulse animations) for colorblind users.
- **Voice Control:** Features interrupt mechanics (*Stop* button for long outputs) and exact transcription confirmation before the AI begins processing.

### 🗺️ Roadmap

- [x] **Phase 1: Base Architecture.** Docker containers (Frontend, Backend, DB) orchestrated with Docker Compose, FastAPI, PostgreSQL (`pgvector`), and React UI.
- [x] **Phase 2: AI Orchestration.** FastAPI REST endpoints and multi-agent system with LangChain and Groq.
- [x] **Phase 3: Sensory Integration.** Client-side voice transcription and synthesis using the native Web Speech API in React.
- [x] **Phase 4: Function Calling.** Secure local integrations (via `.env`) with Google Calendar, Drive, Gmail, GitHub, Spotify, and Weather API.
- [x] **Phase 5: Persistence & Semantic Memory.** Relational chat history and vector-search notes module using `pgvector`.
- [ ] **Next Steps (v1.0):** Multi-language support (`i18n`) for the English-speaking community, automated test suite and performance tuning, and final UI refinements.
