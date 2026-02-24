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
import json

# Document generation imports
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

# AI imports
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

EMERGENT_LLM_KEY = os.environ.get('EMERGENT_LLM_KEY')
NPPES_API_URL = "https://npiregistry.cms.hhs.gov/api/"

app = FastAPI(title="GrantPilot - Evidence-Based IRB & Grant Applications")
api_router = APIRouter(prefix="/api")

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


# ==================== TEMPLATE LIBRARY ====================

IRB_TEMPLATES = [
    {
        "template_id": "nih_clinical_trial",
        "name": "NIH Clinical Trial Protocol",
        "source": "NIH IRBO",
        "category": "clinical_trial",
        "description": "Standard NIH template for Phase 2/3 clinical trials requiring IND/IDE",
        "sections": {
            "background": "This section should describe the scientific rationale for the study, including:\n\n1. **Disease/Condition Background**: Describe the disease, condition, or public health problem being studied. Include epidemiology, current understanding, and unmet medical needs.\n\n2. **Literature Review**: Summarize relevant published studies that support the study rationale. Include preclinical data if applicable.\n\n3. **Investigational Product**: Describe the drug, device, or intervention being studied, including mechanism of action and prior human experience.\n\n4. **Study Rationale**: Explain why this study is needed and how it will advance the field.",
            "objectives": "**Primary Objective:**\nState the main research question this study aims to answer.\n\n**Secondary Objectives:**\n1. [Secondary objective 1]\n2. [Secondary objective 2]\n\n**Exploratory Objectives (if applicable):**\n1. [Exploratory objective]\n\n**Primary Hypothesis:**\nState the primary hypothesis being tested.\n\n**Secondary Hypotheses:**\n1. [Secondary hypothesis 1]",
            "study_design": "**Study Type:** [Interventional/Observational]\n**Phase:** [1/2/3/4]\n**Design:** [Randomized/Non-randomized], [Controlled/Uncontrolled], [Blinded/Open-label]\n**Arms:** [Number of treatment arms]\n**Duration:** [Study duration]\n**Sample Size:** [Target enrollment]\n\n**Study Schema:**\n[Insert study flow diagram or describe the study timeline]",
            "methodology": "**Study Procedures:**\n\n1. **Screening Visit (Day -28 to -1)**\n   - Informed consent\n   - Medical history and physical examination\n   - Laboratory assessments\n   - Eligibility confirmation\n\n2. **Baseline/Randomization Visit (Day 1)**\n   - Randomization\n   - Study drug administration\n   - Baseline assessments\n\n3. **Treatment Period**\n   - [Describe treatment schedule]\n\n4. **Follow-up Visits**\n   - [Describe follow-up schedule]",
            "participant_eligibility": "**Inclusion Criteria:**\n1. Age ≥18 years\n2. Diagnosis of [condition] confirmed by [method]\n3. [Additional inclusion criteria]\n4. Ability to provide informed consent\n\n**Exclusion Criteria:**\n1. Known hypersensitivity to study drug or components\n2. Pregnant or breastfeeding women\n3. [Additional exclusion criteria]\n4. Participation in another clinical trial within 30 days",
            "recruitment": "**Recruitment Methods:**\n- Referrals from participating clinicians\n- Medical record review\n- Advertisements (IRB-approved)\n- Community outreach\n\n**Recruitment Sites:**\n[List participating sites]\n\n**Retention Strategies:**\n- Regular participant contact\n- Transportation assistance\n- Flexible scheduling",
            "risks_benefits": "**Potential Risks:**\n\n1. **Risks related to study drug:**\n   - [List known side effects with frequencies]\n\n2. **Risks related to procedures:**\n   - Blood draws: bruising, infection, discomfort\n   - [Other procedure risks]\n\n**Risk Minimization:**\n- Regular safety monitoring\n- Stopping rules for adverse events\n- Data Safety Monitoring Board oversight\n\n**Potential Benefits:**\n- [Direct benefits to participants, if any]\n- [Benefits to society/scientific knowledge]",
            "data_management": "**Data Collection:**\n- Electronic data capture (EDC) system\n- Source document verification\n\n**Data Security:**\n- HIPAA compliance\n- Encrypted storage\n- Role-based access controls\n\n**Statistical Analysis:**\n- Primary endpoint: [Analysis method]\n- Secondary endpoints: [Analysis methods]\n- Interim analyses: [If planned]",
            "safety_monitoring": "**Adverse Event Reporting:**\n- All AEs documented within 24 hours\n- SAEs reported to sponsor within 24 hours\n- DSMB reviews safety data [frequency]\n\n**Stopping Rules:**\n1. [Define stopping criteria]\n\n**Data Safety Monitoring Board:**\n- Independent DSMB will review safety data quarterly\n- DSMB charter defines roles and responsibilities"
        }
    },
    {
        "template_id": "stanford_behavioral",
        "name": "Stanford Behavioral Research Protocol",
        "source": "Stanford IRB",
        "category": "behavioral",
        "description": "Template for social and behavioral science research studies",
        "sections": {
            "background": "**Purpose of Research:**\nDescribe in lay language what you hope to discover or learn from this research. What are your research questions?\n\n**Background and Rationale:**\nProvide context for why this research is important. What gap in knowledge does it address? Cite relevant literature.\n\n**Significance:**\nExplain how this research will contribute to the field and potentially benefit participants or society.",
            "objectives": "**Research Questions:**\n1. [Primary research question]\n2. [Secondary research questions]\n\n**Study Aims:**\nAim 1: [Description]\nAim 2: [Description]\n\n**Hypotheses (if applicable):**\nH1: [Hypothesis]\nH2: [Hypothesis]",
            "study_design": "**Study Design:** [Survey/Interview/Experimental/Observational]\n**Duration:** [Total study duration]\n**Number of Sessions:** [If applicable]\n**Session Duration:** [If applicable]\n\n**Study Procedures Overview:**\nProvide a brief overview of what participation entails from the participant's perspective.",
            "methodology": "**Procedures:**\n\n1. **Recruitment:** [How will participants be contacted?]\n\n2. **Consent Process:** [Where, when, and how will consent be obtained?]\n\n3. **Data Collection:**\n   - [Describe each data collection method]\n   - [Surveys, interviews, observations, etc.]\n\n4. **Debriefing (if applicable):**\n   - [Describe debriefing procedures]",
            "participant_eligibility": "**Target Population:**\n[Describe your target population]\n\n**Inclusion Criteria:**\n1. [Criterion 1]\n2. [Criterion 2]\n\n**Exclusion Criteria:**\n1. [Criterion 1]\n2. [Criterion 2]\n\n**Sample Size:**\nTarget: [N participants]\nJustification: [Power analysis or rationale]",
            "recruitment": "**Recruitment Methods:**\n- [Method 1: e.g., Flyers, email, social media]\n- [Method 2]\n\n**Recruitment Materials:**\nAll materials attached for IRB review.\n\n**Compensation:**\n[Amount and form of compensation, if any]\n[Prorated compensation plan for early withdrawal]",
            "risks_benefits": "**Risks:**\n\n*Minimal Risk:* This study involves no more than minimal risk.\n\n*Potential Risks:*\n- Psychological: [e.g., discomfort answering sensitive questions]\n- Privacy: [e.g., risk of data breach]\n- Time: [Participant burden]\n\n*Risk Mitigation:*\n- [How risks will be minimized]\n\n**Benefits:**\n- Direct benefits: [If any]\n- Indirect benefits: [e.g., contribution to knowledge]",
            "data_management": "**Data Collection Tools:**\n- [Qualtrics, REDCap, etc.]\n\n**Identifiers:**\n- [ ] Fully anonymous\n- [ ] Coded/de-identified\n- [ ] Identifiable\n\n**Data Storage:**\n- [Where will data be stored?]\n- [Encryption and access controls]\n\n**Data Retention:**\n- [How long will data be kept?]\n- [Destruction procedures]",
            "safety_monitoring": "**Participant Safety:**\n- [Procedures for participant distress]\n- [Referral resources if needed]\n\n**Data Monitoring:**\n- [Who will have access to data?]\n- [How will data integrity be ensured?]\n\n**Adverse Event Procedures:**\n- [Reporting procedures for any adverse events]"
        }
    },
    {
        "template_id": "harvard_observational",
        "name": "Harvard Observational Study Protocol",
        "source": "Harvard CUHS",
        "category": "observational",
        "description": "Template for observational and epidemiological studies",
        "sections": {
            "background": "**Study Rationale:**\nProvide scientific background and rationale for the study. Include:\n- Current state of knowledge\n- Gap this study addresses\n- Preliminary data (if any)\n- Relevant citations",
            "objectives": "**Primary Objective:**\n[State the main objective]\n\n**Secondary Objectives:**\n1. [Objective]\n2. [Objective]\n\n**Primary Outcome:**\n[Define primary outcome measure]\n\n**Secondary Outcomes:**\n1. [Outcome]\n2. [Outcome]",
            "study_design": "**Design:** Observational [Cohort/Case-control/Cross-sectional]\n**Setting:** [Single-center/Multi-center]\n**Duration:** [Study period]\n\n**Data Sources:**\n- [List data sources: medical records, registries, surveys, etc.]",
            "methodology": "**Study Population:**\n[Define the study population]\n\n**Data Collection:**\n- [Methods for data abstraction]\n- [Variables to be collected]\n- [Timeline for data collection]\n\n**Quality Control:**\n- [Data validation procedures]\n- [Training for data abstractors]",
            "participant_eligibility": "**Inclusion Criteria:**\n1. [Criterion]\n2. [Criterion]\n\n**Exclusion Criteria:**\n1. [Criterion]\n2. [Criterion]\n\n**Sample Size Calculation:**\n[Provide power analysis or sample size justification]",
            "recruitment": "**Participant Identification:**\n[How will eligible participants be identified?]\n\n**Consent Requirements:**\n- [ ] Full informed consent required\n- [ ] Waiver of consent requested (provide justification)\n- [ ] Waiver of documentation of consent requested",
            "risks_benefits": "**Risks:**\nThis observational study involves [minimal/no] risk to participants.\n\nPotential risks include:\n- Privacy/confidentiality breach\n- [Other risks]\n\n**Benefits:**\n- No direct benefit to participants anticipated\n- Societal benefit: [Describe]",
            "data_management": "**Data Sources:**\n- [Electronic health records]\n- [Administrative databases]\n- [Other sources]\n\n**Data Security:**\n- PHI handling procedures\n- Data use agreements\n- De-identification methods\n\n**Statistical Analysis Plan:**\n[Brief overview of planned analyses]",
            "safety_monitoring": "**Privacy Protections:**\n- [Describe safeguards for participant privacy]\n- [HIPAA compliance measures]\n\n**Data Access:**\n- [Who will have access?]\n- [Access controls in place]"
        }
    }
]

