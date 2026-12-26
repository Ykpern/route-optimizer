# Logistics Route Optimizer

[![Tests](https://github.com/Ykpern/route-optimizer/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/route-optimizer/actions/workflows/tests.yml)

A closed delivery tour can be improved by a fast heuristic, but a small exact solver is useful as a reference. This project compares both approaches using synthetic Cartesian geometry.

## How it works

The route model starts from a depot, uses nearest-neighbour ordering and improves it with 2-opt reversals. The independent Held-Karp solver stores best cost/path for every visited-stop bitmask and final stop, then chooses the cheapest return to the depot. Exact distances are reported separately from heuristic results.

### Heuristic tour and exact Held-Karp reference

The route model compares the heuristic and exact solutions separately; the exact solver is deliberately bounded to 12 non-depot stops.

```mermaid
flowchart TD
    A["Depot and Cartesian stop set"] --> B["Nearest-neighbour initial tour"]
    B --> C["Evaluate 2-opt segment reversals"]
    C --> D{"Shorter route found?"}
    D -->|Yes| E["Adopt improved tour"]
    E --> C
    D -->|No| F["Verify closed heuristic tour"]
    A --> G{"At most 12 non-depot stops?"}
    G -->|No| X["Reject oversized exact-solver input"]
    G -->|Yes| H{"Any stops?"}
    H -->|No| I["Return zero-distance depot tour"]
    H -->|Yes| J["Initialize singleton subset costs"]
    J --> K["Extend visited subsets and end-stop states"]
    K --> L["Select best cost predecessor for each state"]
    L --> M{"All subset sizes processed?"}
    M -->|No| K
    M -->|Yes| N["Choose minimum cost including return to depot"]
    N --> O["Exact tour result"]
    I --> O
    O --> P["Report heuristic and exact tours"]
    F --> P
```

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/route-optimizer.git
cd route-optimizer
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`routes` contains IDs, depot names and point-coordinate mappings; distances are Euclidean coordinate units.

| Field | Shape in the fixture |
| --- | --- |
| `routes` | array (2 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "routes": [
    {
      "id": "square",
      "depot": "d",
      "points": {
        "d": [
          0,
          0
        ],
        "a": [
          0,
          2
        ],
        "b": [
          2,
          2
        ],
        "c": [
          2,
          0
        ]
      }
    },
    {
      "id": "line",
      "depot": "d",
      "points": {
        "d": [
          0,
          0
        ],
        "a": [
          2,
          0
        ],
        "b": [
          3,
          0
        ]
      }
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `all_verified` | Whether heuristic tours pass validation | `true` |
| `engineering_analysis.optimal_tours.0.distance` | Exact square fixture tour length | `8.0` |
| `engineering_analysis.optimal_tours.1.tour` | Exact line fixture tour | `["d", "a", "b", "d"]` |

The `engineering_analysis` section comes from `exact_tour.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Change the coordinates or add a stop within the exact-solver limit; compare heuristic and optimal tours manually.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`route_geometry.py`](route_geometry.py) | Build nearest-neighbour and 2-opt tour. |
| [`route_report.py`](route_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`exact_tour.py`](exact_tour.py) | Solve small tours via Held-Karp. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Closed route, coverage of all stops, known square distance and non-increasing objective.

The scenario and `exact_tour.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_exact_tour.py`](test_exact_tour.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['optimal_tours'][0]['distance'], 8)
self.assertEqual(report['optimal_tours'][1]['distance'], 6)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_route_geometry.py
python test_route_report.py
python test_server.py
python test_exact_tour.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The exact solver is limited to 12 non-depot stops due to exponential growth. Road networks, time windows, capacities and live routing are not modelled.

A natural next step would be to add road-network cost matrices, capacity constraints and time windows.
