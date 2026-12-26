# Logistics Route Optimizer

Optimize a closed Euclidean delivery route using nearest-neighbor initialization and 2-opt local search. Uses synthetic Cartesian coordinates, not live roads.

## Run

```sh
python app.py stops.json
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Combinatorial optimization

Construct a nearest-neighbor route, then perform 2-opt segment reversals while distance improves.

## Data contract and behavior

JSON maps stop IDs to Cartesian coordinates. The route begins and ends at the named depot.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Closed route, coverage of all stops, known square distance and non-increasing objective.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add road-network cost matrices, capacity constraints and time windows.
