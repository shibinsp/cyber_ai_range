"""
Asset model for network asset management
"""
import uuid
from datetime import datetime
from enum import Enum as PyEnum
from sqlalchemy import Column, String, Text, DateTime, Enum, JSON
from sqlalchemy.orm import relationship

from app.db.session import Base


class AssetType(str, PyEnum):
    SERVER = "server"
    WORKSTATION = "workstation"
    NETWORK_DEVICE = "network_device"
    CLOUD_RESOURCE = "cloud_resource"
    APPLICATION = "application"
    DATABASE = "database"
    CONTAINER = "container"
    IOT_DEVICE = "iot_device"


class AssetCriticality(str, PyEnum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AssetStatus(str, PyEnum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    MAINTENANCE = "maintenance"
    DECOMMISSIONED = "decommissioned"


class Asset(Base):
    __tablename__ = "assets"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    # Classification
    asset_type = Column(Enum(AssetType), nullable=False)
    criticality = Column(Enum(AssetCriticality), default=AssetCriticality.MEDIUM)
    status = Column(Enum(AssetStatus), default=AssetStatus.ACTIVE)

    # Network Information
    ip_address = Column(String(45), nullable=True)
    mac_address = Column(String(17), nullable=True)
    hostname = Column(String(255), nullable=True)
    fqdn = Column(String(500), nullable=True)

    # System Information
    os = Column(String(100), nullable=True)
    os_version = Column(String(50), nullable=True)
    architecture = Column(String(20), nullable=True)

    # Location
    location = Column(String(255), nullable=True)
    data_center = Column(String(100), nullable=True)
    rack = Column(String(50), nullable=True)

    # Cloud Details
    cloud_provider = Column(String(50), nullable=True)
    cloud_region = Column(String(50), nullable=True)
    cloud_instance_id = Column(String(100), nullable=True)

    # Security
    last_scan = Column(DateTime, nullable=True)
    vulnerability_count = Column(String(10), default="0")
    risk_score = Column(String(10), nullable=True)

    # Metadata
    tags = Column(JSON, nullable=True)
    asset_metadata = Column(JSON, nullable=True)
    services = Column(JSON, nullable=True)  # Running services
    open_ports = Column(JSON, nullable=True)

    # Ownership
    owner = Column(String(255), nullable=True)
    department = Column(String(100), nullable=True)

    # Timestamps
    discovered_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Asset {self.name}>"
