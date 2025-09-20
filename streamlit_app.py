# streamlit_app.py
import streamlit as st
import requests
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import json
import time
import re
import io
from io import BytesIO
import base64
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
import fitz  # PyMuPDF
import docx2txt
import tempfile
import os

# Download NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

# Page configuration
st.set_page_config(
    page_title="AI Recruiter Pro | Innomatics",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS with animations
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        font-family: 'Inter', sans-serif;
        color: white;
    }
    
    .glass-container {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 25px;
        margin: 15px 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        transition: all 0.3s ease;
    }
    
    .glass-container:hover {
        transform: translateY(-5px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.4);
    }
    
    .gradient-text {
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1, #96ceb4);
        background-size: 300% 300%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: gradient 3s ease infinite;
        font-weight: 800;
    }
    
    @keyframes gradient {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .file-upload-success {
        background: rgba(46, 204, 113, 0.2);
        border: 2px solid #2ecc71;
        border-radius: 15px;
        padding: 20px;
        margin: 15px 0;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.02); }
        100% { transform: scale(1); }
    }
    
    .stButton>button {
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4);
        border: none;
        border-radius: 25px;
        color: white;
        font-weight: 600;
        padding: 12px 30px;
        transition: all 0.3s ease;
        width: 100%;
    }
    
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
    }
    
    .job-card {
        background: rgba(255, 255, 255, 0.08);
        border-radius: 15px;
        padding: 20px;
        margin: 10px 0;
        border-left: 4px solid #4ecdc4;
        transition: all 0.3s ease;
    }
    
    .job-card:hover {
        background: rgba(255, 255, 255, 0.12);
        transform: translateX(5px);
    }
    
    .match-badge {
        background: rgba(46, 204, 113, 0.2);
        padding: 8px 15px;
        border-radius: 15px;
        color: #2ecc71;
        font-weight: bold;
        font-size: 1rem;
    }
    
    .medium-match {
        background: rgba(243, 156, 18, 0.2);
        color: #f39c12;
    }
    
    .low-match {
        background: rgba(231, 76, 60, 0.2);
        color: #e74c3c;
    }
    
    .skill-match {
        background: rgba(46, 204, 113, 0.2);
        padding: 5px 10px;
        border-radius: 10px;
        margin: 3px;
        display: inline-block;
        color: #2ecc71;
    }
    
    .skill-missing {
        background: rgba(231, 76, 60, 0.2);
        padding: 5px 10px;
        border-radius: 10px;
        margin: 3px;
        display: inline-block;
        color: #e74c3c;
    }
    
    .progress-bar {
        height: 10px;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 5px;
        overflow: hidden;
        margin: 10px 0;
    }
    
    .progress-fill {
        height: 100%;
        border-radius: 5px;
        transition: width 0.5s ease;
    }
    
    .search-container {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 20px;
        margin: 20px 0;
    }
    
    .stTextInput>div>div>input {
        background: rgba(255, 255, 255, 0.1);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.2);
        border-radius: 10px;
        padding: 12px;
    }
    
    .result-count {
        color: #4ecdc4;
        font-weight: bold;
        font-size: 1.2rem;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)

# Sample data for demonstration
SAMPLE_JOBS = [
    {"title": "Senior Data Scientist", "company": "TechInnovate", "match": 85, "skills": ["Python", "ML", "SQL", "TensorFlow"], "location": "San Francisco", "type": "Full-time"},
    {"title": "Frontend Developer", "company": "WebSolutions Inc", "match": 92, "skills": ["React", "JavaScript", "CSS", "HTML5"], "location": "Remote", "type": "Full-time"},
    {"title": "DevOps Engineer", "company": "CloudTech", "match": 45, "skills": ["AWS", "Docker", "Kubernetes", "Jenkins"], "location": "New York", "type": "Contract"},
    {"title": "ML Engineer", "company": "AI Ventures", "match": 78, "skills": ["Python", "TensorFlow", "PyTorch", "Scikit-learn"], "location": "Austin", "type": "Full-time"},
    {"title": "Full Stack Developer", "company": "DigitalCraft", "match": 88, "skills": ["React", "Node.js", "MongoDB", "Express"], "location": "Chicago", "type": "Full-time"},
    {"title": "Data Analyst", "company": "DataCorp", "match": 65, "skills": ["SQL", "Python", "Excel", "Tableau"], "location": "Remote", "type": "Part-time"},
    {"title": "Backend Engineer", "company": "API Masters", "match": 82, "skills": ["Java", "Spring", "MySQL", "Redis"], "location": "Seattle", "type": "Full-time"}
]

