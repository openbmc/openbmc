import meteorjson
import orjson


def test_orjson_is_meteorjson():
    assert orjson.dumps is meteorjson.dumps
    assert orjson.loads is meteorjson.loads


def test_roundtrip():
    data = {"a": [1, 2.5, None, True], "b": "\u00e4"}
    assert orjson.loads(orjson.dumps(data)) == data
