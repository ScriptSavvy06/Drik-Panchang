# Technical Strategy: In-House API-Driven Panchang Backend

## Executive Summary
This project delivers a high-accuracy, deterministic, and scalable backend system capable of calculating daily Vedic astrological metrics (Panchang), Time Intervals (Muhurat/Choghadiya), and planetary positions in real-time. It completely removes the dependency on static approximations, giving you an engine mathematically identical in precision to institutional sources like DrikPanchang.

## 1. Core Mathematical Accuracy
- **Engine**: The backend utilizes the **Swiss Ephemeris (via `pyswisseph`)**, the absolute gold standard for planetary movement algorithms.
- **Julian Day Timekeeping**: All internal calculations treat time purely as UT (Universal Time) Julian Days. We only convert to timezone-aware standard datetimes (via `pytz` IANA timezones) at the final API response layer. This eradicates all daylight savings and timezone leap-second ambiguity.
- **Dynamic Root-Finding**: Time borders for Tithis, Nakshatras, Yogas, and Karanas are calculated using localized search algorithms to pinpoint the exact moment angular thresholds are crossed, providing exact end-time intervals instead of daily approximations.

## 2. Architecture & Tech Stack
- **FastAPI / Python 3.11**: Chosen for its native asynchronous capabilities, unmatched speed in the Python ecosystem, and out-of-the-box OpenAPI (Swagger) documentation. It guarantees fast I/O while PySwissEph handles the CPU-bound astrological math.
- **Pydantic**: Provides rock-solid schema validation ensuring incoming coordinates and dates are mathematically possible (e.g., Latitudes between -90 and 90).
- **Database (PostgreSQL) + Caching (Redis)**: 
  - *PostgreSQL* ensures we have a relational ledger of API requests, cached interval rules, and ephemeris metadata versions.
  - *Redis* acts as incredibly fast, transient memory to serve identical requests (e.g., "Panchang for Delhi Today") without re-calculating the geometries.

## 3. Scale & Performance Strategy
- **Idempotency**: Requests with identical `Date + Lat + Lon + Tz` always yield the exact same response. This makes aggressive caching at the CDN level (Cloudflare) or Redis level a primary performance driver.
- **Pre-Computation Workers**: Using the stubbed background task framework (which can be extended to Celery), the system can calculate the next 30 days of data for top traffic-driving cities during off-peak hours (midnight).
- **Containerization**: The whole stack is deployed via Docker, ensuring local development is indistinguishable from staging and production.

## 4. Non-Functional Requirements Addressed
- **Deterministic Output**: By pegging to specific ephemeris `sepl_18.se1` data files, mathematical drift is zero.
- **Resilience**: Even if standard Ephemeris data files are missing, the system catches errors rather than providing silently imprecise answers.
- **Versioning**: All API routes sit under `/v1/`, ensuring backward compatibility for clients even if new computational models or features are added in `/v2/`.
