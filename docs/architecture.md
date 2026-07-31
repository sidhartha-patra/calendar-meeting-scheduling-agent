# Architecture

```mermaid
flowchart LR
    Request --> Planner
    Planner --> Policy
    Policy --> Tools
    Tools --> Scenarios[(Mock schedule fixtures)]
    Tools --> Solver[(Deterministic overlap solver)]
    Tools --> Session[(Invite staging state)]
    Tools --> Audit[(Audit events)]
    Audit --> Response
```

The scheduler iterates through half-hour candidate slots within the scenario workday and filters them against participant busy blocks. The first acceptable slot feeds the proposal and invite workflows.
