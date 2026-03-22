# Client Inputs Needed

To proceed with production deployment and final verification of the Panchang API, the following inputs and clarifications are required from you (the client):

## 1. Validation & Parity Tolerances
- **Reference Standard**: While we aim for parity with DrikPanchang, DrikPanchang uses specific adjustments (e.g., center vs. edge of solar disc for sunrise, slight atmospheric refraction constants). What is the acceptable tolerance in minutes/seconds for start and end times of Tithi, Nakshatra, and Sunrise/Sunset? (Usually, ±1 minute is highly acceptable).
- **Ayanamsha Preference**: The current backend defaults to **Lahiri / Chitra Paksha Ayanamsha**, which is the Indian standard. Do you require support for Raman, KP, or Sayan (Tropical) variants via an API parameter, or is Lahiri sufficient?

## 2. Infrastructure Preferences
- **Database Scale**: What is the expected request volume? (Helps determine database instance sizing and connection pooling limits).
- **Pre-computation**: Do you want a background worker to pre-compute panchang for the major 100-200 cities ahead of time every day to guarantee lightning-fast `< 5ms` API responses, or calculate exclusively on-the-fly (`~30-50ms` response times)?

## 3. Deployment Environment
- **Hosting Provider**: Are you deploying on AWS, GCP, Azure, or private VPS? (We have provided Dockerfiles which work universally, but Helm charts or Terraform can be drafted if needed).
- **Ephemeris Licensing & Storage**: `pyswisseph` is open-source (GPL) if for internal use/open-source projects. If for commercial closed-source use, you need an Astrodienst Swiss Ephemeris commercial license. Secondly, the `.se1` ephemeris files must be downloaded and stored in the `/ephe` directory. How would you like these injected into production? (Usually via an S3 pull sequence or baked directly into the Docker image).

## 4. API Security & Access
- The API currently has no authentication (open to `*` via CORS). Do we need to implement API Key validation (e.g., `X-API-Key` headers) to restrict usage to your internal web/mobile apps?
