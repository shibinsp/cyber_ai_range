"""
CTF (Capture The Flag) Challenge Manager
Manages CTF challenges, flag validation, and scoring
"""
import asyncio
import uuid
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from enum import Enum
from dataclasses import dataclass, field, asdict
import json
import re


class ChallengeCategory(str, Enum):
    WEB = "web"
    CRYPTO = "crypto"
    FORENSICS = "forensics"
    PWN = "pwn"
    REVERSE = "reverse"
    MISC = "misc"
    NETWORK = "network"
    OSINT = "osint"


class ChallengeDifficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    INSANE = "insane"


@dataclass
class CTFChallenge:
    """Represents a CTF challenge"""
    id: str
    name: str
    description: str
    category: ChallengeCategory
    difficulty: ChallengeDifficulty
    points: int
    flag: str  # Hashed flag
    flag_format: str
    author: str
    hints: List[Dict[str, Any]] = field(default_factory=list)
    files: List[Dict[str, str]] = field(default_factory=list)
    url: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    solve_count: int = 0
    attempt_count: int = 0
    is_active: bool = True
    created_at: datetime = field(default_factory=datetime.utcnow)
    first_blood: Optional[str] = None  # User ID of first solver
    first_blood_time: Optional[datetime] = None

    def to_dict(self, include_flag: bool = False) -> Dict[str, Any]:
        data = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category.value,
            'difficulty': self.difficulty.value,
            'points': self.points,
            'flag_format': self.flag_format,
            'author': self.author,
            'hints': [{"id": h["id"], "cost": h["cost"], "unlocked": False} for h in self.hints],
            'files': self.files,
            'url': self.url,
            'tags': self.tags,
            'solve_count': self.solve_count,
            'attempt_count': self.attempt_count,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'first_blood': self.first_blood,
            'first_blood_time': self.first_blood_time.isoformat() if self.first_blood_time else None
        }
        if include_flag:
            data['flag'] = self.flag
        return data


@dataclass
class Submission:
    """Represents a flag submission"""
    id: str
    user_id: str
    challenge_id: str
    submitted_flag: str
    is_correct: bool
    points_earned: int
    submitted_at: datetime = field(default_factory=datetime.utcnow)
    ip_address: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'user_id': self.user_id,
            'challenge_id': self.challenge_id,
            'is_correct': self.is_correct,
            'points_earned': self.points_earned,
            'submitted_at': self.submitted_at.isoformat()
        }


@dataclass
class UserScore:
    """Represents a user's CTF score"""
    user_id: str
    username: str
    total_points: int = 0
    challenges_solved: int = 0
    first_bloods: int = 0
    last_submission: Optional[datetime] = None
    rank: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            'user_id': self.user_id,
            'username': self.username,
            'total_points': self.total_points,
            'challenges_solved': self.challenges_solved,
            'first_bloods': self.first_bloods,
            'last_submission': self.last_submission.isoformat() if self.last_submission else None,
            'rank': self.rank
        }


