# Logistics Route Optimizer

A closed delivery tour can be improved by a fast heuristic, but a small exact solver is useful as a reference. This project compares both approaches using synthetic Cartesian geometry.

[![Tests](https://github.com/Ykpern/route-optimizer/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/route-optimizer/actions/workflows/tests.yml)

## A heuristic solution needs a reference

The route model starts from a depot, uses nearest-neighbour ordering and improves it with 2-opt reversals. The independent Held-Karp solver stores best cost/path for every visited-stop bitmask and final stop, then chooses the cheapest return to the depot. Exact distances are reported separately from heuristic results.

Nearest-neighbour construction and 2-opt improve a candidate without proving global optimality. A bitmask dynamic program for tiny stop sets supports correctness comparisons, not large fleet optimization.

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

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`route_geometry.py`](route_geometry.py) | Build nearest-neighbour and 2-opt tour | `length`, `optimize` |
| [`route_report.py`](route_report.py) | Heuristic and exact route report (scenario orchestration) | `base_run`, `run` |
| [`exact_tour.py`](exact_tour.py) | Solve small tours via Held-Karp | `exact`, `analyze` |

## A square and a straight-line tour

The square fixture has exact return-tour length eight; the line fixture reconstructs `d-a-b-d`. The heuristic route checks pass, while Held-Karp supplies an independent exact reference for these small inputs.

`routes` contains IDs, depot names and point-coordinate mappings; distances are Euclidean coordinate units.

Input from [`examples/scenario.json`](examples/scenario.json):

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

| Measurement | Result | Report field |
| --- | --- | --- |
| Whether heuristic tours pass validation | `true` | `all_verified` |
| Exact square fixture tour length | `8.0` | `engineering_analysis.optimal_tours.0.distance` |
| Exact line fixture tour | `["d", "a", "b", "d"]` | `engineering_analysis.optimal_tours.1.tour` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/route-optimizer.git
cd route-optimizer
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Change the coordinates or add a stop within the exact-solver limit; compare heuristic and optimal tours manually.

## Model assumptions and limits

The exact solver is limited to 12 non-depot stops due to exponential growth. Road networks, time windows, capacities and live routing are not modelled.

Further work: Add road-network cost matrices, capacity constraints and time windows.

## Algorithm verification

Core checks: Closed route, coverage of all stops, known square distance and non-increasing objective.

[`test_exact_tour.py`](test_exact_tour.py) checks the sample invariants, including:

```python
self.assertEqual(report['optimal_tours'][0]['distance'], 8)
self.assertEqual(report['optimal_tours'][1]['distance'], 6)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_route_geometry.py
python test_route_report.py
python test_server.py
python test_exact_tour.py
python test_client.py
python test_batch_runner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
