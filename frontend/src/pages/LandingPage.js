import { motion } from 'framer-motion';
import { useAuth } from '../contexts/AuthContext';
import { Button } from '../components/ui/button';
import { 
  FileText, 
  Award, 
  CheckCircle, 
  ArrowRight,
  Sparkles,
  Shield,
  Clock,
  Download
} from 'lucide-react';

export default function LandingPage() {
  const { login } = useAuth();

  const features = [
    {
      icon: <FileText className="h-6 w-6" />,
      title: 'IRB Protocol Generator',
      description: 'Create comprehensive IRB protocols with AI assistance. All standard sections included.'
    },
    {
      icon: <Award className="h-6 w-6" />,
      title: 'Grant Applications',
      description: 'NIH R01, R21, K Awards, NSF, and Foundation grants. Upload custom requirements too.'
    },
    {
      icon: <Sparkles className="h-6 w-6" />,
      title: 'AI-Powered Writing',
      description: 'GPT-5.2 generates professional content tailored to your credentials and research.'
    },
    {
      icon: <Download className="h-6 w-6" />,
      title: 'Export Ready',
      description: 'Download as Word documents or PDFs, formatted for submission.'
    }
  ];

  const benefits = [
    { icon: <Clock className="h-5 w-5" />, text: 'Save 40+ hours per application' },
    { icon: <Shield className="h-5 w-5" />, text: 'HIPAA-compliant platform' },
    { icon: <CheckCircle className="h-5 w-5" />, text: 'Based on NIH 2025 guidelines' }
  ];

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 bg-white/80 backdrop-blur-md z-50 border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-2">
              <div className="bg-slate-900 p-2 rounded-lg">
                <FileText className="h-5 w-5 text-white" />
              </div>
              <span className="font-bold text-xl text-slate-900" style={{ fontFamily: 'Chivo, sans-serif' }}>
                Open Evidence
              </span>
            </div>
            <Button 
              onClick={login}
              className="bg-slate-900 text-white hover:bg-slate-800 rounded-full px-6"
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
              <h1 
                className="text-4xl sm:text-5xl lg:text-6xl font-bold text-slate-900 leading-tight"
                style={{ fontFamily: 'Chivo, sans-serif', letterSpacing: '-0.02em' }}
              >
                AI-Powered IRB Protocols & Grant Applications
              </h1>
              <p className="mt-6 text-lg text-slate-600 max-w-xl">
                Transform your research credentials into professionally written IRB protocols 
                and grant applications. Powered by GPT-5.2, designed for physicians and medical researchers.
              </p>
              
              <div className="mt-8 flex flex-wrap gap-4">
                <Button 
                  onClick={login}
                  size="lg"
                  className="bg-slate-900 text-white hover:bg-slate-800 rounded-full px-8 py-6 text-lg"
                  data-testid="hero-get-started-btn"
                >
                  Get Started Free
                  <ArrowRight className="ml-2 h-5 w-5" />
                </Button>
              </div>

              <div className="mt-10 flex flex-wrap gap-6">
                {benefits.map((benefit, index) => (
                  <div key={index} className="flex items-center gap-2 text-slate-600">
                    <span className="text-teal-600">{benefit.icon}</span>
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
              <div className="relative rounded-2xl overflow-hidden shadow-2xl">
                <img 
                  src="https://images.unsplash.com/photo-1652787542567-f86c0b4c0269?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjY2NjV8MHwxfHNlYXJjaHw0fHxtZWRpY2FsJTIwcmVzZWFyY2hlciUyMHdyaXRpbmd8ZW58MHx8fHwxNzcxODU5OTkzfDA&ixlib=rb-4.1.0&q=85"
                  alt="Medical researcher writing"
                  className="w-full h-auto"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-white/80 to-transparent" />
              </div>
              
              {/* Floating card */}
              <div className="absolute -bottom-6 -left-6 bg-white rounded-xl shadow-lg p-4 border border-slate-200">
                <div className="flex items-center gap-3">
                  <div className="bg-teal-100 p-2 rounded-lg">
                    <CheckCircle className="h-5 w-5 text-teal-600" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-slate-900">NPI Verified</p>
                    <p className="text-xs text-slate-500">Credentials confirmed</p>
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
            <h2 
              className="text-3xl sm:text-4xl font-bold text-slate-900"
              style={{ fontFamily: 'Chivo, sans-serif' }}
            >
              Everything You Need
            </h2>
            <p className="mt-4 text-lg text-slate-600 max-w-2xl mx-auto">
              From IRB protocols to NIH grants, create professional research documents in minutes.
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
                <div className="bg-blue-100 w-12 h-12 rounded-lg flex items-center justify-center text-blue-600 mb-4">
                  {feature.icon}
                </div>
                <h3 className="text-lg font-semibold text-slate-900 mb-2" style={{ fontFamily: 'Chivo, sans-serif' }}>
                  {feature.title}
                </h3>
                <p className="text-slate-600 text-sm">
                  {feature.description}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Grant Types Section */}
      <section className="py-20 bg-slate-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid lg:grid-cols-2 gap-12 items-center">
            <div>
              <h2 
                className="text-3xl sm:text-4xl font-bold text-slate-900 mb-6"
                style={{ fontFamily: 'Chivo, sans-serif' }}
              >
                Supported Grant Types
              </h2>
              <div className="space-y-4">
                {[
                  { name: 'NIH R01', desc: 'Research Project Grant - Full proposals up to 12 pages' },
                  { name: 'NIH R21', desc: 'Exploratory/Developmental Research Grant' },
                  { name: 'NIH K Awards', desc: 'Career Development Awards for researchers' },
                  { name: 'NSF Grants', desc: 'National Science Foundation research funding' },
                  { name: 'Foundation Grants', desc: 'Private foundation and nonprofit funding' },
                  { name: 'Custom Grants', desc: 'Upload your own grant requirements' }
                ].map((grant, index) => (
                  <div key={index} className="flex items-start gap-3 p-4 bg-white rounded-lg border border-slate-200">
                    <CheckCircle className="h-5 w-5 text-teal-600 mt-0.5 flex-shrink-0" />
                    <div>
                      <p className="font-medium text-slate-900">{grant.name}</p>
                      <p className="text-sm text-slate-600">{grant.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
            <div className="relative">
              <img 
                src="https://images.unsplash.com/photo-1748280317551-affaec88027d?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjY2NjV8MHwxfHNlYXJjaHwxfHxtZWRpY2FsJTIwcmVzZWFyY2hlciUyMHdyaXRpbmd8ZW58MHx8fHwxNzcxODU5OTkzfDA&ixlib=rb-4.1.0&q=85"
                alt="Scientist writing notes"
                className="rounded-2xl shadow-xl"
              />
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-slate-900">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 
            className="text-3xl sm:text-4xl font-bold text-white mb-6"
            style={{ fontFamily: 'Chivo, sans-serif' }}
          >
            Start Writing Better Research Documents Today
          </h2>
          <p className="text-slate-400 text-lg mb-8 max-w-2xl mx-auto">
            Join physicians and researchers who are saving hours on their IRB protocols and grant applications.
          </p>
          <Button 
            onClick={login}
            size="lg"
            className="bg-white text-slate-900 hover:bg-slate-100 rounded-full px-8 py-6 text-lg"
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
              <div className="bg-slate-900 p-2 rounded-lg">
                <FileText className="h-4 w-4 text-white" />
              </div>
              <span className="font-semibold text-slate-900">Open Evidence</span>
            </div>
            <p className="text-sm text-slate-500">
              © 2025 Open Evidence. All rights reserved.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