class CTFManager:
    """Manages CTF challenges and scoring"""

    # Pre-built CTF challenges
    CHALLENGES = [
        CTFChallenge(
            id="ctf_web_001",
            name="SQL Injection 101",
            description="""
A simple login page is vulnerable to SQL injection.
Can you bypass the authentication and retrieve the flag?

Target: http://challenges.local:8001/login
            """,
            category=ChallengeCategory.WEB,
            difficulty=ChallengeDifficulty.EASY,
            points=100,
            flag=hashlib.sha256("FLAG{sql_1nj3ct10n_b4s1cs}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            hints=[
                {"id": "hint1", "text": "Try using a single quote in the username field", "cost": 25},
                {"id": "hint2", "text": "The classic payload: ' OR '1'='1", "cost": 50}
            ],
            tags=["sqli", "authentication", "owasp"]
        ),
        CTFChallenge(
            id="ctf_web_002",
            name="XSS Hunter",
            description="""
This web application has a reflected XSS vulnerability.
Find the vulnerable parameter and craft a payload to steal cookies.

Target: http://challenges.local:8002/search
            """,
            category=ChallengeCategory.WEB,
            difficulty=ChallengeDifficulty.EASY,
            points=100,
            flag=hashlib.sha256("FLAG{r3fl3ct3d_xss_p0wn3d}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            hints=[
                {"id": "hint1", "text": "Check the search parameter in the URL", "cost": 25},
                {"id": "hint2", "text": "Try: <script>alert(document.cookie)</script>", "cost": 50}
            ],
            tags=["xss", "reflected", "javascript"]
        ),
        CTFChallenge(
            id="ctf_web_003",
            name="JWT Cracker",
            description="""
This API uses JWT for authentication. The implementation has a critical flaw.
Exploit it to gain admin access and retrieve the flag from /api/admin/flag.

Target: http://challenges.local:8003/api
            """,
            category=ChallengeCategory.WEB,
            difficulty=ChallengeDifficulty.MEDIUM,
            points=200,
            flag=hashlib.sha256("FLAG{jwt_n0n3_4lg0r1thm}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            hints=[
                {"id": "hint1", "text": "Look at the JWT header algorithm", "cost": 50},
                {"id": "hint2", "text": "What happens if you change 'alg' to 'none'?", "cost": 100}
            ],
            tags=["jwt", "authentication", "api"]
        ),
        CTFChallenge(
            id="ctf_crypto_001",
            name="Caesar Salad",
            description="""
We intercepted an encrypted message. It appears to use a classic cipher.

Ciphertext: WKLV LV D VHFUHW PHVVDJH IODJ FDHVDU FLSKHU EURNHQ

Find the flag hidden in the message.
            """,
            category=ChallengeCategory.CRYPTO,
            difficulty=ChallengeDifficulty.EASY,
            points=50,
            flag=hashlib.sha256("FLAG{caesar_cipher_broken}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            hints=[
                {"id": "hint1", "text": "This is a Caesar cipher with a shift", "cost": 10},
                {"id": "hint2", "text": "The shift is 3", "cost": 25}
            ],
            tags=["caesar", "classical", "shift"]
        ),
        CTFChallenge(
            id="ctf_crypto_002",
            name="XOR is Simple",
            description="""
A secret message was XOR encrypted with a single-byte key.

Hex: 4b5a465f7b7830725f31735f6e30745f733363757233217d

Find the plaintext flag.
            """,
            category=ChallengeCategory.CRYPTO,
            difficulty=ChallengeDifficulty.EASY,
            points=75,
            flag=hashlib.sha256("FLAG{x0r_1s_n0t_s3cur3!}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            hints=[
                {"id": "hint1", "text": "XOR with the same key twice gives the original", "cost": 15},
                {"id": "hint2", "text": "Brute force all 256 possible single-byte keys", "cost": 35}
            ],
            tags=["xor", "single-byte", "brute-force"]
        ),
        CTFChallenge(
            id="ctf_crypto_003",
            name="RSA Rookie",
            description="""
We found an RSA public key with a small modulus:

n = 323
e = 5
c = 127

Decrypt the ciphertext to find the flag.
Hint: The flag is a single number converted to FLAG{number}.
            """,
            category=ChallengeCategory.CRYPTO,
            difficulty=ChallengeDifficulty.MEDIUM,
            points=150,
            flag=hashlib.sha256("FLAG{42}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            hints=[
                {"id": "hint1", "text": "Factor n to find p and q", "cost": 30},
                {"id": "hint2", "text": "n = 17 * 19", "cost": 75}
            ],
            tags=["rsa", "factoring", "small-key"]
        ),
        CTFChallenge(
            id="ctf_forensics_001",
            name="Hidden in Plain Sight",
            description="""
A secret message is hidden in this image using steganography.
Find the hidden flag.

Download: challenge_image.png
            """,
            category=ChallengeCategory.FORENSICS,
            difficulty=ChallengeDifficulty.EASY,
            points=100,
            flag=hashlib.sha256("FLAG{st3g4n0gr4phy_1s_fun}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            files=[{"name": "challenge_image.png", "url": "/files/ctf/forensics_001.png"}],
            hints=[
                {"id": "hint1", "text": "Try running strings on the file", "cost": 25},
                {"id": "hint2", "text": "Check the LSB of pixel values", "cost": 50}
            ],
            tags=["steganography", "image", "lsb"]
        ),
        CTFChallenge(
            id="ctf_forensics_002",
            name="Memory Lane",
            description="""
A memory dump was captured from a compromised system.
Find the password stored in notepad.exe's memory.

Download: memory.dmp
            """,
            category=ChallengeCategory.FORENSICS,
            difficulty=ChallengeDifficulty.HARD,
            points=300,
            flag=hashlib.sha256("FLAG{v0l4t1l1ty_m4st3r}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            files=[{"name": "memory.dmp", "url": "/files/ctf/memory.dmp"}],
            hints=[
                {"id": "hint1", "text": "Use Volatility framework", "cost": 50},
                {"id": "hint2", "text": "vol.py -f memory.dmp --profile=Win10 memdump -p <notepad_pid>", "cost": 150}
            ],
            tags=["memory", "volatility", "windows"]
        ),
        CTFChallenge(
            id="ctf_network_001",
            name="Packet Sniffing",
            description="""
We captured network traffic from a suspicious session.
Find the credentials transmitted in clear text.

Download: capture.pcap
            """,
            category=ChallengeCategory.NETWORK,
            difficulty=ChallengeDifficulty.EASY,
            points=75,
            flag=hashlib.sha256("FLAG{w1r3sh4rk_n1nj4}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            files=[{"name": "capture.pcap", "url": "/files/ctf/capture.pcap"}],
            hints=[
                {"id": "hint1", "text": "Look for HTTP POST requests", "cost": 15},
                {"id": "hint2", "text": "Filter: http.request.method == POST", "cost": 35}
            ],
            tags=["pcap", "wireshark", "http"]
        ),
        CTFChallenge(
            id="ctf_reverse_001",
            name="Baby Reverse",
            description="""
A simple crackme challenge. Find the correct password.

Download: crackme.exe
            """,
            category=ChallengeCategory.REVERSE,
            difficulty=ChallengeDifficulty.MEDIUM,
            points=200,
            flag=hashlib.sha256("FLAG{r3v3rs3_3ng1n33r1ng}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            files=[{"name": "crackme.exe", "url": "/files/ctf/crackme.exe"}],
            hints=[
                {"id": "hint1", "text": "Use a disassembler like IDA or Ghidra", "cost": 40},
                {"id": "hint2", "text": "Look for string comparisons", "cost": 100}
            ],
            tags=["crackme", "disassembly", "strings"]
        ),
        CTFChallenge(
            id="ctf_misc_001",
            name="QR Quest",
            description="""
Multiple QR codes are layered in this image.
Decode all layers to find the flag.

Download: qr_layers.png
            """,
            category=ChallengeCategory.MISC,
            difficulty=ChallengeDifficulty.EASY,
            points=50,
            flag=hashlib.sha256("FLAG{qr_c0d3_m4st3r}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            files=[{"name": "qr_layers.png", "url": "/files/ctf/qr_layers.png"}],
            hints=[
                {"id": "hint1", "text": "Try different color channels", "cost": 10},
                {"id": "hint2", "text": "Red, Green, Blue channels each have a QR code", "cost": 25}
            ],
            tags=["qr", "image", "layers"]
        ),
        CTFChallenge(
            id="ctf_pwn_001",
            name="Buffer Overflow Baby",
            description="""
A classic buffer overflow vulnerability.
Exploit it to call the win() function.

nc challenges.local 9001
            """,
            category=ChallengeCategory.PWN,
            difficulty=ChallengeDifficulty.MEDIUM,
            points=250,
            flag=hashlib.sha256("FLAG{buff3r_0v3rfl0w_pr0}".encode()).hexdigest(),
            flag_format="FLAG{...}",
            author="CyberRange Team",
            url="nc challenges.local 9001",
            files=[{"name": "vuln.c", "url": "/files/ctf/vuln.c"}],
            hints=[
                {"id": "hint1", "text": "Find the offset to overwrite the return address", "cost": 50},
                {"id": "hint2", "text": "The offset is 64 bytes", "cost": 125}
            ],
            tags=["bof", "stack", "ret2win"]
        )
    ]

    def __init__(self):
        self._challenges: Dict[str, CTFChallenge] = {c.id: c for c in self.CHALLENGES}
        self._submissions: Dict[str, List[Submission]] = {}  # challenge_id -> submissions
        self._user_scores: Dict[str, UserScore] = {}
        self._user_solves: Dict[str, set] = {}  # user_id -> set of solved challenge_ids
        self._user_hints: Dict[str, Dict[str, set]] = {}  # user_id -> {challenge_id -> set of unlocked hints}

    def get_challenges(
        self,
        category: Optional[ChallengeCategory] = None,
        difficulty: Optional[ChallengeDifficulty] = None,
        user_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Get available challenges with optional filtering"""
        challenges = list(self._challenges.values())

        if category:
            challenges = [c for c in challenges if c.category == category]
        if difficulty:
            challenges = [c for c in challenges if c.difficulty == difficulty]

        result = []
        for challenge in challenges:
            data = challenge.to_dict()
            if user_id:
                data['solved'] = challenge.id in self._user_solves.get(user_id, set())
                # Include unlocked hints
                unlocked = self._user_hints.get(user_id, {}).get(challenge.id, set())
                data['hints'] = [
                    {
                        "id": h["id"],
                        "cost": h["cost"],
                        "unlocked": h["id"] in unlocked,
                        "text": h["text"] if h["id"] in unlocked else None
                    }
                    for h in challenge.hints
                ]
            result.append(data)

        return result

    def get_challenge(self, challenge_id: str, user_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """Get a specific challenge"""
        challenge = self._challenges.get(challenge_id)
        if not challenge:
            return None

        data = challenge.to_dict()
        if user_id:
            data['solved'] = challenge.id in self._user_solves.get(user_id, set())
            unlocked = self._user_hints.get(user_id, {}).get(challenge_id, set())
            data['hints'] = [
                {
                    "id": h["id"],
                    "cost": h["cost"],
                    "unlocked": h["id"] in unlocked,
                    "text": h["text"] if h["id"] in unlocked else None
                }
                for h in challenge.hints
            ]
        return data

    async def submit_flag(
        self,
        user_id: str,
        username: str,
        challenge_id: str,
        flag: str,
        ip_address: Optional[str] = None
    ) -> Dict[str, Any]:
        """Submit a flag for a challenge"""
        challenge = self._challenges.get(challenge_id)
        if not challenge:
            return {"success": False, "message": "Challenge not found"}

        # Check if already solved
        if challenge_id in self._user_solves.get(user_id, set()):
            return {"success": False, "message": "You have already solved this challenge"}

        # Increment attempt count
        challenge.attempt_count += 1

        # Hash the submitted flag and compare
        flag_hash = hashlib.sha256(flag.encode()).hexdigest()
        is_correct = flag_hash == challenge.flag

        # Calculate points (with decay based on solves)
        points_earned = 0
        if is_correct:
            # Dynamic scoring: reduce points as more people solve
            decay_factor = max(0.5, 1 - (challenge.solve_count * 0.02))
            points_earned = int(challenge.points * decay_factor)

            # First blood bonus
            if challenge.first_blood is None:
                points_earned += 50  # Bonus points for first blood
                challenge.first_blood = user_id
                challenge.first_blood_time = datetime.utcnow()

            challenge.solve_count += 1

            # Update user solves
            if user_id not in self._user_solves:
                self._user_solves[user_id] = set()
            self._user_solves[user_id].add(challenge_id)

            # Update user score
            self._update_user_score(user_id, username, points_earned, challenge.first_blood == user_id)

        # Record submission
        submission = Submission(
            id=str(uuid.uuid4()),
            user_id=user_id,
            challenge_id=challenge_id,
            submitted_flag=flag if not is_correct else "[CORRECT]",
            is_correct=is_correct,
            points_earned=points_earned,
            ip_address=ip_address
        )

        if challenge_id not in self._submissions:
            self._submissions[challenge_id] = []
        self._submissions[challenge_id].append(submission)

        if is_correct:
            return {
                "success": True,
                "message": "Correct! Flag accepted!",
                "points_earned": points_earned,
                "first_blood": challenge.first_blood == user_id
            }
        else:
            return {"success": False, "message": "Incorrect flag. Try again!"}

    def _update_user_score(
        self,
        user_id: str,
        username: str,
        points: int,
        first_blood: bool
    ):
        """Update user's score"""
        if user_id not in self._user_scores:
            self._user_scores[user_id] = UserScore(user_id=user_id, username=username)

        score = self._user_scores[user_id]
        score.total_points += points
        score.challenges_solved += 1
        score.last_submission = datetime.utcnow()
        if first_blood:
            score.first_bloods += 1

    async def unlock_hint(
        self,
        user_id: str,
        challenge_id: str,
        hint_id: str
    ) -> Dict[str, Any]:
        """Unlock a hint for a challenge (costs points)"""
        challenge = self._challenges.get(challenge_id)
        if not challenge:
            return {"success": False, "message": "Challenge not found"}

        hint = next((h for h in challenge.hints if h["id"] == hint_id), None)
        if not hint:
            return {"success": False, "message": "Hint not found"}

        # Check if already unlocked
        if user_id in self._user_hints:
            if challenge_id in self._user_hints[user_id]:
                if hint_id in self._user_hints[user_id][challenge_id]:
                    return {"success": True, "hint": hint["text"], "message": "Hint already unlocked"}

        # Check if user has enough points
        user_score = self._user_scores.get(user_id)
        if not user_score or user_score.total_points < hint["cost"]:
            return {"success": False, "message": f"Not enough points. Need {hint['cost']} points."}

        # Deduct points and unlock hint
        user_score.total_points -= hint["cost"]

        if user_id not in self._user_hints:
            self._user_hints[user_id] = {}
        if challenge_id not in self._user_hints[user_id]:
            self._user_hints[user_id][challenge_id] = set()
        self._user_hints[user_id][challenge_id].add(hint_id)

        return {
            "success": True,
            "hint": hint["text"],
            "points_spent": hint["cost"],
            "message": "Hint unlocked!"
        }

    def get_leaderboard(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get the CTF leaderboard"""
        scores = sorted(
            self._user_scores.values(),
            key=lambda s: (-s.total_points, s.last_submission or datetime.min)
        )

        for i, score in enumerate(scores[:limit]):
            score.rank = i + 1

        return [s.to_dict() for s in scores[:limit]]

    def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get detailed stats for a user"""
        score = self._user_scores.get(user_id)
        if not score:
            return {
                "user_id": user_id,
                "total_points": 0,
                "challenges_solved": 0,
                "rank": 0,
                "solved_challenges": []
            }

        # Get solved challenges
        solved_ids = self._user_solves.get(user_id, set())
        solved_challenges = [
            {
                "id": c.id,
                "name": c.name,
                "category": c.category.value,
                "points": c.points
            }
            for c in self._challenges.values()
            if c.id in solved_ids
        ]

        # Calculate rank
        all_scores = sorted(self._user_scores.values(), key=lambda s: -s.total_points)
        rank = next((i + 1 for i, s in enumerate(all_scores) if s.user_id == user_id), 0)

        return {
            "user_id": user_id,
            "username": score.username,
            "total_points": score.total_points,
            "challenges_solved": score.challenges_solved,
            "first_bloods": score.first_bloods,
            "rank": rank,
            "solved_challenges": solved_challenges
        }

    def get_challenge_stats(self) -> Dict[str, Any]:
        """Get overall challenge statistics"""
        total = len(self._challenges)
        by_category = {}
        by_difficulty = {}
        total_solves = 0

        for challenge in self._challenges.values():
            cat = challenge.category.value
            diff = challenge.difficulty.value

            by_category[cat] = by_category.get(cat, 0) + 1
            by_difficulty[diff] = by_difficulty.get(diff, 0) + 1
            total_solves += challenge.solve_count

        return {
            "total_challenges": total,
            "total_solves": total_solves,
            "by_category": by_category,
            "by_difficulty": by_difficulty,
            "total_players": len(self._user_scores)
        }

    def generate_dynamic_flag(self, user_id: str, challenge_id: str) -> str:
        """Generate a unique flag for a user (for dynamic challenges)"""
        secret = f"{user_id}:{challenge_id}:cyberrange_secret"
        flag_hash = hashlib.sha256(secret.encode()).hexdigest()[:16]
        return f"FLAG{{{flag_hash}}}"


# Global instance
ctf_manager = CTFManager()
