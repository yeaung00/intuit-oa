# Coding Challenge Solutions

## Assignment 1: Producer-Consumer Pattern

**Folder:** `assignment-1`

### Description

This project implements a classic Producer-Consumer pattern in Python. It demonstrates thread synchronization using the Wait/Notify mechanism without relying on high-level thread-safe collections (like `queue.Queue`) to showcase understanding of low-level concurrency primitives.

### Setup & Execution

**Prerequisites:** Python 3.x installed.

1.  **Navigate to the assignment directory:**

    ```bash
    cd assignment-1
    ```

2.  **Run the application:**
    This starts the producer and consumer threads and prints the simulation output to the console.

    ```bash
    python producer_consumer.py
    ```

3.  **Run Unit Tests:**
    Execute the test suite to verify thread safety and queue logic.
    ```bash
    python -m unittest tests/test_producer_consumer.py
    ```

### Assumptions & Implementation Details

- **Manual Synchronization:** The solution deliberately uses `threading.Condition` with `wait()` and `notify()` to manage the `shared_queue` state. This ensures the Producer blocks when the queue is full and the Consumer blocks when the queue is empty, satisfying the "Wait/Notify mechanism" requirement.
- **Data Flow:**
  - **Source:** A pre-populated list (`source_container`) simulates the raw data source.
  - **Shared Queue:** A `deque` with a fixed `MAX_QUEUE_SIZE` (5) acts as the buffer.
  - **Destination:** Processed items are moved to `destination_container` for final verification.
- **Termination:** A "Poison Pill" strategy is used to gracefully shut down the consumer thread once the producer has finished its task.

---

## Assignment 2: Functional Data Analysis

**Folder:** `assignment-2`

### Description

This application performs statistical analysis on sales data provided in a CSV format (`data/sales.csv`). It implements a pipeline of functional operations—including mapping, filtering, reducing, and grouping—to answer specific business queries regarding revenue and transaction metrics.

### Setup & Execution

**Prerequisites:** Python 3.x installed.

1.  **Navigate to the assignment directory:**

    ```bash
    cd assignment-2
    ```

2.  **Run the Analysis:**
    This processes the `data/sales.csv` file and prints the results of the 5 analytical queries.

    ```bash
    python sales_analysis.py
    ```

3.  **Run Unit Tests:**
    Execute the test suite to verify the logic of the transformation and aggregation functions.
    ```bash
    python -m unittest tests/test_sales_analysis.py
    ```

### Assumptions & Implementation Details

- **Stream Concepts:** The implementation is verbose to show a deep understanding of stream concepts. For example, `functools.reduce()` is used in place of built-in functions like `sum()` or `max()` to demonstrate how custom reduction logic works in a functional paradigm.
- **Data Types:** Money values are read as strings from the CSV and converted to floats explicitly using a `map` transformation early in the pipeline.
- **CSV Format:** The input data is assumed to be a standard CSV with headers `TransactionID`, `Category`, and `Price`.
