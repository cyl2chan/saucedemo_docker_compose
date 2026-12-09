# Docker Compose Demo (Multi-Container QE Infrastructure) with API testing

## Project Description

There are two phases of this project --- phase 1: docker compose; phase 2: API testing 

### Phase 1 - docker compose demo
In this this phase, I did the following:
- **Run the demo**: Cloned/copied the docker-compose-demo folder. Run docker compose up --build --abort-on-container-exit. Verified tests pass and report.html appears.
- **Added a test to create a new product and verify it exists**: Added new test to test_product_api.py that creates a product, then fetches ALL products and verifies the new one is in the list. Run via docker compose.
- **Wired into GitHub Actions**: Created a .github/workflows/docker-tests.yml that runs docker compose up --build --abort-on-container-exit in CI. Uploaded reports/ as an artifact.
- **Added an Adminer container**: Researched and added an Adminer container (a web UI for PostgreSQL). Connected it to the same 'db' service. After docker compose up, I opened http://localhost:8080 and see the test data in the database visually.

Below are screenshots of my Adminer container:
![alt text]({F5F26EF0-39E8-473A-BBD2-9F7487A3B58B}.png)
![alt text]({5860C018-E20E-450B-9AD4-7A64F5BF3453}.png)

### Phase 2 — Product API Testing with Playwright
I added PUT and PATCH to the Flask product API and built a CRUD test suite using Playwright's APIRequestContext and pytest. The tests send HTTP requests to Flask and verify changes persisted in PostgreSQL by reading the product back through the API.
| Method | Endpoint | Success status | What the tests check |
| --- | --- | --- | --- |
| GET | `/api/products` and `/api/products/{id}` | `200` | The collection is a list, product objects match the JSON schema, and a product matches its collection entry. Missing and non-numeric IDs return `404`. |
| POST | `/api/products` | `201` | The response contains a new ID and the submitted values. A follow-up GET retrieves the product, and the collection includes its ID. |
| PUT | `/api/products/{id}` | `200` | A follow-up GET confirms the replacement. Omitting `in_stock` resets it to `true`, omitting `price` returns `400`, and an unknown ID returns `404`. |
| PATCH | `/api/products/{id}` | `200` | A follow-up GET confirms the price change. An empty payload or one with only an unknown field returns `400`, and an unknown ID returns `404`. |
| DELETE | `/api/products/{id}` | `200` | A follow-up GET returns `404`. Deleting the same ID again also returns `404`. |

## Validation and bug findings
- Parametrized tests exercise missing fields, incorrect types, empty and null values, unexpected fields, and name and price boundaries. POST and PUT use JSON Schema to validate request bodies and return a JSON error with HTTP 400 for invalid input.
- Sending a JSON body with Content-Type: text/plain returns 415 Unsupported Media Type.
- The bug reports record seven bad inputs that originally returned 201 Created on POST, including a price sent as a string, "Yes" as in_stock, a number as the product name, empty and missing fields, and extra field that API does notknow about. The current negative tests expect 400. (Refer to NOTES.md to read bug report and expected versus actual results)


## What This Is
A complete working example of 3 Docker containers working together:
- **db** — PostgreSQL database (seeded with test data)
- **api** — Flask mock API server (CRUD for products)
- **test-runner** — pytest suite that validates the API

## Prerequisites
- Docker Desktop installed (https://www.docker.com/products/docker-desktop/)

## Run Everything (One Command)
```bash
docker compose up --build --abort-on-container-exit
```

## GitHub Actions
The [workflow](.github/workflows/docker-tests.yml) runs the full Docker Compose suite on pushes and pull requests targeting main and uploads test-report artifact.

## View the Test Report
After tests finish, open: `reports/report.html`

## Useful Commands
```bash
# Run tests only (after first build)
docker compose up test-runner

# Rebuild everything from scratch
docker compose build --no-cache

# Tear down everything
docker compose down -v

# Check what's running
docker compose ps

# See logs from a specific container
docker compose logs api
docker compose logs db
```

## Architecture
```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   db         │     │   api        │     │  test-runner  │
│  PostgreSQL  │◄────│  Flask API   │◄────│   pytest      │
│  Port 5432   │     │  Port 5000   │     │              │
└──────────────┘     └──────────────┘     └──────────────┘
     Container 1          Container 2          Container 3
```
