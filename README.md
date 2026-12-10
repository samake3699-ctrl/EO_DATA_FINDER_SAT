# EO Data Finder

**Earth Observation Satellite Data Discovery and Experimental Environmental Monitoring**

**Student:** Adama SAMAKE  
**Group:** M80-103CB-26  
**University:** Moscow Aviation Institute (MAI)  
**Course:** Agile Software Development Methodologies  
**Project type:** Individual semester project

EO Data Finder is a web application designed to search, review, and explore Earth Observation satellite products, with an initial focus on Sentinel-2 imagery and environmental monitoring in Mali.

The project is developed incrementally using Agile principles, with new features delivered and evaluated during each sprint.

## Final Application Screenshot

![EO Data Finder — Sprint 5 analysis workspace, October 2025](docs/screenshots/sprint5-analysis.webp)

*Sikasso pilot analysis: selected Sentinel-2 NDVI, CHIRPS rainfall comparison, and an experimental drought-risk assessment (not an official warning).*

## Sprint 1 — Product and Foundation

The first sprint focused on establishing the product concept and developing an initial React prototype.

**Implemented features:**
- Geographic area selection.
- Start and end date inputs.
- Maximum cloud coverage input.
- Search form validation.
- Demonstration Sentinel-2 product catalogue.
- Simulated vegetation and drought-risk analysis preview.
- Initial user interface and GitHub project organization.

Sprint 1 established the frontend foundation and initial user workflow.

See [Sprint 1 Report](SPRINT_1.md).

## Sprint 2 — Functional MVP

Sprint 2 extends the initial frontend prototype into an integrated application using React, FastAPI, SQLAlchemy, and SQLite.

### Implemented features

**Backend and database**
- Python FastAPI backend.
- SQLite database using SQLAlchemy.
- Three demonstration Sentinel-2 product records.
- REST API endpoint: `GET /api/products`.
- Interactive API documentation through Swagger UI.

**Multi-criteria search**
- Acquisition start date filtering.
- Acquisition end date filtering.
- Maximum cloud coverage filtering.
- Pilot-area validation for Sikasso, Mali.
- React-to-FastAPI API integration.
- Search results retrieved from SQLite.

**Frontend improvements**
- Improved and more consistent interface design.
- Structured satellite product results table.
- Interactive product selection.
- Selected product metadata displayed in the analysis workspace.
- Clear messages when no products match the search criteria.
- Explicit labels for simulated environmental indicators.

**Software quality**
- 14 automated API tests using Pytest.
- Isolated in-memory SQLite database for automated tests.
- Input validation and API response testing.
- Successful React production build.

### Application architecture

`React + Vite → FastAPI → SQLAlchemy → SQLite`

The frontend sends search parameters to the FastAPI backend, which queries the SQLite database and returns matching product metadata.

## Technologies

**Frontend**
- React
- Vite
- JavaScript
- CSS

**Backend**
- Python
- FastAPI
- SQLAlchemy
- SQLite
- Uvicorn

**Testing and development**
- Pytest
- FastAPI TestClient
- Node.js
- pnpm
- Git and GitHub

## Run the project locally

### 1. Frontend

From the project root directory, install the dependencies:

```bash
pnpm install
```

Start the development server:

```bash
pnpm run dev
```

Open the local address displayed by Vite, normally:

`http://localhost:5173`

### 2. Backend (Windows PowerShell)

Open a second terminal and navigate to the backend directory:

```powershell
cd backend
```

If the Python virtual environment does not exist, create it:

```powershell
py -m venv .venv
```

Install backend dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Initialize the demonstration catalogue:

```powershell
.\.venv\Scripts\python.exe seed.py
```

Start FastAPI:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

**Backend API:** `http://127.0.0.1:8000`

**Swagger API documentation:** `http://127.0.0.1:8000/docs`

Both the frontend and backend servers must be running to use the integrated application.


### Copernicus configuration

Create a local `.env` file in the `backend` directory,
using `.env.example` as a template.

```powershell
Copy-Item .env.example .env
```

Replace the placeholder values with your own
Copernicus Data Space OAuth client credentials.

Never commit `.env` to GitHub.

### Satellite and rainfall data

Sentinel-2 bands are downloaded automatically when
a product is selected for analysis.

The application stores generated NDVI GeoTIFF,
PNG and JSON files locally in `backend/data/sentinel2/`.

The CHIRPS analysis requires historical monthly
GeoTIFF files for 1991–2024, plus the selected
analysis year (for example, 2025 or 2026), in
`backend/data/chirps/`, named:

`chirps-v3.0.YYYY.10.tif`

These raster files are not included in the repository.
Without them, the rainfall analysis cannot be reproduced.

## Automated tests

From the `backend` directory, run:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

Sprint 2: 14 automated tests passed.

Sprint 3: 18 automated tests passed.

Sprint 4: 26 automated tests passed.

Sprint 5: 37 automated tests passed.

Sprint 5 frontend: React production build completed successfully.

The tests validate API endpoints, search filters, product
metadata handling, and duplicate detection.

Tests use isolated test data and mocked Copernicus responses.
Live catalogue connectivity was also checked separately.


## Sprint 3 — Growth

Sprint 3 connects EO Data Finder to the real Copernicus
Data Space catalogue and introduces persistent storage
of selected Sentinel-2 product metadata.

