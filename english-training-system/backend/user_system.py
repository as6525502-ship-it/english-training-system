"""
用户系统和数据持久化
User System and Data Persistence
"""

import os
import json
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from threading import Lock
import sys

sys.path.insert(0, str(Path(__file__).parent))
from config import get_settings


@dataclass
class PracticeRecord:
    """练习记录"""
    id: str
    user_id: str
    text: str
    score: float
    rating: str
    accuracy_score: float
    fluency_score: float
    completeness_score: float
    timestamp: str
    mistakes: List[Dict] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)
    duration_seconds: float = 0.0

    def to_dict(self) -> Dict:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'PracticeRecord':
        """从字典创建"""
        return cls(**data)


@dataclass
class User:
    """用户"""
    id: str
    name: str
    created_at: str
    last_active: str
    total_practice_count: int = 0
    total_practice_time: float = 0.0
    average_score: float = 0.0
    level: str = "beginner"
    achievements: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict:
        """转换为字典"""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: Dict) -> 'User':
        """从字典创建"""
        return cls(**data)


class UserManager:
    """用户管理器"""

    def __init__(self):
        """初始化用户管理器"""
        self.settings = get_settings()
        self.data_dir = Path(__file__).parent.parent / self.settings.directories.data
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.users_file = self.data_dir / "users.json"
        self.records_file = self.data_dir / "practice_records.json"

        self.users: Dict[str, User] = {}
        self.records: List[PracticeRecord] = []

        self.lock = Lock()

        # 加载现有数据
        self._load_data()

    def _load_data(self) -> None:
        """加载数据"""
        # 加载用户
        if self.users_file.exists():
            try:
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    users_data = json.load(f)
                    for user_data in users_data:
                        user = User.from_dict(user_data)
                        self.users[user.id] = user
            except Exception as e:
                print(f"加载用户数据失败: {e}")

        # 加载练习记录
        if self.records_file.exists():
            try:
                with open(self.records_file, 'r', encoding='utf-8') as f:
                    records_data = json.load(f)
                    for record_data in records_data:
                        record = PracticeRecord.from_dict(record_data)
                        self.records.append(record)
            except Exception as e:
                print(f"加载练习记录失败: {e}")

    def _save_data(self) -> None:
        """保存数据"""
        with self.lock:
            # 保存用户
            users_data = [user.to_dict() for user in self.users.values()]
            with open(self.users_file, 'w', encoding='utf-8') as f:
                json.dump(users_data, f, ensure_ascii=False, indent=2)

            # 保存练习记录（限制数量）
            max_records = self.settings.users.max_practice_records
            records_to_save = self.records[-max_records:]
            records_data = [record.to_dict() for record in records_to_save]
            with open(self.records_file, 'w', encoding='utf-8') as f:
                json.dump(records_data, f, ensure_ascii=False, indent=2)

    def create_user(self, name: str) -> User:
        """
        创建用户

        Args:
            name: 用户名

        Returns:
            创建的用户
        """
        now = datetime.now().isoformat()

        user = User(
            id=str(uuid.uuid4()),
            name=name,
            created_at=now,
            last_active=now,
        )

        self.users[user.id] = user
        self._save_data()

        return user

    def get_user(self, user_id: str) -> Optional[User]:
        """
        获取用户

        Args:
            user_id: 用户ID

        Returns:
            用户对象，不存在返回None
        """
        return self.users.get(user_id)

    def update_user_activity(self, user_id: str) -> None:
        """
        更新用户活动

        Args:
            user_id: 用户ID
        """
        if user_id in self.users:
            self.users[user_id].last_active = datetime.now().isoformat()
            self._save_data()

    def add_practice_record(
        self,
        user_id: str,
        text: str,
        score: float,
        rating: str,
        accuracy_score: float,
        fluency_score: float,
        completeness_score: float,
        mistakes: List[Dict],
        suggestions: List[str],
        duration_seconds: float = 0.0
    ) -> PracticeRecord:
        """
        添加练习记录

        Args:
            user_id: 用户ID
            text: 练习文本
            score: 总分
            rating: 等级
            accuracy_score: 准确度分数
            fluency_score: 流利度分数
            completeness_score: 完整度分数
            mistakes: 错误列表
            suggestions: 建议列表
            duration_seconds: 练习时长（秒）

        Returns:
            练习记录
        """
        record = PracticeRecord(
            id=str(uuid.uuid4()),
            user_id=user_id,
            text=text,
            score=score,
            rating=rating,
            accuracy_score=accuracy_score,
            fluency_score=fluency_score,
            completeness_score=completeness_score,
            timestamp=datetime.now().isoformat(),
            mistakes=mistakes,
            suggestions=suggestions,
            duration_seconds=duration_seconds,
        )

        self.records.append(record)

        # 更新用户统计
        if user_id in self.users:
            user = self.users[user_id]
            user.total_practice_count += 1
            user.total_practice_time += duration_seconds

            # 更新平均分
            user_records = self.get_user_records(user_id)
            if user_records:
                scores = [r.score for r in user_records]
                user.average_score = sum(scores) / len(scores)

            # 更新等级
            user.level = self._calculate_level(user)

        self._save_data()

        return record

    def get_user_records(
        self,
        user_id: str,
        limit: int = 100
    ) -> List[PracticeRecord]:
        """
        获取用户的练习记录

        Args:
            user_id: 用户ID
            limit: 返回数量限制

        Returns:
            练习记录列表
        """
        user_records = [
            r for r in self.records
            if r.user_id == user_id
        ]

        return user_records[-limit:]

    def get_user_stats(self, user_id: str) -> Dict:
        """
        获取用户统计信息

        Args:
            user_id: 用户ID

        Returns:
            统计信息
        """
        user = self.get_user(user_id)
        if not user:
            return {}

        user_records = self.get_user_records(user_id)

        if not user_records:
            return {
                "user": user.to_dict(),
                "total_practice": 0,
                "average_score": 0,
                "total_time": 0,
                "level": user.level,
                "achievements": user.achievements,
            }

        # 计算统计
        total_practice = len(user_records)
        total_time = sum(r.duration_seconds for r in user_records)
        average_score = sum(r.score for r in user_records) / total_practice

        # 分数分布
        score_distribution = {
            "excellent": len([r for r in user_records if r.rating == "优秀"]),
            "good": len([r for r in user_records if r.rating == "良好"]),
            "fair": len([r for r in user_records if r.rating == "一般"]),
            "poor": len([r for r in user_records if r.rating == "较差"]),
            "fail": len([r for r in user_records if r.rating == "不合格"]),
        }

        # 最近趋势
        recent_records = user_records[-10:]
        recent_trend = []
        for r in recent_records:
            recent_trend.append({
                "date": r.timestamp[:10],
                "score": r.score,
            })

        return {
            "user": user.to_dict(),
            "total_practice": total_practice,
            "average_score": round(average_score, 2),
            "total_time": round(total_time / 60, 1),  # 转换为分钟
            "level": user.level,
            "achievements": user.achievements,
            "score_distribution": score_distribution,
            "recent_trend": recent_trend,
        }

    def _calculate_level(self, user: User) -> str:
        """
        计算用户等级

        Args:
            user: 用户

        Returns:
            等级
        """
        avg_score = user.average_score
        practice_count = user.total_practice_count

        if avg_score >= 4.5 and practice_count >= 100:
            return "master"
        elif avg_score >= 4.0 and practice_count >= 50:
            return "advanced"
        elif avg_score >= 3.5 and practice_count >= 20:
            return "intermediate"
        elif avg_score >= 3.0 and practice_count >= 10:
            return "elementary"
        else:
            return "beginner"

    def get_all_users(self) -> List[User]:
        """
        获取所有用户

        Returns:
            用户列表
        """
        return list(self.users.values())

    def delete_user(self, user_id: str) -> bool:
        """
        删除用户

        Args:
            user_id: 用户ID

        Returns:
            是否成功
        """
        if user_id not in self.users:
            return False

        # 删除用户
        del self.users[user_id]

        # 删除相关记录
        self.records = [r for r in self.records if r.user_id != user_id]

        self._save_data()
        return True

    def get_leaderboard(self, limit: int = 10) -> List[Dict]:
        """
        获取排行榜

        Args:
            limit: 返回数量

        Returns:
            排行榜数据
        """
        users = list(self.users.values())

        # 按平均分排序
        sorted_users = sorted(
            users,
            key=lambda u: u.average_score,
            reverse=True
        )

        leaderboard = []
        for i, user in enumerate(sorted_users[:limit], 1):
            leaderboard.append({
                "rank": i,
                "user_id": user.id,
                "name": user.name,
                "average_score": round(user.average_score, 2),
                "total_practice": user.total_practice_count,
                "level": user.level,
            })

        return leaderboard

    def cleanup_old_records(self, days: int = None) -> int:
        """
        清理旧的练习记录

        Args:
            days: 保留天数，默认使用配置中的值

        Returns:
            删除的记录数量
        """
        if days is None:
            days = self.settings.users.data_retention_days

        cutoff_date = datetime.now() - timedelta(days=days)

        original_count = len(self.records)
        self.records = [
            r for r in self.records
            if datetime.fromisoformat(r.timestamp) > cutoff_date
        ]

        deleted_count = original_count - len(self.records)

        if deleted_count > 0:
            self._save_data()

        return deleted_count


# 全局用户管理器实例
_user_manager: Optional[UserManager] = None


def get_user_manager() -> UserManager:
    """获取全局用户管理器"""
    global _user_manager
    if _user_manager is None:
        _user_manager = UserManager()
    return _user_manager