# Common skills database for matching
COMMON_SKILLS = [
    'python', 'java', 'javascript', 'c++', 'c#', 'php', 'html', 'css', 
    'sql', 'nosql', 'mongodb', 'mysql', 'postgresql', 'aws', 'azure', 
    'google cloud', 'docker', 'kubernetes', 'jenkins', 'git', 'react', 
    'angular', 'vue', 'node.js', 'express', 'django', 'flask', 'spring', 
    'machine learning', 'ai', 'deep learning', 'nlp', 'computer vision', 
    'data analysis', 'tableau', 'power bi', 'excel', 'r', 'tensorflow', 
    'pytorch', 'scikit-learn', 'project management', 'agile', 'scrum', 
    'leadership', 'communication', 'problem solving', 'collaboration',
    'analytical', 'adaptability', 'social', 'go', 'hadoop', 'kafka',
    'spark', 'hive', 'pig', 'cassandra', 'redis', 'elasticsearch', 'kibana',
    'logstash', 'ansible', 'terraform', 'chef', 'puppet', 'linux', 'unix',
    'bash', 'shell scripting', 'networking', 'security', 'cybersecurity',
    'devops', 'ci/cd', 'rest api', 'graphql', 'soap', 'microservices',
    'serverless', 'lambda', 'ec2', 's3', 'rds', 'dynamodb', 'redshift',
    'bigquery', 'bigtable', 'dataflow', 'dataproc', 'cloud functions',
    'cloud run', 'cloud storage', 'cloud sql', 'firestore', 'firebase',
    'heroku', 'vercel', 'netlify', 'digitalocean', 'linode', 'vultr',
    'wordpress', 'shopify', 'magento', 'woocommerce', 'drupal', 'joomla',
    'android', 'ios', 'swift', 'kotlin', 'flutter', 'react native', 'xamarin',
    'ionic', 'cordova', 'phonegap', 'unity', 'unreal engine', 'blender',
    'maya', '3ds max', 'photoshop', 'illustrator', 'premiere pro', 'after effects',
    'figma', 'sketch', 'adobe xd', 'invision', 'zeplin', 'marvel', 'framer',
    'webflow', 'bubble', 'wix', 'squarespace', 'weebly', 'shopify', 'wordpress',
    'seo', 'sem', 'google analytics', 'google tag manager', 'google ads',
    'facebook ads', 'instagram marketing', 'twitter marketing', 'linkedin marketing',
    'email marketing', 'content marketing', 'inbound marketing', 'growth hacking',
    'product management', 'product development', 'user research', 'user experience',
    'user interface', 'usability testing', 'a/b testing', 'data science',
    'data engineering', 'data visualization', 'business intelligence', 'etl',
    'data warehousing', 'data mining', 'statistics', 'probability', 'calculus',
    'linear algebra', 'optimization', 'operations research', 'supply chain',
    'logistics', 'inventory management', 'procurement', 'vendor management',
    'accounting', 'finance', 'investment', 'banking', 'insurance', 'real estate',
    'healthcare', 'pharmaceutical', 'biotechnology', 'medical devices', 'clinical',
    'regulatory affairs', 'quality assurance', 'quality control', 'manufacturing',
    'production', 'operations', 'maintenance', 'reliability', 'safety', 'environmental',
    'sustainability', 'corporate social responsibility', 'human resources',
    'talent acquisition', 'training', 'development', 'compensation', 'benefits',
    'performance management', 'employee relations', 'diversity', 'inclusion',
    'equity', 'legal', 'compliance', 'risk management', 'audit', 'tax', 'treasury',
    'investor relations', 'public relations', 'corporate communications', 'government',
    'public policy', 'advocacy', 'lobbying', 'nonprofit', 'philanthropy', 'education',
    'teaching', 'research', 'academia', 'journalism', 'media', 'publishing',
    'broadcasting', 'entertainment', 'gaming', 'sports', 'hospitality', 'tourism',
    'restaurant', 'food', 'beverage', 'retail', 'ecommerce', 'fashion', 'luxury',
    'automotive', 'aerospace', 'defense', 'energy', 'oil', 'gas', 'renewable',
    'utilities', 'telecommunications', 'transportation', 'logistics', 'construction',
    'architecture', 'engineering', 'design', 'art', 'music', 'film', 'television',
    'theater', 'dance', 'photography', 'writing', 'editing', 'translation',
    'interpretation', 'customer service', 'technical support', 'help desk',
    'it support', 'network administration', 'system administration', 'database',
    'administration', 'security administration', 'cloud administration', 'devops',
    'engineering', 'software development', 'web development', 'mobile development',
    'game development', 'embedded systems', 'firmware', 'hardware', 'electronics',
    'electrical engineering', 'mechanical engineering', 'civil engineering',
    'chemical engineering', 'biomedical engineering', 'industrial engineering',
    'materials science', 'physics', 'chemistry', 'biology', 'geology', 'meteorology',
    'oceanography', 'astronomy', 'astrophysics', 'cosmology', 'mathematics',
    'computer science', 'information technology', 'information systems', 'cybersecurity',
    'digital forensics', 'ethical hacking', 'penetration testing', 'vulnerability',
    'assessment', 'risk assessment', 'business analysis', 'systems analysis',
    'process improvement', 'lean', 'six sigma', 'quality management', 'project',
    'program management', 'portfolio management', 'change management', 'strategy',
    'consulting', 'advisory', 'coaching', 'mentoring', 'facilitation', 'mediation',
    'negotiation', 'conflict resolution', 'decision making', 'critical thinking',
    'creativity', 'innovation', 'entrepreneurship', 'startups', 'venture capital',
    'private equity', 'mergers', 'acquisitions', 'investment banking', 'corporate',
    'development', 'business development', 'sales', 'account management', 'key account',
    'management', 'partner management', 'channel management', 'alliance management',
    'marketing', 'digital marketing', 'content marketing', 'social media', 'community',
    'management', 'product marketing', 'brand management', 'public relations',
    'event management', 'trade shows', 'conferences', 'webinars', 'podcasting',
    'video production', 'graphic design', 'motion graphics', 'animation', 'illustration',
    'ui design', 'ux design', 'interaction design', 'service design', 'design thinking',
    'human centered design', 'design systems', 'prototyping', 'wireframing', 'storyboarding',
    'user flows', 'information architecture', 'content strategy', 'copywriting', 'technical',
    'writing', 'documentation', 'training', 'instructional design', 'elearning', 'lms',
    'knowledge management', 'content management', 'digital asset management', 'records',
    'management', 'archiving', 'preservation', 'curation', 'librarianship', 'research',
    'data analysis', 'statistical analysis', 'qualitative research', 'quantitative research',
    'market research', 'competitive intelligence', 'business intelligence', 'data science',
    'machine learning', 'artificial intelligence', 'natural language processing', 'computer',
    'vision', 'robotics', 'automation', 'iot', 'blockchain', 'cryptocurrency', 'nft',
    'web3', 'metaverse', 'ar', 'vr', 'xr', 'quantum computing', 'edge computing', 'cloud',
    'computing', 'distributed systems', 'parallel computing', 'high performance computing',
    'supercomputing', 'grid computing', 'cluster computing', 'fog computing', 'mist',
    'computing', 'serverless computing', 'function as a service', 'platform as a service',
    'infrastructure as a service', 'software as a service', 'containerization', 'virtualization',
    'microservices', 'api', 'rest', 'graphql', 'grpc', 'soap', 'xml', 'json', 'yaml',
    'protobuf', 'avro', 'thrift', 'message queues', 'kafka', 'rabbitmq', 'activemq',
    'zeromq', 'redis', 'memcached', 'etcd', 'zookeeper', 'consul', 'vault', 'nomad',
    'kubernetes', 'docker', 'containerd', 'rkt', 'podman', 'lxc', 'lxd', 'openvz',
    'virtualbox', 'vmware', 'hyper-v', 'kvm', 'xen', 'qemu', 'proxmox', 'provisioning',
    'configuration management', 'ansible', 'chef', 'puppet', 'saltstack', 'terraform',
    'packer', 'vagrant', 'cloudformation', 'terraform', 'pulumi', 'crossplane', 'gitops',
    'argo', 'flux', 'jenkins', 'gitlab', 'github', 'bitbucket', 'circleci', 'travis',
    'teamcity', 'bamboo', 'drone', 'tekton', 'spinnaker', 'codefresh', 'harness', 'octopus',
    'deploy', 'monitoring', 'logging', 'tracing', 'metrics', 'alerting', 'observability',
    'prometheus', 'grafana', 'loki', 'tempo', 'jaeger', 'zipkin', 'opentelemetry',
    'elasticsearch', 'logstash', 'kibana', 'splunk', 'datadog', 'newrelic', 'appdynamics',
    'dynatrace', 'sumologic', 'sentry', 'rollbar', 'bugsnag', 'airbrake', 'honeycomb',
    'lightstep', 'signalfx', 'wavefront', 'circonus', 'netdata', 'zabbix', 'nagios',
    'icinga', 'prtg', 'solarwinds', 'manageengine', 'opsgenie', 'pagerduty', 'victorops',
    'oncall', 'incident management', 'problem management', 'change management', 'itil',
    'cobit', 'iso', 'soc', 'pci', 'hipaa', 'gdpr', 'ccpa', 'ferpa', 'glba', 'sox',
    'sarbanes-oxley', 'basel', 'dodd-frank', 'cfpb', 'sec', 'finra', 'fincen', 'ofac',
    'fca', 'pcaob', 'aicpa', 'gaap', 'ifrs', 'fasb', 'iasb', 'sec', 'edgar', 'xbrl',
    'sec filings', '10-k', '10-q', '8-k', 'proxy', 'annual report', 'quarterly report',
    'earnings', 'guidance', 'analyst', 'rating', 'upgrade', 'downgrade', 'initiation',
    'coverage', 'target price', 'eps', 'pe', 'pb', 'ps', 'ev', 'ebitda', 'roic', 'roce',
    'roe', 'roa', 'gross margin', 'operating margin', 'net margin', 'ebit', 'ebitda',
    'free cash flow', 'operating cash flow', 'investing cash flow', 'financing cash flow',
    'working capital', 'current ratio', 'quick ratio', 'debt to equity', 'debt to assets',
    'interest coverage', 'asset turnover', 'inventory turnover', 'receivables turnover',
    'payables turnover', 'days sales outstanding', 'days inventory outstanding', 'days',
    'payables outstanding', 'cash conversion cycle', 'economic value added', 'market',
    'value added', 'balanced scorecard', 'kpi', 'okr', 'kri', 'kci', 'kqi', 'sla', 'slo',
    'sli', 'error budget', 'burn rate', 'run rate', 'cac', 'ltr', 'ltv', 'arpa', 'arr',
    'mrr', 'nr', 'churn', 'retention', 'engagement', 'activation', 'acquisition', 'referral',
    'revenue', 'revenue growth', 'revenue retention', 'revenue churn', 'gross revenue',
    'net revenue', 'deferred revenue', 'recognized revenue', 'revenue recognition',
    'asc 606', 'ifrs 15', 'cost of revenue', 'cost of goods sold', 'cogs', 'gross profit',
    'operating expenses', 'sg&a', 'r&d', 'marketing', 'sales', 'general', 'administrative',
    'research', 'development', 'engineering', 'product', 'design', 'customer success',
    'support', 'operations', 'finance', 'legal', 'hr', 'it', 'facilities', 'depreciation',
    'amortization', 'stock based compensation', 'sbc', 'restructuring', 'impairment',
    'goodwill', 'intangible assets', 'tangible assets', 'current assets', 'non-current',
    'assets', 'cash', 'cash equivalents', 'short-term investments', 'accounts receivable',
    'inventory', 'prepaid expenses', 'property plant equipment', 'ppe', 'long-term',
    'investments', 'goodwill', 'intangible assets', 'other assets', 'current liabilities',
    'non-current liabilities', 'accounts payable', 'accrued expenses', 'deferred revenue',
    'short-term debt', 'long-term debt', 'deferred tax liabilities', 'other liabilities',
    'equity', 'common stock', 'preferred stock', 'additional paid-in capital', 'apic',
    'retained earnings', 'treasury stock', 'accumulated other comprehensive income', 'aoci',
    'non-controlling interest', 'nci', 'minority interest', 'cash flow', 'operating',
    'activities', 'investing activities', 'financing activities', 'net change in cash',
    'free cash flow', 'fcff', 'fcfe', 'dividends', 'share repurchases', 'issuances',
    'stock options', 'warrants', 'convertible notes', 'safes', 'priced rounds', 'seed',
    'series a', 'series b', 'series c', 'series d', 'series e', 'series f', 'series g',
    'series h', 'series i', 'series j', 'ipo', 'direct listing', 'spac', 'merger',
    'acquisition', 'lbo', 'mbo', 'buyout', 'recapitalization', 'restructuring', 'bankruptcy',
    'liquidation', 'dissolution', 'winding up', 'administration', 'receivership', 'cva',
    'company voluntary arrangement', 'scheme of arrangement', 'takeover', 'tender offer',
    'proxy fight', 'activist', 'hedge fund', 'private equity', 'venture capital', 'angel',
    'investor', 'accredited investor', 'qualified purchaser', 'sophisticated investor',
    'retail investor', 'institutional investor', 'pension fund', 'endowment', 'foundation',
    'family office', 'sovereign wealth fund', 'hedge fund', 'mutual fund', 'etf', 'index',
    'fund', 'active fund', 'passive fund', 'quant fund', 'algorithmic trading', 'high',
    'frequency trading', 'market making', 'arbitrage', 'statistical arbitrage', 'pairs',
    'trading', 'mean reversion', 'momentum', 'value', 'growth', 'quality', 'low volatility',
    'dividend', 'buyback', 'esg', 'sri', 'impact investing', 'thematic investing', 'factor',
    'investing', 'smart beta', 'alternative investments', 'real estate', 'private equity',
    'venture capital', 'hedge funds', 'commodities', 'infrastructure', 'timber', 'farmland',
    'art', 'wine', 'collectibles', 'cryptocurrencies', 'nfts', 'staking', 'yield farming',
    'liquidity mining', 'defi', 'cefi', 'cex', 'dex', 'amm', 'liquidity pool', 'impermanent',
    'loss', 'slippage', 'gas fees', 'transaction fees', 'network fees', 'mining', 'staking',
    'validation', 'consensus', 'proof of work', 'proof of stake', 'proof of authority',
    'proof of history', 'proof of elapsed time', 'proof of capacity', 'proof of burn',
    'proof of weight', 'byzantine fault tolerance', 'practical byzantine fault tolerance',
    'delegated proof of stake', 'liquid proof of stake', 'nominated proof of stake',
    'hybrid consensus', 'directed acyclic graph', 'blockchain', 'distributed ledger',
    'technology', 'dlt', 'permissioned', 'permissionless', 'public', 'private', 'consortium',
    'federated', 'hybrid', 'sidechain', 'state channel', 'plasma', 'rollup', 'optimistic',
    'rollup', 'zk rollup', 'validium', 'volition', 'sharding', 'parachain', 'bridge',
    'oracle', 'smart contract', 'token', 'coin', 'utility token', 'security token',
    'governance token', 'nft', 'fungible token', 'non-fungible token', 'semi-fungible',
    'token', 'metadata', 'ipfs', 'arweave', 'filecoin', 'sia', 'storj', 'swarm', 'dat',
    'hypercore', 'holochain', 'bitcoin', 'ethereum', 'binance smart chain', 'solana',
    'cardano', 'polkadot', 'cosmos', 'avalanche', 'polygon', 'fantom', 'harmony', 'algorand',
    'tezos', 'eos', 'tron', 'neo', 'waves', 'zilliqa', 'ontology', 'vechain', 'chainlink',
    'filecoin', 'helium', 'theta', 'flow', 'near', 'elrond', 'terra', 'kusama', 'matic',
    'arbitrum', 'optimism', 'starknet', 'zksync', 'loopring', 'immutable x', 'ronin',
    'axie infinity', 'sandbox', 'decentraland', 'cryptovoxels', 'somnium space', 'nifty',
    'island', 'superworld', 'upland', 'earth2', 'secondlife', 'roblox', 'minecraft',
    'fortnite', 'unity', 'unreal engine', 'webgl', 'three.js', 'babylon.js', 'playcanvas',
    'armory', 'godot', 'cryengine', 'amazon lumberyard', 'source', 'frostbite', 'creation',
    'engine', 'rage', 'anvil', 'dunia', 'glacier', 'phoenix', 'vision', 'prism', 'snowdrop',
    'void', 'diesel', 'iron', 'leadwerks', 'torque', 'jmonkeyengine', 'ogre', 'irrlicht',
    'horde3d', 'panda3d', 'blender game engine', 'copperlicht', 'klayge', 'openscenegraph',
    'osg', 'openmw', 'gemini', 'uranium', 'esenthel', 'shiva', 'shiva3d', 'shiva3d',
    'shiva3d', 'shiva3d', 'shiva3d', 'shiva3d', 'shiva3d', 'shiva3d', 'shiva3d', 'shiva3d'
]

