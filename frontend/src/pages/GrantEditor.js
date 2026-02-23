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
import { toast } from 'sonner';
import {
  Award,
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

const grantTypes = [
  { value: 'nih_r01', label: 'NIH R01 - Research Project Grant', description: 'Full research proposal, 12-page limit' },
  { value: 'nih_r21', label: 'NIH R21 - Exploratory Grant', description: 'Exploratory/developmental research' },
  { value: 'nih_k', label: 'NIH K Award - Career Development', description: 'Career development for researchers' },
  { value: 'nsf', label: 'NSF Research Grant', description: 'National Science Foundation funding' },
  { value: 'foundation', label: 'Foundation Grant', description: 'Private foundation/nonprofit funding' },
  { value: 'custom', label: 'Custom Grant', description: 'Use your uploaded grant requirements' }
];

const sections = [
  { key: 'specific_aims', label: 'Specific Aims', description: 'Overall objective, hypothesis, and 2-3 aims' },
  { key: 'significance', label: 'Significance', description: 'Importance, impact, and scientific contribution' },
  { key: 'innovation', label: 'Innovation', description: 'Novel approaches and methodologies' },
  { key: 'approach', label: 'Research Approach', description: 'Methods, expected outcomes, alternatives' },
  { key: 'timeline', label: 'Timeline', description: 'Project milestones and deliverables' },
  { key: 'budget_justification', label: 'Budget Justification', description: 'Personnel, equipment, and cost rationale' },
  { key: 'preliminary_data', label: 'Preliminary Data', description: 'Prior work supporting feasibility' }
];

export default function GrantEditor() {
  const { grantId } = useParams();
  const navigate = useNavigate();
  const isNew = grantId === 'new';
  
  const [loading, setLoading] = useState(!isNew);
  const [saving, setSaving] = useState(false);
  const [generating, setGenerating] = useState(null);
  const [activeTab, setActiveTab] = useState('specific_aims');
  const [customGrants, setCustomGrants] = useState([]);
  
  const [grant, setGrant] = useState({
    title: '',
    grant_type: 'nih_r01',
    custom_grant_id: null,
    status: 'draft',
    specific_aims: '',
    significance: '',
    innovation: '',
    approach: '',
    timeline: '',
    budget_justification: '',
    preliminary_data: ''
  });

  useEffect(() => {
    if (!isNew) {
      fetchGrant();
    }
    fetchCustomGrants();
  }, [grantId, isNew]);

  const fetchGrant = async () => {
    try {
      const response = await fetch(`${API}/grants/${grantId}`, {
        credentials: 'include'
      });
      if (response.ok) {
        const data = await response.json();
        setGrant(data);
      } else {
        toast.error('Grant not found');
        navigate('/grants');
      }
    } catch (error) {
      console.error('Error fetching grant:', error);
      toast.error('Failed to load grant');
    } finally {
      setLoading(false);
    }
  };

  const fetchCustomGrants = async () => {
    try {
      const response = await fetch(`${API}/custom-grants`, {
        credentials: 'include'
      });
      if (response.ok) {
        const data = await response.json();
        setCustomGrants(data);
      }
    } catch (error) {
      console.error('Error fetching custom grants:', error);
    }
  };

  const handleSave = async () => {
    if (!grant.title) {
      toast.error('Please enter a grant title');
      return;
    }

    setSaving(true);
    try {
      const url = isNew ? `${API}/grants` : `${API}/grants/${grantId}`;
      const method = isNew ? 'POST' : 'PUT';
      
      const response = await fetch(url, {
        method,
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(grant)
      });

      if (response.ok) {
        const data = await response.json();
        toast.success(isNew ? 'Grant created' : 'Grant saved');
        if (isNew) {
          navigate(`/grants/${data.grant_id}`, { replace: true });
        }
      } else {
        toast.error('Failed to save grant');
      }
    } catch (error) {
      console.error('Error saving grant:', error);
      toast.error('Failed to save grant');
    } finally {
      setSaving(false);
    }
  };

  const handleGenerate = async (section) => {
    if (isNew) {
      toast.error('Please save the grant first');
      return;
    }

    setGenerating(section);
    try {
      const response = await fetch(`${API}/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
          document_type: 'grant',
          document_id: grantId,
          section
        })
      });

      if (response.ok) {
        const data = await response.json();
        setGrant(prev => ({ ...prev, [section]: data.content }));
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
    const filled = sections.filter(s => grant[s.key]?.trim()).length;
    return { filled, total: sections.length };
  };

  const status = getCompletionStatus();

  if (loading) {
    return (
      <DashboardLayout>
        <div className="flex items-center justify-center min-h-[60vh]">
          <Loader2 className="h-8 w-8 animate-spin text-teal-600" />
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout>
      <div className="max-w-5xl mx-auto" data-testid="grant-editor">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-center gap-4 mb-6"
        >
          <Button 
            variant="ghost" 
            size="icon"
            onClick={() => navigate('/grants')}
            className="flex-shrink-0"
          >
            <ArrowLeft className="h-5 w-5" />
          </Button>
          <div className="flex-1 min-w-0">
            <h1 
              className="text-xl sm:text-2xl font-bold text-slate-900 truncate"
              style={{ fontFamily: 'Chivo, sans-serif' }}
            >
              {isNew ? 'New Grant Application' : grant.title || 'Untitled Grant'}
            </h1>
            <div className="flex items-center gap-2 mt-1">
              <Badge variant="outline" className="bg-amber-50 text-amber-700 border-amber-200">
                {grant.status?.replace('_', ' ')}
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
                onClick={() => window.open(`${API}/export/grant/${grantId}/docx`, '_blank')}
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
              data-testid="save-grant-btn"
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
                <Award className="h-5 w-5 text-teal-600" />
                Grant Information
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="title">Grant Title *</Label>
                  <Input
                    id="title"
                    placeholder="Enter grant title"
                    value={grant.title}
                    onChange={(e) => setGrant({ ...grant, title: e.target.value })}
                    data-testid="grant-title-input"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="grant_type">Grant Type *</Label>
                  <Select
                    value={grant.grant_type}
                    onValueChange={(value) => setGrant({ ...grant, grant_type: value, custom_grant_id: value === 'custom' ? grant.custom_grant_id : null })}
                  >
                    <SelectTrigger data-testid="grant-type-select">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {grantTypes.map((type) => (
                        <SelectItem key={type.value} value={type.value}>
                          <div>
                            <div className="font-medium">{type.label}</div>
                            <div className="text-xs text-slate-500">{type.description}</div>
                          </div>
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>
              
              {grant.grant_type === 'custom' && (
                <div className="mt-4">
                  <Label htmlFor="custom_grant">Custom Grant Template</Label>
                  <Select
                    value={grant.custom_grant_id || ''}
                    onValueChange={(value) => setGrant({ ...grant, custom_grant_id: value })}
                  >
                    <SelectTrigger data-testid="custom-grant-select">
                      <SelectValue placeholder="Select a custom grant template" />
                    </SelectTrigger>
                    <SelectContent>
                      {customGrants.length > 0 ? (
                        customGrants.map((cg) => (
                          <SelectItem key={cg.custom_grant_id} value={cg.custom_grant_id}>
                            {cg.name} - {cg.organization}
                          </SelectItem>
                        ))
                      ) : (
                        <SelectItem value="none" disabled>
                          No custom grants uploaded yet
                        </SelectItem>
                      )}
                    </SelectContent>
                  </Select>
                  {customGrants.length === 0 && (
                    <p className="text-sm text-slate-500 mt-2">
                      <a href="/custom-grants" className="text-blue-600 hover:underline">Upload custom grant requirements</a> to use them here.
                    </p>
                  )}
                </div>
              )}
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
                        className="px-4 py-3 rounded-none border-b-2 border-transparent data-[state=active]:border-teal-600 data-[state=active]:bg-transparent whitespace-nowrap"
                      >
                        <span className="flex items-center gap-2">
                          {grant[section.key]?.trim() ? (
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
                          className="flex-shrink-0 rounded-full border-teal-200 text-teal-600 hover:bg-teal-50"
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
                        placeholder={`Write the ${section.label.toLowerCase()} for your grant...`}
                        value={grant[section.key] || ''}
                        onChange={(e) => setGrant({ ...grant, [section.key]: e.target.value })}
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
