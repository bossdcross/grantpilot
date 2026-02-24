# ProtocolForge - IRB Protocol & Grant Application Generator

## Original Problem Statement
Create a web app that uses physician credentials to create IRB protocols and grant applications (specified to the grant based on information available on the internet). Output should be offered in word document and pdf.

## User Choices
- **AI Integration**: OpenAI GPT-5.2 for content generation
- **Credential Verification**: NPI validation via NPPES Registry API
- **Grant Types**: NIH R01, R21, K Awards, NSF, Foundation, Custom grants with upload capability
- **Authentication**: Emergent-managed Google OAuth + Apple/Institutional SSO placeholders
- **Export Formats**: Word (.docx) and PDF

## Architecture

### Backend (FastAPI + MongoDB)
- Authentication via Emergent Google OAuth
- NPI validation via NPPES Registry API (CMS Government API)
- MongoDB collections: users, user_sessions, credentials, irb_protocols, grants, custom_grants, document_versions
- AI generation using emergentintegrations library with GPT-5.2
- Document export using python-docx and reportlab
- Version history tracking for all documents
- Collaboration system with owner/editor/viewer roles

### Frontend (React + Shadcn UI)
- Landing page with Google, Apple (placeholder), Institutional SSO (placeholder) login options
- Dashboard with document overview and statistics
- Profile page with NPI validation and credentials form
- IRB Protocol editor with 9 sections, AI generation, version history, and collaboration
- Grant Application editor with 7 sections and same features
- Custom Grants upload page
- Export functionality for Word/PDF

## User Personas
1. **Physician Researchers**: Primary users creating IRB protocols for clinical studies
2. **Academic Faculty**: Creating grant applications for NIH, NSF funding
3. **Research Coordinators**: Managing multiple protocols and applications
4. **Collaborative Teams**: Multiple researchers working on shared documents

## Core Requirements (Static)
- [x] Physician credential entry (NPI, institution, department, specialty)
- [x] NPI validation via NPPES Registry
- [x] IRB Protocol generation with all standard sections
- [x] Grant application generation for multiple funding types
- [x] AI-powered content generation using GPT-5.2
- [x] Word document export
- [x] PDF export
- [x] User authentication and session management
- [x] Document versioning and history
- [x] Collaboration with team members

## What's Been Implemented (Feb 24, 2026)

### Phase 1 - MVP (Complete)
- Complete FastAPI server with all CRUD endpoints
- Emergent Google OAuth integration
- Physician credentials management
- IRB Protocol CRUD with 9 sections
- Grant Application CRUD with 7 sections
- Custom Grant template management
- AI content generation for all sections
- Word and PDF export for both document types
- Dashboard statistics endpoint

### Phase 2 - Enhanced Features (Complete)
- **Rebranding**: Changed from "Open Evidence" to "ProtocolForge"
- **NPI Validation**: Real-time validation against NPPES Registry API
  - Returns provider name, specialty, organization, address
  - Auto-fills form fields from NPPES data
- **Apple Sign-In**: Placeholder with informative message
- **Institutional SSO**: Placeholder for partnership setup
- **Document Versioning**: 
  - Automatic version creation on save
  - Version history sheet with timestamps
  - Version comparison (planned)
- **Collaboration Features**:
  - Add collaborators by email
  - Role-based access (owner, editor, viewer)
  - Remove collaborators (owner only)
  - Shared document access

## P0/P1/P2 Features

### P0 (MVP - Complete)
- [x] User authentication
- [x] Physician credentials with NPI validation
- [x] IRB Protocol creation and editing
- [x] Grant Application creation and editing
- [x] AI content generation
- [x] Document export

### P1 (Enhanced - Complete)
- [x] NPI validation via NPPES API
- [x] Document versioning and history
- [x] Collaboration features
- [x] Apple Sign-In placeholder
- [x] Institutional SSO placeholder

### P2 (Future)
- [ ] Full Apple Sign-In integration (requires Apple Developer account)
- [ ] Institutional SSO partnerships (SAML/OAuth)
- [ ] Version comparison/diff view
- [ ] Real-time collaborative editing
- [ ] Document templates library
- [ ] Analytics dashboard
- [ ] Mobile app

## Next Tasks
1. Partner with institutions for SSO integration
2. Apply for Apple Developer account for Sign-In
3. Add version diff/comparison view
4. Create template library for common protocols
5. Add real-time collaborative editing (WebSockets)
