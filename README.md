# logistics-app

A Python console application for managing freight logistics across Australian cities. Employees can record delivery packages, create and search routes, assign trucks, and track the status of packages and deliveries in real time.

## Features

- Create and track delivery packages with customer information
- Create multi-stop delivery routes with automatic arrival time calculation
- Assign trucks to routes based on distance and capacity
- Assign one or multiple packages to a route
- Search routes by ID, status, or start/end location
- View package and route details
- Role-based access for manager and supervisor views
- App state is saved and loaded automatically between sessions

## Architecture

The app follows a **command pattern** — each user action maps to a dedicated command class that validates input and delegates to `ApplicationData`, which acts as the central data store. Models (`Package`, `Route`, `Truck`) handle their own business logic and status transitions. State is persisted to disk using `pickle`.

```
main.py
├── Engine          — main loop, input handling, save/load
├── CommandFactory  — routes input strings to command classes
├── ApplicationData — central data store and business methods
└── models/
    ├── Package     — IDs from 1000, statuses: Unassigned → On Route → Delivered
    ├── Route       — IDs from 20000, statuses: Pending Truck → Ready → In Progress → Completed
    ├── Truck       — Scania / Man / Actros subclasses
    ├── Customer
    └── Location    — enum of 7 Australian cities
```

## Fleet

| Truck   | Count | IDs       | Capacity  | Max Range |
|---------|-------|-----------|-----------|-----------|
| Scania  | 10    | 1001–1010 | 42,000 kg | 8,000 km  |
| Man     | 15    | 1011–1025 | 37,000 kg | 10,000 km |
| Actros  | 15    | 1026–1040 | 26,000 kg | 13,000 km |

## Available Locations

Brisbane, Sydney, Melbourne, Adelaide, Alice Springs, Darwin, Perth

## How to Run

```bash
python main.py
```

Type commands at the prompt. Type `end` to save state and exit.

## Configuration

Two commands require role-based access — `viewpackage unassigned` (supervisor) and `viewroute in_progress` (manager). Passwords are read from environment variables so they are never hardcoded in the source.

Set them in your terminal before running the app:

```bash
export SUPERVISOR_PASSWORD=yourpassword
export MANAGER_PASSWORD=yourpassword
python main.py
```

If the environment variables are not set, the app falls back to default passwords. This is intentional to keep the app runnable out of the box.

## Usage

---

### Create Package

```
createpackage Start location | End location | Weight | Customer name | Customer email
```

Creates a new delivery package.

**Example:**
```
createpackage Sydney | Melbourne | 45 | Alice Smith | alice.smith@gmail.com
```
**Output:**
```
Package created successfully! ID: 1000
```

---

### Create Route

```
createroute Stop 1 | Stop 2 | ... | Departure time
```

Creates a new delivery route. Departure time format: `Mon DD YYYY HH:MM`

**Example:**
```
createroute Sydney | Melbourne | Oct 10 2025 06:00
```
**Output:**
```
Route created successfully. Route ID: 20000
```

---

### Assign Truck

```
assigntruck Route ID
```

Automatically selects and assigns a suitable truck based on route distance.

**Example:**
```
assigntruck 20000
```
**Output:**
```
Truck with ID 1001 assigned to route with ID 20000
```

---

### Start Route

```
startroute Route ID
```

Marks a route as in progress once the truck departs.

**Example:**
```
startroute 20000
```
**Output:**
```
Route #20000 is now in progress.
```

---

### Assign Package to Route

```
assignpackagetoroute Package ID 1 Package ID 2 ... Route ID
```

Assigns one or more packages to a route. Validates truck capacity before adding.

**Example:**
```
assignpackagetoroute 1000 20000
assignpackagetoroute 1000 1001 20000
```
**Output:**
```
Package with ID 1000 added to route with ID 20000.
Remaining Truck capacity at start location: 41955kg
```

---

### Customer Request

```
customerrequest Package ID
```

Retrieves full package details by ID (simulates sending info to the customer).

**Example:**
```
customerrequest 1000
```
**Output:**
```
Sending email to customer with the details of the package:
Package ID: 1000,
 From: Sydney, To: Melbourne,
 Weight: 45kg, Expected arrival: Oct 11 2025 02:31,
 Customer: Alice Smith,
 Customer Email: alice.smith@gmail.com,
 Status: On Route
```

---

### Search Route

```
searchroute all
searchroute 20000
searchroute Pending Truck
searchroute Sydney | Melbourne
```

Searches routes by keyword `all`, route ID, status, or start/end location. To view routes in progress, use `viewroute in_progress` (requires manager access).

**Example:**
```
searchroute 20000
```
**Output:**
```
Route ID: 20000,
 Stops: Sydney(Oct 10 2025, 06:00) -> Melbourne(Oct 10 2025, 16:04)
 Departure: Oct 10 2025, 06:00
 Packages: 0
 Truck: Not Assigned
 Status: Pending Truck
 Next Stop: Melbourne
```

---

### View Package

```
viewpackage 1000
viewpackage unassigned
```

View a package by ID, or list all unassigned packages (requires supervisor access).

**Example:**
```
viewpackage 1000
```
**Output:**
```
Package ID: 1000,
 From: Sydney, To: Melbourne,
 Weight: 45kg, Expected arrival: Not assigned,
 Customer: Alice Smith,
 Customer Email: alice.smith@gmail.com,
 Status: Unassigned
```

---

### View Route

```
viewroute 20000
viewroute in_progress
```

View a route by ID, or list all routes currently in progress (requires manager access).

**Example:**
```
viewroute 20000
```
**Output:**
```
Route ID: 20000,
 Stops: Sydney(Oct 10 2025, 06:00) -> Melbourne(Oct 10 2025, 16:04)
 Departure: Oct 10 2025, 06:00
 Packages: 1
 Truck: Scania Truck 1001
 Status: Ready for Departure
 Next Stop: Melbourne
```

---

## Error Handling

The application validates all input and raises descriptive errors.

**Package errors**
- Duplicate package details → `Package with the same details already exists!`
- Invalid location → `Invalid location: X`
- Zero or negative weight → `Weight must be positive!`
- Non-existent package ID → `Package ID #X does not exist!`

**Route errors**
- Fewer than 2 stops → `A route must have a start and end location.`
- Duplicate stops → `Route cannot contain duplicate locations.`
- Departure time in the past → `Cannot create a route with a departure time in the past!`
- Truck range exceeded → `Cannot assign Truck #X, route will exceed its range!`
- Truck capacity exceeded by existing packages → `Cannot assign Truck #X, packages exceed its capacity!`
- Wrong status for operation → descriptive status error

**Truck errors**
- Truck type exhausted → `Out of <TruckType> trucks!`
- Truck unavailable (schedule conflict) → truck is skipped, next available is selected

**Command errors**
- Wrong number of arguments → `Invalid number of arguments. Expected: X; received: Y.`
- Invalid date format → `Departure time must be in format 'Oct 10 2025 06:00'`
- Unauthorized access → descriptive role error

## Testing

Tests are located in the `tests/` directory and cover:

- **Packages** — creation, retrieval, duplicate handling, status transitions
- **Routes** — creation, truck assignment, package assignment, status transitions
- **Trucks** — availability checks, capacity validation, schedule conflicts
- **Customers** — creation and validation
- **Commands** — all commands including error handling and role-restricted access
- **ApplicationData** — all data methods and counts

Run with:
```bash
python -m pytest tests/
```

## Collaborators

Built as a team project by:

- [Atanas Kosherov](https://github.com/Akosherov)
- Lilia Stoykova
- Miryan Petrov
