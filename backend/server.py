from fastapi import FastAPI, APIRouter, HTTPException, Response, Request, UploadFile, File
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone, timedelta
import httpx
from io import BytesIO
import copy

# Document generation imports
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# AI imports
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Get LLM key
EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')

# NPPES API for NPI validation
NPPES_API_URL = "https://npiregistry.cms.hhs.gov/api/"

# Create the main app
app = FastAPI(title="ProtocolForge - IRB Protocol & Grant Application Generator")

# Create router with /api prefix
api_router = APIRouter(prefix="/api")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ==================== MODELS ====================

class UserBase(BaseModel):
    model_config = ConfigDict(extra="ignore")
    user_id: str
    email: str
    name: str
    picture: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class NPIValidationResult(BaseModel):
    valid: bool
    npi: str
    provider_name: Optional[str] = None
    credential: Optional[str] = None
    specialty: Optional[str] = None
    organization: Optional[str] = None
    address: Optional[str] = None
    error: Optional[str] = None


class PhysicianCredentials(BaseModel):
    model_config = ConfigDict(extra="ignore")
    credential_id: str = Field(default_factory=lambda: f"cred_{uuid.uuid4().hex[:12]}")
    user_id: str
    npi_number: str
    npi_verified: bool = False
    npi_provider_name: Optional[str] = None
    institution: str
    department: str
    specialty: str
    license_number: Optional[str] = None
    license_state: Optional[str] = None
    position_title: Optional[str] = None
    years_experience: Optional[int] = None
    verified: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CredentialCreate(BaseModel):
    npi_number: str
    institution: str
    department: str
    specialty: str
    license_number: Optional[str] = None
    license_state: Optional[str] = None
    position_title: Optional[str] = None
    years_experience: Optional[int] = None


class DocumentVersion(BaseModel):
    model_config = ConfigDict(extra="ignore")
    version_id: str = Field(default_factory=lambda: f"ver_{uuid.uuid4().hex[:12]}")
    document_type: str  # irb or grant
    document_id: str
    version_number: int
    created_by: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    changes_summary: Optional[str] = None
    content_snapshot: Dict[str, Any] = Field(default_factory=dict)


class Collaborator(BaseModel):
    user_id: str
    email: str
    name: str
    role: str  # owner, editor, viewer
    added_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class IRBProtocol(BaseModel):
    model_config = ConfigDict(extra="ignore")
    protocol_id: str = Field(default_factory=lambda: f"irb_{uuid.uuid4().hex[:12]}")
    user_id: str
    title: str
    status: str = "draft"  # draft, in_review, approved
    study_type: str  # biomedical, social_behavioral, data_only
    current_version: int = 1
    
    # Collaboration
    collaborators: List[Collaborator] = Field(default_factory=list)
    
    # Protocol sections
    background: Optional[str] = None
    objectives: Optional[str] = None
    study_design: Optional[str] = None
    methodology: Optional[str] = None
    participant_eligibility: Optional[str] = None
    recruitment: Optional[str] = None
    risks_benefits: Optional[str] = None
    data_management: Optional[str] = None
    safety_monitoring: Optional[str] = None
    
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class IRBProtocolCreate(BaseModel):
    title: str
    study_type: str


class IRBProtocolUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None
    background: Optional[str] = None
    objectives: Optional[str] = None
    study_design: Optional[str] = None
    methodology: Optional[str] = None
    participant_eligibility: Optional[str] = None
    recruitment: Optional[str] = None
    risks_benefits: Optional[str] = None
    data_management: Optional[str] = None
    safety_monitoring: Optional[str] = None


class GrantApplication(BaseModel):
    model_config = ConfigDict(extra="ignore")
    grant_id: str = Field(default_factory=lambda: f"grant_{uuid.uuid4().hex[:12]}")
    user_id: str
    title: str
    grant_type: str  # nih_r01, nih_r21, nih_k, nsf, foundation, custom
    status: str = "draft"
    custom_grant_id: Optional[str] = None
    current_version: int = 1
    
    # Collaboration
    collaborators: List[Collaborator] = Field(default_factory=list)
    
    # Grant sections
    specific_aims: Optional[str] = None
    significance: Optional[str] = None
    innovation: Optional[str] = None
    approach: Optional[str] = None
    timeline: Optional[str] = None
    budget_justification: Optional[str] = None
    preliminary_data: Optional[str] = None
    
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class GrantApplicationCreate(BaseModel):
    title: str
    grant_type: str
    custom_grant_id: Optional[str] = None


class GrantApplicationUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None
    specific_aims: Optional[str] = None
    significance: Optional[str] = None
    innovation: Optional[str] = None
    approach: Optional[str] = None
    timeline: Optional[str] = None
    budget_justification: Optional[str] = None
    preliminary_data: Optional[str] = None


class CustomGrant(BaseModel):
    model_config = ConfigDict(extra="ignore")
    custom_grant_id: str = Field(default_factory=lambda: f"custom_{uuid.uuid4().hex[:12]}")
    user_id: str
    name: str
    organization: str
    deadline: Optional[str] = None
    requirements: str
    max_budget: Optional[str] = None
    eligibility: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class CustomGrantCreate(BaseModel):
    name: str
    organization: str
    deadline: Optional[str] = None
    requirements: str
    max_budget: Optional[str] = None
    eligibility: Optional[str] = None


