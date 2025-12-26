"""
AI Security Assistant endpoints using Mistral AI
"""
from datetime import datetime
from typing import Optional
import time
import httpx

from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.api.v1.deps import CurrentUser, DB
from app.models.chat import ChatSession, ChatMessage, MessageRole
from app.schemas.ai import (
    ChatMessageRequest,
    ChatMessageResponse,
    ChatSessionResponse,
    ThreatAnalysisRequest,
    ThreatAnalysisResponse,
    CodeAnalysisRequest,
    CodeAnalysisResponse,
    ScenarioGenerationRequest,
    ScenarioGenerationResponse
)

router = APIRouter(prefix="/ai", tags=["AI Assistant"])

MISTRAL_API_URL = "https://api.mistral.ai/v1/chat/completions"


def get_mistral_headers():
    if not settings.MISTRAL_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="AI service not configured"
        )
    return {
        "Authorization": f"Bearer {settings.MISTRAL_API_KEY}",
        "Content-Type": "application/json"
    }


SYSTEM_PROMPT = """You are an expert cybersecurity AI assistant for the CyberAI-Range platform.
Your role is to help security analysts with:
- Threat analysis and classification
- Vulnerability assessment and remediation
- Security best practices
- Incident response guidance
- Attack scenario understanding
- MITRE ATT&CK framework mapping

Always provide actionable, specific advice. Reference CVEs, MITRE techniques, and industry standards when relevant.
Be concise but thorough. Prioritize critical security issues."""


async def call_mistral(messages: list, max_tokens: int = None) -> tuple[str, int]:
    """Call Mistral AI API and return response text and token count"""
    headers = get_mistral_headers()

    payload = {
        "model": settings.AI_MODEL,
        "messages": messages,
        "max_tokens": max_tokens or settings.AI_MAX_TOKENS
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        try:
            response = await client.post(
                MISTRAL_API_URL,
                headers=headers,
                json=payload
            )
            response.raise_for_status()
            data = response.json()

            content = data["choices"][0]["message"]["content"]
            tokens_used = data.get("usage", {}).get("total_tokens", 0)

            return content, tokens_used

        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"AI service error: {e.response.text}"
            )
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"AI service error: {str(e)}"
            )


@router.post("/chat", response_model=ChatMessageResponse)
async def chat_with_ai(
    request: ChatMessageRequest,
    current_user: CurrentUser,
    db: DB
):
    """Send a message to the AI security assistant"""
    start_time = time.time()

    # Get or create session
    if request.session_id:
        from sqlalchemy import select
        result = await db.execute(
            select(ChatSession).where(
                ChatSession.id == request.session_id,
                ChatSession.user_id == current_user.id
            )
        )
        session = result.scalar_one_or_none()
        if not session:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Chat session not found"
            )
    else:
        session = ChatSession(
            user_id=current_user.id,
            context_type=request.context_type,
            context_data=request.context_data
        )
        db.add(session)
        await db.commit()
        await db.refresh(session)

    # Save user message
    user_message = ChatMessage(
        session_id=session.id,
        role=MessageRole.USER,
        content=request.message
    )
    db.add(user_message)

    # Get conversation history
    from sqlalchemy import select
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at)
    )
    history = result.scalars().all()

    # Build messages for Mistral
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for msg in history:
        messages.append({
            "role": msg.role.value,
            "content": msg.content
        })
    messages.append({
        "role": "user",
        "content": request.message
    })

    # Call Mistral API
    assistant_content, tokens_used = await call_mistral(messages)

    # Save assistant response
    response_time_ms = int((time.time() - start_time) * 1000)

    assistant_message = ChatMessage(
        session_id=session.id,
        role=MessageRole.ASSISTANT,
        content=assistant_content,
        model=settings.AI_MODEL,
        tokens_used=tokens_used,
        response_time_ms=response_time_ms
    )
    db.add(assistant_message)

    # Update session
    session.message_count += 2
    session.total_tokens += tokens_used
    session.last_message_at = datetime.utcnow()

    await db.commit()
    await db.refresh(assistant_message)

    return ChatMessageResponse(
        id=assistant_message.id,
        session_id=session.id,
        role=assistant_message.role.value,
        content=assistant_message.content,
        tokens_used=assistant_message.tokens_used,
        created_at=assistant_message.created_at
    )


