# Open Evidence - IRB Protocol & Grant Application Generator

## Original Problem Statement
Create a web app that uses physician credentials on open evidence to create IRB protocols and grant applications (specified to the grant based on information available on the internet). Output should be offered in word document and pdf.

## User Choices
- **AI Integration**: OpenAI GPT-5.2 for content generation
- **Credential Verification**: Manual NPI input (Open Evidence API not publicly available)
- **Grant Types**: NIH R01, R21, K Awards, NSF, Foundation, Custom grants with upload capability
- **Authentication**: Emergent-managed Google OAuth (Apple/Institutional placeholders for future)
- **Export Formats**: Word (.docx) and PDF

## Architecture

### Backend (FastAPI + MongoDB)
- Authentication via Emergent Google OAuth
- MongoDB collections: users, user_sessions, credentials, irb_protocols, grants, custom_grants
- AI generation using emergentintegrations library with GPT-5.2
- Document export using python-docx and reportlab

### Frontend (React + Shadcn UI)
- Landing page with product overview
- Dashboard with document overview
- Profile page with physician credentials form
- IRB Protocol editor with 9 sections and AI generation
- Grant Application editor with 7 sections and AI generation
- Custom Grants upload page
- Export functionality for Word/PDF

## User Personas
1. **Physician Researchers**: Primary users creating IRB protocols for clinical studies
2. **Academic Faculty**: Creating grant applications for NIH, NSF funding
3. **Research Coordinators**: Managing multiple protocols and applications

## Core Requirements (Static)
- [x] Physician credential entry (NPI, institution, department, specialty)
- [x] IRB Protocol generation with all standard sections
- [x] Grant application generation for multiple funding types
- [x] AI-powered content generation using GPT-5.2
- [x] Word document export
- [x] PDF export
- [x] User authentication and session management

## What's Been Implemented (Feb 23, 2026)

### Backend
- Complete FastAPI server with all CRUD endpoints
- Emergent Google OAuth integration
- Physician credentials management
- IRB Protocol CRUD with 9 sections
- Grant Application CRUD with 7 sections
- Custom Grant template management
- AI content generation for all sections
- Word and PDF export for both document types
- Dashboard statistics endpoint

### Frontend
- Professional landing page with hero section
- Dashboard with statistics and recent documents
- Profile page with credentials form
- IRB Protocol list and editor with tabbed sections
- Grant Application list and editor with tabbed sections
- Custom Grants page with template upload
- AI generation buttons in all editors
- Export buttons for Word/PDF
- Responsive design with sidebar navigation

## P0/P1/P2 Features

### P0 (MVP Complete)
- [x] User authentication
- [x] Physician credentials
- [x] IRB Protocol creation and editing
- [x] Grant Application creation and editing
- [x] AI content generation
- [x] Document export

### P1 (Next Phase)
- [ ] Apple Sign-In integration
- [ ] Institutional SSO integration
- [ ] Document versioning and history
- [ ] Collaboration features
- [ ] Document templates library

### P2 (Future)
- [ ] Open Evidence API integration (when available)
- [ ] NPI verification via NPPES API
- [ ] Batch document processing
- [ ] Analytics dashboard
- [ ] Mobile app

## Next Tasks
1. Add Apple Sign-In authentication option
2. Implement document versioning
3. Add NPI validation via NPPES API
4. Create template library for common protocols
5. Add collaboration features for team editing