GRANT_TEMPLATES = [
    {
        "template_id": "nih_r01",
        "name": "NIH R01 Research Project Grant",
        "source": "NIH",
        "category": "nih",
        "description": "Standard NIH R01 template for major research projects (up to $500K/year)",
        "sections": {
            "specific_aims": "**SPECIFIC AIMS**\n\n[Opening paragraph: Set the stage with 2-3 sentences about the problem, its significance, and the gap in knowledge.]\n\n[Middle paragraph: Introduce your approach and explain why you are uniquely positioned to address this problem. Summarize your preliminary data.]\n\n**Aim 1: [Title]**\n[Working hypothesis:] We hypothesize that...\n[Approach:] We will...\n[Expected outcomes:] We expect to...\n\n**Aim 2: [Title]**\n[Working hypothesis:] We hypothesize that...\n[Approach:] We will...\n[Expected outcomes:] We expect to...\n\n**Aim 3: [Title]** (optional)\n[Working hypothesis:] We hypothesize that...\n[Approach:] We will...\n[Expected outcomes:] We expect to...\n\n[Closing paragraph: Summarize the expected impact of achieving these aims.]",
            "significance": "**SIGNIFICANCE**\n\n**The Problem:**\n[Describe the health problem or research gap. Use statistics and citations to demonstrate importance.]\n\n**Current State of Knowledge:**\n[Review relevant literature. What is known? What remains unknown?]\n\n**Critical Barrier:**\n[Identify the specific barrier to progress that your research addresses.]\n\n**Impact:**\n[Explain how your research will advance the field. What will be possible after this work is completed that is not possible now?]\n\n[Address how your work relates to the NIH mission and fits within the strategic priorities of the funding institute.]",
            "innovation": "**INNOVATION**\n\n**Novel Approach:**\n[Describe what is innovative about your approach. How does it differ from existing methods?]\n\n**Technical Innovation:**\n[Describe any new techniques, methods, or technologies you will develop or apply.]\n\n**Conceptual Innovation:**\n[Describe any new theoretical frameworks or paradigm shifts your work represents.]\n\n**Comparison to Existing Approaches:**\n[Contrast your approach with current standards. Why is your approach better?]",
            "approach": "**APPROACH**\n\n**Overview:**\n[Provide a brief overview of the experimental strategy and how the aims fit together.]\n\n**Aim 1: [Title]**\n\n*Rationale:* [Why is this aim important?]\n\n*Preliminary Data:* [Present supporting data with figure references]\n\n*Experimental Design:*\n- [Method 1]: [Detailed description]\n- [Method 2]: [Detailed description]\n\n*Expected Outcomes:* [What results do you anticipate?]\n\n*Potential Problems and Alternative Approaches:* [Identify possible challenges and how you will address them]\n\n**Aim 2: [Title]**\n[Same structure as Aim 1]\n\n**Aim 3: [Title]** (if applicable)\n[Same structure as Aim 1]\n\n**Timeline:**\n[Provide a timeline showing when each aim will be completed]\n\n**Rigor and Reproducibility:**\n[Describe your approach to ensuring scientific rigor]",
            "timeline": "**PROJECT TIMELINE**\n\nYear 1:\n- Q1-Q2: [Activities]\n- Q3-Q4: [Activities]\n\nYear 2:\n- Q1-Q2: [Activities]\n- Q3-Q4: [Activities]\n\nYear 3:\n- Q1-Q2: [Activities]\n- Q3-Q4: [Activities]\n\nYear 4:\n- Q1-Q2: [Activities]\n- Q3-Q4: [Activities]\n\nYear 5:\n- Q1-Q2: [Activities]\n- Q3-Q4: [Activities, manuscript preparation, dissemination]",
            "budget_justification": "**BUDGET JUSTIFICATION**\n\n**Personnel:**\n- PI ([X]% effort): [Role and responsibilities]\n- Co-I ([X]% effort): [Role and responsibilities]\n- Postdoctoral Fellow (100% effort): [Role and responsibilities]\n- Research Technician (100% effort): [Role and responsibilities]\n\n**Equipment:**\n- [Equipment item]: [Cost] - [Justification]\n\n**Supplies:**\n- [Category]: [Annual cost] - [Justification]\n\n**Other Expenses:**\n- [Travel]: [Cost] - [Conferences for dissemination]\n- [Publication costs]: [Estimated cost]\n- [Participant costs]: [If applicable]\n\n**Consortium/Subcontract Costs:** (if applicable)\n- [Institution]: [Cost] - [Role]",
            "preliminary_data": "**PRELIMINARY DATA**\n\n[This section demonstrates feasibility and your team's capability to complete the proposed work.]\n\n**[Figure 1 Title]**\n[Description of preliminary data and its significance to the proposed research]\n\n**[Figure 2 Title]**\n[Description of preliminary data]\n\n**Published Work:**\n[Cite your relevant publications that support this proposal]\n\n**Expertise:**\n[Describe your team's expertise and track record relevant to this project]"
        }
    },
    {
        "template_id": "nih_r21",
        "name": "NIH R21 Exploratory/Developmental Grant",
        "source": "NIH",
        "category": "nih",
        "description": "Template for exploratory research, high-risk/high-reward projects (up to $275K over 2 years)",
        "sections": {
            "specific_aims": "**SPECIFIC AIMS** (1 page)\n\n[R21 applications should focus on exploratory, developmental, or high-risk/high-reward research.]\n\n[Opening: Establish the significance and knowledge gap in 2-3 sentences.]\n\n[Describe your innovative approach and why preliminary data may be limited.]\n\n**Aim 1: [Title]**\n[Brief description of approach and expected outcomes]\n\n**Aim 2: [Title]**\n[Brief description of approach and expected outcomes]\n\n[Note: R21s typically have 1-2 aims. Feasibility within 2 years is critical.]",
            "significance": "**SIGNIFICANCE**\n\n[Focus on the potential impact if the exploratory work is successful.]\n\n**Unmet Need:**\n[Describe the problem and why current solutions are inadequate.]\n\n**Potential for High Impact:**\n[Explain the transformative potential if aims are achieved.]\n\n**Fit with R21 Mechanism:**\n[Explain why this is appropriate for R21 (exploratory, developmental, or high-risk).]",
            "innovation": "**INNOVATION**\n\n[Emphasize the novel aspects that make this exploratory research valuable.]\n\n**Novel Concept/Approach:**\n[What new ideas are being tested?]\n\n**Why Exploratory Research is Needed:**\n[Explain why traditional approaches have not addressed this problem.]",
            "approach": "**APPROACH** (6 pages maximum for R21)\n\n**Overall Strategy:**\n[Brief overview of the experimental plan]\n\n**Aim 1: [Title]**\n*Rationale:*\n*Methods:*\n*Expected Outcomes:*\n*Potential Pitfalls:*\n\n**Aim 2: [Title]**\n*Rationale:*\n*Methods:*\n*Expected Outcomes:*\n*Potential Pitfalls:*\n\n**Future Directions:**\n[How will successful completion lead to an R01 or larger project?]",
            "timeline": "**TIMELINE** (2-year project)\n\nYear 1:\n- Months 1-6: [Activities for Aim 1]\n- Months 7-12: [Continue Aim 1, begin Aim 2]\n\nYear 2:\n- Months 13-18: [Complete Aim 2]\n- Months 19-24: [Analysis, manuscript preparation, R01 submission]",
            "budget_justification": "**BUDGET JUSTIFICATION**\n\n[R21 budget limited to $275,000 direct costs over 2 years, typically $125,000-150,000 per year]\n\n**Personnel:**\n- PI ([X]% effort): [Role]\n- [Other personnel]\n\n**Supplies:**\n- [Itemized supplies with justification]\n\n**Other:**\n- [Other costs with justification]",
            "preliminary_data": "**PRELIMINARY DATA** (optional for R21)\n\n[Note: Preliminary data is not required for R21 but can strengthen feasibility.]\n\n[Present any relevant preliminary findings or pilot data if available.]\n\n[If no preliminary data, emphasize the expertise and track record of the research team.]"
        }
    },
    {
        "template_id": "nsf_research",
        "name": "NSF Research Grant",
        "source": "NSF",
        "category": "nsf",
        "description": "National Science Foundation research grant template",
        "sections": {
            "specific_aims": "**PROJECT SUMMARY** (1 page)\n\n**Overview:**\n[Describe the project goals and methods in non-technical terms.]\n\n**Intellectual Merit:**\n[How does this project advance knowledge?]\n\n**Broader Impacts:**\n[How will this benefit society? Include education, outreach, diversity plans.]",
            "significance": "**INTRODUCTION AND BACKGROUND**\n\n**Research Context:**\n[Establish the scientific context and importance of the research questions.]\n\n**Literature Review:**\n[Comprehensive review of relevant prior work.]\n\n**Research Gap:**\n[Identify what is not known and why it matters.]",
            "innovation": "**INTELLECTUAL MERIT**\n\n**Scientific Contribution:**\n[How will this advance the field?]\n\n**Novel Methods:**\n[Describe innovative approaches.]\n\n**Transformative Potential:**\n[Could this change how researchers think about the problem?]",
            "approach": "**RESEARCH PLAN**\n\n**Objective 1: [Title]**\n- Rationale\n- Methods\n- Expected outcomes\n- Timeline\n\n**Objective 2: [Title]**\n- Rationale\n- Methods\n- Expected outcomes\n- Timeline\n\n**Objective 3: [Title]**\n- Rationale\n- Methods\n- Expected outcomes\n- Timeline",
            "timeline": "**PROJECT TIMELINE**\n\n[NSF grants typically 3-5 years]\n\nYear 1: [Major activities]\nYear 2: [Major activities]\nYear 3: [Major activities]",
            "budget_justification": "**BUDGET JUSTIFICATION**\n\n**Senior Personnel:**\n[PI and Co-PI effort and roles]\n\n**Other Personnel:**\n[Graduate students, postdocs, technicians]\n\n**Equipment:**\n[Items >$5,000]\n\n**Travel:**\n[Domestic and international travel for research and dissemination]\n\n**Other Direct Costs:**\n[Materials, supplies, publication costs, etc.]",
            "preliminary_data": "**RESULTS FROM PRIOR NSF SUPPORT** (if applicable)\n\n[For PIs with prior NSF funding, summarize outcomes.]\n\n**PRELIMINARY DATA**\n\n[Present pilot data supporting feasibility.]"
        }
    }
]