class AIGenerationRequest(BaseModel):
    document_type: str  # irb or grant
    document_id: str
    section: str
    context: Optional[Dict[str, Any]] = None


class AddCollaboratorRequest(BaseModel):
    email: str
    role: str = "editor"  # editor or viewer


# ==================== AUTH HELPERS ====================

async def get_current_user(request: Request) -> dict:
    """Get current user from session token in cookie or header"""
    session_token = request.cookies.get("session_token")
    
    if not session_token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            session_token = auth_header.split(" ")[1]
    
    if not session_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session_doc = await db.user_sessions.find_one(
        {"session_token": session_token},
        {"_id": 0}
    )
    
    if not session_doc:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    expires_at = session_doc.get("expires_at")
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired")
    
    user_doc = await db.users.find_one(
        {"user_id": session_doc["user_id"]},
        {"_id": 0}
    )
    
    if not user_doc:
        raise HTTPException(status_code=401, detail="User not found")
    
    return user_doc


# ==================== NPI VALIDATION ====================

@api_router.get("/npi/validate/{npi_number}")
async def validate_npi(npi_number: str, request: Request):
    """Validate NPI number against NPPES registry"""
    await get_current_user(request)  # Ensure authenticated
    
    if not npi_number or len(npi_number) != 10 or not npi_number.isdigit():
        return NPIValidationResult(
            valid=False,
            npi=npi_number,
            error="NPI must be exactly 10 digits"
        )
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client_http:
            response = await client_http.get(
                NPPES_API_URL,
                params={"number": npi_number, "version": "2.1"}
            )
            
            if response.status_code != 200:
                return NPIValidationResult(
                    valid=False,
                    npi=npi_number,
                    error="Failed to connect to NPPES registry"
                )
            
            data = response.json()
            
            if data.get("result_count", 0) == 0:
                return NPIValidationResult(
                    valid=False,
                    npi=npi_number,
                    error="NPI not found in NPPES registry"
                )
            
            result = data["results"][0]
            basic = result.get("basic", {})
            taxonomies = result.get("taxonomies", [])
            addresses = result.get("addresses", [])
            
            # Get provider name
            provider_name = None
            if basic.get("organization_name"):
                provider_name = basic["organization_name"]
            else:
                first_name = basic.get("first_name", "")
                last_name = basic.get("last_name", "")
                provider_name = f"{first_name} {last_name}".strip()
            
            # Get credential
            credential = basic.get("credential", "")
            
            # Get specialty from taxonomy
            specialty = None
            if taxonomies:
                primary_taxonomy = next((t for t in taxonomies if t.get("primary")), taxonomies[0])
                specialty = primary_taxonomy.get("desc", "")
            
            # Get organization
            organization = basic.get("organization_name", "")
            
            # Get address
            address = None
            if addresses:
                addr = addresses[0]
                city = addr.get("city", "")
                state = addr.get("state", "")
                address = f"{city}, {state}" if city and state else None
            
            return NPIValidationResult(
                valid=True,
                npi=npi_number,
                provider_name=provider_name,
                credential=credential,
                specialty=specialty,
                organization=organization,
                address=address
            )
            
    except Exception as e:
        logger.error(f"NPI validation error: {str(e)}")
        return NPIValidationResult(
            valid=False,
            npi=npi_number,
            error=f"Validation error: {str(e)}"
        )


# ==================== AUTH ROUTES ====================

