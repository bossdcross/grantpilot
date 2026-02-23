import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import DashboardLayout from '../components/DashboardLayout';
import { Button } from '../components/ui/button';
import { Card, CardContent } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Input } from '../components/ui/input';
import { Skeleton } from '../components/ui/skeleton';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '../components/ui/dialog';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '../components/ui/dropdown-menu';
import { toast } from 'sonner';
import {
  Award,
  Plus,
  Search,
  MoreVertical,
  Edit,
  Trash2,
  Download,
  Clock,
  Loader2
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const grantTypeLabels = {
  nih_r01: 'NIH R01',
  nih_r21: 'NIH R21',
  nih_k: 'NIH K Award',
  nsf: 'NSF',
  foundation: 'Foundation',
  custom: 'Custom'
};

export default function GrantsList() {
  const navigate = useNavigate();
  const [grants, setGrants] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [deleteDialog, setDeleteDialog] = useState({ open: false, grant: null });
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    fetchGrants();
  }, []);

  const fetchGrants = async () => {
    try {
      const response = await fetch(`${API}/grants`, {
        credentials: 'include'
      });
      if (response.ok) {
        const data = await response.json();
        setGrants(data);
      }
    } catch (error) {
      console.error('Error fetching grants:', error);
      toast.error('Failed to load grants');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteDialog.grant) return;
    
    setDeleting(true);
    try {
      const response = await fetch(`${API}/grants/${deleteDialog.grant.grant_id}`, {
        method: 'DELETE',
        credentials: 'include'
      });
      
      if (response.ok) {
        toast.success('Grant deleted');
        setGrants(grants.filter(g => g.grant_id !== deleteDialog.grant.grant_id));
      } else {
        toast.error('Failed to delete grant');
      }
    } catch (error) {
      console.error('Error deleting grant:', error);
      toast.error('Failed to delete grant');
    } finally {
      setDeleting(false);
      setDeleteDialog({ open: false, grant: null });
    }
  };

  const getStatusBadge = (status) => {
    const styles = {
      draft: 'bg-amber-50 text-amber-700 border-amber-200',
      in_review: 'bg-blue-50 text-blue-700 border-blue-200',
      submitted: 'bg-teal-50 text-teal-700 border-teal-200'
    };
    return styles[status] || styles.draft;
  };

  const getGrantTypeBadge = (type) => {
    const colors = {
      nih_r01: 'bg-blue-100 text-blue-700',
      nih_r21: 'bg-blue-100 text-blue-700',
      nih_k: 'bg-purple-100 text-purple-700',
      nsf: 'bg-green-100 text-green-700',
      foundation: 'bg-orange-100 text-orange-700',
      custom: 'bg-slate-100 text-slate-700'
    };
    return colors[type] || colors.custom;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  const filteredGrants = grants.filter(g =>
    g.title?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <DashboardLayout>
      <div className="max-w-6xl mx-auto" data-testid="grants-list">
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
              Grant Applications
            </h1>
            <p className="text-slate-600 mt-1">
              Create and manage your grant application documents.
            </p>
          </div>
          <Button 
            onClick={() => navigate('/grants/new')}
            className="bg-slate-900 hover:bg-slate-800 text-white rounded-full"
            data-testid="new-grant-btn"
          >
            <Plus className="h-4 w-4 mr-2" />
            New Grant
          </Button>
        </motion.div>

        {/* Search */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="mb-6"
        >
          <div className="relative">
            <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 h-4 w-4 text-slate-400" />
            <Input
              placeholder="Search grants..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 rounded-lg"
              data-testid="search-grants"
            />
          </div>
        </motion.div>

        {/* Grants List */}
        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <Skeleton key={i} className="h-24 rounded-xl" />
            ))}
          </div>
        ) : filteredGrants.length > 0 ? (
          <div className="space-y-4">
            {filteredGrants.map((grant, index) => (
              <motion.div
                key={grant.grant_id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 + index * 0.05 }}
              >
                <Card className="bg-white border-slate-200 hover:shadow-md transition-shadow">
                  <CardContent className="p-4 sm:p-6">
                    <div className="flex items-start justify-between gap-4">
                      <Link 
                        to={`/grants/${grant.grant_id}`}
                        className="flex-1 min-w-0"
                      >
                        <div className="flex items-start gap-4">
                          <div className="bg-teal-100 p-2 rounded-lg hidden sm:block">
                            <Award className="h-5 w-5 text-teal-600" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <h3 className="font-semibold text-slate-900 hover:text-teal-600 transition-colors truncate">
                              {grant.title}
                            </h3>
                            <div className="flex flex-wrap items-center gap-2 mt-2">
                              <Badge variant="outline" className={getStatusBadge(grant.status)}>
                                {grant.status?.replace('_', ' ')}
                              </Badge>
                              <span className={`text-xs px-2 py-1 rounded ${getGrantTypeBadge(grant.grant_type)}`}>
                                {grantTypeLabels[grant.grant_type] || grant.grant_type}
                              </span>
                            </div>
                            <div className="flex items-center gap-2 mt-2">
                              <Clock className="h-3 w-3 text-slate-400" />
                              <span className="text-xs text-slate-500">
                                Updated {formatDate(grant.updated_at)}
                              </span>
                            </div>
                          </div>
                        </div>
                      </Link>
                      
                      <DropdownMenu>
                        <DropdownMenuTrigger asChild>
                          <Button variant="ghost" size="icon" className="flex-shrink-0">
                            <MoreVertical className="h-4 w-4" />
                          </Button>
                        </DropdownMenuTrigger>
                        <DropdownMenuContent align="end">
                          <DropdownMenuItem onClick={() => navigate(`/grants/${grant.grant_id}`)}>
                            <Edit className="h-4 w-4 mr-2" />
                            Edit
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => window.open(`${API}/export/grant/${grant.grant_id}/docx`, '_blank')}>
                            <Download className="h-4 w-4 mr-2" />
                            Download Word
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => window.open(`${API}/export/grant/${grant.grant_id}/pdf`, '_blank')}>
                            <Download className="h-4 w-4 mr-2" />
                            Download PDF
                          </DropdownMenuItem>
                          <DropdownMenuItem 
                            onClick={() => setDeleteDialog({ open: true, grant })}
                            className="text-red-600"
                          >
                            <Trash2 className="h-4 w-4 mr-2" />
                            Delete
                          </DropdownMenuItem>
                        </DropdownMenuContent>
                      </DropdownMenu>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            ))}
          </div>
        ) : (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <Card className="bg-white border-slate-200">
              <CardContent className="p-12 text-center">
                <div className="bg-slate-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4">
                  <Award className="h-8 w-8 text-slate-400" />
                </div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2">No grants yet</h3>
                <p className="text-slate-500 mb-6">Create your first grant application to get started.</p>
                <Button 
                  onClick={() => navigate('/grants/new')}
                  className="bg-slate-900 hover:bg-slate-800 text-white rounded-full"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  Create Grant
                </Button>
              </CardContent>
            </Card>
          </motion.div>
        )}

        {/* Delete Dialog */}
        <Dialog open={deleteDialog.open} onOpenChange={(open) => setDeleteDialog({ open, grant: null })}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Delete Grant</DialogTitle>
              <DialogDescription>
                Are you sure you want to delete "{deleteDialog.grant?.title}"? This action cannot be undone.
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
