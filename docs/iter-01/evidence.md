# 迭代 1 · 证据记录

## 红证据（先写测试，尚无实现时运行）

- 时间：2026-12-29 11:20
- 命令：`.venv\Scripts\python.exe -m pytest -q`
- 退出码：1

```text
EEEEE                                                                    [100%]
=================================== ERRORS ====================================
________________ ERROR at setup of test_ac_1_1_submit_success _________________

tmp_path = WindowsPath('C:/Users/29972/AppData/Local/Temp/pytest-of-29972/pytest-9/test_ac_1_1_submit_success0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x00000280AAF6FA80>

    @pytest.fixture()
    def db_path(tmp_path, monkeypatch):
        path = tmp_path / "test.db"
        monkeypatch.setenv("MEETING_DB", str(path))
>       from app import db as app_db
E       ModuleNotFoundError: No module named 'app'

tests\conftest.py:19: ModuleNotFoundError
_____________ ERROR at setup of test_ac_1_2_daily_limit_rejected ______________

tmp_path = WindowsPath('C:/Users/29972/AppData/Local/Temp/pytest-of-29972/pytest-9/test_ac_1_2_daily_limit_reject0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x00000280AAF6F5C0>

    @pytest.fixture()
    def db_path(tmp_path, monkeypatch):
        path = tmp_path / "test.db"
        monkeypatch.setenv("MEETING_DB", str(path))
>       from app import db as app_db
E       ModuleNotFoundError: No module named 'app'

tests\conftest.py:19: ModuleNotFoundError
____________ ERROR at setup of test_ac_1_3_duration_limit_rejected ____________

tmp_path = WindowsPath('C:/Users/29972/AppData/Local/Temp/pytest-of-29972/pytest-9/test_ac_1_3_duration_limit_rej0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x00000280AADECA70>

    @pytest.fixture()
    def db_path(tmp_path, monkeypatch):
        path = tmp_path / "test.db"
        monkeypatch.setenv("MEETING_DB", str(path))
>       from app import db as app_db
E       ModuleNotFoundError: No module named 'app'

tests\conftest.py:19: ModuleNotFoundError
______________ ERROR at setup of test_ac_1_4_advance_days_rejected ______________

tmp_path = WindowsPath('C:/Users/29972/AppData/Local/Temp/pytest-of-29972/pytest-9/test_ac_1_4_advance_days_rejec0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x00000280AAFAE690>

    @pytest.fixture()
    def db_path(tmp_path, monkeypatch):
        path = tmp_path / "test.db"
        monkeypatch.setenv("MEETING_DB", str(path))
>       from app import db as app_db
E       ModuleNotFoundError: No module named 'app'

tests\conftest.py:19: ModuleNotFoundError
__________ ERROR at setup of test_ac_1_5_invalid_time_range_rejected __________

tmp_path = WindowsPath('C:/Users/29972/AppData/Local/Temp/pytest-of-29972/pytest-9/test_ac_1_5_invalid_time_range0')
monkeypatch = <_pytest.monkeypatch.MonkeyPatch object at 0x00000280AAFAEE00>

    @pytest.fixture()
    def db_path(tmp_path, monkeypatch):
        path = tmp_path / "test.db"
        monkeypatch.setenv("MEETING_DB", str(path))
>       from app import db as app_db
E       ModuleNotFoundError: No module named 'app'

tests\conftest.py:19: ModuleNotFoundError
=========================== short test summary info ===========================
ERROR tests/test_iter01.py::test_ac_1_1_submit_success - ModuleNotFoundError:...
ERROR tests/test_iter01.py::test_ac_1_2_daily_limit_rejected - ModuleNotFound...
ERROR tests/test_iter01.py::test_ac_1_3_duration_limit_rejected - ModuleNotFo...
ERROR tests/test_iter01.py::test_ac_1_4_advance_days_rejected - ModuleNotFoun...
ERROR tests/test_iter01.py::test_ac_1_5_invalid_time_range_rejected - ModuleN...
5 errors in 1.09s
```

## 绿证据（实现后全量通过）

- 时间：2026-12-29 11:24
- 命令：`.venv\Scripts\python.exe -m pytest -q`
- 退出码：0

```text
.....                                                                    [100%]
5 passed, 1 warning in 2.35s
```

## 变异验证（对应 gate.md A3）

工具：`python tools/mutate.py <pytest 节点> "<文件>|<原字符串>|<新字符串>"`，每处变异跑完自动还原，还原后全量复跑 `5 passed`。

| # | 变异操作 | 目标测试 | 结果 |
|---|---|---|---|
| 1 | `app/main.py`：`if active >= MAX_DAILY_BOOKINGS:` → `if active > MAX_DAILY_BOOKINGS:` | `test_ac_1_2_daily_limit_rejected` | 被抓到（EXIT=1，1 failed） |
| 2 | `app/main.py`：`if duration > MAX_DURATION_HOURS:` → `if duration >= MAX_DURATION_HOURS:` | `test_ac_1_3_duration_limit_rejected` | **未被抓到（EXIT=0，1 passed）** |
| 2b | `app/config.py`：`MAX_DURATION_HOURS = 4` → `MAX_DURATION_HOURS = 5`（A3 给的另一种写法「把上限 +1」） | `test_ac_1_3_duration_limit_rejected` | 被抓到（EXIT=1，1 failed） |
| 3 | `app/main.py`：`if end <= start:` → `if False:`（等价于整行删除但保留语法） | `test_ac_1_5_invalid_time_range_rejected` | 被抓到（EXIT=1，1 failed） |

> 变异 2 未被抓到，原因如实记录：AC-1.3 的用例按 gate.md A1 提交 5 小时（`09:00–14:00`），`>=` 与 `>` 对 5 小时的结果相同，只有「恰好 4 小时」才区分得开，而当前 5 条用例里没有恰好 4 小时的提交。是否补该边界用例属于改判据，需学生确认后更新 gate.md A 区并重新签字。