@api_router.post("/auth/session")
async def exchange_session(request: Request, response: Response):
    """Exchange session_id for session_token"""
    body = await request.json()
    session_id = body.get("session_id")
    
    if not session_id:
        raise HTTPException(status_code=400, detail="session_id required")
    
    async with httpx.AsyncClient() as client_http:
        resp = await client_http.get(
            "https://demobackend.emergentagent.com/auth/v1/env/oauth/session-data",
            headers={"X-Session-ID": session_id}
        )
        
        if resp.status_code != 200:
            raise HTTPException(status_code=401, detail="Invalid session")
        
        data = resp.json()
    
    user_id = f"user_{uuid.uuid4().hex[:12]}"
    session_token = data.get("session_token")
    
    existing_user = await db.users.find_one({"email": data["email"]}, {"_id": 0})
    if existing_user:
        user_id = existing_user["user_id"]
        await db.users.update_one(
            {"email": data["email"]},
            {"$set": {
                "name": data.get("name", existing_user.get("name")),
                "picture": data.get("picture", existing_user.get("picture")),
                "updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
    else:
        await db.users.insert_one({
            "user_id": user_id,
            "email": data["email"],
            "name": data.get("name", ""),
            "picture": data.get("picture", ""),
            "created_at": datetime.now(timezone.utc).isoformat()
        })
    
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    await db.user_sessions.insert_one({
        "user_id": user_id,
        "session_token": session_token,
        "expires_at": expires_at.isoformat(),
        "created_at": datetime.now(timezone.utc).isoformat()
    })
    
    response.set_cookie(
        key="session_token",
        value=session_token,
        httponly=True,
        secure=True,
        samesite="none",
        path="/",
        max_age=7 * 24 * 60 * 60
    )
    
    user_doc = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    return user_doc


@api_router.get("/auth/me")
async def get_me(request: Request):
    """Get current user info"""
    user = await get_current_user(request)
    return user


@api_router.post("/auth/logout")
async def logout(request: Request, response: Response):
    """Logout user"""
    session_token = request.cookies.get("session_token")
    if session_token:
        await db.user_sessions.delete_one({"session_token": session_token})
    
    response.delete_cookie(key="session_token", path="/")
    return {"message": "Logged out"}


# ==================== CREDENTIALS ROUTES ====================

@api_router.post("/credentials", response_model=dict)
async def create_credentials(cred: CredentialCreate, request: Request):
    """Create or update physician credentials with NPI validation"""
    user = await get_current_user(request)
    
    # Validate NPI
    npi_result = await validate_npi(cred.npi_number, request)
    npi_verified = npi_result.valid if hasattr(npi_result, 'valid') else npi_result.get('valid', False)
    npi_provider_name = npi_result.provider_name if hasattr(npi_result, 'provider_name') else npi_result.get('provider_name')
    
    existing = await db.credentials.find_one(
        {"user_id": user["user_id"]},
        {"_id": 0}
    )
    
    if existing:
        await db.credentials.update_one(
            {"user_id": user["user_id"]},
            {"$set": {
                **cred.model_dump(),
                "npi_verified": npi_verified,
                "npi_provider_name": npi_provider_name,
                "updated_at": datetime.now(timezone.utc).isoformat()
            }}
        )
        updated = await db.credentials.find_one(
            {"user_id": user["user_id"]},
            {"_id": 0}
        )
        return updated
    
    cred_obj = PhysicianCredentials(
        user_id=user["user_id"],
        npi_verified=npi_verified,
        npi_provider_name=npi_provider_name,
        **cred.model_dump()
    )
    doc = cred_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    doc["updated_at"] = doc["updated_at"].isoformat()
    
    await db.credentials.insert_one(doc)
    result = await db.credentials.find_one(
        {"credential_id": cred_obj.credential_id},
        {"_id": 0}
    )
    return result


@api_router.get("/credentials")
async def get_credentials(request: Request):
    """Get current user's credentials"""
    user = await get_current_user(request)
    
    cred = await db.credentials.find_one(
        {"user_id": user["user_id"]},
        {"_id": 0}
    )
    
    return cred


# ==================== VERSION HISTORY HELPERS ====================

async def save_version(document_type: str, document_id: str, user_id: str, content: dict, changes_summary: str = None):
    """Save a version snapshot of the document"""
    # Get current version number
    latest_version = await db.document_versions.find_one(
        {"document_type": document_type, "document_id": document_id},
        sort=[("version_number", -1)]
    )
    version_number = (latest_version["version_number"] + 1) if latest_version else 1
    
    version = DocumentVersion(
        document_type=document_type,
        document_id=document_id,
        version_number=version_number,
        created_by=user_id,
        changes_summary=changes_summary,
        content_snapshot=content
    )
    
    doc = version.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.document_versions.insert_one(doc)
    
    return version_number


# ==================== IRB PROTOCOL ROUTES ====================

@api_router.post("/irb-protocols", response_model=dict)
async def create_irb_protocol(protocol: IRBProtocolCreate, request: Request):
    """Create new IRB protocol"""
    user = await get_current_user(request)
    
    # Create initial collaborator (owner)
    owner = Collaborator(
        user_id=user["user_id"],
        email=user["email"],
        name=user.get("name", ""),
        role="owner"
    )
    
    protocol_obj = IRBProtocol(
        user_id=user["user_id"],
        title=protocol.title,
        study_type=protocol.study_type,
        collaborators=[owner]
    )
    
    doc = protocol_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    doc["updated_at"] = doc["updated_at"].isoformat()
    for collab in doc["collaborators"]:
        collab["added_at"] = collab["added_at"].isoformat()
    
    await db.irb_protocols.insert_one(doc)
    
    # Save initial version
    await save_version("irb", protocol_obj.protocol_id, user["user_id"], doc, "Initial creation")
    
    result = await db.irb_protocols.find_one(
        {"protocol_id": protocol_obj.protocol_id},
        {"_id": 0}
    )
    return result


@api_router.get("/irb-protocols")
async def get_irb_protocols(request: Request):
    """Get all IRB protocols for current user (owned or collaborated)"""
    user = await get_current_user(request)
    
    # Get protocols where user is owner or collaborator
    protocols = await db.irb_protocols.find(
        {"$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    ).sort("updated_at", -1).to_list(100)
    
    return protocols


@api_router.get("/irb-protocols/{protocol_id}")
async def get_irb_protocol(protocol_id: str, request: Request):
    """Get single IRB protocol"""
    user = await get_current_user(request)
    
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    )
    
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    return protocol


@api_router.put("/irb-protocols/{protocol_id}")
async def update_irb_protocol(protocol_id: str, update: IRBProtocolUpdate, request: Request):
    """Update IRB protocol and save version"""
    user = await get_current_user(request)
    
    # Check access
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"], "collaborators.role": {"$in": ["owner", "editor"]}}
        ]},
        {"_id": 0}
    )
    
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found or access denied")
    
    update_dict = {k: v for k, v in update.model_dump().items() if v is not None}
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    # Increment version
    new_version = protocol.get("current_version", 1) + 1
    update_dict["current_version"] = new_version
    
    result = await db.irb_protocols.update_one(
        {"protocol_id": protocol_id},
        {"$set": update_dict}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    updated = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id},
        {"_id": 0}
    )
    
    # Save version
    await save_version("irb", protocol_id, user["user_id"], updated, f"Updated by {user.get('name', user['email'])}")
    
    return updated