def animated_header():
    col1, col2 = st.columns([3, 1])
    with col1:
        st.markdown("""
        <h1 class='gradient-text' style='font-size: 3.5rem; margin-bottom: 0;'>
            🚀 AI Recruiter Pro Dashboard
        </h1>
        <p style='color: #ccc; font-size: 1.2rem;'>
            Smart Hiring Platform 
        </p>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div style='text-align: center; font-size: 3rem; animation: float 3s ease-in-out infinite;'>
            ⚡
        </div>
        """, unsafe_allow_html=True)

def extract_text_from_file(file):
    """Extract text from uploaded file (PDF, DOCX, TXT)"""
    text = ""
    
    try:
        if file.type == "application/pdf":
            # Extract text from PDF using PyMuPDF
            with fitz.open(stream=file.read(), filetype="pdf") as doc:
                for page in doc:
                    text += page.get_text()
                    
        elif file.type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document":
            # Extract text from DOCX using docx2txt
            text = docx2txt.process(file)
            
        elif file.type == "text/plain":
            # Read text file directly
            text = str(file.read(), "utf-8")
            
    except Exception as e:
        st.error(f"Error extracting text from file: {e}")
        return None
        
    return text

def extract_skills(text):
    """Extract skills from text using common skills database"""
    if not text:
        return []
    
    text_lower = text.lower()
    found_skills = []
    
    for skill in COMMON_SKILLS:
        if re.search(r'\b' + re.escape(skill) + r'\b', text_lower):
            found_skills.append(skill)
    
    return found_skills