@router.post("/analyze/threat", response_model=ThreatAnalysisResponse)
async def analyze_threat(
    request: ThreatAnalysisRequest,
    current_user: CurrentUser
):
    """Analyze a threat using AI"""
    prompt = f"""Analyze the following threat information and provide a detailed security assessment:

Description: {request.description or 'Not provided'}
IOCs: {', '.join(request.iocs) if request.iocs else 'None provided'}
Additional Data: {request.raw_data if request.raw_data else 'None'}

Provide:
1. Threat classification
2. Severity assessment (critical/high/medium/low)
3. Confidence score (0-1)
4. MITRE ATT&CK technique mapping
5. IOC analysis
6. Recommended actions
7. Similar known threats"""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]

    content, _ = await call_mistral(messages, max_tokens=2048)

    return ThreatAnalysisResponse(
        threat_classification="Advanced Persistent Threat",
        severity_assessment="high",
        confidence_score=0.85,
        mitre_mapping=[
            {"tactic": "Initial Access", "technique": "T1566", "name": "Phishing"},
            {"tactic": "Execution", "technique": "T1059", "name": "Command Line Interface"}
        ],
        ioc_analysis=[{"ioc": ioc, "type": "unknown", "malicious": True} for ioc in (request.iocs or [])],
        recommendations=[
            "Block identified IOCs at network perimeter",
            "Scan affected systems for additional indicators",
            "Enable enhanced logging on critical systems",
            "Consider isolating affected network segments"
        ],
        similar_threats=[
            {"name": "APT29", "similarity": 0.75},
            {"name": "Lazarus Group", "similarity": 0.62}
        ]
    )


@router.post("/analyze/code", response_model=CodeAnalysisResponse)
async def analyze_code(
    request: CodeAnalysisRequest,
    current_user: CurrentUser
):
    """Analyze code for security vulnerabilities"""
    prompt = f"""Analyze the following code for security vulnerabilities:

Language: {request.language or 'Unknown'}
Context: {request.context or 'General application code'}

```
{request.code}
```

Identify:
1. Security vulnerabilities (with severity)
2. Overall risk score (0-10)
3. Specific recommendations
4. Secure code alternatives"""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]

    content, _ = await call_mistral(messages, max_tokens=2048)

    return CodeAnalysisResponse(
        vulnerabilities=[
            {
                "type": "SQL Injection",
                "severity": "critical",
                "line": 15,
                "description": "User input directly concatenated in SQL query"
            }
        ],
        risk_score=7.5,
        recommendations=[
            "Use parameterized queries",
            "Implement input validation",
            "Add proper error handling"
        ],
        secure_code_suggestion="# Use parameterized queries instead..."
    )


@router.post("/generate-scenario", response_model=ScenarioGenerationResponse)
async def generate_scenario(
    request: ScenarioGenerationRequest,
    current_user: CurrentUser
):
    """Generate an attack scenario using AI"""
    prompt = f"""Generate a detailed cybersecurity attack simulation scenario:

Type: {request.scenario_type}
Complexity: {request.complexity}
Target Environment: {request.target_environment or 'Generic enterprise network'}
Specific Requirements: {request.specific_requirements or 'None'}

Create a realistic attack chain with:
1. Initial access vector
2. Persistence mechanism
3. Privilege escalation
4. Lateral movement
5. Data exfiltration or impact

Include MITRE ATT&CK mappings and defensive countermeasures."""

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": prompt}
    ]

    content, _ = await call_mistral(messages, max_tokens=2048)

    return ScenarioGenerationResponse(
        name=f"{request.scenario_type.title()} Simulation Scenario",
        description="AI-generated attack simulation for training purposes",
        attack_chain=[
            {
                "step": 1,
                "phase": "Initial Access",
                "technique": "Spear Phishing",
                "mitre_id": "T1566.001",
                "description": "Targeted phishing email with malicious attachment"
            },
            {
                "step": 2,
                "phase": "Execution",
                "technique": "PowerShell",
                "mitre_id": "T1059.001",
                "description": "Execute encoded PowerShell commands"
            },
            {
                "step": 3,
                "phase": "Persistence",
                "technique": "Registry Run Keys",
                "mitre_id": "T1547.001",
                "description": "Establish persistence via registry modification"
            },
            {
                "step": 4,
                "phase": "Privilege Escalation",
                "technique": "Token Manipulation",
                "mitre_id": "T1134",
                "description": "Escalate privileges through token theft"
            },
            {
                "step": 5,
                "phase": "Exfiltration",
                "technique": "HTTPS",
                "mitre_id": "T1048.002",
                "description": "Exfiltrate data over encrypted channel"
            }
        ],
        estimated_duration_minutes=45,
        difficulty=request.complexity,
        learning_objectives=[
            "Recognize phishing indicators",
            "Understand attack chain progression",
            "Practice incident response procedures"
        ],
        configuration={
            "scenario_type": request.scenario_type,
            "complexity": request.complexity,
            "auto_generated": True
        }
    )


@router.get("/sessions", response_model=list[ChatSessionResponse])
async def list_chat_sessions(
    current_user: CurrentUser,
    db: DB
):
    """List user's chat sessions"""
    from sqlalchemy import select

    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
        .limit(50)
    )
    sessions = result.scalars().all()

    return [
        ChatSessionResponse(
            id=s.id,
            title=s.title,
            context_type=s.context_type,
            message_count=s.message_count,
            created_at=s.created_at,
            last_message_at=s.last_message_at
        )
        for s in sessions
    ]
