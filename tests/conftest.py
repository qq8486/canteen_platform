"""测试配置：使用独立临时数据库，避免污染开发数据。"""
import os
import tempfile
import uuid

_tmp = os.path.join(tempfile.gettempdir(), f"canteen_test_{uuid.uuid4().hex[:8]}.db")
os.environ["CANTEEN_DB"] = _tmp
