import { useState, useEffect } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import DashboardLayout from '../components/DashboardLayout';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Badge } from '../components/ui/badge';
import { Skeleton } from '../components/ui/skeleton';
import {
  FileText,
  Award,
  Upload,
  Plus,
  ArrowRight,
  Clock,
  AlertCircle
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function Dashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [stats, setStats] = useState(null);
  const [credentials, setCredentials] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [statsRes, credRes] = await Promise.all([
          fetch(`${API}/dashboard/stats`, { credentials: 'include' }),
          fetch(`${API}/credentials`, { credentials: 'include' })
        ]);
        
        if (statsRes.ok) {
          const statsData = await statsRes.json();
          setStats(statsData);
        }
        
        if (credRes.ok) {
          const credData = await credRes.json();
          setCredentials(credData);
        }
      } catch (error) {
        console.error('Error fetching dashboard data:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const getStatusBadge = (status) => {
    const styles = {
      draft: 'bg-amber-50 text-amber-700 border-amber-200',
      in_review: 'bg-blue-50 text-blue-700 border-blue-200',
      approved: 'bg-teal-50 text-teal-700 border-teal-200',
      submitted: 'bg-blue-50 text-blue-700 border-blue-200'
    };
    return styles[status] || styles.draft;
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric'
    });
  };

  return (
    <DashboardLayout>
      <div className="max-w-6xl mx-auto" data-testid="dashboard">
        {/* Welcome Section */}
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 
            className="text-2xl sm:text-3xl font-bold text-slate-900"
            style={{ fontFamily: 'Chivo, sans-serif' }}
          >
            Welcome back, {user?.name?.split(' ')[0] || 'Researcher'}
          </h1>
          <p className="text-slate-600 mt-1">
            Manage your IRB protocols and grant applications.
          </p>
        </motion.div>

        {/* Credentials Alert */}
        {!loading && !credentials && (
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            className="mb-6"
          >
            <Card className="border-amber-200 bg-amber-50">
              <CardContent className="p-4 flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <AlertCircle className="h-5 w-5 text-amber-600" />
                  <div>
                    <p className="font-medium text-amber-900">Complete Your Profile</p>
                    <p className="text-sm text-amber-700">Add your physician credentials to get started.</p>
                  </div>
                </div>
                <Button 
                  onClick={() => navigate('/profile')}
                  className="bg-amber-600 hover:bg-amber-700 text-white rounded-full"
                  data-testid="complete-profile-btn"
                >
                  Add Credentials
                </Button>
              </CardContent>
            </Card>
          </motion.div>
        )}

        {/* Stats Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
          {loading ? (
            <>
              <Skeleton className="h-24 rounded-xl" />
              <Skeleton className="h-24 rounded-xl" />
              <Skeleton className="h-24 rounded-xl" />
            </>
          ) : (
            <>
              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 }}
              >
                <Card className="bg-white border-slate-200 hover:shadow-md transition-shadow cursor-pointer" onClick={() => navigate('/irb-protocols')}>
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-slate-600">IRB Protocols</p>
                        <p className="text-3xl font-bold text-slate-900 mt-1">{stats?.irb_count || 0}</p>
                      </div>
                      <div className="bg-blue-100 p-3 rounded-xl">
                        <FileText className="h-6 w-6 text-blue-600" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>

              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.2 }}
              >
                <Card className="bg-white border-slate-200 hover:shadow-md transition-shadow cursor-pointer" onClick={() => navigate('/grants')}>
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-slate-600">Grant Applications</p>
                        <p className="text-3xl font-bold text-slate-900 mt-1">{stats?.grant_count || 0}</p>
                      </div>
                      <div className="bg-teal-100 p-3 rounded-xl">
                        <Award className="h-6 w-6 text-teal-600" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>

              <motion.div
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.3 }}
              >
                <Card className="bg-white border-slate-200 hover:shadow-md transition-shadow cursor-pointer" onClick={() => navigate('/custom-grants')}>
                  <CardContent className="p-6">
                    <div className="flex items-center justify-between">
                      <div>
                        <p className="text-sm text-slate-600">Custom Grants</p>
                        <p className="text-3xl font-bold text-slate-900 mt-1">{stats?.custom_grant_count || 0}</p>
                      </div>
                      <div className="bg-purple-100 p-3 rounded-xl">
                        <Upload className="h-6 w-6 text-purple-600" />
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            </>
          )}
        </div>

        {/* Quick Actions */}
        <div className="grid md:grid-cols-2 gap-6 mb-8">
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
          >
            <Card className="bg-slate-900 text-white border-0">
              <CardContent className="p-6">
                <FileText className="h-8 w-8 mb-4" />
                <h3 className="text-xl font-semibold mb-2" style={{ fontFamily: 'Chivo, sans-serif' }}>
                  Create IRB Protocol
                </h3>
                <p className="text-slate-300 text-sm mb-4">
                  Generate a comprehensive IRB protocol with AI assistance.
                </p>
                <Button 
                  onClick={() => navigate('/irb-protocols/new')}
                  className="bg-white text-slate-900 hover:bg-slate-100 rounded-full"
                  data-testid="create-irb-btn"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  New Protocol
                </Button>
              </CardContent>
            </Card>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.5 }}
          >
            <Card className="bg-blue-600 text-white border-0">
              <CardContent className="p-6">
                <Award className="h-8 w-8 mb-4" />
                <h3 className="text-xl font-semibold mb-2" style={{ fontFamily: 'Chivo, sans-serif' }}>
                  Create Grant Application
                </h3>
                <p className="text-blue-100 text-sm mb-4">
                  NIH, NSF, Foundation, or custom grant applications.
                </p>
                <Button 
                  onClick={() => navigate('/grants/new')}
                  className="bg-white text-blue-600 hover:bg-blue-50 rounded-full"
                  data-testid="create-grant-btn"
                >
                  <Plus className="h-4 w-4 mr-2" />
                  New Application
                </Button>
              </CardContent>
            </Card>
          </motion.div>
        </div>

        {/* Recent Documents */}
        <div className="grid md:grid-cols-2 gap-6">
          {/* Recent IRB Protocols */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.6 }}
          >
            <Card className="bg-white border-slate-200">
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-lg" style={{ fontFamily: 'Chivo, sans-serif' }}>
                    Recent IRB Protocols
                  </CardTitle>
                  <Link to="/irb-protocols" className="text-sm text-blue-600 hover:underline flex items-center gap-1">
                    View all <ArrowRight className="h-3 w-3" />
                  </Link>
                </div>
              </CardHeader>
              <CardContent>
                {loading ? (
                  <div className="space-y-3">
                    <Skeleton className="h-16 rounded-lg" />
                    <Skeleton className="h-16 rounded-lg" />
                  </div>
                ) : stats?.recent_irb?.length > 0 ? (
                  <div className="space-y-3">
                    {stats.recent_irb.map((protocol) => (
                      <Link
                        key={protocol.protocol_id}
                        to={`/irb-protocols/${protocol.protocol_id}`}
                        className="block p-3 rounded-lg border border-slate-200 hover:border-blue-200 hover:bg-blue-50/50 transition-colors"
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex-1 min-w-0">
                            <p className="font-medium text-slate-900 truncate">{protocol.title}</p>
                            <div className="flex items-center gap-2 mt-1">
                              <Clock className="h-3 w-3 text-slate-400" />
                              <span className="text-xs text-slate-500">
                                {formatDate(protocol.updated_at)}
                              </span>
                            </div>
                          </div>
                          <Badge variant="outline" className={getStatusBadge(protocol.status)}>
                            {protocol.status?.replace('_', ' ')}
                          </Badge>
                        </div>
                      </Link>
                    ))}
                  </div>
                ) : (
                  <p className="text-slate-500 text-sm py-4 text-center">No protocols yet</p>
                )}
              </CardContent>
            </Card>
          </motion.div>

          {/* Recent Grants */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.7 }}
          >
            <Card className="bg-white border-slate-200">
              <CardHeader className="pb-2">
                <div className="flex items-center justify-between">
                  <CardTitle className="text-lg" style={{ fontFamily: 'Chivo, sans-serif' }}>
                    Recent Grant Applications
                  </CardTitle>
                  <Link to="/grants" className="text-sm text-blue-600 hover:underline flex items-center gap-1">
                    View all <ArrowRight className="h-3 w-3" />
                  </Link>
                </div>
              </CardHeader>
              <CardContent>
                {loading ? (
                  <div className="space-y-3">
                    <Skeleton className="h-16 rounded-lg" />
                    <Skeleton className="h-16 rounded-lg" />
                  </div>
                ) : stats?.recent_grants?.length > 0 ? (
                  <div className="space-y-3">
                    {stats.recent_grants.map((grant) => (
                      <Link
                        key={grant.grant_id}
                        to={`/grants/${grant.grant_id}`}
                        className="block p-3 rounded-lg border border-slate-200 hover:border-teal-200 hover:bg-teal-50/50 transition-colors"
                      >
                        <div className="flex items-start justify-between">
                          <div className="flex-1 min-w-0">
                            <p className="font-medium text-slate-900 truncate">{grant.title}</p>
                            <div className="flex items-center gap-2 mt-1">
                              <span className="text-xs text-slate-500 uppercase">
                                {grant.grant_type?.replace('_', ' ')}
                              </span>
                            </div>
                          </div>
                          <Badge variant="outline" className={getStatusBadge(grant.status)}>
                            {grant.status?.replace('_', ' ')}
                          </Badge>
                        </div>
                      </Link>
                    ))}
                  </div>
                ) : (
                  <p className="text-slate-500 text-sm py-4 text-center">No grants yet</p>
                )}
              </CardContent>
            </Card>
          </motion.div>
        </div>
      </div>
    </DashboardLayout>
  );
}
