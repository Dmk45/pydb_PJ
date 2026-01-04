# Database Control API

A comprehensive FastAPI-based REST API for full control of database operations, including schema management, data manipulation, and table operations.

## Features

- ✅ Full CRUD operations for tables and data
- ✅ Schema creation and validation
- ✅ Dynamic row and column management
- ✅ Type checking and validation
- ✅ Persistent storage (save/load)
- ✅ RESTful API with Swagger documentation
- ✅ Docker containerization
- ✅ In-memory database with type safety
- ✅ CORS support for cross-origin requests

## Quick Start

### Using Docker Compose

```bash
# Navigate to project root
cd /path/to/Botwork-new

# Build and run
docker-compose up --build

# Access API at http://localhost:8000
# Swagger docs at http://localhost:8000/docs
# ReDoc at http://localhost:8000/redoc
```

### Local Development

```bash
# Install dependencies
pip install fastapi uvicorn

# Run the API
python database/control_api.py

# API will be available at http://localhost:8000
```

## API Endpoints

### Health & Info

- `GET /health` - Health check endpoint
- `GET /api/info` - Get API information and available endpoints

### Table Management

#### Create Table
```
POST /api/tables/create
Content-Type: application/json

{
  "name": "my_table",
  "col_schema": {
    "id": "int",
    "name": "str",
    "data": "dict"
  },
  "rows": ["row1", "row2", "row3"],
  "default_file_path": "/app/data/my_table.db"
}
```

#### List Tables
```
GET /api/tables
```

#### Get Table Info
```
GET /api/tables/{table_name}
```

#### Delete Table
```
DELETE /api/tables/{table_name}
```

### Schema Management

#### Create/Update Schema
```
POST /api/tables/{table_name}/schema/create
Content-Type: application/json

{
  "col": "column_name",
  "custom_schema": {
    "key1": "str",
    "key2": "int",
    "nested": {
      "sub_key": "bool"
    }
  }
}
```

#### Get Schema
```
GET /api/tables/{table_name}/schema/{col}
```

### Data Operations

#### Insert Data
```
POST /api/tables/{table_name}/data/insert
Content-Type: application/json

{
  "col": "column_name",
  "row": "row_name",
  "value": {"key": "value"},
  "type_validation": true
}
```

#### Get Data
```
POST /api/tables/{table_name}/data/get
Content-Type: application/json

{
  "col": "column_name",
  "row": "row_name"
}
```

#### Get All Data
```
GET /api/tables/{table_name}/data/all
```

#### Find by Value
```
POST /api/tables/{table_name}/data/find
Content-Type: application/json

"search_value"
```

#### Validate Schema
```
POST /api/tables/{table_name}/validate
Content-Type: application/json

{
  "col": "column_name",
  "row": "row_name",
  "value": {"key": "value"},
  "val_check": true
}
```

### Row Management

#### Add Row
```
POST /api/tables/{table_name}/rows/add
Content-Type: application/json

{
  "row": "new_row_name"
}
```

#### Delete Row
```
DELETE /api/tables/{table_name}/rows/{row_id}
```

### Column Management

#### Add Column
```
POST /api/tables/{table_name}/columns/add
Content-Type: application/json

{
  "col": "new_column_name",
  "type": "str"
}
```

Supported types: `int`, `str`, `float`, `dict`, `list`, `bool`, `tuple`, `set`, `bytes`

#### Delete Column
```
DELETE /api/tables/{table_name}/columns/{col_id}
```

### Persistence

#### Save Table
```
POST /api/tables/{table_name}/save?file_path=/path/to/file.db
```

#### Load Table
```
POST /api/tables/load?file_path=/path/to/file.db
```

## Example Workflow

### 1. Create a Table
```bash
curl -X POST "http://localhost:8000/api/tables/create" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "users",
    "col_schema": {
      "user_id": "int",
      "username": "str",
      "email": "str",
      "metadata": "dict"
    },
    "rows": ["user_1", "user_2", "user_3"]
  }'
```

### 2. Define Schema for a Column
```bash
curl -X POST "http://localhost:8000/api/tables/users/schema/create" \
  -H "Content-Type: application/json" \
  -d '{
    "col": "metadata",
    "custom_schema": {
      "age": "int",
      "location": "str",
      "verified": "bool"
    }
  }'
```

### 3. Insert Data
```bash
curl -X POST "http://localhost:8000/api/tables/users/data/insert" \
  -H "Content-Type: application/json" \
  -d '{
    "col": "metadata",
    "row": "user_1",
    "value": {
      "age": 25,
      "location": "New York",
      "verified": true
    }
  }'
```

### 4. Retrieve Data
```bash
curl -X POST "http://localhost:8000/api/tables/users/data/get" \
  -H "Content-Type: application/json" \
  -d '{
    "col": "metadata",
    "row": "user_1"
  }'
```

### 5. Get All Data
```bash
curl -X GET "http://localhost:8000/api/tables/users/data/all"
```

### 6. Save Table
```bash
curl -X POST "http://localhost:8000/api/tables/users/save?file_path=/app/data/users.db"
```

## Response Format

All endpoints return a standardized response:

```json
{
  "success": true,
  "message": "Operation description",
  "data": {
    "key": "value"
  }
}
```

## Error Handling

Errors return appropriate HTTP status codes:

- `400` - Bad request / Invalid operation
- `404` - Table not found
- `500` - Server error

Error response:
```json
{
  "detail": "Error message describing what went wrong"
}
```

## Type Conversion

The API automatically converts type strings to Python types:

| String | Python Type |
|--------|-------------|
| `int` | `int` |
| `str` | `str` |
| `float` | `float` |
| `dict` | `dict` |
| `list` | `list` |
| `bool` | `bool` |
| `tuple` | `tuple` |
| `set` | `set` |
| `bytes` | `bytes` |

## Environment Variables

- `PYTHONUNBUFFERED=1` - Unbuffered output
- `PYTHONPATH=/app` - Python path configuration

## Docker Configuration

### Building the Image
```bash
docker build -t database-control-api:latest .
```

### Running the Container
```bash
docker run -p 8000:8000 \
  -v $(pwd)/database:/app/database \
  -v $(pwd)/src:/app/src \
  -v $(pwd)/data:/app/data \
  database-control-api:latest
```

## Accessing API Documentation

Once the API is running:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## Project Structure

```
Botwork-new/
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose setup
├── database/
│   ├── control_api.py      # FastAPI application
│   ├── col_data.py         # Tabledb class
│   ├── obj.py              # Uni class
│   ├── storage.py          # Storage utilities
│   └── requirements.txt     # Database dependencies
├── src/
│   ├── main.py
│   ├── database.py
│   ├── objects.py
│   └── requirements.txt     # Source dependencies
└── data/                    # Data storage directory
```

## Performance Considerations

- Tables are stored in memory for fast access
- Each table can handle multiple operations concurrently
- Large datasets should be loaded/saved strategically
- Consider pagination for large result sets

## Security Notes

- API uses CORS allowing all origins (configure for production)
- No authentication implemented (add if needed)
- Data is stored in-memory (persists to disk via save)
- Consider adding request validation and rate limiting for production

## Future Enhancements

- [ ] Authentication and authorization
- [ ] Database transactions
- [ ] Query filtering and sorting
- [ ] Batch operations
- [ ] Export to CSV/JSON
- [ ] Import from CSV/JSON
- [ ] Data backup and versioning
- [ ] Performance metrics and logging

## License

MIT
