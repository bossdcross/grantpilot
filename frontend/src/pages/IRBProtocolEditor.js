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
import { Separator } from '../components/ui/separator';
import { toast } from 'sonner';
import {
  FileText,
  Save,
  Sparkles,
  Download,
  ArrowLeft,
  Loader2,
  CheckCircle,
  AlertCircle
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
  
  const [protocol, setProtocol] = useState({
    title: '',
    study_type: 'biomedical',
    status: 'draft',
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
    if (!isNew) {
      fetchProtocol();
    }
  }, [protocolId, isNew]);

  const fetchProtocol = async () => {
    try {
      const response = await fetch(`${API}/irb-protocols/${protocolId}`, {
        credentials: 'include'
      });
      if (response.ok) {
        const data = await response.json();
        setProtocol(data);
      } else {
        toast.error('Protocol not found');
        navigate('/irb-protocols');
      }
    } catch (error) {
      console.error('Error fetching protocol:', error);
      toast.error('Failed to load protocol');
    } finally {
      setLoading(false);
    }
  };

  const handleSave = async () => {
    if (!protocol.title) {
      toast.error('Please enter a protocol title');
      return;
    }

    setSaving(true);
    try {
      const url = isNew ? `${API}/irb-protocols` : `${API}/irb-protocols/${protocolId}`;
      const method = isNew ? 'POST' : 'PUT';
      
      const response = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(protocol)
      });

      if (response.ok) {
        const data = await response.json();
        toast.success(isNew ? 'Protocol created' : 'Protocol saved');
        if (isNew) {
          navigate(`/irb-protocols/${data.protocol_id}`, { replace: true });
        }
      } else {
        toast.error('Failed to save protocol');
      }
    } catch (error) {
      console.error('Error saving protocol:', error);
      toast.error('Failed to save protocol');
    } finally {
      setSaving(false);
    }
  };

  const handleGenerate = async (section) => {
    if (isNew) {
      toast.error('Please save the protocol first');
      return;
    }

    setGenerating(section);
    try {
      const response = await fetch(`${API}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
          document_type: 'irb',
          document_id: protocolId,
          section
        })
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
      console.error('Error generating content:', error);
      toast.error('Failed to generate content');
    } finally {
      setGenerating(null);
    }
  };

  const getCompletionStatus = () => {
    const filled = sections.filter(s => protocol[s.key]?.trim()).length;
    return { filled, total: sections.length };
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
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-center gap-4 mb-6"
        >
          <Button 
            variant="ghost" 
            size="icon"
            onClick={() => navigate('/irb-protocols')}
            className="flex-shrink-0"
          >
            <ArrowLeft className="h-5 w-5" />
          </Button>
          <div className="flex-1 min-w-0">
            <h1 
              className="text-xl sm:text-2xl font-bold text-slate-900 truncate"
              style={{ fontFamily: 'Chivo, sans-serif' }}
            >
              {isNew ? 'New IRB Protocol' : protocol.title || 'Untitled Protocol'}
            </h1>
            <div className="flex items-center gap-2 mt-1">
              <Badge variant="outline" className="bg-amber-50 text-amber-700 border-amber-200">
                {protocol.status?.replace('_', ' ')}
              </Badge>
              <span className="text-sm text-slate-500">
                {status.filled}/{status.total} sections completed
              </span>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {!isNew && (
              <Button
                variant="outline"
                onClick={() => window.open(`${API}/export/irb/${protocolId}/docx`, '_blank')}
                className="hidden sm:flex rounded-full"
                data-testid="download-docx-btn"
              >
                <Download className="h-4 w-4 mr-2" />
                Export
              </Button>
            )}
            <Button
              onClick={handleSave}
              disabled={saving}
              className="bg-slate-900 hover:bg-slate-800 text-white rounded-full"
              data-testid="save-protocol-btn"
            >
              {saving ? (
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
              ) : (
                <Save className="h-4 w-4 mr-2" />
              )}
              Save
            </Button>
          </div>
        </motion.div>

        {/* Basic Info */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          <Card className="bg-white border-slate-200 mb-6">
            <CardHeader className="pb-4">
              <CardTitle className="flex items-center gap-2 text-lg">
                <FileText className="h-5 w-5 text-blue-600" />
                Protocol Information
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="title">Protocol Title *</Label>
                  <Input
                    id="title"
                    placeholder="Enter protocol title"
                    value={protocol.title}
                    onChange={(e) => setProtocol({ ...protocol, title: e.target.value })}
                    data-testid="protocol-title-input"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="study_type">Study Type *</Label>
                  <Select
                    value={protocol.study_type}
                    onValueChange={(value) => setProtocol({ ...protocol, study_type: value })}
                  >
                    <SelectTrigger data-testid="study-type-select">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="biomedical">Biomedical Research</SelectItem>
                      <SelectItem value="social_behavioral">Social/Behavioral Research</SelectItem>
                      <SelectItem value="data_only">Data/Specimen Only</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>

        {/* Sections */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <Card className="bg-white border-slate-200">
            <CardContent className="p-0">
              <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
                <div className="border-b border-slate-200 overflow-x-auto">
                  <TabsList className="h-auto p-0 bg-transparent flex justify-start rounded-none">
                    {sections.map((section) => (
                      <TabsTrigger
                        key={section.key}
                        value={section.key}
                        className="px-4 py-3 rounded-none border-b-2 border-transparent data-[state=active]:border-blue-600 data-[state=active]:bg-transparent whitespace-nowrap"
                      >
                        <span className="flex items-center gap-2">
                          {protocol[section.key]?.trim() ? (
                            <CheckCircle className="h-3 w-3 text-teal-600" />
                          ) : (
                            <AlertCircle className="h-3 w-3 text-slate-300" />
                          )}
                          <span className="hidden sm:inline">{section.label}</span>
                          <span className="sm:hidden">{section.label.split(' ')[0]}</span>
                        </span>
                      </TabsTrigger>
                    ))}
                  </TabsList>
                </div>

                {sections.map((section) => (
                  <TabsContent key={section.key} value={section.key} className="p-6 mt-0">
                    <div className="space-y-4">
                      <div className="flex items-start justify-between gap-4">
                        <div>
                          <h3 className="font-semibold text-slate-900">{section.label}</h3>
                          <p className="text-sm text-slate-500">{section.description}</p>
                        </div>
                        <Button
                          variant="outline"
                          onClick={() => handleGenerate(section.key)}
                          disabled={generating === section.key || isNew}
                          className="flex-shrink-0 rounded-full border-blue-200 text-blue-600 hover:bg-blue-50"
                          data-testid={`generate-${section.key}-btn`}
                        >
                          {generating === section.key ? (
                            <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                          ) : (
                            <Sparkles className="h-4 w-4 mr-2" />
                          )}
                          Generate with AI
                        </Button>
                      </div>
                      <Textarea
                        placeholder={`Write the ${section.label.toLowerCase()} for your protocol...`}
                        value={protocol[section.key] || ''}
                        onChange={(e) => setProtocol({ ...protocol, [section.key]: e.target.value })}
                        className="min-h-[300px] resize-y"
                        data-testid={`${section.key}-textarea`}
                      />
                    </div>
                  </TabsContent>
                ))}
              </Tabs>
            </CardContent>
          </Card>
        </motion.div>
      </div>
    </DashboardLayout>
  );
}
