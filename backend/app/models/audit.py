"""
Audit log model with tamper-proof integrity
"""
import uuid
import hashlib
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON

from app.db.session import Base


class AuditLog(Base):
    """
    Tamper-proof audit logging with hash chain integrity
    Each log entry contains a hash of the previous entry
    """
    __tablename__ = "audit_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String(36), ForeignKey("users.id"), nullable=True)

    # Action details
    action = Column(String(100), nullable=False)  # e.g., "user.login", "simulation.start"
    resource_type = Column(String(100), nullable=True)
    resource_id = Column(String(36), nullable=True)

    # Request details
    method = Column(String(10), nullable=True)  # HTTP method
    endpoint = Column(String(500), nullable=True)
    status_code = Column(String(10), nullable=True)

    # Details
    details = Column(JSON, nullable=True)
    old_value = Column(JSON, nullable=True)
    new_value = Column(JSON, nullable=True)

    # Client info
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    session_id = Column(String(36), nullable=True)

    # Integrity - Hash chain for tamper detection
    previous_hash = Column(String(64), nullable=True)
    entry_hash = Column(String(64), nullable=False)

    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    from sqlalchemy.orm import relationship
    user = relationship("User", back_populates="audit_logs")

    def compute_hash(self) -> str:
        """Compute hash for this entry"""
        data = f"{self.id}|{self.user_id}|{self.action}|{self.resource_type}|{self.resource_id}|{self.details}|{self.ip_address}|{self.created_at}|{self.previous_hash}"
        return hashlib.sha256(data.encode()).hexdigest()

    @classmethod
    def create_entry(
        cls,
        action: str,
        previous_hash: str = None,
        **kwargs
    ) -> "AuditLog":
        """Create a new audit log entry with hash chain"""
        entry = cls(
            action=action,
            previous_hash=previous_hash,
            **kwargs
        )
        entry.entry_hash = entry.compute_hash()
        return entry

    def verify_integrity(self) -> bool:
        """Verify this entry hasn't been tampered with"""
        return self.entry_hash == self.compute_hash()

    def __repr__(self):
        return f"<AuditLog {self.action} at {self.created_at}>"
