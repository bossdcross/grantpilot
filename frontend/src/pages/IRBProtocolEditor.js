import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import DashboardLayout from '../components/DashboardLayout';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Badge } from '../components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/avatar';
import { ScrollArea } from '../components/ui/scroll-area';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '../components/ui/dialog';
import {
  Sheet,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from '../components/ui/sheet';
import { toast } from 'sonner';
import {
  FileText,
  Save,
  Sparkles,
  Download,
  ArrowLeft,
  Loader2,
  CheckCircle,
  AlertCircle,
  History,
  Users,
  Plus,
  Trash2,
  Clock
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const sections = [
  { key: 'background', label: 'Background & Rationale', description: 'Context, literature review, and research gap' },
  { key: 'objectives', label: 'Objectives & Hypotheses', description: 'Primary and secondary objectives' },
  { key: 'study_design', label: 'Study Design', description: 'Type of study, timeline, and approach' },
  { key: 'methodology', label: 'Methodology', description: 'Procedures, interventions, data collection' },
  { key: 'participant_eligibility', label: 'Participant Eligibility', description: 'Inclusion and exclusion criteria' },
  { key: 'recruitment', label: 'Recruitment & Retention', description: 'Recruitment strategies and materials' },
  { key: 'risks_benefits', label: 'Risks & Benefits', description: 'Risk analysis and expected benefits' },
  { key: 'data_management', label: 'Data Management', description: 'Data collection, storage, and analysis' },
  { key: 'safety_monitoring', label: 'Safety Monitoring', description: 'Adverse events and stopping rules' }
];

export default function IRBProtocolEditor() {
  const { protocolId } = useParams();
  const navigate = useNavigate();
  const isNew = protocolId === 'new';
  
  const [loading, setLoading] = useState(!isNew);
  const [saving, setSaving] = useState(false);
  const [generating, setGenerating] = useState(null);
  const [activeTab, setActiveTab] = useState('background');
  const [versions, setVersions] = useState([]);
  const [loadingVersions, setLoadingVersions] = useState(false);
  const [showVersionSheet, setShowVersionSheet] = useState(false);
  const [showCollabDialog, setShowCollabDialog] = useState(false);
  const [collabEmail, setCollabEmail] = useState('');
  const [collabRole, setCollabRole] = useState('editor');
  const [addingCollab, setAddingCollab] = useState(false);
  
  const [protocol, setProtocol] = useState({
    title: '',
    study_type: 'biomedical',
    status: 'draft',
    current_version: 1,
    collaborators: [],
    background: '',
    objectives: '',
    study_design: '',
    methodology: '',
    participant_eligibility: '',
    recruitment: '',
    risks_benefits: '',
    data_management: '',
    safety_monitoring: ''
  });

  useEffect(() => {
    if (!isNew) fetchProtocol();
  }, [protocolId, isNew]);

  const fetchProtocol = async () => {
    try {
      const response = await fetch(`${API}/irb-protocols/${protocolId}`, { credentials: 'include' });
      if (response.ok) {
        const data = await response.json();
        setProtocol(data);
      } else {
        toast.error('Protocol not found');
        navigate('/irb-protocols');
      }
    } catch (error) {
      toast.error('Failed to load protocol');
    } finally {
      setLoading(false);
    }
  };

  const fetchVersions = async () => {
    if (isNew) return;
    setLoadingVersions(true);
    try {
      const response = await fetch(`${API}/irb-protocols/${protocolId}/versions`, { credentials: 'include' });
      if (response.ok) setVersions(await response.json());
    } catch (error) {
      console.error('Error fetching versions:', error);
    } finally {
      setLoadingVersions(false);
    }
  };

  const handleSave = async () => {
    if (!protocol.title) { toast.error('Please enter a protocol title'); return; }
    setSaving(true);
    try {
      const url = isNew ? `${API}/irb-protocols` : `${API}/irb-protocols/${protocolId}`;
      const response = await fetch(url, {
        method: isNew ? 'POST' : 'PUT',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(protocol)
      });
      if (response.ok) {
        const data = await response.json();
        toast.success(isNew ? 'Protocol created' : 'Protocol saved');
        if (isNew) navigate(`/irb-protocols/${data.protocol_id}`, { replace: true });
        else setProtocol(data);
      } else toast.error('Failed to save protocol');
    } catch (error) {
      toast.error('Failed to save protocol');
    } finally {
      setSaving(false);
    }
  };

  const handleGenerate = async (section) => {
    if (isNew) { toast.error('Please save the protocol first'); return; }
    setGenerating(section);
    try {
      const response = await fetch(`${API}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ document_type: 'irb', document_id: protocolId, section })
      });
      if (response.ok) {
        const data = await response.json();
        setProtocol(prev => ({ ...prev, [section]: data.content }));
        toast.success('Content generated');
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Generation failed');
      }
    } catch (error) {
      toast.error('Failed to generate content');
    } finally {
      setGenerating(null);
    }
  };

  const handleAddCollaborator = async () => {
    if (!collabEmail) { toast.error('Please enter an email'); return; }
    setAddingCollab(true);
    try {
      const response = await fetch(`${API}/irb-protocols/${protocolId}/collaborators`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({ email: collabEmail, role: collabRole })
      });
      if (response.ok) {
        const data = await response.json();
        setProtocol(data);
        setCollabEmail('');
        setShowCollabDialog(false);
        toast.success('Collaborator added');
      } else {
        const error = await response.json();
        toast.error(error.detail || 'Failed to add collaborator');
      }
    } catch (error) {
      toast.error('Failed to add collaborator');
    } finally {
      setAddingCollab(false);
    }
  };

  const handleRemoveCollaborator = async (userId) => {
    try {
      const response = await fetch(`${API}/irb-protocols/${protocolId}/collaborators/${userId}`, {
        method: 'DELETE', credentials: 'include'
      });
      if (response.ok) {
        const data = await response.json();
        setProtocol(data);
        toast.success('Collaborator removed');
      } else toast.error('Failed to remove collaborator');
    } catch (error) {
      toast.error('Failed to remove collaborator');
    }
  };

  const getCompletionStatus = () => {
    const filled = sections.filter(s => protocol[s.key]?.trim()).length;
    return { filled, total: sections.length };
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleString('en-US', {
      month: 'short', day: 'numeric', year: 'numeric', hour: '2-digit', minute: '2-digit'
    });
  };

  const status = getCompletionStatus();

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center min-h-[60vh]">
          <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="max-w-5xl mx-auto" data-testid="irb-protocol-editor">
        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} className="flex items-center gap-4 mb-6">
          <Button variant="ghost" size="icon" onClick={() => navigate('/irb-protocols')} className="flex-shrink-0">
            <ArrowLeft className="h-5 w-5" />
          </Button>
          <div className="flex-1 min-w-0">
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 truncate" style={{ fontFamily: 'Chivo, sans-serif' }}>
              {isNew ? 'New IRB Protocol' : protocol.title || 'Untitled Protocol'}
            </h1>
            <div className="flex items-center gap-2 mt-1 flex-wrap">
              <Badge variant="outline" className="bg-amber-50 text-amber-700 border-amber-200">{protocol.status?.replace('_', ' ')}</Badge>
              <span className="text-sm text-slate-500">{status.filled}/{status.total} sections</span>
              {!isNew && <span className="text-sm text-slate-500">• v{protocol.current_version || 1}</span>}
            </div>
          </div>
          <div className="flex items-center gap-2">
            {!isNew && (
              <Sheet open={showVersionSheet} onOpenChange={setShowVersionSheet}>
                <SheetTrigger asChild>
                  <Button variant="outline" size="icon" onClick={() => { setShowVersionSheet(true); fetchVersions(); }} className="hidden sm:flex" data-testid="version-history-btn">
                    <History className="h-4 w-4" />
                  </Button>
                </SheetTrigger>
                <SheetContent>
                  <SheetHeader><SheetTitle>Version History</SheetTitle><SheetDescription>View previous versions</SheetDescription></SheetHeader>
                  <ScrollArea className="h-[calc(100vh-150px)] mt-4">
                    {loadingVersions ? (
                      <div className="flex justify-center py-8"><Loader2 className="h-6 w-6 animate-spin text-blue-600" /></div>
                    ) : versions.length > 0 ? (
                      <div className="space-y-3">
                        {versions.map((version) => (
                          <div key={version.version_id} className="p-3 rounded-lg border border-slate-200 hover:bg-slate-50">
                            <div className="flex items-center justify-between mb-1">
                              <span className="font-medium text-slate-900">Version {version.version_number}</span>
                              <Badge variant="outline" className="text-xs">{version.version_number === protocol.current_version ? 'Current' : ''}</Badge>
                            </div>
                            <p className="text-sm text-slate-600">{version.changes_summary || 'No description'}</p>
                            <div className="flex items-center gap-1 mt-2 text-xs text-slate-500"><Clock className="h-3 w-3" />{formatDate(version.created_at)}</div>
                          </div>
                        ))}
                      </div>
                    ) : <p className="text-center text-slate-500 py-8">No version history yet</p>}
                  </ScrollArea>
                </SheetContent>
              </Sheet>
            )}
            {!isNew && <Button variant="outline" size="icon" onClick={() => setShowCollabDialog(true)} className="hidden sm:flex" data-testid="collaborators-btn"><Users className="h-4 w-4" /></Button>}
            {!isNew && <Button variant="outline" onClick={() => window.open(`${API}/export/irb/${protocolId}/docx`, '_blank')} className="hidden sm:flex rounded-full" data-testid="download-docx-btn"><Download className="h-4 w-4 mr-2" />Export</Button>}
            <Button onClick={handleSave} disabled={saving} className="bg-slate-900 hover:bg-slate-800 text-white rounded-full" data-testid="save-protocol-btn">
              {saving ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Save className="h-4 w-4 mr-2" />}Save
            </Button>
          </div>
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}>
          <Card className="bg-white border-slate-200 mb-6">
            <CardHeader className="pb-4"><CardTitle className="flex items-center gap-2 text-lg"><FileText className="h-5 w-5 text-blue-600" />Protocol Information</CardTitle></CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-2 gap-4">
                <div className="space-y-2"><Label htmlFor="title">Protocol Title *</Label><Input id="title" placeholder="Enter protocol title" value={protocol.title} onChange={(e) => setProtocol({ ...protocol, title: e.target.value })} data-testid="protocol-title-input" /></div>
                <div className="space-y-2"><Label htmlFor="study_type">Study Type *</Label>
                  <Select value={protocol.study_type} onValueChange={(value) => setProtocol({ ...protocol, study_type: value })}>
                    <SelectTrigger data-testid="study-type-select"><SelectValue /></SelectTrigger>
                    <SelectContent><SelectItem value="biomedical">Biomedical Research</SelectItem><SelectItem value="social_behavioral">Social/Behavioral Research</SelectItem><SelectItem value="data_only">Data/Specimen Only</SelectItem></SelectContent>
                  </Select>
                </div>
              </div>
              {!isNew && protocol.collaborators?.length > 0 && (
                <div className="mt-4 pt-4 border-t border-slate-100">
                  <Label className="text-xs text-slate-500 mb-2 block">Collaborators</Label>
                  <div className="flex flex-wrap gap-2">
                    {protocol.collaborators.map((collab, idx) => (
                      <div key={idx} className="flex items-center gap-2 bg-slate-50 px-3 py-1 rounded-full">
                        <Avatar className="h-5 w-5"><AvatarFallback className="text-xs bg-blue-100 text-blue-600">{collab.name?.charAt(0) || '?'}</AvatarFallback></Avatar>
                        <span className="text-sm text-slate-700">{collab.name || collab.email}</span>
                        <Badge variant="outline" className="text-xs px-1">{collab.role}</Badge>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }}>
          <Card className="bg-white border-slate-200">
            <CardContent className="p-0">
              <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
                <div className="border-b border-slate-200 overflow-x-auto">
                  <TabsList className="h-auto p-0 bg-transparent flex justify-start rounded-none">
                    {sections.map((section) => (
                      <TabsTrigger key={section.key} value={section.key} className="px-4 py-3 rounded-none border-b-2 border-transparent data-[state=active]:border-blue-600 data-[state=active]:bg-transparent whitespace-nowrap">
                        <span className="flex items-center gap-2">
                          {protocol[section.key]?.trim() ? <CheckCircle className="h-3 w-3 text-teal-600" /> : <AlertCircle className="h-3 w-3 text-slate-300" />}
                          <span className="hidden sm:inline">{section.label}</span><span className="sm:hidden">{section.label.split(' ')[0]}</span>
                        </span>
                      </TabsTrigger>
                    ))}
                  </TabsList>
                </div>
                {sections.map((section) => (
                  <TabsContent key={section.key} value={section.key} className="p-6 mt-0">
                    <div className="space-y-4">
                      <div className="flex items-start justify-between gap-4">
                        <div><h3 className="font-semibold text-slate-900">{section.label}</h3><p className="text-sm text-slate-500">{section.description}</p></div>
                        <Button variant="outline" onClick={() => handleGenerate(section.key)} disabled={generating === section.key || isNew} className="flex-shrink-0 rounded-full border-blue-200 text-blue-600 hover:bg-blue-50" data-testid={`generate-${section.key}-btn`}>
                          {generating === section.key ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Sparkles className="h-4 w-4 mr-2" />}Generate with AI
                        </Button>
                      </div>
                      <Textarea placeholder={`Write the ${section.label.toLowerCase()} for your protocol...`} value={protocol[section.key] || ''} onChange={(e) => setProtocol({ ...protocol, [section.key]: e.target.value })} className="min-h-[300px] resize-y" data-testid={`${section.key}-textarea`} />
                    </div>
                  </TabsContent>
                ))}
              </Tabs>
            </CardContent>
          </Card>
        </motion.div>

        <Dialog open={showCollabDialog} onOpenChange={setShowCollabDialog}>
          <DialogContent>
            <DialogHeader><DialogTitle>Manage Collaborators</DialogTitle><DialogDescription>Add team members to collaborate</DialogDescription></DialogHeader>
            {protocol.collaborators?.length > 0 && (
              <div className="space-y-2 mb-4">
                <Label className="text-sm text-slate-500">Current Collaborators</Label>
                {protocol.collaborators.map((collab, idx) => (
                  <div key={idx} className="flex items-center justify-between p-2 bg-slate-50 rounded-lg">
                    <div className="flex items-center gap-2">
                      <Avatar className="h-8 w-8"><AvatarFallback className="bg-blue-100 text-blue-600">{collab.name?.charAt(0) || '?'}</AvatarFallback></Avatar>
                      <div><p className="text-sm font-medium">{collab.name || collab.email}</p><p className="text-xs text-slate-500">{collab.email}</p></div>
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge variant="outline">{collab.role}</Badge>
                      {collab.role !== 'owner' && <Button variant="ghost" size="icon" onClick={() => handleRemoveCollaborator(collab.user_id)} className="h-8 w-8 text-red-600 hover:bg-red-50"><Trash2 className="h-4 w-4" /></Button>}
                    </div>
                  </div>
                ))}
              </div>
            )}
            <div className="space-y-4">
              <div className="space-y-2"><Label htmlFor="collab-email">Email Address</Label><Input id="collab-email" placeholder="colleague@institution.edu" value={collabEmail} onChange={(e) => setCollabEmail(e.target.value)} /></div>
              <div className="space-y-2"><Label htmlFor="collab-role">Role</Label>
                <Select value={collabRole} onValueChange={setCollabRole}><SelectTrigger><SelectValue /></SelectTrigger><SelectContent><SelectItem value="editor">Editor - Can edit</SelectItem><SelectItem value="viewer">Viewer - Read only</SelectItem></SelectContent></Select>
              </div>
            </div>
            <DialogFooter>
              <Button variant="outline" onClick={() => setShowCollabDialog(false)}>Close</Button>
              <Button onClick={handleAddCollaborator} disabled={addingCollab || !collabEmail} className="bg-slate-900 hover:bg-slate-800">{addingCollab ? <Loader2 className="h-4 w-4 mr-2 animate-spin" /> : <Plus className="h-4 w-4 mr-2" />}Add Collaborator</Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>
    </DashboardLayout>
  );
}
