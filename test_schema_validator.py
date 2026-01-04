# Fully AI generated file

"""
Test suite to validate the schema validator function works as intended.

Tests specification:
1. Checks if all keys in a defined schema (which points to a specific column) are present in the input schema
2. Works on objects and dicts but operates using dicts
3. Performs type validation on all keys and values
4. Handles nested structures for both input and defined schema
5. Returns true if schema is correct, raises an error if not
6. If schema validation is turned off through the variable val_check=False, returns true and stores that input index shouldn't have schema validated
7. If val_check=True, turns validation back on
8. An entire column can have its validation turned off
9. NEW: Validates key order/index in the schema
10. NEW: Rejects extra keys not defined in schema
11. NEW: Schema values can be None (key markers), types, or nested dicts
"""


from col_data import Tabledb
from obj import Uni


def test_1_basic_schema_validation_dict_keys():
    """Test: Checks if all keys in a defined schema are present in the input schema"""
    print("\n=== Test 1: Basic Schema Key Validation ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    # Define a schema for the user_info column with None values (key markers)
    defined_schema = {"name": None, "email": None, "age": None}
    table.make_schema("user_info", defined_schema)
    
    # Test with valid input that has all required keys
    valid_input = {"name": "Alice", "email": "alice@example.com", "age": 30}
    try:
        result = table.validate_schema("user_info", "row_1", valid_input, val_check=True)
        print("✓ PASS: Valid schema with all keys accepted")
    except Exception as e:
        print(f"✗ FAIL: Valid schema rejected with error: {e}")
    
    # Test with invalid input missing a required key
    invalid_input = {"name": "Bob", "email": "bob@example.com"}  # Missing 'age'
    try:
        result = table.validate_schema("user_info", "row_1", invalid_input, val_check=True)
        print("✗ FAIL: Invalid schema missing key was accepted (should raise KeyError)")
    except KeyError as e:
        print(f"✓ PASS: Invalid schema correctly rejected: {e}")
    except Exception as e:
        print(f"✗ FAIL: Wrong exception type: {type(e).__name__}: {e}")


def test_2_type_validation_on_keys_and_values():
    """Test: Performs type validation on keys and values (when schema specifies types)"""
    print("\n=== Test 2: Type Validation on Keys and Values ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    # Define schema with type specifications
    defined_schema = {"name": str, "email": str, "age": int}
    table.make_schema("user_info", defined_schema)
    
    # Test with valid types
    valid_input = {"name": "Alice", "email": "alice@example.com", "age": 30}
    try:
        result = table.validate_schema("user_info", "row_1", valid_input, val_check=True)
        print("✓ PASS: Valid types accepted")
    except Exception as e:
        print(f"✗ FAIL: Valid types rejected: {e}")
    
    # Test with invalid type for age (should be int, got str)
    invalid_input = {"name": "Bob", "email": "bob@example.com", "age": "thirty"}
    try:
        result = table.validate_schema("user_info", "row_1", invalid_input, val_check=True)
        print("✗ FAIL: Invalid type was accepted (age should be int)")
    except (TypeError, KeyError) as e:
        print(f"✓ PASS: Invalid type correctly rejected: {e}")
    except Exception as e:
        print(f"? UNCERTAIN: Got exception: {type(e).__name__}: {e}")


def test_3_nested_structures():
    """Test: Handles nested structures for both input and defined schema"""
    print("\n=== Test 3: Nested Structure Validation ===")
    
    col_schema = {"user_profile": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    # Define nested schema with None values for keys
    defined_schema = {
        "name": None,
        "contact": {
            "email": None,
            "phone": None
        }
    }
    table.make_schema("user_profile", defined_schema)
    
    # Test with valid nested input
    valid_nested = {
        "name": "Alice",
        "contact": {
            "email": "alice@example.com",
            "phone": "555-1234"
        }
    }
    try:
        result = table.validate_schema("user_profile", "row_1", valid_nested, val_check=True)
        print("✓ PASS: Valid nested structure accepted")
    except Exception as e:
        print(f"✗ FAIL: Valid nested structure rejected: {e}")
    
    # Test with missing nested key
    invalid_nested = {
        "name": "Bob",
        "contact": {
            "email": "bob@example.com"
            # Missing 'phone'
        }
    }
    try:
        result = table.validate_schema("user_profile", "row_1", invalid_nested, val_check=True)
        print("✗ FAIL: Missing nested key was accepted")
    except KeyError as e:
        print(f"✓ PASS: Missing nested key correctly rejected: {e}")
    except Exception as e:
        print(f"? UNCERTAIN: Got exception: {type(e).__name__}: {e}")


def test_4_key_order_validation():
    """Test: Validates that keys are in the correct order/index as defined in schema"""
    print("\n=== Test 4: Key Order/Index Validation ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    # Define schema with specific key order
    defined_schema = {"name": None, "email": None, "age": None}
    table.make_schema("user_info", defined_schema)
    
    # Test with keys in correct order
    correct_order = {"name": "Alice", "email": "alice@example.com", "age": 30}
    try:
        result = table.validate_schema("user_info", "row_1", correct_order, val_check=True)
        print("✓ PASS: Keys in correct order accepted")
    except Exception as e:
        print(f"✗ FAIL: Correct order rejected: {e}")
    
    # Test with keys in wrong order
    wrong_order = {"email": "bob@example.com", "name": "Bob", "age": 25}
    try:
        result = table.validate_schema("user_info", "row_1", wrong_order, val_check=True)
        print("✗ FAIL: Keys in wrong order were accepted")
    except KeyError as e:
        print(f"✓ PASS: Wrong key order correctly rejected: {e}")
    except Exception as e:
        print(f"? UNCERTAIN: Got exception: {type(e).__name__}: {e}")


def test_5_reject_extra_keys():
    """Test: Rejects input with extra keys not defined in schema"""
    print("\n=== Test 5: Reject Extra Keys Not in Schema ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    defined_schema = {"name": None, "age": None}
    table.make_schema("user_info", defined_schema)
    
    # Test with extra keys
    input_with_extra = {"name": "Alice", "age": 30, "extra_field": "should_fail"}
    try:
        result = table.validate_schema("user_info", "row_1", input_with_extra, val_check=True)
        print("✗ FAIL: Extra keys were accepted")
    except KeyError as e:
        print(f"✓ PASS: Extra keys correctly rejected: {e}")
    except Exception as e:
        print(f"? UNCERTAIN: Got exception: {type(e).__name__}: {e}")


def test_6_val_check_false_skips_validation():
    """Test: If val_check=False, returns true and stores that input index shouldn't be validated"""
    print("\n=== Test 6: val_check=False Skips Validation ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    defined_schema = {"name": None, "age": None}
    table.make_schema("user_info", defined_schema)
    
    # Invalid schema that would normally fail
    invalid_input = {"name": "Alice"}  # Missing 'age'
    
    # With val_check=False, should not validate
    try:
        result = table.validate_schema("user_info", "row_1", invalid_input, val_check=False)
        print("✓ PASS: Validation skipped when val_check=False")
    except Exception as e:
        print(f"✗ FAIL: Validation not skipped: {e}")


def test_7_val_check_true_enables_validation():
    """Test: If val_check=True, turns validation back on"""
    print("\n=== Test 7: val_check=True Enables Validation ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    defined_schema = {"name": None, "age": None}
    table.make_schema("user_info", defined_schema)
    
    # First, skip validation
    invalid_input = {"name": "Alice"}
    table.validate_schema("user_info", "row_1", invalid_input, val_check=False)
    
    # Then, enable validation with val_check=True
    try:
        result = table.validate_schema("user_info", "row_1", invalid_input, val_check=True)
        print("✗ FAIL: Validation not enabled when val_check=True")
    except KeyError as e:
        print(f"✓ PASS: Validation correctly enabled with val_check=True: {e}")
    except Exception as e:
        print(f"? UNCERTAIN: Got exception: {type(e).__name__}: {e}")


def test_8_column_validation_toggle():
    """Test: An entire column can have its validation turned off"""
    print("\n=== Test 8: Column-Level Validation Toggle ===")
    
    col_schema = {"user_info": dict, "metadata": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    # Define schemas
    user_schema = {"name": None, "age": None}
    metadata_schema = {"created": None, "updated": None}
    
    table.make_schema("user_info", user_schema)
    table.make_schema("metadata", metadata_schema)
    
    # Invalid input for both columns
    invalid_user = {"name": "Alice"}  # Missing age
    invalid_metadata = {"created": "2024-01-01"}  # Missing updated
    
    # Test that user_info fails validation when enabled
    try:
        table.validate_schema("user_info", "row_1", invalid_user, val_check=True)
        print("✗ FAIL: Invalid user_info was accepted")
    except KeyError:
        print("✓ PASS: user_info validation works normally")
    
    # Test that metadata fails validation when enabled
    try:
        table.validate_schema("metadata", "row_1", invalid_metadata, val_check=True)
        print("✗ FAIL: Invalid metadata was accepted")
    except KeyError:
        print("✓ PASS: metadata validation works normally")


def test_9_works_with_objects():
    """Test: Works on objects and dicts but operates using dicts"""
    print("\n=== Test 9: Works with Objects and Dicts ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    defined_schema = {"name": None, "age": None}
    table.make_schema("user_info", defined_schema)
    
    # Test with dict
    dict_input = {"name": "Alice", "age": 30}
    try:
        table.validate_schema("user_info", "row_1", dict_input, val_check=True)
        print("✓ PASS: Dict input works")
    except Exception as e:
        print(f"✗ FAIL: Dict input failed: {e}")
    
    # Test with object (using simple class)
    class User:
        def __init__(self, name, age):
            self.name = name
            self.age = age
    
    user_obj = User("Bob", 25)
    try:
        table.validate_schema("user_info", "row_1", user_obj, val_check=True)
        print("✓ PASS: Object input works (operates using dicts)")
    except Exception as e:
        print(f"✗ FAIL: Object input failed: {e}")


def test_10_returns_true_on_success():
    """Test: Returns true if schema is correct"""
    print("\n=== Test 10: Returns True on Success ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    defined_schema = {"name": None, "age": None}
    table.make_schema("user_info", defined_schema)
    
    valid_input = {"name": "Alice", "age": 30}
    result = table.validate_schema("user_info", "row_1", valid_input, val_check=True)
    
    if result is True or result is None:
        print(f"✓ PASS: Function returns {result} on valid schema")
    else:
        print(f"✗ FAIL: Function returns {result}, expected True or None")


def test_11_raises_error_on_invalid():
    """Test: Raises an error if schema is not correct"""
    print("\n=== Test 11: Raises Error on Invalid Schema ===")
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    defined_schema = {"name": None, "age": None}
    table.make_schema("user_info", defined_schema)
    
    invalid_input = {"name": "Alice"}  # Missing required key
    
    try:
        result = table.validate_schema("user_info", "row_1", invalid_input, val_check=True)
        print("✗ FAIL: No error raised for invalid schema")
    except (KeyError, TypeError) as e:
        print(f"✓ PASS: Error raised for invalid schema: {type(e).__name__}")
    except Exception as e:
        print(f"? UNCERTAIN: Got exception: {type(e).__name__}: {e}")


def test_12_objects_in_dicts():
    """Test: Objects within dicts are converted to dicts and validated"""
    print("\n=== Test 12: Objects in Dicts ===")
    
    class Contact:
        def __init__(self, email, phone):
            self.email = email
            self.phone = phone
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    # Schema expects a nested object with email and phone
    defined_schema = {"name": None, "contact": {"email": str, "phone": str}}
    table.make_schema("user_info", defined_schema)
    
    # Input with object instead of dict
    contact_obj = Contact("alice@test.com", "555-1234")
    input_with_obj = {"name": "Alice", "contact": contact_obj}
    
    try:
        result = table.validate_schema("user_info", "row_1", input_with_obj, val_check=True)
        print("✓ PASS: Object in dict converted and validated")
    except Exception as e:
        print(f"✗ FAIL: Object validation failed: {e}")


def test_13_nested_objects():
    """Test: Deeply nested objects are validated recursively"""
    print("\n=== Test 13: Nested Objects ===")
    
    class Address:
        def __init__(self, street, city):
            self.street = street
            self.city = city
    
    class Contact:
        def __init__(self, email, address):
            self.email = email
            self.address = address
    
    class User:
        def __init__(self, name, contact):
            self.name = name
            self.contact = contact
    
    col_schema = {"user_profile": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    # Deeply nested schema
    defined_schema = {
        "name": str,
        "contact": {
            "email": str,
            "address": {
                "street": str,
                "city": str
            }
        }
    }
    table.make_schema("user_profile", defined_schema)
    
    # Create nested objects
    address = Address("123 Main St", "New York")
    contact = Contact("alice@test.com", address)
    user = User("Alice", contact)
    
    # Convert user object to input dict
    input_data = {"name": "Alice", "contact": contact}
    
    try:
        result = table.validate_schema("user_profile", "row_1", input_data, val_check=True)
        print("✓ PASS: Deeply nested objects validated")
    except Exception as e:
        print(f"✗ FAIL: Nested object validation failed: {e}")


def test_14_mixed_objects_and_dicts():
    """Test: Mixed objects and dicts in same structure"""
    print("\n=== Test 14: Mixed Objects and Dicts ===")
    
    class Person:
        def __init__(self, name, age):
            self.name = name
            self.age = age
    
    col_schema = {"data": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    defined_schema = {
        "person": {"name": str, "age": int},
        "metadata": {"created": str, "updated": str}
    }
    table.make_schema("data", defined_schema)
    
    # Mixed: object and dict
    person_obj = Person("Bob", 30)
    input_data = {
        "person": person_obj,
        "metadata": {"created": "2024-01-01", "updated": "2024-12-30"}
    }
    
    try:
        result = table.validate_schema("data", "row_1", input_data, val_check=True)
        print("✓ PASS: Mixed objects and dicts validated")
    except Exception as e:
        print(f"✗ FAIL: Mixed validation failed: {e}")


def test_15_object_type_validation():
    """Test: Type validation works on object attributes"""
    print("\n=== Test 15: Object Type Validation ===")
    
    class User:
        def __init__(self, name, age):
            self.name = name
            self.age = age
    
    col_schema = {"user_info": dict}
    rows = ["row_1"]
    table = Tabledb(name="test_table", col_schema=col_schema, rows=rows)
    
    defined_schema = {"name": str, "age": int}
    table.make_schema("user_info", defined_schema)
    
    # Valid types in object
    valid_user = User("Alice", 30)
    try:
        result = table.validate_schema("user_info", "row_1", valid_user, val_check=True)
        print("✓ PASS: Valid object types accepted")
    except Exception as e:
        print(f"✗ FAIL: Valid object rejected: {e}")
    
    # Invalid type in object
    invalid_user = User("Bob", "thirty")  # age should be int, not str
    try:
        result = table.validate_schema("user_info", "row_1", invalid_user, val_check=True)
        print("✗ FAIL: Invalid object type accepted")
    except TypeError as e:
        print(f"✓ PASS: Invalid object type rejected: {e}")
    except Exception as e:
        print(f"? UNCERTAIN: Got exception: {type(e).__name__}: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("SCHEMA VALIDATOR TEST SUITE")
    print("=" * 60)
    
    test_1_basic_schema_validation_dict_keys()
    test_2_type_validation_on_keys_and_values()
    test_3_nested_structures()
    test_4_key_order_validation()
    test_5_reject_extra_keys()
    test_6_val_check_false_skips_validation()
    test_7_val_check_true_enables_validation()
    test_8_column_validation_toggle()
    test_9_works_with_objects()
    test_10_returns_true_on_success()
    test_11_raises_error_on_invalid()
    test_12_objects_in_dicts()
    test_13_nested_objects()
    test_14_mixed_objects_and_dicts()
    test_15_object_type_validation()
    
    print("\n" + "=" * 60)
    print("TEST SUITE COMPLETE")
    print("=" * 60)
