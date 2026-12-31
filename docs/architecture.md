# AETHRIX architecture

```mermaid
flowchart LR
  UI[React + TypeScript command centre] -->|typed fetch| API[FastAPI /api/v1]
  API --> DASH[Dashboard service]
  DASH --> DEMO[Demonstration dataset]
  API -. future .-> ENGINE[NetworkX simulation engine]
  ENGINE -. future .-> DB[(SQLite / SQLAlchemy)]
```

The frontend owns presentation and request state. The API owns validation, CORS, versioning, and service composition. Demonstration data is explicitly marked in responses and the interface. Future simulation work has a dedicated engine boundary and will not be implemented as fake endpoints.
