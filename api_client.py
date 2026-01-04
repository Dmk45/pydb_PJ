"""
Database Control API Client Library

Provides a Python client for interacting with the Database Control API.
"""

import requests
import json
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass


@dataclass
class APIResponse:
    """Response from API operations"""
    success: bool
    message: str
    data: Optional[Any] = None


class DatabaseControlClient:
    """Client for interacting with Database Control API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        Initialize the client.
        
        Args:
            base_url: Base URL of the API (default: http://localhost:8000)
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def _request(self, method: str, endpoint: str, **kwargs) -> APIResponse:
        """Make HTTP request to API"""
        url = f"{self.base_url}{endpoint}"
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            
            if response.text:
                data = response.json()
                return APIResponse(
                    success=data.get('success', True),
                    message=data.get('message', ''),
                    data=data.get('data')
                )
            return APIResponse(success=True, message="Success")
        except requests.exceptions.HTTPError as e:
            try:
                error_data = e.response.json()
                return APIResponse(success=False, message=error_data.get('detail', str(e)))
            except:
                return APIResponse(success=False, message=str(e))
        except Exception as e:
            return APIResponse(success=False, message=str(e))
    
    # ========== Health & Info ==========
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        response = self.session.get(f"{self.base_url}/health")
        response.raise_for_status()
        return response.json()
    
    def get_info(self) -> Dict[str, Any]:
        """Get API information"""
        response = self.session.get(f"{self.base_url}/api/info")
        response.raise_for_status()
        return response.json()
    
    # ========== Table Management ==========
    
    def create_table(
        self,
        name: str,
        col_schema: Dict[str, str],
        rows: List[str],
        default_file_path: Optional[str] = None
    ) -> APIResponse:
        """Create a new table"""
        return self._request(
            "POST",
            "/api/tables/create",
            json={
                "name": name,
                "col_schema": col_schema,
                "rows": rows,
                "default_file_path": default_file_path
            }
        )
    
    def list_tables(self) -> APIResponse:
        """List all tables"""
        return self._request("GET", "/api/tables")
    
    def get_table_info(self, table_id: str) -> APIResponse:
        """Get table information by ID"""
        return self._request("GET", f"/api/tables/{table_id}")
    
    def delete_table(self, table_id: str) -> APIResponse:
        """Delete a table by ID"""
        return self._request("DELETE", f"/api/tables/{table_id}")
    
    # ========== Schema Management ==========
    
    def create_schema(
        self,
        table_id: str,
        col: Union[str, int],
        custom_schema: Dict[str, Any]
    ) -> APIResponse:
        """Create schema for a column"""
        return self._request(
            "POST",
            f"/api/tables/{table_id}/schema/create",
            json={
                "col": col,
                "custom_schema": custom_schema
            }
        )
    
    def get_schema(self, table_id: str, col: Union[str, int]) -> APIResponse:
        """Get schema for a column"""
        return self._request("GET", f"/api/tables/{table_id}/schema/{col}")
    
    # ========== Data Operations ==========
    
    def insert(
        self,
        table_id: str,
        col: Union[str, int],
        row: Union[str, int],
        value: Any,
        type_validation: bool = True
    ) -> APIResponse:
        """Insert data into table"""
        return self._request(
            "POST",
            f"/api/tables/{table_id}/data/insert",
            json={
                "col": col,
                "row": row,
                "value": value,
                "type_validation": type_validation
            }
        )
    
    def get_data(
        self,
        table_id: str,
        col: Union[str, int],
        row: Union[str, int]
    ) -> APIResponse:
        """Retrieve data from table"""
        return self._request(
            "POST",
            f"/api/tables/{table_id}/data/get",
            json={
                "col": col,
                "row": row
            }
        )
    
    def get_all_data(self, table_id: str) -> APIResponse:
        """Get all data from table"""
        return self._request("GET", f"/api/tables/{table_id}/data/all")
    
    def find_by_value(self, table_id: str, value: Any) -> APIResponse:
        """Find all cells matching a value"""
        return self._request(
            "POST",
            f"/api/tables/{table_id}/data/find",
            json=value
        )
    
    # ========== Validation ==========
    
    def validate_schema(
        self,
        table_id: str,
        col: Union[str, int],
        row: Union[str, int],
        value: Dict[str, Any],
        val_check: bool = True
    ) -> APIResponse:
        """Validate data against schema"""
        return self._request(
            "POST",
            f"/api/tables/{table_id}/validate",
            json={
                "col": col,
                "row": row,
                "value": value,
                "val_check": val_check
            }
        )
    
    # ========== Row Management ==========
    
    def add_row(self, table_id: str, row: str) -> APIResponse:
        """Add a new row to table"""
        return self._request(
            "POST",
            f"/api/tables/{table_id}/rows/add",
            json={"row": row}
        )
    
    def delete_row(self, table_id: str, row_id: Union[str, int]) -> APIResponse:
        """Delete a row from table"""
        return self._request("DELETE", f"/api/tables/{table_id}/rows/{row_id}")
    
    # ========== Column Management ==========
    
    def add_column(
        self,
        table_id: str,
        col: str,
        col_type: str = "str"
    ) -> APIResponse:
        """Add a new column to table"""
        return self._request(
            "POST",
            f"/api/tables/{table_id}/columns/add",
            json={
                "col": col,
                "type": col_type
            }
        )
    
    def delete_column(self, table_id: str, col_id: Union[str, int]) -> APIResponse:
        """Delete a column from table"""
        return self._request("DELETE", f"/api/tables/{table_id}/columns/{col_id}")
    
    # ========== Persistence ==========
    
    def save_table(
        self,
        table_id: str,
        file_path: Optional[str] = None
    ) -> APIResponse:
        """Save table to disk"""
        params = {}
        if file_path:
            params['file_path'] = file_path
        return self._request("POST", f"/api/tables/{table_id}/save", params=params)
    
    def load_table(self, file_path: str) -> APIResponse:
        """Load table from disk"""
        return self._request(
            "POST",
            "/api/tables/load",
            params={"file_path": file_path}
        )
    
    def close(self):
        """Close the session"""
        self.session.close()


# Example usage
if __name__ == "__main__":
    client = DatabaseControlClient()
    
    # Check health
    print("Checking API health...")
    health = client.health_check()
    print(f"Health: {health}")
    
    # Create table
    print("\nCreating table...")
    response = client.create_table(
        name="example",
        col_schema={"id": "int", "name": "str", "data": "dict"},
        rows=["row1", "row2", "row3"]
    )
    print(f"Response: {response}")
    
    # Insert data
    print("\nInserting data...")
    response = client.insert(
        table_name="example",
        col="data",
        row="row1",
        value={"key": "value", "count": 42}
    )
    print(f"Response: {response}")
    
    # Get data
    print("\nRetrieving data...")
    response = client.get_data(
        table_name="example",
        col="data",
        row="row1"
    )
    print(f"Response: {response}")
    
    # Get all data
    print("\nGetting all data...")
    response = client.get_all_data("example")
    print(f"Response: {response}")
    
    client.close()
