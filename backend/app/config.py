"""환경 변수로 바꿀 수 있는 설정과 업무 규칙의 상수."""

import os
from datetime import timedelta
from zoneinfo import ZoneInfo

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./asset_desk.db")

# 반납 기한과 연체는 이 시간대의 날짜로 판단한다.
BUSINESS_TIMEZONE = ZoneInfo("Asia/Seoul")

SESSION_LIFETIME = timedelta(hours=8)
MAX_LOAN_QUANTITY = 5
MAX_LOAN_DAYS = 30
MAX_ITEM_QUANTITY = 1000
