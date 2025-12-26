"""
Alert Service
Manages security alerts, notifications, and alert rules
"""
import asyncio
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any, Callable
from enum import Enum
from dataclasses import dataclass, field
import json
import re


class AlertSeverity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class AlertStatus(str, Enum):
    NEW = "new"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    FALSE_POSITIVE = "false_positive"
    ESCALATED = "escalated"


class AlertCategory(str, Enum):
    INTRUSION = "intrusion"
    MALWARE = "malware"
    DATA_EXFILTRATION = "data_exfiltration"
    AUTHENTICATION = "authentication"
    POLICY_VIOLATION = "policy_violation"
    VULNERABILITY = "vulnerability"
    CONFIGURATION = "configuration"
    AVAILABILITY = "availability"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"


@dataclass
class Alert:
    """Represents a security alert"""
    id: str
    title: str
    description: str
    severity: AlertSeverity
    category: AlertCategory
    status: AlertStatus = AlertStatus.NEW
    source: str = "system"
    source_ip: Optional[str] = None
    target_ip: Optional[str] = None
    affected_asset: Optional[str] = None
    mitre_technique: Optional[str] = None
    raw_data: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
    acknowledged_at: Optional[datetime] = None
    acknowledged_by: Optional[str] = None
    resolved_at: Optional[datetime] = None
    resolved_by: Optional[str] = None
    notes: List[Dict[str, Any]] = field(default_factory=list)
    related_alerts: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'severity': self.severity.value,
            'category': self.category.value,
            'status': self.status.value,
            'source': self.source,
            'source_ip': self.source_ip,
            'target_ip': self.target_ip,
            'affected_asset': self.affected_asset,
            'mitre_technique': self.mitre_technique,
            'raw_data': self.raw_data,
            'tags': self.tags,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'acknowledged_by': self.acknowledged_by,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'resolved_by': self.resolved_by,
            'notes': self.notes,
            'related_alerts': self.related_alerts
        }


@dataclass
class AlertRule:
    """Represents an alert detection rule"""
    id: str
    name: str
    description: str
    enabled: bool = True
    severity: AlertSeverity = AlertSeverity.MEDIUM
    category: AlertCategory = AlertCategory.SUSPICIOUS_ACTIVITY
    conditions: Dict[str, Any] = field(default_factory=dict)
    actions: List[str] = field(default_factory=list)
    cooldown_minutes: int = 5
    last_triggered: Optional[datetime] = None
    trigger_count: int = 0
    created_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'enabled': self.enabled,
            'severity': self.severity.value,
            'category': self.category.value,
            'conditions': self.conditions,
            'actions': self.actions,
            'cooldown_minutes': self.cooldown_minutes,
            'last_triggered': self.last_triggered.isoformat() if self.last_triggered else None,
            'trigger_count': self.trigger_count,
            'created_at': self.created_at.isoformat()
        }