# ==================== MODELS ====================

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
    document_type: str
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
    role: str
    added_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class EvidenceSource(BaseModel):
    title: str
    authors: Optional[str] = None
    journal: Optional[str] = None
    year: Optional[str] = None
    pmid: Optional[str] = None
    doi: Optional[str] = None
    abstract: Optional[str] = None
    relevance_score: Optional[float] = None


class EvidenceSearchResult(BaseModel):
    query: str
    sources: List[EvidenceSource]
    summary: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="ignore")
    message_id: str = Field(default_factory=lambda: f"msg_{uuid.uuid4().hex[:12]}")
    document_type: str
    document_id: str
    user_id: str
    role: str  # user or assistant
    content: str
    evidence_refs: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class IRBProtocol(BaseModel):
    model_config = ConfigDict(extra="ignore")
    protocol_id: str = Field(default_factory=lambda: f"irb_{uuid.uuid4().hex[:12]}")
    user_id: str
    title: str
    status: str = "draft"
    study_type: str
    template_id: Optional[str] = None
    current_version: int = 1
    collaborators: List[Collaborator] = Field(default_factory=list)
    evidence_cache: List[Dict] = Field(default_factory=list)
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
    template_id: Optional[str] = None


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
    grant_type: str
    status: str = "draft"
    template_id: Optional[str] = None
    custom_grant_id: Optional[str] = None
    current_version: int = 1
    collaborators: List[Collaborator] = Field(default_factory=list)
    evidence_cache: List[Dict] = Field(default_factory=list)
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
    template_id: Optional[str] = None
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


