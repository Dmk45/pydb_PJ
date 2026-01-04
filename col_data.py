import string
from typing import Any, Dict, List, Callable, Optional, Union
import random
from obj import Uni
import pickle
import os

class Tabledb:
    def __init__(self, name: str, col_schema: Dict[str, type], rows: List[str], defult_file_path: str = None):
        """Initialize table with column schema and row names."""
        self.name = name
        chars = string.ascii_letters + string.digits
        self.id = name + "_" + "".join(random.choice(chars) for _ in range(6))

        self.col_index: Dict[str, Uni] = {
            col_name: Uni(index=i, type=_type_)
            for i, (col_name, _type_) in enumerate(col_schema.items())
        }

        self.row_index: Dict[str, int] = {row: i for i, row in enumerate(rows)}
        self.schema_assignements: Dict[int, Dict] = {}
        self.schema_checks: Dict[int, Callable[[Any], bool]] = {}
        self.store: List[List[Any]] = [[None] * len(col_schema) for _ in rows]
        self.entry_type_validation: Dict[tuple, bool] = {}
        # Set default to /app/data, or use provided path
        self.defult_file_path = defult_file_path or "/app/data"
    
    def save(self, file_path: str = None):
        """
        Permanently saves the entire database object to a file.
        If no path is provided, it uses the default file path.
        Creates directories if they don't exist.
        """
        if self.defult_file_path != None and file_path is None:
            path = self.defult_file_path
        else:
            path = file_path or f"{self.name}.db"
        
        # Create directory if it doesn't exist
        directory = os.path.dirname(path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        
        # If path is a directory (no file extension), save with table name
        if os.path.isdir(path) or (not os.path.splitext(path)[1]):
            path = os.path.join(path, f"{self.name}.db")
            os.makedirs(path.rsplit(os.sep, 1)[0], exist_ok=True)
        
        with open(path, "wb") as f:
            pickle.dump(self, f)
        print(f"Database '{self.name}' saved successfully to {path}")
    @staticmethod
    def load(file_path: str):
        """
        Loads a database object from a file.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"No database file found at {file_path}")
        
        # Create directory for the file if it doesn't exist
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        
        with open(file_path, "rb") as f:
            db = pickle.load(f)
        print(f"Database '{db.name}' loaded successfully from {file_path}")
        return db

    # ============================================================================
    # SCHEMA MANAGEMENT
    # ============================================================================

    def make_schema(self, col, custom_schema) -> Dict[str, type]:
        """Define schema for column: {key: type|dict|None}"""
        col = self._translate_col(col)
        self.schema_assignements[col] = custom_schema
        return self.schema_assignements

    def get_schema(self, col) -> Dict[int, Any]:
        """Retrieve schema definition for column."""
        col = self._translate_col(col)
        return self.schema_assignements[col]

    # ============================================================================
    # SCHEMA VALIDATION
    # ============================================================================

    def validate_schema(self, col, row, value: Dict, val_check=True) -> bool:
        """Validate input data against column schema. val_check: enable/disable validation."""
        col_idx = self._translate_col(col)
        row_idx = self._translate_row(row)
        
        if val_check is False:
            self.entry_type_validation[(row_idx, col_idx)] = False
            return True
        
        self.entry_type_validation[(row_idx, col_idx)] = True
        
        if col_idx not in self.schema_assignements:
            return True
        
        input_dict = self.convert_to_dict(col, row, value)
        defined_schema = self.get_schema(col)
        self._validate_against_schema(input_dict, defined_schema, col)
        return True
    
    def _validate_against_schema(self, input_data: Dict, schema: Dict, col_name: str) -> None:
        """Recursively validate: key presence, order, type, and nested structures."""
        schema_keys = list(schema.keys())
        input_keys = list(input_data.keys())
        
        # Check all required keys present
        for schema_key in schema_keys:
            if schema_key not in input_data:
                raise KeyError(f"Missing required key '{schema_key}' in column '{col_name}'")
        
        # Check key order
        input_schema_keys = [k for k in input_keys if k in schema_keys]
        for idx, (expected_key, actual_key) in enumerate(zip(schema_keys, input_schema_keys)):
            if expected_key != actual_key:
                raise KeyError(
                    f"Key '{expected_key}' expected at index {idx}, "
                    f"but '{actual_key}' found in column '{col_name}'"
                )
        
        # Check no extra keys
        extra_keys = set(input_keys) - set(schema_keys)
        if extra_keys:
            raise KeyError(
                f"Unexpected keys {extra_keys} in column '{col_name}', "
                f"only {set(schema_keys)} allowed"
            )
        
        # Validate values
        for schema_key, schema_value in schema.items():
            input_value = input_data[schema_key]
            
            if isinstance(schema_value, dict):
                if isinstance(input_value, dict):
                    nested_input = input_value
                elif hasattr(input_value, '__dict__'):
                    nested_input = self.convert_to_dict("", "", input_value)
                else:
                    raise TypeError(
                        f"Column '{col_name}', key '{schema_key}': "
                        f"Expected dict or object, got {type(input_value).__name__}"
                    )
                self._validate_against_schema(nested_input, schema_value, col_name)
            
            elif isinstance(schema_value, type):
                if not isinstance(input_value, schema_value):
                    raise TypeError(
                        f"Column '{col_name}', key '{schema_key}': "
                        f"Expected {schema_value.__name__}, got {type(input_value).__name__}"
                    )

    def find_nested(self, col, row, value) -> list:
        """Find all nested structures (dicts, lists, objects) in value."""
        found_items = []
        processed = set()
        stack = [value]
        
        while stack:
            current = stack.pop()
            current_id = id(current)
            
            if current_id in processed:
                continue
            processed.add(current_id)
            found_items.append({'type': type(current), 'contents': current})
            
            if isinstance(current, dict):
                for v in current.values():
                    if id(v) not in processed and (isinstance(v, (dict, list, tuple, set)) or hasattr(v, '__dict__')):
                        stack.append(v)
            
            elif isinstance(current, (list, tuple, set)):
                for v in current:
                    if id(v) not in processed and (isinstance(v, (dict, list, tuple, set)) or hasattr(v, '__dict__')):
                        stack.append(v)
            
            elif hasattr(current, '__dict__') and not isinstance(current, type):
                for attr_value in current.__dict__.values():
                    if id(attr_value) not in processed and (isinstance(attr_value, (dict, list, tuple, set)) or hasattr(attr_value, '__dict__')):
                        stack.append(attr_value)
        
        return found_items

    # ============================================================================
    # DATA CONVERSION
    # ============================================================================

    def convert_to_dict(self, col, row, value) -> Dict:
        """Convert value to dict: dict→dict, object→__dict__, list/tuple/set→indexed dict."""
        if isinstance(value, dict):
            return value
        if value is None:
            return {'_value': None}
        if isinstance(value, tuple):
            return {str(i): item for i, item in enumerate(value)}
        if isinstance(value, list):
            return {str(i): item for i, item in enumerate(value)}
        if isinstance(value, set):
            return {str(i): item for i, item in enumerate(value)}
        
        if hasattr(value, '__dict__'):
            result = {k: v for k, v in value.__dict__.items() if not k.startswith('__')}
            if result:
                return result
        
        if hasattr(value, '__class__'):
            result = {}
            for attr_name in dir(value):
                if not attr_name.startswith('__'):
                    try:
                        attr_value = getattr(value, attr_name)
                        if not callable(attr_value):
                            result[attr_name] = attr_value
                    except:
                        pass
            if result:
                return result
        
        return {'_value': value}

    # ============================================================================
    # DATA INSERTION & RETRIEVAL
    # ============================================================================

    def insert(self, col: Union[str, int], row: Union[str, int], value: Any, type_validation: bool = True) -> None:
        """Insert value at column/row with optional type validation."""
        col_idx = self._translate_col(col)
        row_idx = self._translate_row(row)
        
        self.entry_type_validation[(row_idx, col_idx)] = type_validation
        self._validate_type(col_idx, row_idx, value)
        self.store[row_idx][col_idx] = value
        print(f"[Tabledb] Inserted value '{value}' at column '{col}' and row '{row}'")
        return value

    def _validate_type(self, col_idx: int, row_idx: int, value: Any) -> None:
        """Validate value type against column's expected type."""
        if value is None:
            return
            
        col_name = self._col_name_from_index(col_idx)
        expected_type = self._expected_type(col_idx)
        
        if expected_type is False:
            return
        
        entry_key = (row_idx, col_idx)
        if entry_key in self.entry_type_validation and not self.entry_type_validation[entry_key]:
            return
        
        if expected_type is not None and not isinstance(value, expected_type):
            raise TypeError(
                f"Column '{col_name}': "
                f"Value '{value}' is not of type {expected_type.__name__}, "
                f"got {type(value).__name__}"
            )

    def get_data(self, col: Union[str, int], row: Union[str, int]) -> Any:
        """Retrieve value from column/row."""
        col_idx = self._translate_col(col)
        row_idx = self._translate_row(row)
        value = self.store[row_idx][col_idx]
        self._validate_type(col_idx, row_idx, value)
        return value
    def get_from_value(self, value: Any) -> List[Dict[str, Any]]:
        """Retrieve specific rows and colomns matching a given value."""
        results = []
        for row_idx, row in enumerate(self.store):
            for col in row:
                if col == value:
                    row_data = {}
                    for col_name, uni in self.col_index.items():
                        col_idx = uni._get_('index')
                        row_data[col_name] = row[col_idx]
                    results.append(row_data)
        return results


    # ============================================================================
    # ROW & COLUMN MANAGEMENT
    # ============================================================================

    def add_row(self, row: str) -> None:
        """Add new row to table."""
        if row in self.row_index:
            raise KeyError(f"Row '{row}' already exists")
        self.row_index[row] = len(self.store)
        self.store.append([None] * len(self.col_index))

    def add_column(self, col: str, _type_: type) -> None:
        """Add new column with specified type."""
        if col in self.col_index:
            raise KeyError(f"Column '{col}' already exists")
        col_idx = len(self.col_index)
        self.col_index[col] = Uni(index=col_idx, type=_type_)
        for row in self.store:
            row.append(None)

    def delete_row(self, row: Union[str, int]) -> None:
        """Delete row and update indices."""
        row_idx = self._translate_row(row)
        del self.store[row_idx]
        for r, idx in list(self.row_index.items()):
            if idx == row_idx:
                del self.row_index[r]
            elif idx > row_idx:
                self.row_index[r] = idx - 1

    def delete_column(self, col: Union[str, int]) -> None:
        """Delete column and update indices."""
        col_idx = self._translate_col(col)
        col_name = self._col_name_from_index(col_idx)
        del self.col_index[col_name]
        for row in self.store:
            del row[col_idx]
        for c, uni in self.col_index.items():
            if uni._get_('index') > col_idx:
                self.col_index[c] = Uni(index=uni._get_('index') - 1, type=uni._get_('type'))

    def get_all_data(self) -> List[Dict[str, Any]]:
        """Return all data as list of row dicts."""
        result = []
        for row_idx, row in enumerate(self.store):
            row_data = {}
            for col_name, uni in self.col_index.items():
                col_idx = uni._get_('index')
                row_data[col_name] = row[col_idx]
            result.append(row_data)
        return result
    
    # ============================================================================
    # INTERNAL HELPERS
    # ============================================================================

    def _translate_col(self, col: Union[str, int]) -> int:
        """Convert column name or index to column index."""
        if isinstance(col, str):
            if col not in self.col_index:
                raise KeyError(f"Unknown column '{col}'")
            return self.col_index[col]._get_('index')
        return int(col)

    def _translate_row(self, row: Union[str, int]) -> int:
        """Convert row name or index to row index."""
        if isinstance(row, str):
            if row not in self.row_index:
                raise KeyError(f"Unknown row '{row}'")
            return self.row_index[row]
        return int(row)

    def _col_name_from_index(self, col_idx: int) -> str:
        """Get column name from column index."""
        for name, uni in self.col_index.items():
            if uni._get_('index') == col_idx:
                return name
        raise KeyError(f"Column index '{col_idx}' not found")

    def _expected_type(self, col_idx: int) -> Optional[type]:
        """Get expected type for column."""
        col_name = self._col_name_from_index(col_idx)
        return self.col_index[col_name]._get_('type')
    
    def __repr__(self):
        """String representation of table."""
        return f"<Tabledb {self.name} (ID: {self.id})>"
    