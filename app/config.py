"""预约规则的上限配置（PRD §4.3 的暂定值）。"""

MAX_DAILY_BOOKINGS = 2   # 每人单日有效预约数上限（统计待审 + 已通过）
MAX_DURATION_HOURS = 4   # 单次预约最长时长（小时）
MAX_ADVANCE_DAYS = 7     # 可预约的未来天数