class EvidenceSearchRequest(BaseModel):
    query: str
    document_type: Optional[str] = None
    document_id: Optional[str] = None
    max_results: int = 10


class ChatRequest(BaseModel):
    document_type: str
    document_id: str
    message: str
    context_section: Optional[str] = None


class AIGenerationRequest(BaseModel):
    document_type: str
    document_id: str
    section: str
    context: Optional[Dict[str, Any]] = None
    use_evidence: bool = True


class AddCollaboratorRequest(BaseModel):
    email: str
    role: str = "editor"


# ==================== AUTH HELPERS ====================

async def get_current_user(request: Request) -> dict:
    session_token = request.cookies.get("session_token")
    if not session_token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            session_token = auth_header.split(" ")[1]
    if not session_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    session_doc = await db.user_sessions.find_one({"session_token": session_token}, {"_id": 0})
    if not session_doc:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    expires_at = session_doc.get("expires_at")
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=401, detail="Session expired")
    
    user_doc = await db.users.find_one({"user_id": session_doc["user_id"]}, {"_id": 0})
    if not user_doc:
        raise HTTPException(status_code=401, detail="User not found")
    return user_doc


async def save_version(document_type: str, document_id: str, user_id: str, content: dict, changes_summary: str = None):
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


# ==================== TEMPLATE ROUTES ====================

@api_router.get("/templates/irb")
async def get_irb_templates(request: Request):
    await get_current_user(request)
    return IRB_TEMPLATES


@api_router.get("/templates/irb/{template_id}")
async def get_irb_template(template_id: str, request: Request):
    await get_current_user(request)
    for template in IRB_TEMPLATES:
        if template["template_id"] == template_id:
            return template
    raise HTTPException(status_code=404, detail="Template not found")


@api_router.get("/templates/grant")
async def get_grant_templates(request: Request):
    await get_current_user(request)
    return GRANT_TEMPLATES


@api_router.get("/templates/grant/{template_id}")
async def get_grant_template(template_id: str, request: Request):
    await get_current_user(request)
    for template in GRANT_TEMPLATES:
        if template["template_id"] == template_id:
            return template
    raise HTTPException(status_code=404, detail="Template not found")


# ==================== EVIDENCE SEARCH (OpenEvidence-style) ====================