@api_router.delete("/irb-protocols/{protocol_id}")
async def delete_irb_protocol(protocol_id: str, request: Request):
    """Delete IRB protocol (owner only)"""
    user = await get_current_user(request)
    
    result = await db.irb_protocols.delete_one(
        {"protocol_id": protocol_id, "user_id": user["user_id"]}
    )
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Protocol not found or not owner")
    
    # Delete versions
    await db.document_versions.delete_many({"document_type": "irb", "document_id": protocol_id})
    
    return {"message": "Protocol deleted"}


@api_router.get("/irb-protocols/{protocol_id}/versions")
async def get_irb_versions(protocol_id: str, request: Request):
    """Get version history for IRB protocol"""
    user = await get_current_user(request)
    
    # Check access
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]}
    )
    
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    versions = await db.document_versions.find(
        {"document_type": "irb", "document_id": protocol_id},
        {"_id": 0, "content_snapshot": 0}
    ).sort("version_number", -1).to_list(50)
    
    return versions


@api_router.get("/irb-protocols/{protocol_id}/versions/{version_number}")
async def get_irb_version(protocol_id: str, version_number: int, request: Request):
    """Get specific version of IRB protocol"""
    user = await get_current_user(request)
    
    # Check access
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]}
    )
    
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    version = await db.document_versions.find_one(
        {"document_type": "irb", "document_id": protocol_id, "version_number": version_number},
        {"_id": 0}
    )
    
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")
    
    return version


@api_router.post("/irb-protocols/{protocol_id}/collaborators")
async def add_irb_collaborator(protocol_id: str, collab_req: AddCollaboratorRequest, request: Request):
    """Add collaborator to IRB protocol"""
    user = await get_current_user(request)
    
    # Check if user is owner
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found or not owner")
    
    # Find user by email
    collab_user = await db.users.find_one({"email": collab_req.email}, {"_id": 0})
    
    if not collab_user:
        raise HTTPException(status_code=404, detail="User not found with that email")
    
    # Check if already a collaborator
    existing_collabs = protocol.get("collaborators", [])
    if any(c.get("email") == collab_req.email for c in existing_collabs):
        raise HTTPException(status_code=400, detail="User is already a collaborator")
    
    new_collab = {
        "user_id": collab_user["user_id"],
        "email": collab_user["email"],
        "name": collab_user.get("name", ""),
        "role": collab_req.role,
        "added_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.irb_protocols.update_one(
        {"protocol_id": protocol_id},
        {"$push": {"collaborators": new_collab}}
    )
    
    updated = await db.irb_protocols.find_one({"protocol_id": protocol_id}, {"_id": 0})
    return updated


@api_router.delete("/irb-protocols/{protocol_id}/collaborators/{collab_user_id}")
async def remove_irb_collaborator(protocol_id: str, collab_user_id: str, request: Request):
    """Remove collaborator from IRB protocol"""
    user = await get_current_user(request)
    
    # Check if user is owner
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found or not owner")
    
    await db.irb_protocols.update_one(
        {"protocol_id": protocol_id},
        {"$pull": {"collaborators": {"user_id": collab_user_id, "role": {"$ne": "owner"}}}}
    )
    
    updated = await db.irb_protocols.find_one({"protocol_id": protocol_id}, {"_id": 0})
    return updated


# ==================== GRANT APPLICATION ROUTES ====================

@api_router.post("/grants", response_model=dict)
async def create_grant(grant: GrantApplicationCreate, request: Request):
    """Create new grant application"""
    user = await get_current_user(request)
    
    # Create initial collaborator (owner)
    owner = Collaborator(
        user_id=user["user_id"],
        email=user["email"],
        name=user.get("name", ""),
        role="owner"
    )
    
    grant_obj = GrantApplication(
        user_id=user["user_id"],
        title=grant.title,
        grant_type=grant.grant_type,
        custom_grant_id=grant.custom_grant_id,
        collaborators=[owner]
    )
    
    doc = grant_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    doc["updated_at"] = doc["updated_at"].isoformat()
    for collab in doc["collaborators"]:
        collab["added_at"] = collab["added_at"].isoformat()
    
    await db.grants.insert_one(doc)
    
    # Save initial version
    await save_version("grant", grant_obj.grant_id, user["user_id"], doc, "Initial creation")
    
    result = await db.grants.find_one(
        {"grant_id": grant_obj.grant_id},
        {"_id": 0}
    )
    return result


