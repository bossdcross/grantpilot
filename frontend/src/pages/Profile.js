import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import DashboardLayout from '../components/DashboardLayout';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Avatar, AvatarFallback, AvatarImage } from '../components/ui/avatar';
import { Badge } from '../components/ui/badge';
import { Separator } from '../components/ui/separator';
import { toast } from 'sonner';
import {
  User,
  Building2,
  Stethoscope,
  Save,
  CheckCircle,
  LogOut,
  Loader2,
  AlertCircle,
  Search
} from 'lucide-react';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const specialties = [
  'Allergy and Immunology',
  'Anesthesiology',
  'Cardiology',
  'Dermatology',
  'Emergency Medicine',
  'Endocrinology',
  'Family Medicine',
  'Gastroenterology',
  'General Surgery',
  'Geriatric Medicine',
  'Hematology',
  'Infectious Disease',
  'Internal Medicine',
  'Nephrology',
  'Neurology',
  'Obstetrics and Gynecology',
  'Oncology',
  'Ophthalmology',
  'Orthopedic Surgery',
  'Otolaryngology',
  'Pathology',
  'Pediatrics',
  'Physical Medicine',
  'Plastic Surgery',
  'Psychiatry',
  'Pulmonology',
  'Radiology',
  'Rheumatology',
  'Thoracic Surgery',
  'Urology',
  'Vascular Surgery',
  'Other'
];

const usStates = [
  'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
  'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
  'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
  'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
  'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY', 'DC'
];