def extract_job_details(text):
    """Extract job details from job description text"""
    if not text:
        return {"title": "Unknown", "required_skills": [], "preferred_skills": []}
    
    text_lower = text.lower()
    
    # Try to extract job title (simple heuristic)
    title = "Unknown Position"
    title_patterns = [
        r"position:\s*([^\n]+)",
        r"job title:\s*([^\n]+)",
        r"role:\s*([^\n]+)",
        r"title:\s*([^\n]+)",
        r"hiring\s+for\s+([^\n]+)",
    ]
    
    for pattern in title_patterns:
        match = re.search(pattern, text_lower, re.IGNORECASE)
        if match:
            title = match.group(1).strip()
            break
    
    # Extract skills from job description
    required_skills = []
    preferred_skills = []
    
    # Look for required skills section
    required_section_patterns = [
        r"required skills[:\-](.?)(?=preferred|desired|qualifications|$)",
        r"must have[:\-](.?)(?=nice to have|preferred|desired|qualifications|$)",
        r"essential skills[:\-](.?)(?=preferred|desired|qualifications|$)",
    ]
    
    preferred_section_patterns = [
        r"preferred skills[:\-](.?)(?=required|qualifications|$)",
        r"nice to have[:\-](.?)(?=required|qualifications|$)",
        r"desired skills[:\-](.?)(?=required|qualifications|$)",
    ]
    
    # Extract from required section
    for pattern in required_section_patterns:
        match = re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL)
        if match:
            section_text = match.group(1)
            required_skills = extract_skills(section_text)
            break
    
    # Extract from preferred section
    for pattern in preferred_section_patterns:
        match = re.search(pattern, text_lower, re.IGNORECASE | re.DOTALL)
        if match:
            section_text = match.group(1)
            preferred_skills = extract_skills(section_text)
            break
    
    # If no sections found, extract from entire text
    if not required_skills and not preferred_skills:
        all_skills = extract_skills(text_lower)
        required_skills = all_skills  # Assume all are required if no sections found
    
    return {
        "title": title,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills
    }

