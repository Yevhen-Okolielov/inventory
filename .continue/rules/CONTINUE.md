# Project Overview

This project is an Inventory API built using FastAPI, a modern, fast (high-performance) web framework for building APIs with Python 3.7+ based on standard Python type hints. The application interacts with a PostgreSQL database using asyncpg for asynchronous database operations.

## Key Technologies Used

- **FastAPI**: A modern, fast (high-performance) web framework for building APIs with Python 3.7+.
- **asyncpg**: Asynchronous PostgreSQL driver and connection pool for Python.
- **Pydantic**: Data parsing and validation using Python type annotations.
- **dotenv**: Loads environment variables from a `.env` file into `os.environ`.
- **Typer**: A library to create CLI applications in Python 3.6+.
- **Rich**: Rich is a Python library for rich text and beautiful formatting in the terminal.

## High-Level Architecture

The project follows a typical FastAPI architecture with separate components for handling API routes, database interactions, models, and command-line interface (CLI) commands.

### Main Components

1. **app/main.py**: Contains the main FastAPI application instance and defines all API routes.
2. **app/database.py**: Manages database connections using asyncpg.
3. **app/models.py**: Defines Pydantic models for request and response validation.
4. **app/cli.py**: Provides a command-line interface to interact with the API.
5. **tests/test_main.py**: Contains unit tests for the FastAPI application.

## Getting Started

### Prerequisites

- Python 3.7+
- PostgreSQL database
- `pip` (Python package installer)

### Installation Instructions

1. Clone the repository:
   ```sh
   git clone <repository-url>
   cd <project-directory>
   ```

2. Install dependencies:
   ```sh
   pip install -r requirements.txt
   ```

3. Set up environment variables by creating a `.env` file in the root directory with the following content:
   ```
   POSTGRES_USER=your_db_user
   POSTGRES_PASSWORD=your_db_password
   POSTGRES_DB=your_db_name
   POSTGRES_PORT=5432
   POSTGRES_HOST=localhost
   ```

4. Start the FastAPI application:
   ```sh
   uvicorn app.main:app --reload
   ```

### Basic Usage Examples

- **List all servers**:
  ```sh
  python app/cli.py list
  ```

- **Get details of a server by ID**:
  ```sh
  python app/cli.py get <server_id>
  ```

- **Create a new server**:
  ```sh
  python app/cli.py create --hostname web-01 --ip 192.168.1.10
  ```

- **Update an existing server**:
  ```sh
  python app/cli.py update --server_id <server_id> --hostname new-hostname
  ```

- **Delete a server by ID**:
  ```sh
  python app/cli.py delete <server_id>
  ```

### Running Tests

To run the unit tests, use the following command:

```sh
pytest
```

## Project Structure

The project is organized into several directories and files as follows:

- **app/**: Contains the main application code.
  - **main.py**: Main FastAPI application instance.
  - **database.py**: Database connection management.
  - **models.py**: Pydantic models for request and response validation.
  - **cli.py**: Command-line interface for interacting with the API.
  - **__init__.py**: Initializes the `app` package.

- **tests/**: Contains unit tests for the application.
  - **test_main.py**: Tests for the FastAPI routes.

## Development Workflow

### Coding Standards or Conventions

- Follow PEP 8 style guide for Python code.
- Use type hints wherever possible to improve code readability and maintainability.
- Use Pydantic models for request and response validation.

### Testing Approach

- Unit tests are written using `pytest`.
- Mock database interactions where necessary to isolate the API logic.

### Build and Deployment Process

1. **Build**: Ensure all dependencies are installed and environment variables are set.
2. **Deploy**: Run the FastAPI application using a production-ready server like `gunicorn` or `uvicorn`.

### Contribution Guidelines

- Fork the repository and create a new branch for your feature or bug fix.
- Write tests to cover your changes.
- Submit a pull request with a clear description of the changes.

## Key Concepts

### Domain-Specific Terminology

- **Server**: Represents a server entity in the inventory system.
- **State**: The operational state of a server (active, offline, retired).

### Core Abstractions

- **FastAPI Application**: Manages API routes and request handling.
- **asyncpg Connection Pool**: Manages database connections asynchronously.
- **Pydantic Models**: Validate and parse incoming data.

### Design Patterns Used

- **Dependency Injection**: FastAPI's dependency injection system is used to manage database connections.
- **Asynchronous Programming**: asyncpg and FastAPI are designed for asynchronous operations, improving performance.

## Common Tasks

### Step-by-Step Guides for Frequent Development Tasks

1. **Adding a New Route**:
   - Define the route in `app/main.py`.
   - Create corresponding Pydantic models in `app/models.py` if needed.
   - Write unit tests in `tests/test_main.py`.

2. **Updating Database Schema**:
   - Modify the database schema using SQL migrations (if applicable).
   - Update the FastAPI application to reflect changes.

3. **Running CLI Commands**:
   - Use `python app/cli.py <command>` to interact with the API.

### Examples of Common Operations

- **Creating a New Server**:
  ```sh
  python app/cli.py create --hostname web-01 --ip 192.168.1.10
  ```

- **Updating an Existing Server**:
  ```sh
  python app/cli.py update --server_id <server_id> --hostname new-hostname
  ```

## Troubleshooting

### Common Issues and Their Solutions

- **Database Connection Errors**: Ensure the database is running and the connection details in `.env` are correct.
- **Pydantic Validation Errors**: Check that the request payload matches the expected Pydantic model.

### Debugging Tips

- Use `print` statements or a debugger to inspect variables and flow.
- Run tests with verbose output for more detailed error messages:
  ```sh
  pytest -v
  ```

## References

- **FastAPI Documentation**: [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)
- **asyncpg Documentation**: [https://magicstack.github.io/asyncpg/current/](https://magicstack.github.io/asyncpg/current/)
- **Pydantic Documentation**: [https://pydantic-docs.helpmanual.io/](https://pydantic-docs.helpmanual.io/)
- **Typer Documentation**: [https://typer.tiangolo.com/](https://typer.tiangolo.com/)
- **Rich Documentation**: [https://rich.readthedocs.io/en/stable/](https://rich.readthedocs.io/en/stable/)

This guide should help developers understand and work with the project effectively. If any information is missing or needs verification, please review the codebase and update this document accordingly.