@api_router.get("/grants")
async def get_grants(request: Request):
    """Get all grants for current user (owned or collaborated)"""
    user = await get_current_user(request)
    
    grants = await db.grants.find(
        {"$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    ).sort("updated_at", -1).to_list(100)
    
    return grants


@api_router.get("/grants/{grant_id}")
async def get_grant(grant_id: str, request: Request):
    """Get single grant"""
    user = await get_current_user(request)
    
    grant = await db.grants.find_one(
        {"grant_id": grant_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    )
    
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    return grant


@api_router.put("/grants/{grant_id}")
async def update_grant(grant_id: str, update: GrantApplicationUpdate, request: Request):
    """Update grant application and save version"""
    user = await get_current_user(request)
    
    # Check access
    grant = await db.grants.find_one(
        {"grant_id": grant_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"], "collaborators.role": {"$in": ["owner", "editor"]}}
        ]},
        {"_id": 0}
    )
    
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found or access denied")
    
    update_dict = {k: v for k, v in update.model_dump().items() if v is not None}
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    
    # Increment version
    new_version = grant.get("current_version", 1) + 1
    update_dict["current_version"] = new_version
    
    result = await db.grants.update_one(
        {"grant_id": grant_id},
        {"$set": update_dict}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    updated = await db.grants.find_one(
        {"grant_id": grant_id},
        {"_id": 0}
    )
    
    # Save version
    await save_version("grant", grant_id, user["user_id"], updated, f"Updated by {user.get('name', user['email'])}")
    
    return updated


@api_router.delete("/grants/{grant_id}")
async def delete_grant(grant_id: str, request: Request):
    """Delete grant (owner only)"""
    user = await get_current_user(request)
    
    result = await db.grants.delete_one(
        {"grant_id": grant_id, "user_id": user["user_id"]}
    )
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Grant not found or not owner")
    
    # Delete versions
    await db.document_versions.delete_many({"document_type": "grant", "document_id": grant_id})
    
    return {"message": "Grant deleted"}


@api_router.get("/grants/{grant_id}/versions")
async def get_grant_versions(grant_id: str, request: Request):
    """Get version history for grant"""
    user = await get_current_user(request)
    
    grant = await db.grants.find_one(
        {"grant_id": grant_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]}
    )
    
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    versions = await db.document_versions.find(
        {"document_type": "grant", "document_id": grant_id},
        {"_id": 0, "content_snapshot": 0}
    ).sort("version_number", -1).to_list(50)
    
    return versions


@api_router.post("/grants/{grant_id}/collaborators")
async def add_grant_collaborator(grant_id: str, collab_req: AddCollaboratorRequest, request: Request):
    """Add collaborator to grant"""
    user = await get_current_user(request)
    
    grant = await db.grants.find_one(
        {"grant_id": grant_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found or not owner")
    
    collab_user = await db.users.find_one({"email": collab_req.email}, {"_id": 0})
    
    if not collab_user:
        raise HTTPException(status_code=404, detail="User not found with that email")
    
    existing_collabs = grant.get("collaborators", [])
    if any(c.get("email") == collab_req.email for c in existing_collabs):
        raise HTTPException(status_code=400, detail="User is already a collaborator")
    
    new_collab = {
        "user_id": collab_user["user_id"],
        "email": collab_user["email"],
        "name": collab_user.get("name", ""),
        "role": collab_req.role,
        "added_at": datetime.now(timezone.utc).isoformat()
    }
    
    await db.grants.update_one(
        {"grant_id": grant_id},
        {"$push": {"collaborators": new_collab}}
    )
    
    updated = await db.grants.find_one({"grant_id": grant_id}, {"_id": 0})
    return updated


# ==================== CUSTOM GRANT ROUTES ====================

@api_router.post("/custom-grants", response_model=dict)
async def create_custom_grant(grant: CustomGrantCreate, request: Request):
    """Create custom grant template"""
    user = await get_current_user(request)
    
    grant_obj = CustomGrant(
        user_id=user["user_id"],
        **grant.model_dump()
    )
    
    doc = grant_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    
    await db.custom_grants.insert_one(doc)
    result = await db.custom_grants.find_one(
        {"custom_grant_id": grant_obj.custom_grant_id},
        {"_id": 0}
    )
    return result


@api_router.get("/custom-grants")
async def get_custom_grants(request: Request):
    """Get all custom grants for current user"""
    user = await get_current_user(request)
    
    grants = await db.custom_grants.find(
        {"user_id": user["user_id"]},
        {"_id": 0}
    ).sort("created_at", -1).to_list(100)
    
    return grants


@api_router.get("/custom-grants/{custom_grant_id}")
async def get_custom_grant(custom_grant_id: str, request: Request):
    """Get single custom grant"""
    user = await get_current_user(request)
    
    grant = await db.custom_grants.find_one(
        {"custom_grant_id": custom_grant_id, "user_id": user["user_id"]},
        {"_id": 0}
    )
    
    if not grant:
        raise HTTPException(status_code=404, detail="Custom grant not found")
    
    return grant


@api_router.delete("/custom-grants/{custom_grant_id}")
async def delete_custom_grant(custom_grant_id: str, request: Request):
    """Delete custom grant"""
    user = await get_current_user(request)
    
    result = await db.custom_grants.delete_one(
        {"custom_grant_id": custom_grant_id, "user_id": user["user_id"]}
    )
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Custom grant not found")
    
    return {"message": "Custom grant deleted"}


# ==================== AI GENERATION ROUTES ====================

@api_router.post("/generate")
async def generate_content(gen_request: AIGenerationRequest, request: Request):
    """Generate content using AI"""
    user = await get_current_user(request)
    
    # Get user credentials for context
    credentials = await db.credentials.find_one(
        {"user_id": user["user_id"]},
        {"_id": 0}
    )
    
    cred_context = ""
    if credentials:
        cred_context = f"""
Principal Investigator Information:
- Name: {credentials.get('npi_provider_name', user.get('name', 'N/A'))}
- Institution: {credentials.get('institution', 'N/A')}
- Department: {credentials.get('department', 'N/A')}
- Specialty: {credentials.get('specialty', 'N/A')}
- Position: {credentials.get('position_title', 'N/A')}
- Years of Experience: {credentials.get('years_experience', 'N/A')}
- NPI Verified: {'Yes' if credentials.get('npi_verified') else 'No'}
"""
    
    # Get document context
    doc_context = ""
    if gen_request.document_type == "irb":
        doc = await db.irb_protocols.find_one(
            {"protocol_id": gen_request.document_id, "$or": [
                {"user_id": user["user_id"]},
                {"collaborators.user_id": user["user_id"]}
            ]},
            {"_id": 0}
        )
        if doc:
            doc_context = f"""
IRB Protocol: {doc.get('title', 'Untitled')}
Study Type: {doc.get('study_type', 'N/A')}
Current Sections:
- Background: {doc.get('background', 'Not yet written')[:500] if doc.get('background') else 'Not yet written'}
- Objectives: {doc.get('objectives', 'Not yet written')[:500] if doc.get('objectives') else 'Not yet written'}
"""
    elif gen_request.document_type == "grant":
        doc = await db.grants.find_one(
            {"grant_id": gen_request.document_id, "$or": [
                {"user_id": user["user_id"]},
                {"collaborators.user_id": user["user_id"]}
            ]},
            {"_id": 0}
        )
        if doc:
            grant_type_names = {
                "nih_r01": "NIH R01 Research Project Grant",
                "nih_r21": "NIH R21 Exploratory Grant",
                "nih_k": "NIH K Career Development Award",
                "nsf": "NSF Research Grant",
                "foundation": "Foundation Grant",
                "custom": "Custom/Institutional Grant"
            }
            doc_context = f"""
Grant Application: {doc.get('title', 'Untitled')}
Grant Type: {grant_type_names.get(doc.get('grant_type'), doc.get('grant_type'))}
Current Sections:
- Specific Aims: {doc.get('specific_aims', 'Not yet written')[:500] if doc.get('specific_aims') else 'Not yet written'}
- Significance: {doc.get('significance', 'Not yet written')[:500] if doc.get('significance') else 'Not yet written'}
"""
            if doc.get('custom_grant_id'):
                custom = await db.custom_grants.find_one(
                    {"custom_grant_id": doc['custom_grant_id']},
                    {"_id": 0}
                )
                if custom:
                    doc_context += f"""
Custom Grant Requirements:
- Organization: {custom.get('organization', 'N/A')}
- Requirements: {custom.get('requirements', 'N/A')}
- Eligibility: {custom.get('eligibility', 'N/A')}
- Max Budget: {custom.get('max_budget', 'N/A')}
"""
    
    # Build section-specific prompts
    section_prompts = {
        # IRB sections
        "background": "Write a comprehensive Background and Rationale section for this IRB protocol. Include relevant literature context, the gap in current knowledge, and why this study is needed.",
        "objectives": "Write clear, measurable Objectives and Hypotheses for this IRB protocol. Include primary and secondary objectives.",
        "study_design": "Write a detailed Study Design section including the type of study, timeline, and overall approach.",
        "methodology": "Write a comprehensive Methodology section including procedures, interventions, data collection methods, and schedule of events.",
        "participant_eligibility": "Write detailed Inclusion and Exclusion Criteria for study participants.",
        "recruitment": "Write a Recruitment and Retention plan including recruitment strategies, materials, and retention approaches.",
        "risks_benefits": "Write a thorough Risks and Benefits analysis including potential risks, mitigation strategies, and expected benefits.",
        "data_management": "Write a Data Management plan including data collection, storage, security measures, and analysis approach.",
        "safety_monitoring": "Write a Safety Monitoring plan including adverse event reporting, data safety monitoring, and stopping rules.",
        # Grant sections
        "specific_aims": "Write a compelling 1-page Specific Aims section. Include the overall objective, central hypothesis, and 2-3 specific aims with clear rationale.",
        "significance": "Write the Significance section addressing the importance of the problem, how it will improve scientific knowledge, and expected impact.",
        "innovation": "Write the Innovation section explaining how this project challenges current paradigms, introduces new approaches, or develops novel methodologies.",
        "approach": "Write a detailed Research Strategy/Approach section including preliminary studies, methods, expected outcomes, and potential problems with alternatives.",
        "timeline": "Create a detailed project timeline with milestones and deliverables.",
        "budget_justification": "Write a Budget Justification explaining personnel, equipment, supplies, and other costs.",
        "preliminary_data": "Write a Preliminary Data section summarizing relevant prior work that supports the feasibility of this project."
    }
    
    prompt = section_prompts.get(gen_request.section, f"Write the {gen_request.section} section for this document.")
    
    if gen_request.context:
        prompt += f"\n\nAdditional context from the user: {gen_request.context}"
    
    system_message = f"""You are an expert medical research writer specializing in IRB protocols and grant applications. 
You have extensive experience writing successful NIH, NSF, and foundation grant applications, as well as IRB protocols that receive expedited approval.

{cred_context}

{doc_context}

Write in a professional, academic style appropriate for peer review. Be specific, clear, and thorough.
Format the output in clean paragraphs suitable for a formal document."""
    
    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"gen_{uuid.uuid4().hex[:8]}",
            system_message=system_message
        ).with_model("openai", "gpt-5.2")
        
        user_message = UserMessage(text=prompt)
        response = await chat.send_message(user_message)
        
        return {"content": response, "section": gen_request.section}
    except Exception as e:
        logger.error(f"AI generation error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"AI generation failed: {str(e)}")


# ==================== DOCUMENT EXPORT ROUTES ====================

@api_router.get("/export/irb/{protocol_id}/docx")
async def export_irb_docx(protocol_id: str, request: Request):
    """Export IRB protocol as Word document"""
    user = await get_current_user(request)
    
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    )
    
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    credentials = await db.credentials.find_one(
        {"user_id": user["user_id"]},
        {"_id": 0}
    )
    
    # Create Word document
    doc = Document()
    
    # Title
    title = doc.add_heading(protocol.get('title', 'IRB Protocol'), 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Protocol info
    doc.add_paragraph(f"Protocol ID: {protocol_id}")
    doc.add_paragraph(f"Study Type: {protocol.get('study_type', 'N/A').replace('_', ' ').title()}")
    doc.add_paragraph(f"Status: {protocol.get('status', 'Draft').title()}")
    doc.add_paragraph(f"Version: {protocol.get('current_version', 1)}")
    
    if credentials:
        doc.add_paragraph(f"Principal Investigator: {credentials.get('npi_provider_name') or credentials.get('position_title', '')} at {credentials.get('institution', '')}")
        doc.add_paragraph(f"Department: {credentials.get('department', '')}")
        doc.add_paragraph(f"NPI: {credentials.get('npi_number', '')} {'(Verified)' if credentials.get('npi_verified') else ''}")
    
    doc.add_paragraph("")
    
    # Sections
    sections = [
        ("1. Background and Rationale", "background"),
        ("2. Objectives and Hypotheses", "objectives"),
        ("3. Study Design", "study_design"),
        ("4. Methodology", "methodology"),
        ("5. Participant Eligibility", "participant_eligibility"),
        ("6. Recruitment and Retention", "recruitment"),
        ("7. Risks and Benefits", "risks_benefits"),
        ("8. Data Management", "data_management"),
        ("9. Safety Monitoring", "safety_monitoring")
    ]
    
    for heading, key in sections:
        doc.add_heading(heading, level=1)
        content = protocol.get(key) or "[Section not yet completed]"
        doc.add_paragraph(content)
    
    # Save to buffer
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    filename = f"IRB_Protocol_{protocol_id}.docx"
    
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@api_router.get("/export/irb/{protocol_id}/pdf")
async def export_irb_pdf(protocol_id: str, request: Request):
    """Export IRB protocol as PDF"""
    user = await get_current_user(request)
    
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    )
    
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    credentials = await db.credentials.find_one(
        {"user_id": user["user_id"]},
        {"_id": 0}
    )
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=72)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        alignment=1,
        spaceAfter=30
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=20,
        spaceAfter=10
    )
    
    story = []
    
    # Title
    story.append(Paragraph(protocol.get('title', 'IRB Protocol'), title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Protocol info
    story.append(Paragraph(f"Protocol ID: {protocol_id}", styles['Normal']))
    story.append(Paragraph(f"Study Type: {protocol.get('study_type', 'N/A').replace('_', ' ').title()}", styles['Normal']))
    story.append(Paragraph(f"Status: {protocol.get('status', 'Draft').title()}", styles['Normal']))
    story.append(Paragraph(f"Version: {protocol.get('current_version', 1)}", styles['Normal']))
    
    if credentials:
        story.append(Paragraph(f"Principal Investigator: {credentials.get('npi_provider_name') or credentials.get('position_title', '')} at {credentials.get('institution', '')}", styles['Normal']))
        story.append(Paragraph(f"Department: {credentials.get('department', '')}", styles['Normal']))
    
    story.append(Spacer(1, 0.3*inch))
    
    # Sections
    sections = [
        ("1. Background and Rationale", "background"),
        ("2. Objectives and Hypotheses", "objectives"),
        ("3. Study Design", "study_design"),
        ("4. Methodology", "methodology"),
        ("5. Participant Eligibility", "participant_eligibility"),
        ("6. Recruitment and Retention", "recruitment"),
        ("7. Risks and Benefits", "risks_benefits"),
        ("8. Data Management", "data_management"),
        ("9. Safety Monitoring", "safety_monitoring")
    ]
    
    for heading, key in sections:
        story.append(Paragraph(heading, heading_style))
        content = protocol.get(key) or "[Section not yet completed]"
        content = content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        story.append(Paragraph(content, styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    
    filename = f"IRB_Protocol_{protocol_id}.pdf"
    
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@api_router.get("/export/grant/{grant_id}/docx")
async def export_grant_docx(grant_id: str, request: Request):
    """Export grant application as Word document"""
    user = await get_current_user(request)
    
    grant = await db.grants.find_one(
        {"grant_id": grant_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    )
    
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    credentials = await db.credentials.find_one(
        {"user_id": user["user_id"]},
        {"_id": 0}
    )
    
    grant_type_names = {
        "nih_r01": "NIH R01 Research Project Grant",
        "nih_r21": "NIH R21 Exploratory Grant",
        "nih_k": "NIH K Career Development Award",
        "nsf": "NSF Research Grant",
        "foundation": "Foundation Grant",
        "custom": "Custom/Institutional Grant"
    }
    
    # Create Word document
    doc = Document()
    
    # Title
    title = doc.add_heading(grant.get('title', 'Grant Application'), 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Grant info
    doc.add_paragraph(f"Grant Type: {grant_type_names.get(grant.get('grant_type'), grant.get('grant_type'))}")
    doc.add_paragraph(f"Status: {grant.get('status', 'Draft').title()}")
    doc.add_paragraph(f"Version: {grant.get('current_version', 1)}")
    
    if credentials:
        doc.add_paragraph(f"Principal Investigator: {credentials.get('npi_provider_name') or credentials.get('position_title', '')} at {credentials.get('institution', '')}")
        doc.add_paragraph(f"Department: {credentials.get('department', '')}")
    
    doc.add_paragraph("")
    
    # Sections
    sections = [
        ("Specific Aims", "specific_aims"),
        ("Significance", "significance"),
        ("Innovation", "innovation"),
        ("Approach", "approach"),
        ("Timeline", "timeline"),
        ("Budget Justification", "budget_justification"),
        ("Preliminary Data", "preliminary_data")
    ]
    
    for heading, key in sections:
        doc.add_heading(heading, level=1)
        content = grant.get(key) or "[Section not yet completed]"
        doc.add_paragraph(content)
    
    # Save to buffer
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    
    filename = f"Grant_{grant_id}.docx"
    
    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@api_router.get("/export/grant/{grant_id}/pdf")
async def export_grant_pdf(grant_id: str, request: Request):
    """Export grant application as PDF"""
    user = await get_current_user(request)
    
    grant = await db.grants.find_one(
        {"grant_id": grant_id, "$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    )
    
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    credentials = await db.credentials.find_one(
        {"user_id": user["user_id"]},
        {"_id": 0}
    )
    
    grant_type_names = {
        "nih_r01": "NIH R01 Research Project Grant",
        "nih_r21": "NIH R21 Exploratory Grant",
        "nih_k": "NIH K Career Development Award",
        "nsf": "NSF Research Grant",
        "foundation": "Foundation Grant",
        "custom": "Custom/Institutional Grant"
    }
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           rightMargin=72, leftMargin=72,
                           topMargin=72, bottomMargin=72)
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        alignment=1,
        spaceAfter=30
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=14,
        spaceBefore=20,
        spaceAfter=10
    )
    
    story = []
    
    # Title
    story.append(Paragraph(grant.get('title', 'Grant Application'), title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Grant info
    story.append(Paragraph(f"Grant Type: {grant_type_names.get(grant.get('grant_type'), grant.get('grant_type'))}", styles['Normal']))
    story.append(Paragraph(f"Status: {grant.get('status', 'Draft').title()}", styles['Normal']))
    story.append(Paragraph(f"Version: {grant.get('current_version', 1)}", styles['Normal']))
    
    if credentials:
        story.append(Paragraph(f"Principal Investigator: {credentials.get('npi_provider_name') or credentials.get('position_title', '')} at {credentials.get('institution', '')}", styles['Normal']))
    
    story.append(Spacer(1, 0.3*inch))
    
    # Sections
    sections = [
        ("Specific Aims", "specific_aims"),
        ("Significance", "significance"),
        ("Innovation", "innovation"),
        ("Approach", "approach"),
        ("Timeline", "timeline"),
        ("Budget Justification", "budget_justification"),
        ("Preliminary Data", "preliminary_data")
    ]
    
    for heading, key in sections:
        story.append(Paragraph(heading, heading_style))
        content = grant.get(key) or "[Section not yet completed]"
        content = content.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        story.append(Paragraph(content, styles['Normal']))
    
    doc.build(story)
    buffer.seek(0)
    
    filename = f"Grant_{grant_id}.pdf"
    
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ==================== DASHBOARD STATS ====================

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(request: Request):
    """Get dashboard statistics"""
    user = await get_current_user(request)
    
    irb_count = await db.irb_protocols.count_documents({"$or": [
        {"user_id": user["user_id"]},
        {"collaborators.user_id": user["user_id"]}
    ]})
    grant_count = await db.grants.count_documents({"$or": [
        {"user_id": user["user_id"]},
        {"collaborators.user_id": user["user_id"]}
    ]})
    custom_grant_count = await db.custom_grants.count_documents({"user_id": user["user_id"]})
    
    # Get recent documents
    recent_irb = await db.irb_protocols.find(
        {"$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    ).sort("updated_at", -1).limit(3).to_list(3)
    
    recent_grants = await db.grants.find(
        {"$or": [
            {"user_id": user["user_id"]},
            {"collaborators.user_id": user["user_id"]}
        ]},
        {"_id": 0}
    ).sort("updated_at", -1).limit(3).to_list(3)
    
    return {
        "irb_count": irb_count,
        "grant_count": grant_count,
        "custom_grant_count": custom_grant_count,
        "recent_irb": recent_irb,
        "recent_grants": recent_grants
    }


# Include router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