def calculate_match_score(resume_skills, job_required_skills, job_preferred_skills):
    """Calculate match score between resume and job description"""
    if not job_required_skills and not job_preferred_skills:
        return 0
    
    # Calculate required skills match
    required_match = 0
    if job_required_skills:
        matched_required = set(resume_skills) & set(job_required_skills)
        required_match = len(matched_required) / len(job_required_skills)
    
    # Calculate preferred skills match
    preferred_match = 0
    if job_preferred_skills:
        matched_preferred = set(resume_skills) & set(job_preferred_skills)
        preferred_match = len(matched_preferred) / len(job_preferred_skills)
    
    # Weighted score (70% required, 30% preferred)
    if job_required_skills and job_preferred_skills:
        total_score = (required_match * 0.7) + (preferred_match * 0.3)
    elif job_required_skills:
        total_score = required_match
    else:
        total_score = preferred_match
    
    return round(total_score * 100, 2)

def get_match_verdict(score):
    """Get verdict based on match score"""
    if score >= 80:
        return "High Suitability", "#2ecc71"
    elif score >= 50:
        return "Medium Suitability", "#f39c12"
    else:
        return "Low Suitability", "#e74c3c"

def display_file_upload_feedback():
    """Show visual feedback for uploaded files"""
    if 'resume_file' in st.session_state and st.session_state.resume_file is not None:
        st.markdown(f"""
        <div class='file-upload-success'>
            <h3 style='color: #2ecc71; margin: 0;'>✅ Resume Uploaded Successfully!</h3>
            <p style='color: #ddd; margin: 5px 0;'>📄 File: {st.session_state.resume_file.name}</p>
            <p style='color: #2ecc71; margin: 0;'>Ready for analysis</p>
        </div>
        """, unsafe_allow_html=True)
    
    if 'jd_file' in st.session_state and st.session_state.jd_file is not None:
        st.markdown(f"""
        <div class='file-upload-success'>
            <h3 style='color: #2ecc71; margin: 0;'>✅ Job Description Uploaded Successfully!</h3>
            <p style='color: #ddd; margin: 5px 0;'>📋 File: {st.session_state.jd_file.name}</p>
            <p style='color: #2ecc71; margin: 0;'>Ready for matching</p>
        </div>
        """, unsafe_allow_html=True)

