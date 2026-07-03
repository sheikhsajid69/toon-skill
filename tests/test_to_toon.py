import sys
from pathlib import Path

# Ensure the repository root is in the path so we can import from scripts
sys.path.insert(0, str(Path(__file__).parent.parent))

from scripts.to_toon import encode_obj, encode_array, is_uniform_object_array, fallback_encode


def test_is_uniform_object_array():
    # Valid uniform array
    arr = [
        {"id": 1, "role": "admin"},
        {"id": 2, "role": "user"}
    ]
    assert is_uniform_object_array(arr) is True

    # Non-dict items
    assert is_uniform_object_array([1, 2, 3]) is False

    # Mismatched keys
    mismatched = [
        {"id": 1, "role": "admin"},
        {"id": 2, "name": "Bob"}
    ]
    assert is_uniform_object_array(mismatched) is False

    # Nested value (non-scalar)
    nested = [
        {"id": 1, "config": {"a": 1}},
        {"id": 2, "config": {"b": 2}}
    ]
    assert is_uniform_object_array(nested) is False


def test_flat_object():
    obj = {"name": "Alice", "age": 30, "admin": True}
    res = encode_obj(obj)
    assert len(res) == 3
    assert "name: Alice" in res
    assert "age: 30" in res
    assert "admin: true" in res


def test_nested_object():
    obj = {"config": {"port": 8080, "debug": False}}
    res = encode_obj(obj)
    assert len(res) == 3
    assert "config:" in res
    assert "  port: 8080" in res
    assert "  debug: false" in res


def test_primitive_array():
    res = encode_array("tags", ["python", "cli", "toon"], 0)
    assert res == ["tags[3]: python,cli,toon"]


def test_uniform_array_of_objects():
    arr = [
        {"id": 1, "role": "admin"},
        {"id": 2, "role": "user"}
    ]
    res = encode_array("users", arr, 0)
    assert len(res) == 3
    assert res[0] == "users[2]{id,role}:"
    assert res[1] == "  1,admin"
    assert res[2] == "  2,user"


def test_fallback_encode():
    # Flat object
    flat_data = {"a": 1, "b": "hello"}
    encoded_flat = fallback_encode(flat_data)
    assert encoded_flat == "a: 1\nb: hello\n"

    # Tabular list
    list_data = [
        {"x": 10, "y": 20},
        {"x": 30, "y": 40}
    ]
    encoded_list = fallback_encode(list_data)
    assert encoded_list == "items[2]{x,y}:\n  10,20\n  30,40\n"
