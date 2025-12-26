"""
Threat Intelligence Service
Integrates threat intelligence feeds and IOC management
"""
import asyncio
import uuid
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from enum import Enum
from dataclasses import dataclass, field
import json
import re


class IOCType(str, Enum):
    IP_ADDRESS = "ip"
    DOMAIN = "domain"
    URL = "url"
    FILE_HASH_MD5 = "md5"
    FILE_HASH_SHA1 = "sha1"
    FILE_HASH_SHA256 = "sha256"
    EMAIL = "email"
    CVE = "cve"
    MUTEX = "mutex"
    REGISTRY = "registry"
    USER_AGENT = "user_agent"
    YARA = "yara"


class ThreatLevel(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    UNKNOWN = "unknown"


class ThreatCategory(str, Enum):
    MALWARE = "malware"
    RANSOMWARE = "ransomware"
    APT = "apt"
    BOTNET = "botnet"
    C2 = "c2"
    PHISHING = "phishing"
    EXPLOIT = "exploit"
    SCANNER = "scanner"
    SPAM = "spam"
    TOR = "tor"
    VPN = "vpn"
    PROXY = "proxy"


@dataclass
class IOC:
    """Represents an Indicator of Compromise"""
    id: str
    type: IOCType
    value: str
    threat_level: ThreatLevel
    categories: List[ThreatCategory] = field(default_factory=list)
    description: Optional[str] = None
    source: str = "internal"
    first_seen: datetime = field(default_factory=datetime.utcnow)
    last_seen: datetime = field(default_factory=datetime.utcnow)
    expiration: Optional[datetime] = None
    tags: List[str] = field(default_factory=list)
    related_iocs: List[str] = field(default_factory=list)
    mitre_techniques: List[str] = field(default_factory=list)
    confidence: int = 80  # 0-100
    false_positive_count: int = 0
    true_positive_count: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'type': self.type.value,
            'value': self.value,
            'threat_level': self.threat_level.value,
            'categories': [c.value for c in self.categories],
            'description': self.description,
            'source': self.source,
            'first_seen': self.first_seen.isoformat(),
            'last_seen': self.last_seen.isoformat(),
            'expiration': self.expiration.isoformat() if self.expiration else None,
            'tags': self.tags,
            'related_iocs': self.related_iocs,
            'mitre_techniques': self.mitre_techniques,
            'confidence': self.confidence,
            'false_positive_count': self.false_positive_count,
            'true_positive_count': self.true_positive_count,
            'metadata': self.metadata
        }


@dataclass
class ThreatActor:
    """Represents a threat actor profile"""
    id: str
    name: str
    aliases: List[str] = field(default_factory=list)
    description: str = ""
    motivation: str = ""  # financial, espionage, hacktivism, etc.
    sophistication: str = ""  # novice, intermediate, advanced, expert
    origin_country: Optional[str] = None
    target_sectors: List[str] = field(default_factory=list)
    target_countries: List[str] = field(default_factory=list)
    known_tools: List[str] = field(default_factory=list)
    mitre_techniques: List[str] = field(default_factory=list)
    associated_iocs: List[str] = field(default_factory=list)
    first_seen: Optional[datetime] = None
    last_activity: Optional[datetime] = None
    references: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'aliases': self.aliases,
            'description': self.description,
            'motivation': self.motivation,
            'sophistication': self.sophistication,
            'origin_country': self.origin_country,
            'target_sectors': self.target_sectors,
            'target_countries': self.target_countries,
            'known_tools': self.known_tools,
            'mitre_techniques': self.mitre_techniques,
            'associated_iocs': self.associated_iocs,
            'first_seen': self.first_seen.isoformat() if self.first_seen else None,
            'last_activity': self.last_activity.isoformat() if self.last_activity else None,
            'references': self.references
        }