@api_router.post("/evidence/search")
async def search_evidence(search_req: EvidenceSearchRequest, request: Request):
    """Search for medical evidence using AI to synthesize published research"""
    user = await get_current_user(request)
    
    system_message = """You are a medical research assistant that helps find and synthesize evidence from published literature. 
When given a research query, provide:
1. A list of 5-10 relevant published studies with titles, authors, journals, years, and PMIDs when available
2. A synthesis of the evidence addressing the query

Format your response as JSON with this structure:
{
    "sources": [
        {
            "title": "Study title",
            "authors": "Author names",
            "journal": "Journal name",
            "year": "Publication year",
            "pmid": "PubMed ID if known",
            "abstract": "Brief summary of findings"
        }
    ],
    "summary": "Synthesized summary of the evidence"
}

Focus on peer-reviewed sources, clinical trials, systematic reviews, and guidelines. Always be accurate about what is known vs unknown."""

    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"evidence_{uuid.uuid4().hex[:8]}",
            system_message=system_message
        ).with_model("openai", "gpt-5.2")
        
        prompt = f"Find and synthesize published medical evidence for: {search_req.query}\n\nProvide up to {search_req.max_results} relevant sources."
        response = await chat.send_message(UserMessage(text=prompt))
        
        # Parse response
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                data = json.loads(json_match.group())
                sources = [EvidenceSource(**s) for s in data.get("sources", [])]
                summary = data.get("summary", "")
            else:
                sources = []
                summary = response
        except:
            sources = []
            summary = response
        
        result = EvidenceSearchResult(
            query=search_req.query,
            sources=sources,
            summary=summary
        )
        
        # Cache evidence if document provided
        if search_req.document_type and search_req.document_id:
            cache_entry = {
                "query": search_req.query,
                "summary": summary,
                "source_count": len(sources),
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
            collection = "irb_protocols" if search_req.document_type == "irb" else "grants"
            id_field = "protocol_id" if search_req.document_type == "irb" else "grant_id"
            await db[collection].update_one(
                {id_field: search_req.document_id},
                {"$push": {"evidence_cache": cache_entry}}
            )
        
        return result
        
    except Exception as e:
        logger.error(f"Evidence search error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Evidence search failed: {str(e)}")


# ==================== AI CHAT ====================

@api_router.post("/chat")
async def chat_with_ai(chat_req: ChatRequest, request: Request):
    """Chat with AI research assistant about the document"""
    user = await get_current_user(request)
    
    # Get document context
    doc_context = ""
    if chat_req.document_type == "irb":
        doc = await db.irb_protocols.find_one(
            {"protocol_id": chat_req.document_id},
            {"_id": 0}
        )
        if doc:
            doc_context = f"IRB Protocol: {doc.get('title', 'Untitled')}\nStudy Type: {doc.get('study_type', 'N/A')}"
            if chat_req.context_section and doc.get(chat_req.context_section):
                doc_context += f"\n\nCurrent {chat_req.context_section} section:\n{doc.get(chat_req.context_section)[:2000]}"
    elif chat_req.document_type == "grant":
        doc = await db.grants.find_one(
            {"grant_id": chat_req.document_id},
            {"_id": 0}
        )
        if doc:
            doc_context = f"Grant: {doc.get('title', 'Untitled')}\nGrant Type: {doc.get('grant_type', 'N/A')}"
            if chat_req.context_section and doc.get(chat_req.context_section):
                doc_context += f"\n\nCurrent {chat_req.context_section} section:\n{doc.get(chat_req.context_section)[:2000]}"
    
    # Get chat history
    chat_history = await db.chat_messages.find(
        {"document_type": chat_req.document_type, "document_id": chat_req.document_id}
    ).sort("created_at", -1).limit(10).to_list(10)
    chat_history.reverse()
    
    history_context = ""
    for msg in chat_history:
        role = "User" if msg["role"] == "user" else "Assistant"
        history_context += f"{role}: {msg['content'][:500]}\n\n"
    
    system_message = f"""You are an expert medical research writing assistant helping with IRB protocols and grant applications.
You have access to published medical literature and can help find evidence, suggest improvements, and answer questions about research methodology.

{doc_context}

Previous conversation:
{history_context}

Provide helpful, evidence-based suggestions. When citing evidence, be specific about sources.
If asked to modify content, provide the revised text that can be directly used."""

    try:
        chat = LlmChat(
            api_key=EMERGENT_LLM_KEY,
            session_id=f"chat_{uuid.uuid4().hex[:8]}",
            system_message=system_message
        ).with_model("openai", "gpt-5.2")
        
        response = await chat.send_message(UserMessage(text=chat_req.message))
        
        # Save messages to DB
        user_msg = {
            "message_id": f"msg_{uuid.uuid4().hex[:12]}",
            "document_type": chat_req.document_type,
            "document_id": chat_req.document_id,
            "user_id": user["user_id"],
            "role": "user",
            "content": chat_req.message,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        assistant_msg = {
            "message_id": f"msg_{uuid.uuid4().hex[:12]}",
            "document_type": chat_req.document_type,
            "document_id": chat_req.document_id,
            "user_id": user["user_id"],
            "role": "assistant",
            "content": response,
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        await db.chat_messages.insert_many([user_msg, assistant_msg])
        
        return {"response": response, "message_id": assistant_msg["message_id"]}
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@api_router.get("/chat/{document_type}/{document_id}")
async def get_chat_history(document_type: str, document_id: str, request: Request):
    """Get chat history for a document"""
    user = await get_current_user(request)
    
    messages = await db.chat_messages.find(
        {"document_type": document_type, "document_id": document_id},
        {"_id": 0}
    ).sort("created_at", 1).to_list(100)
    
    return messages


# ==================== AUTH ROUTES ====================

@api_router.post("/auth/session")
async def exchange_session(request: Request, response: Response):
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
            {"$set": {"name": data.get("name"), "picture": data.get("picture"), "updated_at": datetime.now(timezone.utc).isoformat()}}
        )
    else:
        await db.users.insert_one({
            "user_id": user_id, "email": data["email"], "name": data.get("name", ""),
            "picture": data.get("picture", ""), "created_at": datetime.now(timezone.utc).isoformat()
        })
    
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    await db.user_sessions.insert_one({
        "user_id": user_id, "session_token": session_token,
        "expires_at": expires_at.isoformat(), "created_at": datetime.now(timezone.utc).isoformat()
    })
    
    response.set_cookie(key="session_token", value=session_token, httponly=True, secure=True, samesite="none", path="/", max_age=7*24*60*60)
    user_doc = await db.users.find_one({"user_id": user_id}, {"_id": 0})
    return user_doc


@api_router.get("/auth/me")
async def get_me(request: Request):
    return await get_current_user(request)


@api_router.post("/auth/logout")
async def logout(request: Request, response: Response):
    session_token = request.cookies.get("session_token")
    if session_token:
        await db.user_sessions.delete_one({"session_token": session_token})
    response.delete_cookie(key="session_token", path="/")
    return {"message": "Logged out"}


# ==================== NPI VALIDATION ====================

@api_router.get("/npi/validate/{npi_number}")
async def validate_npi(npi_number: str, request: Request):
    await get_current_user(request)
    if not npi_number or len(npi_number) != 10 or not npi_number.isdigit():
        return NPIValidationResult(valid=False, npi=npi_number, error="NPI must be exactly 10 digits")
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client_http:
            response = await client_http.get(NPPES_API_URL, params={"number": npi_number, "version": "2.1"})
            if response.status_code != 200:
                return NPIValidationResult(valid=False, npi=npi_number, error="Failed to connect to NPPES")
            
            data = response.json()
            if data.get("result_count", 0) == 0:
                return NPIValidationResult(valid=False, npi=npi_number, error="NPI not found")
            
            result = data["results"][0]
            basic = result.get("basic", {})
            taxonomies = result.get("taxonomies", [])
            addresses = result.get("addresses", [])
            
            provider_name = basic.get("organization_name") or f"{basic.get('first_name', '')} {basic.get('last_name', '')}".strip()
            specialty = taxonomies[0].get("desc", "") if taxonomies else None
            address = f"{addresses[0].get('city', '')}, {addresses[0].get('state', '')}" if addresses else None
            
            return NPIValidationResult(
                valid=True, npi=npi_number, provider_name=provider_name,
                credential=basic.get("credential", ""), specialty=specialty,
                organization=basic.get("organization_name", ""), address=address
            )
    except Exception as e:
        return NPIValidationResult(valid=False, npi=npi_number, error=str(e))


# ==================== CREDENTIALS ====================

@api_router.post("/credentials")
async def create_credentials(cred: CredentialCreate, request: Request):
    user = await get_current_user(request)
    npi_result = await validate_npi(cred.npi_number, request)
    npi_verified = npi_result.valid if hasattr(npi_result, 'valid') else False
    npi_provider_name = npi_result.provider_name if hasattr(npi_result, 'provider_name') else None
    
    existing = await db.credentials.find_one({"user_id": user["user_id"]}, {"_id": 0})
    if existing:
        await db.credentials.update_one(
            {"user_id": user["user_id"]},
            {"$set": {**cred.model_dump(), "npi_verified": npi_verified, "npi_provider_name": npi_provider_name, "updated_at": datetime.now(timezone.utc).isoformat()}}
        )
        return await db.credentials.find_one({"user_id": user["user_id"]}, {"_id": 0})
    
    cred_obj = PhysicianCredentials(user_id=user["user_id"], npi_verified=npi_verified, npi_provider_name=npi_provider_name, **cred.model_dump())
    doc = cred_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    doc["updated_at"] = doc["updated_at"].isoformat()
    await db.credentials.insert_one(doc)
    return await db.credentials.find_one({"credential_id": cred_obj.credential_id}, {"_id": 0})


@api_router.get("/credentials")
async def get_credentials(request: Request):
    user = await get_current_user(request)
    return await db.credentials.find_one({"user_id": user["user_id"]}, {"_id": 0})


# ==================== IRB PROTOCOLS ====================

@api_router.post("/irb-protocols")
async def create_irb_protocol(protocol: IRBProtocolCreate, request: Request):
    user = await get_current_user(request)
    owner = Collaborator(user_id=user["user_id"], email=user["email"], name=user.get("name", ""), role="owner")
    
    # Apply template if specified
    template_content = {}
    if protocol.template_id:
        for t in IRB_TEMPLATES:
            if t["template_id"] == protocol.template_id:
                template_content = t.get("sections", {})
                break
    
    protocol_obj = IRBProtocol(
        user_id=user["user_id"], title=protocol.title, study_type=protocol.study_type,
        template_id=protocol.template_id, collaborators=[owner], **template_content
    )
    
    doc = protocol_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    doc["updated_at"] = doc["updated_at"].isoformat()
    for c in doc["collaborators"]:
        c["added_at"] = c["added_at"].isoformat()
    
    await db.irb_protocols.insert_one(doc)
    await save_version("irb", protocol_obj.protocol_id, user["user_id"], doc, "Initial creation")
    return await db.irb_protocols.find_one({"protocol_id": protocol_obj.protocol_id}, {"_id": 0})


@api_router.get("/irb-protocols")
async def get_irb_protocols(request: Request):
    user = await get_current_user(request)
    return await db.irb_protocols.find(
        {"$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0}
    ).sort("updated_at", -1).to_list(100)


@api_router.get("/irb-protocols/{protocol_id}")
async def get_irb_protocol(protocol_id: str, request: Request):
    user = await get_current_user(request)
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0}
    )
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    return protocol


@api_router.put("/irb-protocols/{protocol_id}")
async def update_irb_protocol(protocol_id: str, update: IRBProtocolUpdate, request: Request):
    user = await get_current_user(request)
    protocol = await db.irb_protocols.find_one(
        {"protocol_id": protocol_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0}
    )
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    update_dict = {k: v for k, v in update.model_dump().items() if v is not None}
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_dict["current_version"] = protocol.get("current_version", 1) + 1
    
    await db.irb_protocols.update_one({"protocol_id": protocol_id}, {"$set": update_dict})
    updated = await db.irb_protocols.find_one({"protocol_id": protocol_id}, {"_id": 0})
    await save_version("irb", protocol_id, user["user_id"], updated, f"Updated by {user.get('name', user['email'])}")
    return updated


@api_router.delete("/irb-protocols/{protocol_id}")
async def delete_irb_protocol(protocol_id: str, request: Request):
    user = await get_current_user(request)
    result = await db.irb_protocols.delete_one({"protocol_id": protocol_id, "user_id": user["user_id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Protocol not found")
    await db.document_versions.delete_many({"document_type": "irb", "document_id": protocol_id})
    await db.chat_messages.delete_many({"document_type": "irb", "document_id": protocol_id})
    return {"message": "Protocol deleted"}


@api_router.get("/irb-protocols/{protocol_id}/versions")
async def get_irb_versions(protocol_id: str, request: Request):
    user = await get_current_user(request)
    protocol = await db.irb_protocols.find_one({"protocol_id": protocol_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]})
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    return await db.document_versions.find({"document_type": "irb", "document_id": protocol_id}, {"_id": 0, "content_snapshot": 0}).sort("version_number", -1).to_list(50)


@api_router.post("/irb-protocols/{protocol_id}/collaborators")
async def add_irb_collaborator(protocol_id: str, collab_req: AddCollaboratorRequest, request: Request):
    user = await get_current_user(request)
    protocol = await db.irb_protocols.find_one({"protocol_id": protocol_id, "user_id": user["user_id"]}, {"_id": 0})
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found or not owner")
    
    collab_user = await db.users.find_one({"email": collab_req.email}, {"_id": 0})
    if not collab_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if any(c.get("email") == collab_req.email for c in protocol.get("collaborators", [])):
        raise HTTPException(status_code=400, detail="User already a collaborator")
    
    new_collab = {"user_id": collab_user["user_id"], "email": collab_user["email"], "name": collab_user.get("name", ""), "role": collab_req.role, "added_at": datetime.now(timezone.utc).isoformat()}
    await db.irb_protocols.update_one({"protocol_id": protocol_id}, {"$push": {"collaborators": new_collab}})
    return await db.irb_protocols.find_one({"protocol_id": protocol_id}, {"_id": 0})


@api_router.delete("/irb-protocols/{protocol_id}/collaborators/{collab_user_id}")
async def remove_irb_collaborator(protocol_id: str, collab_user_id: str, request: Request):
    user = await get_current_user(request)
    protocol = await db.irb_protocols.find_one({"protocol_id": protocol_id, "user_id": user["user_id"]}, {"_id": 0})
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found or not owner")
    await db.irb_protocols.update_one({"protocol_id": protocol_id}, {"$pull": {"collaborators": {"user_id": collab_user_id, "role": {"$ne": "owner"}}}})
    return await db.irb_protocols.find_one({"protocol_id": protocol_id}, {"_id": 0})


# ==================== GRANTS ====================

@api_router.post("/grants")
async def create_grant(grant: GrantApplicationCreate, request: Request):
    user = await get_current_user(request)
    owner = Collaborator(user_id=user["user_id"], email=user["email"], name=user.get("name", ""), role="owner")
    
    template_content = {}
    if grant.template_id:
        for t in GRANT_TEMPLATES:
            if t["template_id"] == grant.template_id:
                template_content = t.get("sections", {})
                break
    
    grant_obj = GrantApplication(
        user_id=user["user_id"], title=grant.title, grant_type=grant.grant_type,
        template_id=grant.template_id, custom_grant_id=grant.custom_grant_id,
        collaborators=[owner], **template_content
    )
    
    doc = grant_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    doc["updated_at"] = doc["updated_at"].isoformat()
    for c in doc["collaborators"]:
        c["added_at"] = c["added_at"].isoformat()
    
    await db.grants.insert_one(doc)
    await save_version("grant", grant_obj.grant_id, user["user_id"], doc, "Initial creation")
    return await db.grants.find_one({"grant_id": grant_obj.grant_id}, {"_id": 0})


@api_router.get("/grants")
async def get_grants(request: Request):
    user = await get_current_user(request)
    return await db.grants.find(
        {"$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0}
    ).sort("updated_at", -1).to_list(100)


@api_router.get("/grants/{grant_id}")
async def get_grant(grant_id: str, request: Request):
    user = await get_current_user(request)
    grant = await db.grants.find_one(
        {"grant_id": grant_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0}
    )
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    return grant


@api_router.put("/grants/{grant_id}")
async def update_grant(grant_id: str, update: GrantApplicationUpdate, request: Request):
    user = await get_current_user(request)
    grant = await db.grants.find_one(
        {"grant_id": grant_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0}
    )
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    update_dict = {k: v for k, v in update.model_dump().items() if v is not None}
    update_dict["updated_at"] = datetime.now(timezone.utc).isoformat()
    update_dict["current_version"] = grant.get("current_version", 1) + 1
    
    await db.grants.update_one({"grant_id": grant_id}, {"$set": update_dict})
    updated = await db.grants.find_one({"grant_id": grant_id}, {"_id": 0})
    await save_version("grant", grant_id, user["user_id"], updated, f"Updated by {user.get('name', user['email'])}")
    return updated


@api_router.delete("/grants/{grant_id}")
async def delete_grant(grant_id: str, request: Request):
    user = await get_current_user(request)
    result = await db.grants.delete_one({"grant_id": grant_id, "user_id": user["user_id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Grant not found")
    await db.document_versions.delete_many({"document_type": "grant", "document_id": grant_id})
    await db.chat_messages.delete_many({"document_type": "grant", "document_id": grant_id})
    return {"message": "Grant deleted"}


@api_router.get("/grants/{grant_id}/versions")
async def get_grant_versions(grant_id: str, request: Request):
    user = await get_current_user(request)
    grant = await db.grants.find_one({"grant_id": grant_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]})
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    return await db.document_versions.find({"document_type": "grant", "document_id": grant_id}, {"_id": 0, "content_snapshot": 0}).sort("version_number", -1).to_list(50)


@api_router.post("/grants/{grant_id}/collaborators")
async def add_grant_collaborator(grant_id: str, collab_req: AddCollaboratorRequest, request: Request):
    user = await get_current_user(request)
    grant = await db.grants.find_one({"grant_id": grant_id, "user_id": user["user_id"]}, {"_id": 0})
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found or not owner")
    
    collab_user = await db.users.find_one({"email": collab_req.email}, {"_id": 0})
    if not collab_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if any(c.get("email") == collab_req.email for c in grant.get("collaborators", [])):
        raise HTTPException(status_code=400, detail="User already a collaborator")
    
    new_collab = {"user_id": collab_user["user_id"], "email": collab_user["email"], "name": collab_user.get("name", ""), "role": collab_req.role, "added_at": datetime.now(timezone.utc).isoformat()}
    await db.grants.update_one({"grant_id": grant_id}, {"$push": {"collaborators": new_collab}})
    return await db.grants.find_one({"grant_id": grant_id}, {"_id": 0})


# ==================== CUSTOM GRANTS ====================

@api_router.post("/custom-grants")
async def create_custom_grant(grant: CustomGrantCreate, request: Request):
    user = await get_current_user(request)
    grant_obj = CustomGrant(user_id=user["user_id"], **grant.model_dump())
    doc = grant_obj.model_dump()
    doc["created_at"] = doc["created_at"].isoformat()
    await db.custom_grants.insert_one(doc)
    return await db.custom_grants.find_one({"custom_grant_id": grant_obj.custom_grant_id}, {"_id": 0})


@api_router.get("/custom-grants")
async def get_custom_grants(request: Request):
    user = await get_current_user(request)
    return await db.custom_grants.find({"user_id": user["user_id"]}, {"_id": 0}).sort("created_at", -1).to_list(100)


@api_router.get("/custom-grants/{custom_grant_id}")
async def get_custom_grant(custom_grant_id: str, request: Request):
    user = await get_current_user(request)
    grant = await db.custom_grants.find_one({"custom_grant_id": custom_grant_id, "user_id": user["user_id"]}, {"_id": 0})
    if not grant:
        raise HTTPException(status_code=404, detail="Custom grant not found")
    return grant


@api_router.delete("/custom-grants/{custom_grant_id}")
async def delete_custom_grant(custom_grant_id: str, request: Request):
    user = await get_current_user(request)
    result = await db.custom_grants.delete_one({"custom_grant_id": custom_grant_id, "user_id": user["user_id"]})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Custom grant not found")
    return {"message": "Custom grant deleted"}


# ==================== AI GENERATION ====================

@api_router.post("/generate")
async def generate_content(gen_request: AIGenerationRequest, request: Request):
    user = await get_current_user(request)
    
    credentials = await db.credentials.find_one({"user_id": user["user_id"]}, {"_id": 0})
    cred_context = ""
    if credentials:
        cred_context = f"PI: {credentials.get('npi_provider_name', user.get('name', 'N/A'))} at {credentials.get('institution', 'N/A')}, {credentials.get('department', 'N/A')}, {credentials.get('specialty', 'N/A')}"
    
    doc_context = ""
    evidence_context = ""
    
    if gen_request.document_type == "irb":
        doc = await db.irb_protocols.find_one({"protocol_id": gen_request.document_id}, {"_id": 0})
        if doc:
            doc_context = f"IRB Protocol: {doc.get('title')}\nStudy Type: {doc.get('study_type')}"
            if doc.get('evidence_cache'):
                evidence_context = "\nRelevant Evidence:\n" + "\n".join([e.get('summary', '')[:500] for e in doc['evidence_cache'][-3:]])
    elif gen_request.document_type == "grant":
        doc = await db.grants.find_one({"grant_id": gen_request.document_id}, {"_id": 0})
        if doc:
            doc_context = f"Grant: {doc.get('title')}\nGrant Type: {doc.get('grant_type')}"
            if doc.get('evidence_cache'):
                evidence_context = "\nRelevant Evidence:\n" + "\n".join([e.get('summary', '')[:500] for e in doc['evidence_cache'][-3:]])
    
    section_prompts = {
        "background": "Write a comprehensive Background section with literature citations.",
        "objectives": "Write clear Objectives and Hypotheses with measurable outcomes.",
        "study_design": "Write a detailed Study Design section.",
        "methodology": "Write comprehensive Methodology with procedures and timelines.",
        "participant_eligibility": "Write detailed Inclusion and Exclusion Criteria.",
        "recruitment": "Write a Recruitment and Retention plan.",
        "risks_benefits": "Write a thorough Risks and Benefits analysis.",
        "data_management": "Write a Data Management plan.",
        "safety_monitoring": "Write a Safety Monitoring plan.",
        "specific_aims": "Write a compelling 1-page Specific Aims section.",
        "significance": "Write the Significance section.",
        "innovation": "Write the Innovation section.",
        "approach": "Write detailed Research Approach/Strategy.",
        "timeline": "Create a project timeline with milestones.",
        "budget_justification": "Write Budget Justification.",
        "preliminary_data": "Write Preliminary Data section."
    }
    
    prompt = section_prompts.get(gen_request.section, f"Write the {gen_request.section} section.")
    if gen_request.use_evidence:
        prompt += "\n\nBase your writing on published medical evidence. Include specific citations where appropriate."
    
    system_message = f"""You are an expert medical research writer. {cred_context}

{doc_context}
{evidence_context}

Write professional, publication-quality content with appropriate citations."""

    try:
        chat = LlmChat(api_key=EMERGENT_LLM_KEY, session_id=f"gen_{uuid.uuid4().hex[:8]}", system_message=system_message).with_model("openai", "gpt-5.2")
        response = await chat.send_message(UserMessage(text=prompt))
        return {"content": response, "section": gen_request.section}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


# ==================== EXPORT ====================

@api_router.get("/export/irb/{protocol_id}/docx")
async def export_irb_docx(protocol_id: str, request: Request):
    user = await get_current_user(request)
    protocol = await db.irb_protocols.find_one({"protocol_id": protocol_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0})
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    credentials = await db.credentials.find_one({"user_id": user["user_id"]}, {"_id": 0})
    
    doc = Document()
    title = doc.add_heading(protocol.get('title', 'IRB Protocol'), 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph(f"Protocol ID: {protocol_id}")
    doc.add_paragraph(f"Version: {protocol.get('current_version', 1)}")
    if credentials:
        doc.add_paragraph(f"PI: {credentials.get('npi_provider_name', '')} - {credentials.get('institution', '')}")
    doc.add_paragraph("")
    
    sections = [("Background", "background"), ("Objectives", "objectives"), ("Study Design", "study_design"),
                ("Methodology", "methodology"), ("Eligibility", "participant_eligibility"), ("Recruitment", "recruitment"),
                ("Risks/Benefits", "risks_benefits"), ("Data Management", "data_management"), ("Safety", "safety_monitoring")]
    
    for heading, key in sections:
        doc.add_heading(heading, level=1)
        doc.add_paragraph(protocol.get(key) or "[Not completed]")
    
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            headers={"Content-Disposition": f"attachment; filename=IRB_{protocol_id}.docx"})


@api_router.get("/export/irb/{protocol_id}/pdf")
async def export_irb_pdf(protocol_id: str, request: Request):
    user = await get_current_user(request)
    protocol = await db.irb_protocols.find_one({"protocol_id": protocol_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0})
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
    styles = getSampleStyleSheet()
    story = [Paragraph(protocol.get('title', 'IRB Protocol'), styles['Title']), Spacer(1, 0.3*inch)]
    
    sections = [("Background", "background"), ("Objectives", "objectives"), ("Study Design", "study_design"),
                ("Methodology", "methodology"), ("Eligibility", "participant_eligibility"), ("Recruitment", "recruitment"),
                ("Risks/Benefits", "risks_benefits"), ("Data Management", "data_management"), ("Safety", "safety_monitoring")]
    
    for heading, key in sections:
        story.append(Paragraph(heading, styles['Heading2']))
        content = (protocol.get(key) or "[Not completed]").replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        story.append(Paragraph(content, styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
    
    doc.build(story)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=IRB_{protocol_id}.pdf"})


@api_router.get("/export/grant/{grant_id}/docx")
async def export_grant_docx(grant_id: str, request: Request):
    user = await get_current_user(request)
    grant = await db.grants.find_one({"grant_id": grant_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0})
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    doc = Document()
    title = doc.add_heading(grant.get('title', 'Grant Application'), 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(f"Grant Type: {grant.get('grant_type', 'N/A')}")
    doc.add_paragraph(f"Version: {grant.get('current_version', 1)}")
    doc.add_paragraph("")
    
    sections = [("Specific Aims", "specific_aims"), ("Significance", "significance"), ("Innovation", "innovation"),
                ("Approach", "approach"), ("Timeline", "timeline"), ("Budget", "budget_justification"), ("Preliminary Data", "preliminary_data")]
    
    for heading, key in sections:
        doc.add_heading(heading, level=1)
        doc.add_paragraph(grant.get(key) or "[Not completed]")
    
    buffer = BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                            headers={"Content-Disposition": f"attachment; filename=Grant_{grant_id}.docx"})


@api_router.get("/export/grant/{grant_id}/pdf")
async def export_grant_pdf(grant_id: str, request: Request):
    user = await get_current_user(request)
    grant = await db.grants.find_one({"grant_id": grant_id, "$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}, {"_id": 0})
    if not grant:
        raise HTTPException(status_code=404, detail="Grant not found")
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=72)
    styles = getSampleStyleSheet()
    story = [Paragraph(grant.get('title', 'Grant Application'), styles['Title']), Spacer(1, 0.3*inch)]
    
    sections = [("Specific Aims", "specific_aims"), ("Significance", "significance"), ("Innovation", "innovation"),
                ("Approach", "approach"), ("Timeline", "timeline"), ("Budget", "budget_justification"), ("Preliminary Data", "preliminary_data")]
    
    for heading, key in sections:
        story.append(Paragraph(heading, styles['Heading2']))
        content = (grant.get(key) or "[Not completed]").replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        story.append(Paragraph(content, styles['Normal']))
        story.append(Spacer(1, 0.2*inch))
    
    doc.build(story)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=Grant_{grant_id}.pdf"})


# ==================== DASHBOARD ====================

@api_router.get("/dashboard/stats")
async def get_dashboard_stats(request: Request):
    user = await get_current_user(request)
    query = {"$or": [{"user_id": user["user_id"]}, {"collaborators.user_id": user["user_id"]}]}
    
    return {
        "irb_count": await db.irb_protocols.count_documents(query),
        "grant_count": await db.grants.count_documents(query),
        "custom_grant_count": await db.custom_grants.count_documents({"user_id": user["user_id"]}),
        "recent_irb": await db.irb_protocols.find(query, {"_id": 0}).sort("updated_at", -1).limit(3).to_list(3),
        "recent_grants": await db.grants.find(query, {"_id": 0}).sort("updated_at", -1).limit(3).to_list(3)
    }


app.include_router(api_router)
app.add_middleware(CORSMiddleware, allow_credentials=True, allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','), allow_methods=["*"], allow_headers=["*"])

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
