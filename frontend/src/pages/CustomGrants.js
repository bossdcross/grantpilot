import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import DashboardLayout from '../components/DashboardLayout';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Textarea } from '../components/ui/textarea';
import { Skeleton } from '../components/ui/skeleton';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '../components/ui/dialog';
import { toast } from 'sonner';
import {
  Upload,
  Plus,
  Trash2,
  Building2,
  Calendar,
  DollarSign,
  Loader2
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function CustomGrants() {
  const navigate = useNavigate();
  const [customGrants, setCustomGrants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [saving, setSaving] = useState(false);
  const [deleteDialog, setDeleteDialog] = useState({ open: false, grant: null });
  const [deleting, setDeleting] = useState(false);
  
  const [formData, setFormData] = useState({
    name: '',
    organization: '',
    deadline: '',
    requirements: '',
    max_budget: '',
    eligibility: ''
  });

  useEffect(() => {
    fetchCustomGrants();
  }, []);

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
      toast.error('Failed to load custom grants');
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!formData.name || !formData.organization || !formData.requirements) {
      toast.error('Please fill in all required fields');
      return;
    }

    setSaving(true);
    try {
      const response = await fetch(`${API}/custom-grants`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify(formData)
      });

      if (response.ok) {
        const data = await response.json();
        setCustomGrants([data, ...customGrants]);
        setShowForm(false);
        setFormData({
          name: '',
          organization: '',
          deadline: '',
          requirements: '',
          max_budget: '',
          eligibility: ''
        });
        toast.success('Custom grant template saved');
      } else {
        toast.error('Failed to save custom grant');
      }
    } catch (error) {
      console.error('Error saving custom grant:', error);
      toast.error('Failed to save custom grant');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteDialog.grant) return;
    
    setDeleting(true);
    try {
      const response = await fetch(`${API}/custom-grants/${deleteDialog.grant.custom_grant_id}`, {
        method: 'DELETE',
        credentials: 'include'
      });
      
      if (response.ok) {
        toast.success('Custom grant deleted');
        setCustomGrants(customGrants.filter(g => g.custom_grant_id !== deleteDialog.grant.custom_grant_id));
      } else {
        toast.error('Failed to delete custom grant');
      }
    } catch (error) {
      console.error('Error deleting custom grant:', error);
      toast.error('Failed to delete custom grant');
    } finally {
      setDeleting(false);
      setDeleteDialog({ open: false, grant: null });
    }
  };

  return (
    <DashboardLayout>
      <div className="max-w-4xl mx-auto" data-testid="custom-grants-page">
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-8"
        >
          <div>
            <h1 
              className="text-2xl sm:text-3xl font-bold text-slate-900"
              style={{ fontFamily: 'Chivo, sans-serif' }}
            >
              Custom Grants
            </h1>
            <p className="text-slate-600 mt-1">
              Upload requirements for local or institutional grants.
            </p>
          </div>
          <Button 
            onClick={() => setShowForm(true)}
            className="bg-slate-900 hover:bg-slate-800 text-white rounded-full"
            data-testid="add-custom-grant-btn"
          >
            <Plus className="h-4 w-4 mr-2" />
            Add Custom Grant
          </Button>
        </motion.div>

        {/* Form Card */}
        {showForm && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-6"
          >
            <Card className="bg-white border-slate-200">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Upload className="h-5 w-5 text-purple-600" />
                  New Custom Grant Template
                </CardTitle>
                <CardDescription>
                  Enter the grant details and requirements for AI-assisted writing.
                </CardDescription>
              </CardHeader>
              <CardContent>
                <form onSubmit={handleSubmit} className="space-y-4">
                  <div className="grid md:grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="name">Grant Name *</Label>
                      <Input
                        id="name"
                        placeholder="e.g., Medical Research Innovation Fund"
                        value={formData.name}
                        onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                        data-testid="grant-name-input"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="organization">Organization *</Label>
                      <Input
                        id="organization"
                        placeholder="e.g., Stanford University"
                        value={formData.organization}
                        onChange={(e) => setFormData({ ...formData, organization: e.target.value })}
                        data-testid="organization-input"
                      />
                    </div>
                  </div>

                  <div className="grid md:grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <Label htmlFor="deadline">
                        <Calendar className="h-4 w-4 inline mr-1" />
                        Deadline
                      </Label>
                      <Input
                        id="deadline"
                        placeholder="e.g., March 15, 2025"
                        value={formData.deadline}
                        onChange={(e) => setFormData({ ...formData, deadline: e.target.value })}
                        data-testid="deadline-input"
                      />
                    </div>
                    <div className="space-y-2">
                      <Label htmlFor="max_budget">
                        <DollarSign className="h-4 w-4 inline mr-1" />
                        Maximum Budget
                      </Label>
                      <Input
                        id="max_budget"
                        placeholder="e.g., $50,000"
                        value={formData.max_budget}
                        onChange={(e) => setFormData({ ...formData, max_budget: e.target.value })}
                        data-testid="max-budget-input"
                      />
                    </div>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="requirements">Grant Requirements *</Label>
                    <Textarea
                      id="requirements"
                      placeholder="Paste or type the grant requirements, application guidelines, evaluation criteria, and any specific formatting instructions..."
                      value={formData.requirements}
                      onChange={(e) => setFormData({ ...formData, requirements: e.target.value })}
                      className="min-h-[150px]"
                      data-testid="requirements-textarea"
                    />
                    <p className="text-xs text-slate-500">
                      Include application guidelines, evaluation criteria, formatting requirements, and any specific sections required.
                    </p>
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="eligibility">Eligibility Criteria</Label>
                    <Textarea
                      id="eligibility"
                      placeholder="Who is eligible to apply? Any restrictions or requirements..."
                      value={formData.eligibility}
                      onChange={(e) => setFormData({ ...formData, eligibility: e.target.value })}
                      className="min-h-[80px]"
                      data-testid="eligibility-textarea"
                    />
                  </div>

                  <div className="flex justify-end gap-3 pt-4">
                    <Button
                      type="button"
                      variant="outline"
                      onClick={() => setShowForm(false)}
                      className="rounded-full"
                    >
                      Cancel
                    </Button>
                    <Button
                      type="submit"
                      disabled={saving}
                      className="bg-slate-900 hover:bg-slate-800 text-white rounded-full"
                      data-testid="save-custom-grant-btn"
                    >
                      {saving ? (
                        <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                      ) : (
                        <Upload className="h-4 w-4 mr-2" />
                      )}
                      Save Template
                    </Button>
                  </div>
                </form>
              </CardContent>
            </Card>
          </motion.div>
        )}

        {/* Custom Grants List */}
        {loading ? (
          <div className="space-y-4">
            {[1, 2].map((i) => (
              <Skeleton key={i} className="h-32 rounded-xl" />
            ))}
          </div>
        ) : customGrants.length > 0 ? (
          <div className="space-y-4">
            {customGrants.map((grant, index) => (
              <motion.div
                key={grant.custom_grant_id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 + index * 0.05 }}
              >
                <Card className="bg-white border-slate-200 hover:shadow-md transition-shadow">
                  <CardContent className="p-6">
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-start gap-4">
                          <div className="bg-purple-100 p-2 rounded-lg hidden sm:block">
                            <Upload className="h-5 w-5 text-purple-600" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <h3 className="font-semibold text-slate-900">{grant.name}</h3>
                            <div className="flex items-center gap-2 mt-1 text-sm text-slate-600">
                              <Building2 className="h-4 w-4" />
                              {grant.organization}
                            </div>
                            {(grant.deadline || grant.max_budget) && (
                              <div className="flex flex-wrap gap-3 mt-2 text-xs text-slate-500">
                                {grant.deadline && (
                                  <span className="flex items-center gap-1">
                                    <Calendar className="h-3 w-3" />
                                    {grant.deadline}
                                  </span>
                                )}
                                {grant.max_budget && (
                                  <span className="flex items-center gap-1">
                                    <DollarSign className="h-3 w-3" />
                                    {grant.max_budget}
                                  </span>
                                )}
                              </div>
                            )}
                            <p className="text-sm text-slate-500 mt-2 line-clamp-2">
                              {grant.requirements}
                            </p>
                          </div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        <Button
                          variant="outline"
                          onClick={() => navigate(`/grants/new?custom=${grant.custom_grant_id}`)}
                          className="rounded-full"
                        >
                          Use Template
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => setDeleteDialog({ open: true, grant })}
                          className="text-red-600 hover:bg-red-50"
                        >
                          <Trash2 className="h-4 w-4" />
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        ) : !showForm && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <Card className="bg-white border-slate-200">
              <CardContent className="p-12 text-center">
                <div className="bg-slate-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Upload className="h-8 w-8 text-slate-400" />
                </div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2">No custom grants yet</h3>
                <p className="text-slate-500 mb-6 max-w-md mx-auto">
                  Add your institutional or local grant requirements to generate tailored applications.
                </p>
                <Button 
                  onClick={() => setShowForm(true)}
                  className="bg-slate-900 hover:bg-slate-800 text-white rounded-full"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  Add Custom Grant
                </Button>
              </CardContent>
            </Card>
          </motion.div>
        )}

        {/* Delete Dialog */}
        <Dialog open={deleteDialog.open} onOpenChange={(open) => setDeleteDialog({ open, grant: null })}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Delete Custom Grant</DialogTitle>
              <DialogDescription>
                Are you sure you want to delete "{deleteDialog.grant?.name}"? This action cannot be undone.
              </DialogDescription>
            </DialogHeader>
            <DialogFooter>
              <Button variant="outline" onClick={() => setDeleteDialog({ open: false, grant: null })}>
                Cancel
              </Button>
              <Button 
                variant="destructive" 
                onClick={handleDelete}
                disabled={deleting}
              >
                {deleting ? <Loader2 className="h-4 w-4 animate-spin mr-2" /> : null}
                Delete
              </Button>
            </DialogFooter>
          </DialogContent>
        </Dialog>
      </div>
    </DashboardLayout>
  );
}