class ThreatIntelService:
    """Threat intelligence management service"""

    # Sample threat intelligence data
    SAMPLE_IOCS = [
        IOC(
            id="ioc_001",
            type=IOCType.IP_ADDRESS,
            value="185.220.101.1",
            threat_level=ThreatLevel.HIGH,
            categories=[ThreatCategory.TOR, ThreatCategory.C2],
            description="Known Tor exit node used for C2 communication",
            source="abuse.ch",
            tags=["tor", "c2", "anonymization"],
            confidence=95
        ),
        IOC(
            id="ioc_002",
            type=IOCType.DOMAIN,
            value="malware-c2.evil.com",
            threat_level=ThreatLevel.CRITICAL,
            categories=[ThreatCategory.C2, ThreatCategory.MALWARE],
            description="Active C2 server for Emotet malware",
            source="threatfox",
            tags=["emotet", "banking-trojan", "c2"],
            mitre_techniques=["T1071", "T1573"],
            confidence=98
        ),
        IOC(
            id="ioc_003",
            type=IOCType.FILE_HASH_SHA256,
            value="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
            threat_level=ThreatLevel.CRITICAL,
            categories=[ThreatCategory.RANSOMWARE],
            description="LockBit 3.0 ransomware sample",
            source="malwarebazaar",
            tags=["lockbit", "ransomware", "encryption"],
            mitre_techniques=["T1486", "T1490"],
            confidence=100
        ),
        IOC(
            id="ioc_004",
            type=IOCType.URL,
            value="http://phishing-site.com/login.php",
            threat_level=ThreatLevel.HIGH,
            categories=[ThreatCategory.PHISHING],
            description="Credential phishing page mimicking Office 365",
            source="phishtank",
            tags=["phishing", "o365", "credential-theft"],
            confidence=90
        ),
        IOC(
            id="ioc_005",
            type=IOCType.IP_ADDRESS,
            value="45.33.32.156",
            threat_level=ThreatLevel.MEDIUM,
            categories=[ThreatCategory.SCANNER],
            description="Known scanning IP associated with Shodan",
            source="internal",
            tags=["scanner", "reconnaissance"],
            confidence=85
        ),
        IOC(
            id="ioc_006",
            type=IOCType.EMAIL,
            value="attacker@malicious-domain.com",
            threat_level=ThreatLevel.HIGH,
            categories=[ThreatCategory.PHISHING, ThreatCategory.SPAM],
            description="Email address used in BEC campaigns",
            source="internal",
            tags=["bec", "spearphishing"],
            confidence=88
        ),
        IOC(
            id="ioc_007",
            type=IOCType.CVE,
            value="CVE-2021-44228",
            threat_level=ThreatLevel.CRITICAL,
            categories=[ThreatCategory.EXPLOIT],
            description="Log4Shell - Critical RCE in Apache Log4j",
            source="nvd",
            tags=["log4j", "rce", "java"],
            mitre_techniques=["T1190", "T1059"],
            confidence=100
        )
    ]

    SAMPLE_THREAT_ACTORS = [
        ThreatActor(
            id="ta_001",
            name="APT29",
            aliases=["Cozy Bear", "The Dukes", "YTTRIUM"],
            description="Russian state-sponsored threat actor focused on espionage",
            motivation="espionage",
            sophistication="expert",
            origin_country="Russia",
            target_sectors=["government", "defense", "energy", "healthcare"],
            target_countries=["USA", "UK", "EU"],
            known_tools=["Cobalt Strike", "WellMess", "WellMail", "SoreFang"],
            mitre_techniques=["T1566", "T1078", "T1105", "T1071"],
            first_seen=datetime(2008, 1, 1),
            last_activity=datetime(2024, 1, 15),
            references=["https://attack.mitre.org/groups/G0016/"]
        ),
        ThreatActor(
            id="ta_002",
            name="LockBit",
            aliases=["LockBit Gang", "LockBit 3.0"],
            description="Ransomware-as-a-Service operation",
            motivation="financial",
            sophistication="advanced",
            origin_country="Unknown",
            target_sectors=["healthcare", "manufacturing", "finance", "legal"],
            known_tools=["LockBit ransomware", "StealBit"],
            mitre_techniques=["T1486", "T1490", "T1027", "T1083"],
            first_seen=datetime(2019, 9, 1),
            last_activity=datetime(2024, 1, 20),
            references=["https://www.cisa.gov/lockbit"]
        ),
        ThreatActor(
            id="ta_003",
            name="Lazarus Group",
            aliases=["Hidden Cobra", "Zinc", "APT38"],
            description="North Korean state-sponsored threat actor",
            motivation="financial",
            sophistication="expert",
            origin_country="North Korea",
            target_sectors=["finance", "cryptocurrency", "defense", "media"],
            target_countries=["USA", "South Korea", "Japan"],
            known_tools=["RATANKBA", "HARDRAIN", "BADCALL"],
            mitre_techniques=["T1566", "T1059", "T1547", "T1560"],
            first_seen=datetime(2007, 1, 1),
            last_activity=datetime(2024, 1, 18),
            references=["https://attack.mitre.org/groups/G0032/"]
        )
    ]

    def __init__(self):
        self._iocs: Dict[str, IOC] = {ioc.id: ioc for ioc in self.SAMPLE_IOCS}
        self._threat_actors: Dict[str, ThreatActor] = {ta.id: ta for ta in self.SAMPLE_THREAT_ACTORS}
        self._feed_status: Dict[str, Dict[str, Any]] = {}

    async def add_ioc(
        self,
        ioc_type: IOCType,
        value: str,
        threat_level: ThreatLevel,
        categories: List[ThreatCategory],
        description: Optional[str] = None,
        source: str = "internal",
        tags: Optional[List[str]] = None,
        mitre_techniques: Optional[List[str]] = None,
        confidence: int = 80
    ) -> IOC:
        """Add a new IOC"""
        ioc_id = str(uuid.uuid4())

        ioc = IOC(
            id=ioc_id,
            type=ioc_type,
            value=value,
            threat_level=threat_level,
            categories=categories,
            description=description,
            source=source,
            tags=tags or [],
            mitre_techniques=mitre_techniques or [],
            confidence=confidence
        )

        self._iocs[ioc_id] = ioc
        return ioc

    async def check_ioc(self, value: str) -> List[IOC]:
        """Check if a value matches any known IOCs"""
        matches = []
        value_lower = value.lower().strip()

        for ioc in self._iocs.values():
            if ioc.value.lower() == value_lower:
                matches.append(ioc)
                ioc.last_seen = datetime.utcnow()

        return matches

    async def bulk_check(self, values: List[str]) -> Dict[str, List[IOC]]:
        """Check multiple values against IOC database"""
        results = {}
        for value in values:
            matches = await self.check_ioc(value)
            if matches:
                results[value] = matches
        return results

    async def get_iocs(
        self,
        ioc_type: Optional[IOCType] = None,
        threat_level: Optional[ThreatLevel] = None,
        category: Optional[ThreatCategory] = None,
        source: Optional[str] = None,
        limit: int = 100
    ) -> List[IOC]:
        """Get IOCs with optional filtering"""
        iocs = list(self._iocs.values())

        if ioc_type:
            iocs = [i for i in iocs if i.type == ioc_type]
        if threat_level:
            iocs = [i for i in iocs if i.threat_level == threat_level]
        if category:
            iocs = [i for i in iocs if category in i.categories]
        if source:
            iocs = [i for i in iocs if i.source == source]

        # Filter expired IOCs
        now = datetime.utcnow()
        iocs = [i for i in iocs if not i.expiration or i.expiration > now]

        return sorted(iocs, key=lambda i: i.last_seen, reverse=True)[:limit]

    async def get_ioc(self, ioc_id: str) -> Optional[IOC]:
        """Get IOC by ID"""
        return self._iocs.get(ioc_id)

    async def update_ioc(
        self,
        ioc_id: str,
        threat_level: Optional[ThreatLevel] = None,
        confidence: Optional[int] = None,
        tags: Optional[List[str]] = None
    ) -> Optional[IOC]:
        """Update an IOC"""
        ioc = self._iocs.get(ioc_id)
        if not ioc:
            return None

        if threat_level:
            ioc.threat_level = threat_level
        if confidence is not None:
            ioc.confidence = confidence
        if tags:
            ioc.tags = tags

        return ioc

    async def delete_ioc(self, ioc_id: str) -> bool:
        """Delete an IOC"""
        if ioc_id in self._iocs:
            del self._iocs[ioc_id]
            return True
        return False

    async def report_false_positive(self, ioc_id: str) -> Optional[IOC]:
        """Report an IOC as false positive"""
        ioc = self._iocs.get(ioc_id)
        if ioc:
            ioc.false_positive_count += 1
            # Reduce confidence based on FP reports
            ioc.confidence = max(0, ioc.confidence - 5)
        return ioc

    async def confirm_true_positive(self, ioc_id: str) -> Optional[IOC]:
        """Confirm an IOC as true positive"""
        ioc = self._iocs.get(ioc_id)
        if ioc:
            ioc.true_positive_count += 1
            # Increase confidence based on TP confirmations
            ioc.confidence = min(100, ioc.confidence + 2)
        return ioc

    # Threat Actor methods
    async def get_threat_actors(
        self,
        motivation: Optional[str] = None,
        origin_country: Optional[str] = None,
        target_sector: Optional[str] = None
    ) -> List[ThreatActor]:
        """Get threat actors with optional filtering"""
        actors = list(self._threat_actors.values())

        if motivation:
            actors = [a for a in actors if a.motivation == motivation]
        if origin_country:
            actors = [a for a in actors if a.origin_country == origin_country]
        if target_sector:
            actors = [a for a in actors if target_sector in a.target_sectors]

        return actors

    async def get_threat_actor(self, actor_id: str) -> Optional[ThreatActor]:
        """Get threat actor by ID"""
        return self._threat_actors.get(actor_id)

    async def search_threat_actor(self, query: str) -> List[ThreatActor]:
        """Search threat actors by name or alias"""
        query_lower = query.lower()
        results = []

        for actor in self._threat_actors.values():
            if (query_lower in actor.name.lower() or
                any(query_lower in alias.lower() for alias in actor.aliases)):
                results.append(actor)

        return results

    # Feed management
    async def sync_feed(self, feed_name: str) -> Dict[str, Any]:
        """Simulate syncing a threat intelligence feed"""
        # In production, this would fetch from real threat intel APIs
        feeds = {
            "abuse.ch": {"iocs_added": 150, "iocs_updated": 45, "last_sync": datetime.utcnow()},
            "threatfox": {"iocs_added": 89, "iocs_updated": 23, "last_sync": datetime.utcnow()},
            "malwarebazaar": {"iocs_added": 234, "iocs_updated": 67, "last_sync": datetime.utcnow()},
            "phishtank": {"iocs_added": 567, "iocs_updated": 123, "last_sync": datetime.utcnow()},
            "alienvault_otx": {"iocs_added": 345, "iocs_updated": 89, "last_sync": datetime.utcnow()}
        }

        if feed_name not in feeds:
            return {"error": f"Unknown feed: {feed_name}"}

        self._feed_status[feed_name] = feeds[feed_name]
        return feeds[feed_name]

    async def get_feed_status(self) -> Dict[str, Any]:
        """Get status of all threat intel feeds"""
        return self._feed_status

    # Analytics
    async def get_ioc_stats(self) -> Dict[str, Any]:
        """Get IOC statistics"""
        iocs = list(self._iocs.values())

        return {
            "total": len(iocs),
            "by_type": {
                t.value: len([i for i in iocs if i.type == t])
                for t in IOCType
            },
            "by_threat_level": {
                l.value: len([i for i in iocs if i.threat_level == l])
                for l in ThreatLevel
            },
            "by_category": {
                c.value: len([i for i in iocs if c in i.categories])
                for c in ThreatCategory
            },
            "average_confidence": sum(i.confidence for i in iocs) / len(iocs) if iocs else 0,
            "sources": list(set(i.source for i in iocs))
        }

    async def enrich_ioc(self, value: str, ioc_type: IOCType) -> Dict[str, Any]:
        """Enrich an IOC with additional context"""
        # Simulated enrichment - in production would use real threat intel APIs
        enrichment = {
            "value": value,
            "type": ioc_type.value,
            "enrichment_sources": ["virustotal", "shodan", "whois"]
        }

        if ioc_type == IOCType.IP_ADDRESS:
            enrichment.update({
                "geolocation": {
                    "country": "Unknown",
                    "city": "Unknown",
                    "asn": "AS12345",
                    "organization": "Unknown ISP"
                },
                "reputation_score": 25,
                "open_ports": [22, 80, 443],
                "last_seen_malicious": datetime.utcnow().isoformat()
            })
        elif ioc_type == IOCType.DOMAIN:
            enrichment.update({
                "whois": {
                    "registrar": "Unknown Registrar",
                    "creation_date": "2023-01-01",
                    "expiration_date": "2025-01-01"
                },
                "dns_records": ["A: 1.2.3.4", "MX: mail.example.com"],
                "reputation_score": 15
            })
        elif ioc_type in [IOCType.FILE_HASH_MD5, IOCType.FILE_HASH_SHA256]:
            enrichment.update({
                "detection_ratio": "45/70",
                "file_type": "PE32 executable",
                "file_size": "2.5 MB",
                "first_submission": datetime.utcnow().isoformat(),
                "sandbox_results": ["malicious_behavior", "network_communication"]
            })

        return enrichment


# Global instance
threat_intel_service = ThreatIntelService()