class AlertService:
    """Security alert management service"""

    # Pre-defined alert rules
    DEFAULT_RULES = [
        AlertRule(
            id="rule_brute_force",
            name="Brute Force Detection",
            description="Detects multiple failed login attempts",
            severity=AlertSeverity.HIGH,
            category=AlertCategory.AUTHENTICATION,
            conditions={
                "event_type": "login_failed",
                "threshold": 5,
                "time_window_minutes": 10
            },
            actions=["alert", "block_ip"]
        ),
        AlertRule(
            id="rule_port_scan",
            name="Port Scan Detection",
            description="Detects port scanning activity",
            severity=AlertSeverity.MEDIUM,
            category=AlertCategory.INTRUSION,
            conditions={
                "event_type": "connection_attempt",
                "unique_ports": 10,
                "time_window_minutes": 1
            },
            actions=["alert", "log"]
        ),
        AlertRule(
            id="rule_data_exfil",
            name="Data Exfiltration Detection",
            description="Detects large data transfers to external IPs",
            severity=AlertSeverity.CRITICAL,
            category=AlertCategory.DATA_EXFILTRATION,
            conditions={
                "event_type": "data_transfer",
                "size_threshold_mb": 100,
                "destination": "external"
            },
            actions=["alert", "block", "notify_admin"]
        ),
        AlertRule(
            id="rule_malware_signature",
            name="Malware Signature Match",
            description="Detects known malware signatures",
            severity=AlertSeverity.CRITICAL,
            category=AlertCategory.MALWARE,
            conditions={
                "event_type": "file_scan",
                "signature_match": True
            },
            actions=["alert", "quarantine", "notify_admin"]
        ),
        AlertRule(
            id="rule_suspicious_process",
            name="Suspicious Process Execution",
            description="Detects execution of suspicious processes",
            severity=AlertSeverity.HIGH,
            category=AlertCategory.SUSPICIOUS_ACTIVITY,
            conditions={
                "event_type": "process_start",
                "suspicious_indicators": ["powershell -enc", "cmd /c", "certutil"]
            },
            actions=["alert", "log"]
        ),
        AlertRule(
            id="rule_config_change",
            name="Critical Configuration Change",
            description="Detects changes to critical system configurations",
            severity=AlertSeverity.MEDIUM,
            category=AlertCategory.CONFIGURATION,
            conditions={
                "event_type": "config_change",
                "critical_files": ["/etc/passwd", "/etc/shadow", "registry"]
            },
            actions=["alert", "log", "backup"]
        ),
        AlertRule(
            id="rule_new_admin",
            name="New Admin Account Created",
            description="Detects creation of new administrator accounts",
            severity=AlertSeverity.HIGH,
            category=AlertCategory.POLICY_VIOLATION,
            conditions={
                "event_type": "user_created",
                "role": "admin"
            },
            actions=["alert", "notify_admin"]
        ),
        AlertRule(
            id="rule_c2_communication",
            name="C2 Communication Detected",
            description="Detects potential Command & Control communication",
            severity=AlertSeverity.CRITICAL,
            category=AlertCategory.MALWARE,
            conditions={
                "event_type": "network_connection",
                "pattern": "beaconing",
                "known_bad_ips": True
            },
            actions=["alert", "block", "isolate", "notify_admin"]
        )
    ]

    def __init__(self):
        self._alerts: Dict[str, Alert] = {}
        self._rules: Dict[str, AlertRule] = {r.id: r for r in self.DEFAULT_RULES}
        self._subscribers: List[Callable] = []
        self._event_buffer: Dict[str, List[Dict[str, Any]]] = {}

    async def create_alert(
        self,
        title: str,
        description: str,
        severity: AlertSeverity,
        category: AlertCategory,
        source: str = "system",
        source_ip: Optional[str] = None,
        target_ip: Optional[str] = None,
        affected_asset: Optional[str] = None,
        mitre_technique: Optional[str] = None,
        raw_data: Optional[Dict[str, Any]] = None,
        tags: Optional[List[str]] = None
    ) -> Alert:
        """Create a new alert"""
        alert_id = str(uuid.uuid4())

        alert = Alert(
            id=alert_id,
            title=title,
            description=description,
            severity=severity,
            category=category,
            source=source,
            source_ip=source_ip,
            target_ip=target_ip,
            affected_asset=affected_asset,
            mitre_technique=mitre_technique,
            raw_data=raw_data or {},
            tags=tags or []
        )

        self._alerts[alert_id] = alert

        # Notify subscribers
        await self._notify_subscribers(alert)

        # Find related alerts
        alert.related_alerts = self._find_related_alerts(alert)

        return alert

    async def _notify_subscribers(self, alert: Alert):
        """Notify all subscribers about new alert"""
        for subscriber in self._subscribers:
            try:
                if asyncio.iscoroutinefunction(subscriber):
                    await subscriber(alert)
                else:
                    subscriber(alert)
            except Exception:
                pass  # Don't let subscriber errors affect alert creation

    def subscribe(self, callback: Callable):
        """Subscribe to alert notifications"""
        self._subscribers.append(callback)

    def unsubscribe(self, callback: Callable):
        """Unsubscribe from alert notifications"""
        if callback in self._subscribers:
            self._subscribers.remove(callback)

    async def get_alert(self, alert_id: str) -> Optional[Alert]:
        """Get alert by ID"""
        return self._alerts.get(alert_id)

    async def get_alerts(
        self,
        severity: Optional[AlertSeverity] = None,
        status: Optional[AlertStatus] = None,
        category: Optional[AlertCategory] = None,
        source_ip: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Alert]:
        """Get alerts with optional filtering"""
        alerts = list(self._alerts.values())

        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        if status:
            alerts = [a for a in alerts if a.status == status]
        if category:
            alerts = [a for a in alerts if a.category == category]
        if source_ip:
            alerts = [a for a in alerts if a.source_ip == source_ip]
        if start_time:
            alerts = [a for a in alerts if a.created_at >= start_time]
        if end_time:
            alerts = [a for a in alerts if a.created_at <= end_time]

        return sorted(alerts, key=lambda a: a.created_at, reverse=True)[:limit]

    async def update_alert_status(
        self,
        alert_id: str,
        status: AlertStatus,
        user_id: str,
        note: Optional[str] = None
    ) -> Optional[Alert]:
        """Update alert status"""
        alert = self._alerts.get(alert_id)
        if not alert:
            return None

        alert.status = status
        alert.updated_at = datetime.utcnow()

        if status == AlertStatus.ACKNOWLEDGED:
            alert.acknowledged_at = datetime.utcnow()
            alert.acknowledged_by = user_id
        elif status == AlertStatus.RESOLVED:
            alert.resolved_at = datetime.utcnow()
            alert.resolved_by = user_id

        if note:
            alert.notes.append({
                "timestamp": datetime.utcnow().isoformat(),
                "user_id": user_id,
                "action": f"Status changed to {status.value}",
                "note": note
            })

        return alert

    async def add_note(
        self,
        alert_id: str,
        user_id: str,
        note: str
    ) -> Optional[Alert]:
        """Add a note to an alert"""
        alert = self._alerts.get(alert_id)
        if not alert:
            return None

        alert.notes.append({
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "note": note
        })
        alert.updated_at = datetime.utcnow()

        return alert

    def _find_related_alerts(self, alert: Alert) -> List[str]:
        """Find alerts related to the given alert"""
        related = []
        time_window = timedelta(hours=1)

        for other in self._alerts.values():
            if other.id == alert.id:
                continue

            # Same source IP
            if alert.source_ip and alert.source_ip == other.source_ip:
                if abs((alert.created_at - other.created_at).total_seconds()) < time_window.total_seconds():
                    related.append(other.id)
                    continue

            # Same target IP
            if alert.target_ip and alert.target_ip == other.target_ip:
                if abs((alert.created_at - other.created_at).total_seconds()) < time_window.total_seconds():
                    related.append(other.id)
                    continue

            # Same category and severity
            if alert.category == other.category and alert.severity == other.severity:
                if abs((alert.created_at - other.created_at).total_seconds()) < time_window.total_seconds():
                    related.append(other.id)

        return related[:10]  # Limit to 10 related alerts

    async def process_event(self, event: Dict[str, Any]) -> Optional[Alert]:
        """Process a security event and create alert if rules match"""
        event_type = event.get("event_type")
        source_ip = event.get("source_ip")

        # Buffer events for correlation
        if source_ip:
            if source_ip not in self._event_buffer:
                self._event_buffer[source_ip] = []
            self._event_buffer[source_ip].append({
                **event,
                "timestamp": datetime.utcnow()
            })
            # Keep only last 100 events per IP
            self._event_buffer[source_ip] = self._event_buffer[source_ip][-100:]

        # Check each rule
        for rule in self._rules.values():
            if not rule.enabled:
                continue

            if self._check_rule(rule, event):
                # Check cooldown
                if rule.last_triggered:
                    cooldown = timedelta(minutes=rule.cooldown_minutes)
                    if datetime.utcnow() - rule.last_triggered < cooldown:
                        continue

                # Create alert
                alert = await self.create_alert(
                    title=rule.name,
                    description=f"{rule.description}\n\nTriggered by: {json.dumps(event, default=str)}",
                    severity=rule.severity,
                    category=rule.category,
                    source="rule:" + rule.id,
                    source_ip=source_ip,
                    target_ip=event.get("target_ip"),
                    affected_asset=event.get("asset"),
                    raw_data=event,
                    tags=["automated", rule.id]
                )

                rule.last_triggered = datetime.utcnow()
                rule.trigger_count += 1

                return alert

        return None

    def _check_rule(self, rule: AlertRule, event: Dict[str, Any]) -> bool:
        """Check if event matches rule conditions"""
        conditions = rule.conditions

        # Check event type
        if "event_type" in conditions:
            if event.get("event_type") != conditions["event_type"]:
                return False

        # Check threshold conditions
        if "threshold" in conditions:
            source_ip = event.get("source_ip")
            if source_ip and source_ip in self._event_buffer:
                recent_events = [
                    e for e in self._event_buffer[source_ip]
                    if (datetime.utcnow() - e["timestamp"]).total_seconds() < conditions.get("time_window_minutes", 10) * 60
                ]
                if len(recent_events) < conditions["threshold"]:
                    return False

        # Check signature match
        if conditions.get("signature_match"):
            if not event.get("malware_detected"):
                return False

        # Check suspicious indicators
        if "suspicious_indicators" in conditions:
            command = event.get("command", "").lower()
            if not any(ind.lower() in command for ind in conditions["suspicious_indicators"]):
                return False

        return True

    # Rule management
    async def get_rules(self) -> List[AlertRule]:
        """Get all alert rules"""
        return list(self._rules.values())

    async def get_rule(self, rule_id: str) -> Optional[AlertRule]:
        """Get rule by ID"""
        return self._rules.get(rule_id)

    async def create_rule(
        self,
        name: str,
        description: str,
        severity: AlertSeverity,
        category: AlertCategory,
        conditions: Dict[str, Any],
        actions: Optional[List[str]] = None
    ) -> AlertRule:
        """Create a new alert rule"""
        rule_id = str(uuid.uuid4())

        rule = AlertRule(
            id=rule_id,
            name=name,
            description=description,
            severity=severity,
            category=category,
            conditions=conditions,
            actions=actions or ["alert"]
        )

        self._rules[rule_id] = rule
        return rule

    async def update_rule(
        self,
        rule_id: str,
        enabled: Optional[bool] = None,
        conditions: Optional[Dict[str, Any]] = None,
        severity: Optional[AlertSeverity] = None
    ) -> Optional[AlertRule]:
        """Update an alert rule"""
        rule = self._rules.get(rule_id)
        if not rule:
            return None

        if enabled is not None:
            rule.enabled = enabled
        if conditions is not None:
            rule.conditions = conditions
        if severity is not None:
            rule.severity = severity

        return rule

    async def delete_rule(self, rule_id: str) -> bool:
        """Delete an alert rule"""
        if rule_id in self._rules:
            del self._rules[rule_id]
            return True
        return False

    async def get_alert_stats(self) -> Dict[str, Any]:
        """Get alert statistics"""
        alerts = list(self._alerts.values())
        now = datetime.utcnow()
        last_24h = now - timedelta(hours=24)

        return {
            "total": len(alerts),
            "last_24h": len([a for a in alerts if a.created_at >= last_24h]),
            "by_severity": {
                "critical": len([a for a in alerts if a.severity == AlertSeverity.CRITICAL]),
                "high": len([a for a in alerts if a.severity == AlertSeverity.HIGH]),
                "medium": len([a for a in alerts if a.severity == AlertSeverity.MEDIUM]),
                "low": len([a for a in alerts if a.severity == AlertSeverity.LOW]),
                "info": len([a for a in alerts if a.severity == AlertSeverity.INFO])
            },
            "by_status": {
                "new": len([a for a in alerts if a.status == AlertStatus.NEW]),
                "acknowledged": len([a for a in alerts if a.status == AlertStatus.ACKNOWLEDGED]),
                "in_progress": len([a for a in alerts if a.status == AlertStatus.IN_PROGRESS]),
                "resolved": len([a for a in alerts if a.status == AlertStatus.RESOLVED])
            },
            "by_category": {
                cat.value: len([a for a in alerts if a.category == cat])
                for cat in AlertCategory
            }
        }

    async def generate_sample_alerts(self):
        """Generate sample alerts for testing"""
        samples = [
            {
                "title": "Brute Force Attack Detected",
                "description": "Multiple failed login attempts from 192.168.1.100",
                "severity": AlertSeverity.HIGH,
                "category": AlertCategory.AUTHENTICATION,
                "source_ip": "192.168.1.100",
                "target_ip": "10.0.0.5",
                "affected_asset": "web-server-01"
            },
            {
                "title": "Suspicious PowerShell Execution",
                "description": "Encoded PowerShell command detected on workstation",
                "severity": AlertSeverity.HIGH,
                "category": AlertCategory.SUSPICIOUS_ACTIVITY,
                "source_ip": "10.0.10.50",
                "affected_asset": "workstation-015",
                "mitre_technique": "T1059.001"
            },
            {
                "title": "Potential Data Exfiltration",
                "description": "Large outbound data transfer to unknown external IP",
                "severity": AlertSeverity.CRITICAL,
                "category": AlertCategory.DATA_EXFILTRATION,
                "source_ip": "10.0.0.20",
                "target_ip": "203.0.113.50",
                "affected_asset": "file-server-01"
            },
            {
                "title": "Malware Signature Detected",
                "description": "Known ransomware signature found in uploaded file",
                "severity": AlertSeverity.CRITICAL,
                "category": AlertCategory.MALWARE,
                "affected_asset": "email-gateway",
                "mitre_technique": "T1486"
            },
            {
                "title": "Unauthorized Configuration Change",
                "description": "Firewall rules modified outside of change window",
                "severity": AlertSeverity.MEDIUM,
                "category": AlertCategory.CONFIGURATION,
                "affected_asset": "firewall-01"
            }
        ]

        for sample in samples:
            await self.create_alert(**sample)


# Global instance
alert_service = AlertService()