export default function Profile() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [validatingNpi, setValidatingNpi] = useState(false);
  const [npiValidation, setNpiValidation] = useState(null);
  const [credentials, setCredentials] = useState({
    npi_number: '',
    institution: '',
    department: '',
    specialty: '',
    license_number: '',
    license_state: '',
    position_title: '',
    years_experience: ''
  });

  useEffect(() => {
    const fetchCredentials = async () => {
      try {
        const response = await fetch(`${API}/credentials`, {
          credentials: 'include'
        });
        if (response.ok) {
          const data = await response.json();
          if (data) {
            setCredentials({
              npi_number: data.npi_number || '',
              institution: data.institution || '',
              department: data.department || '',
              specialty: data.specialty || '',
              license_number: data.license_number || '',
              license_state: data.license_state || '',
              position_title: data.position_title || '',
              years_experience: data.years_experience?.toString() || ''
            });
            if (data.npi_verified) {
              setNpiValidation({
                valid: true,
                provider_name: data.npi_provider_name
              });
            }
          }
        }
      } catch (error) {
        console.error('Error fetching credentials:', error);
      } finally {
        setLoading(false);
      }
    };

    fetchCredentials();
  }, []);

  const validateNpi = async () => {
    if (!credentials.npi_number || credentials.npi_number.length !== 10) {
      toast.error('Please enter a valid 10-digit NPI number');
      return;
    }

    setValidatingNpi(true);
    setNpiValidation(null);

    try {
      const response = await fetch(`${API}/npi/validate/${credentials.npi_number}`, {
        credentials: 'include'
      });
      
      if (response.ok) {
        const data = await response.json();
        setNpiValidation(data);
        
        if (data.valid) {
          toast.success('NPI verified successfully!');
          // Auto-fill some fields if available
          if (data.specialty && !credentials.specialty) {
            setCredentials(prev => ({ ...prev, specialty: data.specialty }));
          }
          if (data.organization && !credentials.institution) {
            setCredentials(prev => ({ ...prev, institution: data.organization }));
          }
        } else {
          toast.error(data.error || 'NPI not found in NPPES registry');
        }
      }
    } catch (error) {
      console.error('Error validating NPI:', error);
      toast.error('Failed to validate NPI');
    } finally {
      setValidatingNpi(false);
    }
  };

  const handleSave = async () => {
    if (!credentials.npi_number || !credentials.institution || !credentials.department || !credentials.specialty) {
      toast.error('Please fill in all required fields');
      return;
    }

    setSaving(true);
    try {
      const response = await fetch(`${API}/credentials`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        credentials: 'include',
        body: JSON.stringify({
          ...credentials,
          years_experience: credentials.years_experience ? parseInt(credentials.years_experience) : null
        })
      });

      if (response.ok) {
        const data = await response.json();
        if (data.npi_verified) {
          setNpiValidation({ valid: true, provider_name: data.npi_provider_name });
        }
        toast.success('Credentials saved successfully');
      } else {
        toast.error('Failed to save credentials');
      }
    } catch (error) {
      console.error('Error saving credentials:', error);
      toast.error('Failed to save credentials');
    } finally {
      setSaving(false);
    }
  };

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  return (
    <DashboardLayout>
      <div className="max-w-4xl mx-auto" data-testid="profile-page">
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 
            className="text-2xl sm:text-3xl font-bold text-slate-900"
            style={{ fontFamily: 'Chivo, sans-serif' }}
          >
            Profile & Credentials
          </h1>
          <p className="text-slate-600 mt-1">
            Manage your physician credentials for document generation.
          </p>
        </motion.div>

        <div className="space-y-6">
          {/* User Info Card */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
          >
            <Card className="bg-white border-slate-200">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <User className="h-5 w-5 text-blue-600" />
                  Account Information
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-4">
                  <Avatar className="h-16 w-16">
                    <AvatarImage src={user?.picture} />
                    <AvatarFallback className="bg-blue-100 text-blue-600 text-xl">
                      {user?.name?.charAt(0) || 'U'}
                    </AvatarFallback>
                  </Avatar>
                  <div>
                    <p className="font-semibold text-lg text-slate-900">{user?.name}</p>
                    <p className="text-slate-600">{user?.email}</p>
                    <Badge variant="outline" className="mt-2 bg-green-50 text-green-700 border-green-200">
                      <CheckCircle className="h-3 w-3 mr-1" />
                      Google Account Verified
                    </Badge>
                  </div>
                </div>
              </CardContent>
            </Card>
          </motion.div>

          {/* Credentials Form */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
          >
            <Card className="bg-white border-slate-200">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Stethoscope className="h-5 w-5 text-teal-600" />
                  Physician Credentials
                </CardTitle>
                <CardDescription>
                  Your credentials are used to personalize generated documents. NPI is validated against the NPPES registry.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-6">
                {loading ? (
                  <div className="flex items-center justify-center py-8">
                    <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
                  </div>
                ) : (
                  <>
                    {/* NPI Number with Validation */}
                    <div className="space-y-2">
                      <Label htmlFor="npi" className="flex items-center gap-1">
                        NPI Number <span className="text-red-500">*</span>
                      </Label>
                      <div className="flex gap-2">
                        <Input
                          id="npi"
                          placeholder="1234567890"
                          value={credentials.npi_number}
                          onChange={(e) => {
                            setCredentials({ ...credentials, npi_number: e.target.value });
                            setNpiValidation(null);
                          }}
                          className="font-mono tracking-wider flex-1"
                          maxLength={10}
                          data-testid="npi-input"
                        />
                        <Button
                          type="button"
                          variant="outline"
                          onClick={validateNpi}
                          disabled={validatingNpi || credentials.npi_number.length !== 10}
                          className="rounded-full"
                          data-testid="validate-npi-btn"
                        >
                          {validatingNpi ? (
                            <Loader2 className="h-4 w-4 animate-spin" />
                          ) : (
                            <Search className="h-4 w-4" />
                          )}
                          <span className="ml-2 hidden sm:inline">Verify NPI</span>
                        </Button>
                      </div>
                      
                      {/* NPI Validation Result */}
                      {npiValidation && (
                        <div className={`flex items-start gap-2 p-3 rounded-lg ${
                          npiValidation.valid 
                            ? 'bg-teal-50 border border-teal-200' 
                            : 'bg-red-50 border border-red-200'
                        }`}>
                          {npiValidation.valid ? (
                            <>
                              <CheckCircle className="h-5 w-5 text-teal-600 flex-shrink-0 mt-0.5" />
                              <div>
                                <p className="font-medium text-teal-900">NPI Verified</p>
                                {npiValidation.provider_name && (
                                  <p className="text-sm text-teal-700">{npiValidation.provider_name}</p>
                                )}
                                {npiValidation.specialty && (
                                  <p className="text-sm text-teal-600">{npiValidation.specialty}</p>
                                )}
                                {npiValidation.address && (
                                  <p className="text-xs text-teal-600">{npiValidation.address}</p>
                                )}
                              </div>
                            </>
                          ) : (
                            <>
                              <AlertCircle className="h-5 w-5 text-red-600 flex-shrink-0 mt-0.5" />
                              <div>
                                <p className="font-medium text-red-900">Verification Failed</p>
                                <p className="text-sm text-red-700">{npiValidation.error}</p>
                              </div>
                            </>
                          )}
                        </div>
                      )}
                      
                      <p className="text-xs text-slate-500">
                        10-digit National Provider Identifier - Validated via NPPES Registry
                      </p>
                    </div>

                    <Separator />

                    {/* Institution & Department */}
                    <div className="grid md:grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label htmlFor="institution" className="flex items-center gap-1">
                          <Building2 className="h-4 w-4" />
                          Institution <span className="text-red-500">*</span>
                        </Label>
                        <Input
                          id="institution"
                          placeholder="Harvard Medical School"
                          value={credentials.institution}
                          onChange={(e) => setCredentials({ ...credentials, institution: e.target.value })}
                          data-testid="institution-input"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="department" className="flex items-center gap-1">
                          Department <span className="text-red-500">*</span>
                        </Label>
                        <Input
                          id="department"
                          placeholder="Department of Medicine"
                          value={credentials.department}
                          onChange={(e) => setCredentials({ ...credentials, department: e.target.value })}
                          data-testid="department-input"
                        />
                      </div>
                    </div>

                    {/* Specialty & Position */}
                    <div className="grid md:grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label htmlFor="specialty" className="flex items-center gap-1">
                          Specialty <span className="text-red-500">*</span>
                        </Label>
                        <Select
                          value={credentials.specialty}
                          onValueChange={(value) => setCredentials({ ...credentials, specialty: value })}
                        >
                          <SelectTrigger data-testid="specialty-select">
                            <SelectValue placeholder="Select specialty" />
                          </SelectTrigger>
                          <SelectContent>
                            {specialties.map((spec) => (
                              <SelectItem key={spec} value={spec}>
                                {spec}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="position">Position Title</Label>
                        <Input
                          id="position"
                          placeholder="Associate Professor"
                          value={credentials.position_title}
                          onChange={(e) => setCredentials({ ...credentials, position_title: e.target.value })}
                          data-testid="position-input"
                        />
                      </div>
                    </div>

                    {/* License Info */}
                    <div className="grid md:grid-cols-3 gap-4">
                      <div className="space-y-2">
                        <Label htmlFor="license">License Number</Label>
                        <Input
                          id="license"
                          placeholder="MD123456"
                          value={credentials.license_number}
                          onChange={(e) => setCredentials({ ...credentials, license_number: e.target.value })}
                          className="font-mono"
                          data-testid="license-input"
                        />
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="state">License State</Label>
                        <Select
                          value={credentials.license_state}
                          onValueChange={(value) => setCredentials({ ...credentials, license_state: value })}
                        >
                          <SelectTrigger data-testid="state-select">
                            <SelectValue placeholder="State" />
                          </SelectTrigger>
                          <SelectContent>
                            {usStates.map((state) => (
                              <SelectItem key={state} value={state}>
                                {state}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                      <div className="space-y-2">
                        <Label htmlFor="experience">Years of Experience</Label>
                        <Input
                          id="experience"
                          type="number"
                          placeholder="10"
                          min="0"
                          max="60"
                          value={credentials.years_experience}
                          onChange={(e) => setCredentials({ ...credentials, years_experience: e.target.value })}
                          data-testid="experience-input"
                        />
                      </div>
                    </div>

                    <div className="flex justify-end pt-4">
                      <Button
                        onClick={handleSave}
                        disabled={saving}
                        className="bg-slate-900 hover:bg-slate-800 text-white rounded-full px-6"
                        data-testid="save-credentials-btn"
                      >
                        {saving ? (
                          <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                        ) : (
                          <Save className="h-4 w-4 mr-2" />
                        )}
                        Save Credentials
                      </Button>
                    </div>
                  </>
                )}
              </CardContent>
            </Card>
          </motion.div>

          {/* Logout Section */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
          >
            <Card className="bg-white border-slate-200">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium text-slate-900">Sign Out</p>
                    <p className="text-sm text-slate-500">Sign out of your account on this device.</p>
                  </div>
                  <Button
                    variant="outline"
                    onClick={handleLogout}
                    className="border-red-200 text-red-600 hover:bg-red-50 rounded-full"
                    data-testid="logout-btn"
                  >
                    <LogOut className="h-4 w-4 mr-2" />
                    Sign Out
                  </Button>
                </div>
              </CardContent>
            </Card>
          </motion.div>
        </div>
      </div>
    </DashboardLayout>
  );
}
