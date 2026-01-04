"""
FastAPI Control Program for Database Management

This module provides a complete REST API for controlling all database operations,
schema management, and data manipulation for the Tabledb, HistoryDatabase, and
PositionsDatabase classes.
"""

from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional, Union
import json
import sys
import os
from pathlib import Path

# Add paths for imports
sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from col_data import Tabledb
from obj import Uni

# Initialize FastAPI app
app = FastAPI(
    title="Database Control API",
    description="Complete REST API for controlling all database operations",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class SchemaRequest(BaseModel):
    """Request model for schema operations"""
    col: Union[str, int] = Field(..., description="Column name or index")
    custom_schema: Dict[str, Any] = Field(..., description="Schema definition")


class InsertRequest(BaseModel):
    """Request model for data insertion"""
    col: Union[str, int] = Field(..., description="Column name or index")
    row: Union[str, int] = Field(..., description="Row name or index")
    value: Any = Field(..., description="Value to insert")
    type_validation: bool = Field(True, description="Enable type validation")


class GetRequest(BaseModel):
    """Request model for data retrieval"""
    col: Union[str, int] = Field(..., description="Column name or index")
    row: Union[str, int] = Field(..., description="Row name or index")


class ValidateSchemaRequest(BaseModel):
    """Request model for schema validation"""
    col: Union[str, int] = Field(..., description="Column name or index")
    row: Union[str, int] = Field(..., description="Row name or index")
    value: Dict[str, Any] = Field(..., description="Value to validate")
    val_check: bool = Field(True, description="Enable validation")


class RowRequest(BaseModel):
    """Request model for row operations"""
    row: str = Field(..., description="Row name")


class ColumnRequest(BaseModel):
    """Request model for column operations"""
    col: str = Field(..., description="Column name")
    type: Optional[str] = Field(None, description="Python type as string (int, str, dict, etc)")


class TableCreateRequest(BaseModel):
    """Request model for table creation"""
    name: str = Field(..., description="Table name")
    col_schema: Dict[str, str] = Field(..., description="Column schema with type names")
    rows: List[str] = Field(..., description="Row names")
    default_file_path: Optional[str] = Field(None, description="Default file path for saves")


class TableMetadata(BaseModel):
    """Response model for table metadata"""
    name: str
    id: str
    columns: Dict[str, str]
    rows: List[str]
    total_rows: int
    total_columns: int


class DataResponse(BaseModel):
    """Generic response model for data operations"""
    success: bool
    message: str
    data: Optional[Any] = None


# ============================================================================
# IN-MEMORY DATABASE STORAGE
# ============================================================================

# Store all created tables in memory (keyed by table ID, not name)
TABLES: Dict[str, Tabledb] = {}


def find_table_by_id_or_name(table_id: Optional[str] = None, table_name: Optional[str] = None) -> Tabledb:
    """Find a table by ID or name. If name matches multiple IDs, raises error."""
    if table_id:
        if table_id not in TABLES:
            raise HTTPException(status_code=404, detail=f"Table with ID '{table_id}' not found")
        return TABLES[table_id]
    
    if table_name:
        matching_tables = [table for table in TABLES.values() if table.name == table_name]
        if not matching_tables:
            raise HTTPException(status_code=404, detail=f"Table '{table_name}' not found")
        if len(matching_tables) > 1:
            raise HTTPException(
                status_code=409, 
                detail=f"Multiple tables with name '{table_name}' found. Please specify table ID. IDs: {[t.id for t in matching_tables]}"
            )
        return matching_tables[0]
    
    raise HTTPException(status_code=400, detail="Either table_id or table_name must be provided")


def get_type_from_string(type_str: str) -> type:
    """Convert type string to actual Python type"""
    type_map = {
        'int': int,
        'str': str,
        'float': float,
        'dict': dict,
        'list': list,
        'bool': bool,
        'tuple': tuple,
        'set': set,
        'bytes': bytes,
        'None': type(None),
    }
    return type_map.get(type_str, str)


def get_string_from_type(type_obj: type) -> str:
    """Convert Python type to string representation"""
    return type_obj.__name__


# ============================================================================
# TABLE CREATION & MANAGEMENT ENDPOINTS
# ============================================================================

@app.post("/api/tables/create", response_model=DataResponse)
async def create_table(request: TableCreateRequest):
    """Create a new table with specified schema and rows"""
    try:
        # Convert type strings to actual types
        col_schema = {
            col_name: get_type_from_string(type_str)
            for col_name, type_str in request.col_schema.items()
        }
        
        # Create table instance
        table = Tabledb(
            name=request.name,
            col_schema=col_schema,
            rows=request.rows,
            defult_file_path=request.default_file_path
        )
        
        # Store in memory by ID (allows multiple tables with same name but different IDs)
        TABLES[table.id] = table
        
        return DataResponse(
            success=True,
            message=f"Table '{request.name}' created successfully",
            data={
                "name": table.name,
                "id": table.id,
                "columns": len(table.col_index),
                "rows": len(table.row_index)
            }
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/tables", response_model=DataResponse)
async def list_tables():
    """List all available tables"""
    try:
        tables_list = [
            {
                "name": table.name,
                "id": table.id,
                "columns": len(table.col_index),
                "rows": len(table.row_index)
            }
            for table in TABLES.values()
        ]
        return DataResponse(
            success=True,
            message=f"Found {len(tables_list)} tables",
            data=tables_list
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/tables/{table_id}", response_model=TableMetadata)
async def get_table_info(table_id: str):
    """Get metadata about a specific table by ID"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        return TableMetadata(
            name=table.name,
            id=table.id,
            columns={
                col_name: get_string_from_type(uni._get_('type'))
                for col_name, uni in table.col_index.items()
            },
            rows=list(table.row_index.keys()),
            total_rows=len(table.row_index),
            total_columns=len(table.col_index)
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/tables/{table_id}", response_model=DataResponse)
async def delete_table(table_id: str):
    """Delete a table from memory by ID"""
    try:
        if table_id not in TABLES:
            raise HTTPException(status_code=404, detail=f"Table with ID '{table_id}' not found")
        
        del TABLES[table_id]
        return DataResponse(
            success=True,
            message=f"Table (ID: '{table_id}') deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# SCHEMA MANAGEMENT ENDPOINTS
# ============================================================================

@app.post("/api/tables/{table_id}/schema/create", response_model=DataResponse)
async def create_schema(table_id: str, request: SchemaRequest):
    """Create/define a schema for a column"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        result = table.make_schema(request.col, request.custom_schema)
        
        return DataResponse(
            success=True,
            message=f"Schema created for column '{request.col}'",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/tables/{table_id}/schema/{col}", response_model=DataResponse)
async def get_schema(table_id: str, col: Union[str, int]):
    """Retrieve schema definition for a column"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        schema = table.get_schema(col)
        
        return DataResponse(
            success=True,
            message=f"Schema retrieved for column '{col}'",
            data=schema
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# DATA INSERTION & RETRIEVAL ENDPOINTS
# ============================================================================

@app.post("/api/tables/{table_id}/data/insert", response_model=DataResponse)
async def insert_data(table_id: str, request: InsertRequest):
    """Insert data into table"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        result = table.insert(
            col=request.col,
            row=request.row,
            value=request.value,
            type_validation=request.type_validation
        )
        
        return DataResponse(
            success=True,
            message=f"Data inserted at [{request.row}, {request.col}]",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/tables/{table_id}/data/get", response_model=DataResponse)
async def get_data(table_id: str, request: GetRequest):
    """Retrieve data from table"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        result = table.get_data(request.col, request.row)
        
        return DataResponse(
            success=True,
            message=f"Data retrieved from [{request.row}, {request.col}]",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/tables/{table_id}/data/find", response_model=DataResponse)
async def find_from_value(table_id: str, value: Any = Body(...)):
    """Find all cells matching a specific value"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        result = table.get_from_value(value)
        
        return DataResponse(
            success=True,
            message=f"Found {len(result)} matches for value '{value}'",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/api/tables/{table_id}/data/all", response_model=DataResponse)
async def get_all_data(table_id: str):
    """Get all data from table as list of dicts"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        result = table.get_all_data()
        
        return DataResponse(
            success=True,
            message=f"Retrieved all data ({len(result)} rows)",
            data=result
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# SCHEMA VALIDATION ENDPOINTS
# ============================================================================

@app.post("/api/tables/{table_id}/validate", response_model=DataResponse)
async def validate_schema(table_id: str, request: ValidateSchemaRequest):
    """Validate data against column schema"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        result = table.validate_schema(
            col=request.col,
            row=request.row,
            value=request.value,
            val_check=request.val_check
        )
        
        return DataResponse(
            success=True,
            message=f"Validation {'enabled' if result else 'disabled'} for [{request.row}, {request.col}]",
            data={"valid": result}
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# ROW & COLUMN MANAGEMENT ENDPOINTS
# ============================================================================

@app.post("/api/tables/{table_id}/rows/add", response_model=DataResponse)
async def add_row(table_id: str, request: RowRequest):
    """Add a new row to table"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        table.add_row(request.row)
        
        return DataResponse(
            success=True,
            message=f"Row '{request.row}' added successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/tables/{table_id}/rows/{row_id}", response_model=DataResponse)
async def delete_row(table_id: str, row_id: Union[str, int]):
    """Delete a row from table"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        table.delete_row(row_id)
        
        return DataResponse(
            success=True,
            message=f"Row '{row_id}' deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/tables/{table_id}/columns/add", response_model=DataResponse)
async def add_column(table_id: str, request: ColumnRequest):
    """Add a new column to table"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        col_type = get_type_from_string(request.type or 'str')
        table.add_column(request.col, col_type)
        
        return DataResponse(
            success=True,
            message=f"Column '{request.col}' ({request.type or 'str'}) added successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/tables/{table_id}/columns/{col_id}", response_model=DataResponse)
async def delete_column(table_id: str, col_id: Union[str, int]):
    """Delete a column from table"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        table.delete_column(col_id)
        
        return DataResponse(
            success=True,
            message=f"Column '{col_id}' deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# PERSISTENCE ENDPOINTS
# ============================================================================

@app.post("/api/tables/{table_id}/save", response_model=DataResponse)
async def save_table(table_id: str, file_path: Optional[str] = None):
    """Save table to disk"""
    try:
        table = find_table_by_id_or_name(table_id=table_id)
        table.save(file_path)
        
        return DataResponse(
            success=True,
            message=f"Table '{table}' saved successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/tables/load", response_model=DataResponse)
async def load_table(file_path: str):
    """Load table from disk"""
    try:
        table = Tabledb.load(file_path)
        TABLES[table.id] = table
        
        return DataResponse(
            success=True,
            message=f"Table '{table.name}' loaded successfully",
            data={
                "name": table.name,
                "id": table.id,
                "columns": len(table.col_index),
                "rows": len(table.row_index)
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


# ============================================================================
# HEALTH & INFO ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "tables_loaded": len(TABLES),
        "service": "Database Control API"
    }


@app.get("/api/info")
async def get_info():
    """Get API information"""
    return {
        "name": "Database Control API",
        "version": "1.0.0",
        "description": "Complete REST API for controlling all database operations",
        "endpoints": {
            "tables": "/api/tables",
            "schema": "/api/tables/{table_name}/schema",
            "data": "/api/tables/{table_name}/data",
            "rows": "/api/tables/{table_name}/rows",
            "columns": "/api/tables/{table_name}/columns",
            "persistence": "/api/tables/save|load",
            "health": "/health"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