def display_job_card(job, index):
    """Display a single job card with match information"""
    verdict, color = get_match_verdict(job['match'])
    
    st.markdown(f"""
    <div class='job-card'>
        <div style='display: flex; justify-content: space-between; align-items: center;'>
            <h3 style='margin: 0; color: white;'>{job['title']}</h3>
            <span class='match-badge' style='background-color: rgba({int(color[1:3], 16)}, {int(color[3:5], 16)}, {int(color[5:7], 16)}, 0.2); color: {color};'>
                {job['match']}% Match
            </span>
        </div>
        <p style='color: #ccc; margin: 5px 0;'><strong>{job['company']}</strong> • {job['location']} • {job['type']}</p>
        <p style='color: {color}; margin: 5px 0; font-weight: 600;'>{verdict}</p>
        
        <div class='progress-bar'>
            <div class='progress-fill' style='width: {job['match']}%; background: {color};'></div>
        </div>
        
        <div style='margin-top: 15px;'>
            <p style='color: #ddd; margin-bottom: 8px;'><strong>Key Skills:</strong></p>
    """, unsafe_allow_html=True)
    
    # Display skills
    col1, col2 = st.columns(2)
    with col1:
        for skill in job['skills'][:len(job['skills'])//2]:
            st.markdown(f"<span class='skill-match'>{skill}</span>", unsafe_allow_html=True)
    with col2:
        for skill in job['skills'][len(job['skills'])//2:]:
            st.markdown(f"<span class='skill-match'>{skill}</span>", unsafe_allow_html=True)
    
    st.markdown("</div></div>", unsafe_allow_html=True)
    
    # Apply button
    if st.button(f"Apply Now →", key=f"apply_{index}"):
        st.success(f"Application submitted for {job['title']} at {job['company']}!")
        time.sleep(1)
        st.rerun()

def display_search_results(search_query=None):
    """Display job search results with clear visibility"""
    if search_query:
        filtered_jobs = [job for job in SAMPLE_JOBS 
                        if search_query.lower() in job['title'].lower() or 
                        search_query.lower() in job['company'].lower() or
                        any(search_query.lower() in skill.lower() for skill in job['skills'])]
        
        if filtered_jobs:
            st.markdown(f"""
            <div class='result-count'>
                🔍 Found {len(filtered_jobs)} jobs matching "{search_query}"
            </div>
            """, unsafe_allow_html=True)
            
            for i, job in enumerate(filtered_jobs):
                display_job_card(job, i)
        else:
            st.warning(f"No jobs found matching '{search_query}'. Try a different search term.")
            
            # Show some sample jobs as suggestions
            st.info("💡 Try searching for: Data Scientist, Developer, Engineer, Analyst, etc.")
            
            st.markdown("""
            <div style='text-align: center; padding: 30px; color: #ccc;'>
                <h3>🎯 Popular Job Categories</h3>
                <div style='display: flex; justify-content: center; flex-wrap: wrap; gap: 10px; margin: 20px 0;'>
                    <span class='skill-match'>Data Science</span>
                    <span class='skill-match'>Web Development</span>
                    <span class='skill-match'>DevOps</span>
                    <span class='skill-match'>Machine Learning</span>
                    <span class='skill-match'>Backend</span>
                    <span class='skill-match'>Frontend</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        # Display all jobs if no search query
        st.markdown(f"""
        <div class='result-count'>
            📋 Showing all {len(SAMPLE_JOBS)} available jobs
        </div>
        """, unsafe_allow_html=True)
        
        for i, job in enumerate(SAMPLE_JOBS):
            display_job_card(job, i)

def main():
    """Main application function"""
    animated_header()
    
    # Initialize session state
    if 'resume_file' not in st.session_state:
        st.session_state.resume_file = None
    if 'jd_file' not in st.session_state:
        st.session_state.jd_file = None
    if 'resume_text' not in st.session_state:
        st.session_state.resume_text = None
    if 'jd_text' not in st.session_state:
        st.session_state.jd_text = None
    if 'resume_skills' not in st.session_state:
        st.session_state.resume_skills = []
    if 'job_details' not in st.session_state:
        st.session_state.job_details = {}
    
    # Main layout
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("""
        <div class='glass-container'>
            <h2 style='color: white;'>📁 Upload Files</h2>
            <p style='color: #ccc;'>Upload your resume and job description to get started</p>
        </div>
        """, unsafe_allow_html=True)
        
        # File uploaders
        resume_file = st.file_uploader("Upload Resume (PDF, DOCX, TXT)", 
                                     type=['pdf', 'docx', 'txt'],
                                     key='resume_uploader')
        
        jd_file = st.file_uploader("Upload Job Description (PDF, DOCX, TXT)", 
                                 type=['pdf', 'docx', 'txt'],
                                 key='jd_uploader')
        
        if resume_file:
            st.session_state.resume_file = resume_file
            st.session_state.resume_text = extract_text_from_file(resume_file)
            if st.session_state.resume_text:
                st.session_state.resume_skills = extract_skills(st.session_state.resume_text)
        
        if jd_file:
            st.session_state.jd_file = jd_file
            st.session_state.jd_text = extract_text_from_file(jd_file)
            if st.session_state.jd_text:
                st.session_state.job_details = extract_job_details(st.session_state.jd_text)
        
        # Display file upload feedback
        display_file_upload_feedback()
        
        # Analyze button
        if st.button("🚀 Analyze Match", use_container_width=True):
            if st.session_state.resume_text and st.session_state.jd_text:
                match_score = calculate_match_score(
                    st.session_state.resume_skills,
                    st.session_state.job_details.get('required_skills', []),
                    st.session_state.job_details.get('preferred_skills', [])
                )
                
                verdict, color = get_match_verdict(match_score)
                
                st.markdown(f"""
                <div class='glass-container' style='text-align: center;'>
                    <h2 style='color: {color};'>Match Score: {match_score}%</h2>
                    <p style='color: {color}; font-size: 1.2rem; font-weight: 600;'>{verdict}</p>
                    
                    <div class='progress-bar'>
                        <div class='progress-fill' style='width: {match_score}%; background: {color};'></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # Display skills analysis
                st.markdown("""
                <div class='glass-container'>
                    <h3 style='color: white;'>🔍 Skills Analysis</h3>
                """, unsafe_allow_html=True)
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("*✅ Your Skills:*")
                    for skill in st.session_state.resume_skills[:10]:
                        st.markdown(f"<span class='skill-match'>{skill}</span>", unsafe_allow_html=True)
                
                with col2:
                    st.markdown("*🎯 Required Skills:*")
                    required_skills = st.session_state.job_details.get('required_skills', [])
                    for skill in required_skills[:10]:
                        if skill in st.session_state.resume_skills:
                            st.markdown(f"<span class='skill-match'>{skill}</span>", unsafe_allow_html=True)
                        else:
                            st.markdown(f"<span class='skill-missing'>{skill}</span>", unsafe_allow_html=True)
                
            else:
                st.warning("Please upload both resume and job description files.")
    
    with col2:
        st.markdown("""
        <div class='glass-container'>
            <h2 style='color: white;'>🔍 Job Search</h2>
            <p style='color: #ccc;'>Find your perfect job match from our database</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Search functionality
        search_container = st.container()
        with search_container:
            col1, col2 = st.columns([3, 1])
            with col1:
                search_query = st.text_input("Search jobs by title, company, or skills:", 
                                           placeholder="e.g., Data Scientist, Python, Remote...")
            with col2:
                st.markdown("<br>", unsafe_allow_html=True)
                if st.button("🔍 Search", use_container_width=True):
                    pass
        
        # Display search results
        display_search_results(search_query)

# Run the app
if __name__ == "__main__":
    main()