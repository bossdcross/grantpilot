import { motion } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { 
  Plane, 
  Award, 
  CheckCircle, 
  ArrowRight,
  Sparkles,
  Shield,
  Clock,
  Download,
  BookOpen,
  Search
} from 'lucide-react';

export default function LandingPage() {
  const { login } = useAuth();

  const features = [
    {
      icon: <BookOpen className="h-6 w-6" />,
      title: 'Evidence-Based Writing',
      description: 'AI searches published medical literature to back every claim with real citations.'
    },
    {
      icon: <Award className="h-6 w-6" />,
      title: 'Template Library',
      description: 'NIH, Stanford, Harvard templates with all standard sections pre-formatted.'
    },
    {
      icon: <Sparkles className="h-6 w-6" />,
      title: 'AI Research Assistant',
      description: 'Chat with AI to refine your writing, find evidence, and improve methodology.'
    },
    {
      icon: <Download className="h-6 w-6" />,
      title: 'Export Ready',
      description: 'Download as Word documents or PDFs, formatted for submission.'
    }
  ];

  const benefits = [
    { icon: <Clock className="h-5 w-5" />, text: 'Save 40+ hours per application' },
    { icon: <Shield className="h-5 w-5" />, text: 'Evidence from published research' },
    { icon: <CheckCircle className="h-5 w-5" />, text: 'NIH 2025 compliant templates' }
  ];

  const handleAppleSignIn = () => {
    alert('Apple Sign-In coming soon! Please use Google Sign-In for now.');
  };

  const handleInstitutionalSignIn = () => {
    alert('Institutional Sign-In requires partnership setup. Contact your institution administrator.');
  };

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 bg-white/80 backdrop-blur-md z-50 border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-2">
              <div className="bg-indigo-600 p-2 rounded-lg">
                <Plane className="h-5 w-5 text-white" />
              </div>
              <span className="font-bold text-xl text-slate-900" style={{ fontFamily: 'Chivo, sans-serif' }}>
                GrantPilot
              </span>
            </div>
            <Button 
              onClick={login}
              className="bg-indigo-600 text-white hover:bg-indigo-700 rounded-full px-6"
              data-testid="nav-login-btn"
            >
              Get Started
            </Button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5 }}
            >
              <div className="inline-flex items-center gap-2 bg-indigo-50 text-indigo-700 px-3 py-1 rounded-full text-sm font-medium mb-6">
                <Search className="h-4 w-4" />
                Powered by Published Evidence
              </div>
              <h1 
                className="text-4xl sm:text-5xl lg:text-6xl font-bold text-slate-900 leading-tight"
                style={{ fontFamily: 'Chivo, sans-serif', letterSpacing: '-0.02em' }}
              >
                Evidence-Based IRB & Grant Writing
              </h1>
              <p className="mt-6 text-lg text-slate-600 max-w-xl">
                Draft IRB protocols and grant applications backed by real published evidence. 
                AI searches medical literature to cite relevant studies and strengthen your proposals.
              </p>
              
              <div className="mt-8 space-y-4">
                <div className="flex flex-wrap gap-4">
                  <Button 
                    onClick={login}
                    size="lg"
                    className="bg-indigo-600 text-white hover:bg-indigo-700 rounded-full px-8 py-6 text-lg"
                    data-testid="hero-google-btn"
                  >
                    <svg className="h-5 w-5 mr-2" viewBox="0 0 24 24">
                      <path fill="currentColor" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                      <path fill="currentColor" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                      <path fill="currentColor" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"/>
                      <path fill="currentColor" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"/>
                    </svg>
                    Sign in with Google
                  </Button>
                </div>
                
                <div className="flex flex-wrap gap-3">
                  <Button 
                    onClick={handleAppleSignIn}
                    variant="outline"
                    className="rounded-full border-slate-300"
                    data-testid="hero-apple-btn"
                  >
                    <svg className="h-5 w-5 mr-2" viewBox="0 0 24 24" fill="currentColor">
                      <path d="M18.71 19.5c-.83 1.24-1.71 2.45-3.05 2.47-1.34.03-1.77-.79-3.29-.79-1.53 0-2 .77-3.27.82-1.31.05-2.3-1.32-3.14-2.53C4.25 17 2.94 12.45 4.7 9.39c.87-1.52 2.43-2.48 4.12-2.51 1.28-.02 2.5.87 3.29.87.78 0 2.26-1.07 3.81-.91.65.03 2.47.26 3.64 1.98-.09.06-2.17 1.28-2.15 3.81.03 3.02 2.65 4.03 2.68 4.04-.03.07-.42 1.44-1.38 2.83M13 3.5c.73-.83 1.94-1.46 2.94-1.5.13 1.17-.34 2.35-1.04 3.19-.69.85-1.83 1.51-2.95 1.42-.15-1.15.41-2.35 1.05-3.11z"/>
                    </svg>
                    Apple
                  </Button>
                  <Button 
                    onClick={handleInstitutionalSignIn}
                    variant="outline"
                    className="rounded-full border-slate-300"
                    data-testid="hero-institutional-btn"
                  >
                    <svg className="h-5 w-5 mr-2" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                      <path d="M12 2L2 7l10 5 10-5-10-5z"/>
                      <path d="M2 17l10 5 10-5"/>
                      <path d="M2 12l10 5 10-5"/>
                    </svg>
                    Institutional SSO
                  </Button>
                </div>
              </div>

              <div className="mt-10 flex flex-wrap gap-6">
                {benefits.map((benefit, index) => (
                  <div key={index} className="flex items-center gap-2 text-slate-600">
                    <span className="text-indigo-600">{benefit.icon}</span>
                    <span className="text-sm">{benefit.text}</span>
                  </div>
                ))}
              </div>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ duration: 0.5, delay: 0.2 }}
              className="relative hidden lg:block"
            >
              <div className="relative rounded-2xl overflow-hidden shadow-2xl bg-slate-900 p-6">
                <div className="flex items-center gap-2 mb-4">
                  <div className="w-3 h-3 rounded-full bg-red-500"></div>
                  <div className="w-3 h-3 rounded-full bg-yellow-500"></div>
                  <div className="w-3 h-3 rounded-full bg-green-500"></div>
                </div>
                <div className="space-y-3 font-mono text-sm">
                  <div className="text-slate-400">// Evidence Search</div>
                  <div className="text-indigo-400">query: "efficacy of immunotherapy in NSCLC"</div>
                  <div className="text-slate-400 mt-4">// Found 8 relevant studies</div>
                  <div className="text-green-400">✓ KEYNOTE-024 Trial (NEJM 2016)</div>
                  <div className="text-green-400">✓ CheckMate 057 (Lancet 2015)</div>
                  <div className="text-green-400">✓ PACIFIC Trial (NEJM 2018)</div>
                  <div className="text-slate-400 mt-4">// Synthesizing evidence...</div>
                  <div className="text-white">Ready to draft Background section</div>
                </div>
              </div>
              
              <div className="absolute -bottom-6 -left-6 bg-white rounded-xl shadow-lg p-4 border border-slate-200">
                <div className="flex items-center gap-3">
                  <div className="bg-green-100 p-2 rounded-lg">
                    <CheckCircle className="h-5 w-5 text-green-600" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-slate-900">8 Citations Found</p>
                    <p className="text-xs text-slate-500">From PubMed & trials</p>
                  </div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl sm:text-4xl font-bold text-slate-900" style={{ fontFamily: 'Chivo, sans-serif' }}>
              Research-Backed Writing
            </h2>
            <p className="mt-4 text-lg text-slate-600 max-w-2xl mx-auto">
              Every section of your protocol or grant is informed by real published evidence.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.4, delay: index * 0.1 }}
                viewport={{ once: true }}
                className="bg-slate-50 rounded-xl p-6 hover:shadow-md transition-shadow border border-slate-100"
              >
                <div className="bg-indigo-100 w-12 h-12 rounded-lg flex items-center justify-center text-indigo-600 mb-4">
                  {feature.icon}
                </div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2" style={{ fontFamily: 'Chivo, sans-serif' }}>
                  {feature.title}
                </h3>
                <p className="text-slate-600 text-sm">{feature.description}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Template Library Section */}
      <section className="py-20 bg-slate-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-3xl sm:text-4xl font-bold text-slate-900 mb-6" style={{ fontFamily: 'Chivo, sans-serif' }}>
                Professional Template Library
              </h2>
              <div className="space-y-4">
                {[
                  { name: 'NIH Clinical Trial', desc: 'Phase 2/3 trials with IND/IDE requirements', source: 'NIH IRBO' },
                  { name: 'Stanford Behavioral', desc: 'Social and behavioral research template', source: 'Stanford IRB' },
                  { name: 'Harvard Observational', desc: 'Epidemiological and observational studies', source: 'Harvard CUHS' },
                  { name: 'NIH R01', desc: 'Full research project grant (12 pages)', source: 'NIH' },
                  { name: 'NIH R21', desc: 'Exploratory/developmental research', source: 'NIH' },
                  { name: 'NSF Research', desc: 'National Science Foundation format', source: 'NSF' }
                ].map((template, index) => (
                  <div key={index} className="flex items-start gap-3 p-4 bg-white rounded-lg border border-slate-200">
                    <CheckCircle className="h-5 w-5 text-indigo-600 mt-0.5 flex-shrink-0" />
                    <div className="flex-1">
                      <div className="flex items-center justify-between">
                        <p className="font-medium text-slate-900">{template.name}</p>
                        <span className="text-xs text-indigo-600 bg-indigo-50 px-2 py-1 rounded">{template.source}</span>
                      </div>
                      <p className="text-sm text-slate-600">{template.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="relative">
              <img 
                src="https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=800"
                alt="Medical research"
                className="rounded-2xl shadow-xl"
              />
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-indigo-600">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-6" style={{ fontFamily: 'Chivo, sans-serif' }}>
            Start Writing Evidence-Based Documents Today
          </h2>
          <p className="text-indigo-100 text-lg mb-8 max-w-2xl mx-auto">
            Join researchers using AI to find evidence and write stronger IRB protocols and grant applications.
          </p>
          <Button 
            onClick={login}
            size="lg"
            className="bg-white text-indigo-600 hover:bg-indigo-50 rounded-full px-8 py-6 text-lg"
            data-testid="cta-get-started-btn"
          >
            Get Started Free
            <ArrowRight className="ml-2 h-5 w-5" />
          </Button>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="bg-indigo-600 p-2 rounded-lg">
                <Plane className="h-4 w-4 text-white" />
              </div>
              <span className="font-semibold text-slate-900">GrantPilot</span>
            </div>
            <p className="text-sm text-slate-500">© 2025 GrantPilot. All rights reserved.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