### Implemented features

- Real Sentinel-2 Level-2A catalogue integration.
- Date and maximum cloud coverage filters.
- Satellite product search for the Sikasso pilot area.
- Display of real acquisition dates, product names,
  cloud coverage, and availability information.
- Interactive product selection in React.
- Saving selected product metadata in SQLite.
- Duplicate product detection.
- Navigation to the analysis workspace.
- Improved search messages and interface feedback.

### Application architecture

React + Vite → FastAPI → Copernicus Data Space

                       ↓
                  SQLAlchemy
                       ↓
                     SQLite

Copernicus provides real satellite product metadata.
SQLite stores the metadata of selected products.
Environmental analysis results remain simulated.

### Testing and validation

- 18 automated backend tests passed.
- Successful live Copernicus catalogue search.
- Successful product metadata persistence.
- React search and analysis navigation validated.
- Production build completed successfully.
- Oxlint completed with zero warnings and errors.

### Sprint 3 report and demonstration

- [Sprint 3 Report](SPRINT_3.md)
- [Watch Sprint 3 Demo](https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/tag/sprint-3)



## Sprint 4 — Environmental Analytics

Sprint 4 introduces real environmental analysis for the
Sikasso pilot area in Mali.

### Implemented features

- Search for real Sentinel-2 Level-2A products.
- Select a satellite product for analysis.
- Automatically download B04, B08, dataMask and SCL.
- Calculate NDVI for the selected product.
- Exclude invalid or unsuitable pixels using SCL.
- Generate a georeferenced NDVI GeoTIFF and PNG preview.
- Calculate October 2025 rainfall anomalies using CHIRPS v3.
- Compare rainfall against 1991–2020 and 1995–2024.
- Display real results in the React Analysis Workspace.
- Reuse previously generated product analyses.

### Architecture

React + Vite → FastAPI → Copernicus Data Space
                     ↓
             Python + Rasterio
                     ↓
        NDVI GeoTIFF / PNG / JSON

CHIRPS historical files → Python → Rainfall anomalies

### Testing

- 26 automated Python tests passed, including 3 scientific calculation tests.
- Real Sentinel-2 product processing tested manually.
- Dynamic NDVI map and statistics displayed in React.

### Limitations at the end of Sprint 4

- Only the Sikasso pilot area is supported.
- CHIRPS rainfall represents one pilot grid location.
- Rainfall analysis currently uses October 2025.
- Raster files are stored locally and excluded from Git.
- Historical CHIRPS files must be obtained separately.
- Drought-risk prediction is not implemented yet.
- Results are experimental, not operational warnings.

## Agile project management

Development follows an iterative sprint-based workflow using GitHub Projects for task tracking and progress monitoring.

**Sprint reports and demo videos:**

- **Sprint 1 — Product and Foundation**
  - [Sprint 1 Report](SPRINT_1.md)
  - [Watch Sprint 1 Demo](https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/tag/sprint-1)

- **Sprint 2 — From Prototype to Functional MVP**
  - [Sprint 2 Report](SPRINT_2.md)
  - [Watch Sprint 2 Demo](https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/tag/sprint-2)

  
- **Sprint 3 — Growth**
  - [Sprint 3 Report](SPRINT_3.md)
  - [Watch Sprint 3 Demo](https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/tag/sprint-3)

- **Sprint 4 — Environmental Analytics**
  - [Sprint 4 Report](SPRINT_4.md)
  - [Watch Sprint 4 Demo](https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/tag/sprint-4)


- **Sprint 5 — Finalization and Drought-Risk Assessment**
  - [Sprint 5 Report](SPRINT_5.md)
  - [Watch Sprint 5 Demo](https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/tag/sprint-5)

**GitHub Project Board:**
https://github.com/users/samake3699-ctrl/projects/1/views/1




## Sprint 5 — Finalization and Drought-Risk Assessment

Sprint 5 completes the experimental EO Data Finder MVP for the Sikasso pilot area in Mali.

### Implemented Features

- Experimental drought-risk classification using CHIRPS rainfall percentiles (P10 and P20).
- Historical rainfall baseline: 1991–2020.
- Three drought-risk levels: High, Moderate, and Low.
- Dynamic rainfall analysis for the selected period.
- Sentinel-2 NDVI analysis as complementary vegetation information.
- Dynamic three-page PDF report generation.
- Final interface improvements and documentation.

### Scientific Results

| Period | Rainfall | Anomaly | Drought Risk |
|---|---:|---:|---|
| October 2025 | 38.25 mm | -60.19% | High |
| October 2026 | 116.06 mm | +20.80% | Low |

The drought-risk classification is based on CHIRPS rainfall. NDVI is a complementary indicator, not an input to the classification.

The results are experimental and do not represent official drought warnings.

### Testing and Validation

- 37 Python automated tests passed.
- React production build completed successfully.
- Dynamic PDF export validated using 2025 and 2026 data.

### Sprint 5 Deliverables

- [Sprint 5 Report](SPRINT_5.md)
- [One-Page Agile Reflection](SPRINT_5_AGILE_REFLECTION.md)
- [Final Demonstration Video](https://github.com/samake3699-ctrl/EO_DATA_FINDER_SAT/releases/tag/sprint-5)
- [Agile Project Board](https://github.com/users/samake3699-ctrl/projects/1/views/1)
