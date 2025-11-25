# Python Affirmation Generator — Animated Edition

![Python](https://img.shields.io/badge/python-3.12.7-blue)
![FastAPI](https://img.shields.io/badge/fastapi-latest-brightgreen)
![HTMX](https://img.shields.io/badge/htmx-latest-orange)
![Tailwind](https://img.shields.io/badge/tailwindcss-latest-blue)
![Jinja2](https://img.shields.io/badge/jinja2-latest-yellow)
![httpx](https://img.shields.io/badge/httpx-latest-purple)
![API](https://img.shields.io/badge/api-endpoints-blue)
![Render](https://img.shields.io/badge/render-deployed-brightgreen)

**Animated, interactive affirmation generator with instant results**

> Fetches fresh affirmations asynchronously via an external API — no full page reload needed.  
> Includes a small in-memory cache to avoid spamming the API.

---

## Endpoints

| Path           | Method | Description                                                       |
|----------------|--------|-------------------------------------------------------------------|
| `/`            | `GET`  | Main page with initial affirmation                                 |
| `/fact`        | `GET`  | Returns a new animated affirmation card (HTMX partial)            |
| `/api/fact`    | `GET`  | Returns raw affirmation JSON (internal API endpoint)              |

---

## Affirmation Source & Caching

Affirmations are fetched from the public API:

**https://www.affirmations.dev/**

- Handled inside `fetch_affirmation_from_api()` using **httpx.AsyncClient**  
- A small **in-memory cache (10 seconds)** prevents duplicate API requests and reduces load  
- Fallback affirmations are used if the API fails or returns invalid data  
- Each affirmation gets a pseudo-**ID** based on timestamp, since the API does not provide IDs

---

## Features

- Get **fresh animated affirmations** instantly  
- Works asynchronously with **HTMX + FastAPI**  
- **Keyboard support**: press Space to fetch a new affirmation  
- Responsive, animated design using **Tailwind CSS**  
- Separate JSON API: `/api/fact`  
- Graceful fallback messages if the external API is down  

---

## Technology Stack

- **Python 3.12**  
- **FastAPI** – high-performance backend  
- **httpx** – async API client  
- **Jinja2** – HTML templating  
- **HTMX** – partial updates without full page reload  
- **Tailwind CSS** – responsive UI  
- **Render.com** – zero-config deployment
