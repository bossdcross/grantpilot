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
  FileText,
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

export default function IRBProtocolsList() {
  const navigate = useNavigate();
  const [protocols, setProtocols] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [deleteDialog, setDeleteDialog] = useState({ open: false, protocol: null });
  const [deleting, setDeleting] = useState(false);

  useEffect(() => {
    fetchProtocols();
  }, []);

  const fetchProtocols = async () => {
    try {
      const response = await fetch(`${API}/irb-protocols`, {
        credentials: 'include'
      });
      if (response.ok) {
        const data = await response.json();
        setProtocols(data);
      }
    } catch (error) {
      console.error('Error fetching protocols:', error);
      toast.error('Failed to load protocols');
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async () => {
    if (!deleteDialog.protocol) return;
    
    setDeleting(true);
    try {
      const response = await fetch(`${API}/irb-protocols/${deleteDialog.protocol.protocol_id}`, {
        method: 'DELETE',
        credentials: 'include'
      });
      
      if (response.ok) {
        toast.success('Protocol deleted');
        setProtocols(protocols.filter(p => p.protocol_id !== deleteDialog.protocol.protocol_id));
      } else {
        toast.error('Failed to delete protocol');
      }
    } catch (error) {
      console.error('Error deleting protocol:', error);
      toast.error('Failed to delete protocol');
    } finally {
      setDeleting(false);
      setDeleteDialog({ open: false, protocol: null });
    }
  };

  const getStatusBadge = (status) => {
    const styles = {
      draft: 'bg-amber-50 text-amber-700 border-amber-200',
      in_review: 'bg-blue-50 text-blue-700 border-blue-200',
      approved: 'bg-teal-50 text-teal-700 border-teal-200'
    };
    return styles[status] || styles.draft;
  };

  const getStudyTypeBadge = (type) => {
    const types = {
      biomedical: 'Biomedical',
      social_behavioral: 'Social/Behavioral',
      data_only: 'Data/Specimen Only'
    };
    return types[type] || type;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  const filteredProtocols = protocols.filter(p =>
    p.title?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <DashboardLayout>
      <div className="max-w-6xl mx-auto" data-testid="irb-protocols-list">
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
              IRB Protocols
            </h1>
            <p className="text-slate-600 mt-1">
              Create and manage your IRB protocol documents.
            </p>
          </div>
          <Button 
            onClick={() => navigate('/irb-protocols/new')}
            className="bg-slate-900 hover:bg-slate-800 text-white rounded-full"
            data-testid="new-protocol-btn"
          >
            <Plus className="h-4 w-4 mr-2" />
            New Protocol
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
              placeholder="Search protocols..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10 rounded-lg"
              data-testid="search-protocols"
            />
          </div>
        </motion.div>

        {/* Protocols List */}
        {loading ? (
          <div className="space-y-4">
            {[1, 2, 3].map((i) => (
              <Skeleton key={i} className="h-24 rounded-xl" />
            ))}
          </div>
        ) : filteredProtocols.length > 0 ? (
          <div className="space-y-4">
            {filteredProtocols.map((protocol, index) => (
              <motion.div
                key={protocol.protocol_id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 + index * 0.05 }}
              >
                <Card className="bg-white border-slate-200 hover:shadow-md transition-shadow">
                  <CardContent className="p-4 sm:p-6">
                    <div className="flex items-start justify-between gap-4">
                      <Link 
                        to={`/irb-protocols/${protocol.protocol_id}`}
                        className="flex-1 min-w-0"
                      >
                        <div className="flex items-start gap-4">
                          <div className="bg-blue-100 p-2 rounded-lg hidden sm:block">
                            <FileText className="h-5 w-5 text-blue-600" />
                          </div>
                          <div className="flex-1 min-w-0">
                            <h3 className="font-semibold text-slate-900 hover:text-blue-600 transition-colors truncate">
                              {protocol.title}
                            </h3>
                            <div className="flex flex-wrap items-center gap-2 mt-2">
                              <Badge variant="outline" className={getStatusBadge(protocol.status)}>
                                {protocol.status?.replace('_', ' ')}
                              </Badge>
                              <span className="text-xs text-slate-500 bg-slate-100 px-2 py-1 rounded">
                                {getStudyTypeBadge(protocol.study_type)}
                              </span>
                            </div>
                            <div className="flex items-center gap-2 mt-2">
                              <Clock className="h-3 w-3 text-slate-400" />
                              <span className="text-xs text-slate-500">
                                Updated {formatDate(protocol.updated_at)}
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
                          <DropdownMenuItem onClick={() => navigate(`/irb-protocols/${protocol.protocol_id}`)}>
                            <Edit className="h-4 w-4 mr-2" />
                            Edit
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => window.open(`${API}/export/irb/${protocol.protocol_id}/docx`, '_blank')}>
                            <Download className="h-4 w-4 mr-2" />
                            Download Word
                          </DropdownMenuItem>
                          <DropdownMenuItem onClick={() => window.open(`${API}/export/irb/${protocol.protocol_id}/pdf`, '_blank')}>
                            <Download className="h-4 w-4 mr-2" />
                            Download PDF
                          </DropdownMenuItem>
                          <DropdownMenuItem 
                            onClick={() => setDeleteDialog({ open: true, protocol })}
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
                  <FileText className="h-8 w-8 text-slate-400" />
                </div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2">No protocols yet</h3>
                <p className="text-slate-500 mb-6">Create your first IRB protocol to get started.</p>
                <Button 
                  onClick={() => navigate('/irb-protocols/new')}
                  className="bg-slate-900 hover:bg-slate-800 text-white rounded-full"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  Create Protocol
                </Button>
              </CardContent>
            </Card>
          </motion.div>
        )}

        {/* Delete Dialog */}
        <Dialog open={deleteDialog.open} onOpenChange={(open) => setDeleteDialog({ open, protocol: null })}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Delete Protocol</DialogTitle>
              <DialogDescription>
                Are you sure you want to delete "{deleteDialog.protocol?.title}"? This action cannot be undone.
              </DialogDescription>
            </DialogHeader>
            <DialogFooter>
              <Button variant="outline" onClick={() => setDeleteDialog({ open: false, protocol: null })}>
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
