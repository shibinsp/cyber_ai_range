"""
Network Scanner Service
Provides network discovery and port scanning capabilities
"""
import asyncio
import ipaddress
import socket
import struct
from datetime import datetime
from typing import Optional, Dict, List, Any
from enum import Enum
from dataclasses import dataclass, field, asdict
import uuid
import json
import random


class ScanType(str, Enum):
    PING_SWEEP = "ping_sweep"
    PORT_SCAN = "port_scan"
    SERVICE_DETECTION = "service_detection"
    OS_DETECTION = "os_detection"
    VULNERABILITY_SCAN = "vulnerability_scan"
    FULL_SCAN = "full_scan"


class ScanStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class DiscoveredHost:
    """Represents a discovered host on the network"""
    ip_address: str
    hostname: Optional[str] = None
    mac_address: Optional[str] = None
    vendor: Optional[str] = None
    os_guess: Optional[str] = None
    os_confidence: int = 0
    is_up: bool = True
    latency_ms: float = 0.0
    open_ports: List[Dict[str, Any]] = field(default_factory=list)
    services: List[Dict[str, Any]] = field(default_factory=list)
    vulnerabilities: List[Dict[str, Any]] = field(default_factory=list)
    last_seen: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data['last_seen'] = self.last_seen.isoformat()
        return data


@dataclass
class ScanResult:
    """Represents a network scan result"""
    id: str
    scan_type: ScanType
    target: str
    status: ScanStatus
    started_at: datetime
    completed_at: Optional[datetime] = None
    progress: int = 0
    hosts_discovered: List[DiscoveredHost] = field(default_factory=list)
    total_hosts_scanned: int = 0
    open_ports_found: int = 0
    services_detected: int = 0
    vulnerabilities_found: int = 0
    error_message: Optional[str] = None
    scan_options: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        data = {
            'id': self.id,
            'scan_type': self.scan_type.value,
            'target': self.target,
            'status': self.status.value,
            'started_at': self.started_at.isoformat(),
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'progress': self.progress,
            'hosts_discovered': [h.to_dict() for h in self.hosts_discovered],
            'total_hosts_scanned': self.total_hosts_scanned,
            'open_ports_found': self.open_ports_found,
            'services_detected': self.services_detected,
            'vulnerabilities_found': self.vulnerabilities_found,
            'error_message': self.error_message,
            'scan_options': self.scan_options
        }
        return data


class NetworkScanner:
    """Network scanning and discovery service"""

    # Common ports to scan
    COMMON_PORTS = [
        21, 22, 23, 25, 53, 80, 110, 111, 135, 139, 143, 443, 445, 993, 995,
        1723, 3306, 3389, 5432, 5900, 8080, 8443, 8888, 27017
    ]

    # Service signatures
    SERVICE_BANNERS = {
        21: ("ftp", "FTP", ["vsftpd", "ProFTPD", "FileZilla"]),
        22: ("ssh", "SSH", ["OpenSSH", "Dropbear"]),
        23: ("telnet", "Telnet", ["Linux telnetd", "Cisco IOS"]),
        25: ("smtp", "SMTP", ["Postfix", "Sendmail", "Microsoft SMTP"]),
        53: ("dns", "DNS", ["BIND", "dnsmasq", "Microsoft DNS"]),
        80: ("http", "HTTP", ["Apache", "nginx", "IIS", "LiteSpeed"]),
        110: ("pop3", "POP3", ["Dovecot", "Cyrus"]),
        143: ("imap", "IMAP", ["Dovecot", "Cyrus", "Microsoft Exchange"]),
        443: ("https", "HTTPS", ["Apache", "nginx", "IIS"]),
        445: ("smb", "SMB", ["Samba", "Windows SMB"]),
        3306: ("mysql", "MySQL", ["MySQL", "MariaDB", "Percona"]),
        3389: ("rdp", "RDP", ["Microsoft Terminal Services"]),
        5432: ("postgresql", "PostgreSQL", ["PostgreSQL"]),
        5900: ("vnc", "VNC", ["RealVNC", "TightVNC", "TigerVNC"]),
        8080: ("http-proxy", "HTTP Proxy", ["Apache Tomcat", "Jetty", "Jenkins"]),
        27017: ("mongodb", "MongoDB", ["MongoDB"]),
    }

    # OS fingerprints (simplified)
    OS_FINGERPRINTS = {
        "ttl_64": ["Linux", "macOS", "FreeBSD"],
        "ttl_128": ["Windows"],
        "ttl_255": ["Cisco IOS", "Solaris"],
    }

    # MAC vendor prefixes (sample)
    MAC_VENDORS = {
        "00:0C:29": "VMware",
        "08:00:27": "VirtualBox",
        "52:54:00": "QEMU/KVM",
        "00:50:56": "VMware",
        "00:1A:2B": "Cisco",
        "00:1E:68": "Hewlett-Packard",
        "00:25:90": "Dell",
        "3C:D9:2B": "Apple",
        "F4:5C:89": "Apple",
    }

    def __init__(self):
        self._scans: Dict[str, ScanResult] = {}
        self._active_scans: Dict[str, asyncio.Task] = {}

    async def start_scan(
        self,
        target: str,
        scan_type: ScanType = ScanType.PORT_SCAN,
        ports: Optional[List[int]] = None,
        options: Optional[Dict[str, Any]] = None
    ) -> ScanResult:
        """Start a new network scan"""
        scan_id = str(uuid.uuid4())

        scan = ScanResult(
            id=scan_id,
            scan_type=scan_type,
            target=target,
            status=ScanStatus.PENDING,
            started_at=datetime.utcnow(),
            scan_options=options or {}
        )

        self._scans[scan_id] = scan

        # Start scan in background
        task = asyncio.create_task(
            self._run_scan(scan, ports or self.COMMON_PORTS)
        )
        self._active_scans[scan_id] = task

        return scan

    async def _run_scan(self, scan: ScanResult, ports: List[int]):
        """Run the actual scan"""
        try:
            scan.status = ScanStatus.RUNNING

            # Parse target (could be single IP, range, or CIDR)
            targets = self._parse_target(scan.target)
            total_targets = len(targets)

            for i, target_ip in enumerate(targets):
                if scan.status == ScanStatus.CANCELLED:
                    break

                # Update progress
                scan.progress = int((i / total_targets) * 100)
                scan.total_hosts_scanned = i + 1

                # Simulate host discovery
                host = await self._scan_host(target_ip, ports, scan.scan_type)
                if host and host.is_up:
                    scan.hosts_discovered.append(host)
                    scan.open_ports_found += len(host.open_ports)
                    scan.services_detected += len(host.services)
                    scan.vulnerabilities_found += len(host.vulnerabilities)

                # Small delay to simulate real scanning
                await asyncio.sleep(0.1)

            scan.status = ScanStatus.COMPLETED
            scan.completed_at = datetime.utcnow()
            scan.progress = 100

        except asyncio.CancelledError:
            scan.status = ScanStatus.CANCELLED
        except Exception as e:
            scan.status = ScanStatus.FAILED
            scan.error_message = str(e)
        finally:
            if scan.id in self._active_scans:
                del self._active_scans[scan.id]

    def _parse_target(self, target: str) -> List[str]:
        """Parse target specification into list of IPs"""
        targets = []

        try:
            # Check if it's a CIDR notation
            if "/" in target:
                network = ipaddress.ip_network(target, strict=False)
                # Limit to first 256 hosts for performance
                for ip in list(network.hosts())[:256]:
                    targets.append(str(ip))
            # Check if it's a range (e.g., 192.168.1.1-10)
            elif "-" in target:
                parts = target.rsplit(".", 1)
                if len(parts) == 2:
                    base = parts[0]
                    range_part = parts[1]
                    if "-" in range_part:
                        start, end = range_part.split("-")
                        for i in range(int(start), int(end) + 1):
                            targets.append(f"{base}.{i}")
                    else:
                        targets.append(target)
            else:
                # Single IP
                targets.append(target)
        except Exception:
            targets.append(target)

        return targets

    async def _scan_host(
        self,
        ip: str,
        ports: List[int],
        scan_type: ScanType
    ) -> Optional[DiscoveredHost]:
        """Scan a single host"""
        # Simulate host discovery with realistic data
        # In production, this would use actual network scanning

        # Randomly determine if host is up (80% chance for demo)
        is_up = random.random() < 0.8

        if not is_up:
            return DiscoveredHost(ip_address=ip, is_up=False)

        # Generate realistic host data
        host = DiscoveredHost(
            ip_address=ip,
            is_up=True,
            latency_ms=round(random.uniform(0.5, 50.0), 2)
        )

        # Generate MAC address
        mac_prefix = random.choice(list(self.MAC_VENDORS.keys()))
        mac_suffix = ":".join([f"{random.randint(0, 255):02X}" for _ in range(3)])
        host.mac_address = f"{mac_prefix}:{mac_suffix}"
        host.vendor = self.MAC_VENDORS.get(mac_prefix, "Unknown")

        # Try to resolve hostname
        try:
            host.hostname = socket.getfqdn(ip)
            if host.hostname == ip:
                host.hostname = f"host-{ip.replace('.', '-')}.local"
        except Exception:
            host.hostname = None

        # Simulate port scanning
        if scan_type in [ScanType.PORT_SCAN, ScanType.SERVICE_DETECTION,
                         ScanType.FULL_SCAN, ScanType.VULNERABILITY_SCAN]:
            open_ports = self._simulate_port_scan(ports)
            host.open_ports = open_ports

        # Simulate service detection
        if scan_type in [ScanType.SERVICE_DETECTION, ScanType.FULL_SCAN,
                         ScanType.VULNERABILITY_SCAN]:
            host.services = self._detect_services(host.open_ports)

        # Simulate OS detection
        if scan_type in [ScanType.OS_DETECTION, ScanType.FULL_SCAN]:
            os_info = self._detect_os()
            host.os_guess = os_info["os"]
            host.os_confidence = os_info["confidence"]

        # Simulate vulnerability detection
        if scan_type == ScanType.VULNERABILITY_SCAN:
            host.vulnerabilities = self._detect_vulnerabilities(host.services)

        return host

    def _simulate_port_scan(self, ports: List[int]) -> List[Dict[str, Any]]:
        """Simulate port scanning results"""
        open_ports = []

        for port in ports:
            # Random chance of port being open (varies by port)
            if port in [22, 80, 443]:
                chance = 0.7
            elif port in [21, 25, 3306, 5432]:
                chance = 0.3
            else:
                chance = 0.15

            if random.random() < chance:
                service_info = self.SERVICE_BANNERS.get(port, ("unknown", "Unknown", ["Unknown"]))
                open_ports.append({
                    "port": port,
                    "protocol": "tcp",
                    "state": "open",
                    "service": service_info[0],
                    "service_name": service_info[1]
                })

        return open_ports

    def _detect_services(self, open_ports: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect services running on open ports"""
        services = []

        for port_info in open_ports:
            port = port_info["port"]
            service_data = self.SERVICE_BANNERS.get(port)

            if service_data:
                service_name, display_name, products = service_data
                product = random.choice(products)

                # Generate version
                if "Apache" in product:
                    version = f"2.4.{random.randint(40, 58)}"
                elif "nginx" in product:
                    version = f"1.{random.randint(18, 25)}.{random.randint(0, 5)}"
                elif "OpenSSH" in product:
                    version = f"8.{random.randint(0, 9)}p1"
                elif "MySQL" in product:
                    version = f"8.0.{random.randint(25, 35)}"
                elif "PostgreSQL" in product:
                    version = f"15.{random.randint(0, 5)}"
                else:
                    version = f"{random.randint(1, 10)}.{random.randint(0, 9)}"

                services.append({
                    "port": port,
                    "name": service_name,
                    "product": product,
                    "version": version,
                    "extrainfo": "",
                    "confidence": random.randint(80, 100)
                })

        return services

    def _detect_os(self) -> Dict[str, Any]:
        """Simulate OS detection"""
        os_options = [
            ("Linux 5.x", "Ubuntu 22.04", 95),
            ("Linux 4.x", "CentOS 7", 90),
            ("Windows 10", "Windows 10 Pro", 92),
            ("Windows Server 2019", "Windows Server 2019", 88),
            ("FreeBSD 13", "FreeBSD 13.2", 85),
            ("macOS 14", "macOS Sonoma", 87),
        ]

        os_choice = random.choice(os_options)
        return {
            "os": os_choice[0],
            "os_detail": os_choice[1],
            "confidence": os_choice[2]
        }

    def _detect_vulnerabilities(self, services: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect potential vulnerabilities based on services"""
        vulnerabilities = []

        vuln_database = {
            "Apache": [
                {"cve": "CVE-2023-25690", "severity": "high", "title": "HTTP Request Smuggling"},
                {"cve": "CVE-2023-27522", "severity": "medium", "title": "mod_proxy_uwsgi HTTP Response Splitting"},
            ],
            "nginx": [
                {"cve": "CVE-2022-41741", "severity": "high", "title": "MP4 Module Memory Corruption"},
            ],
            "OpenSSH": [
                {"cve": "CVE-2023-38408", "severity": "critical", "title": "Remote Code Execution via PKCS#11"},
            ],
            "MySQL": [
                {"cve": "CVE-2023-22028", "severity": "medium", "title": "Server Optimizer DoS"},
            ],
            "vsftpd": [
                {"cve": "CVE-2011-2523", "severity": "critical", "title": "Backdoor Command Execution"},
            ],
            "Samba": [
                {"cve": "CVE-2021-44142", "severity": "critical", "title": "Heap Overflow RCE"},
            ],
        }

        for service in services:
            product = service.get("product", "")
            for vuln_product, vulns in vuln_database.items():
                if vuln_product.lower() in product.lower():
                    # 30% chance of vulnerability being present
                    for vuln in vulns:
                        if random.random() < 0.3:
                            vulnerabilities.append({
                                **vuln,
                                "service": service["name"],
                                "port": service["port"],
                                "product": product,
                                "version": service.get("version", "")
                            })

        return vulnerabilities

    async def get_scan(self, scan_id: str) -> Optional[ScanResult]:
        """Get scan result by ID"""
        return self._scans.get(scan_id)

    async def get_all_scans(self) -> List[ScanResult]:
        """Get all scan results"""
        return list(self._scans.values())

    async def cancel_scan(self, scan_id: str) -> bool:
        """Cancel a running scan"""
        if scan_id in self._active_scans:
            self._active_scans[scan_id].cancel()
            return True
        return False

    async def delete_scan(self, scan_id: str) -> bool:
        """Delete a scan result"""
        if scan_id in self._scans:
            if scan_id in self._active_scans:
                self._active_scans[scan_id].cancel()
            del self._scans[scan_id]
            return True
        return False

    async def quick_scan(self, target: str) -> DiscoveredHost:
        """Perform a quick scan of a single host"""
        host = await self._scan_host(
            target,
            self.COMMON_PORTS[:10],  # Only scan top 10 ports
            ScanType.SERVICE_DETECTION
        )
        return host


# Global instance
network_scanner = NetworkScanner()
