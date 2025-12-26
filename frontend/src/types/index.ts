// User types
export interface User {
  id: string;
  email: string;
  full_name: string;
  role: 'admin' | 'analyst' | 'trainee' | 'viewer';
  is_active: boolean;
  is_verified: boolean;
  mfa_enabled: boolean;
  created_at: string;
  last_login?: string;
}

// Auth types
export interface LoginRequest {
  username: string;
  password: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
}

// Dashboard types
export interface DashboardMetrics {
  active_threats: number;
  blocked_attacks: number;
  system_health: number;
  ai_detection_rate: number;
  training_completion: number;
  vulnerability_score: number;
  total_assets: number;
  critical_vulnerabilities: number;
}

export interface ActivityItem {
  id: string;
  type: string;
  title: string;
  description: string;
  severity?: string;
  timestamp: string;
  user?: string;
  metadata?: Record<string, unknown>;
}

export interface AIInsight {
  id: string;
  type: 'recommendation' | 'alert' | 'prediction';
  priority: 'critical' | 'high' | 'medium' | 'low';
  title: string;
  description: string;
  action?: string;
  related_items?: string[];
  created_at: string;
}

export interface GlobalThreatData {
  source_lat: number;
  source_lng: number;
  target_lat: number;
  target_lng: number;
  source_country: string;
  target_country: string;
  threat_type: string;
  severity: string;
  count: number;
}

// Threat types
export type ThreatSeverity = 'critical' | 'high' | 'medium' | 'low' | 'info';
export type ThreatStatus = 'active' | 'investigating' | 'contained' | 'resolved' | 'false_positive';

export interface Threat {
  id: string;
  name: string;
  description?: string;
  severity: ThreatSeverity;
  threat_type: string;
  status: ThreatStatus;
  source_ip?: string;
  source_country?: string;
  target_ip?: string;
  ai_analysis?: string;
  ai_confidence_score?: string;
  ai_recommendations?: string[];
  detected_at: string;
  resolved_at?: string;
}

// Simulation types
export type SimulationStatus = 'draft' | 'scheduled' | 'running' | 'paused' | 'completed' | 'failed' | 'cancelled';
export type ScenarioType = 'ransomware' | 'phishing' | 'ddos' | 'sql_injection' | 'zero_day' | 'apt' | 'social_engineering' | 'insider_threat' | 'malware' | 'custom';

export interface Simulation {
  id: string;
  name: string;
  description?: string;
  scenario_type: ScenarioType;
  status: SimulationStatus;
  progress_percentage: string;
  configuration?: Record<string, unknown>;
  created_by: string;
  created_at: string;
  started_at?: string;
  completed_at?: string;
}

export interface ScenarioTemplate {
  id: string;
  name: string;
  description: string;
  scenario_type: ScenarioType;
  difficulty: string;
  estimated_duration_minutes: number;
  attack_steps: Array<{
    step: number;
    action: string;
    mitre: string;
  }>;
  default_configuration: Record<string, unknown>;
}

// Chat types
export interface ChatMessage {
  id: string;
  session_id: string;
  role: 'user' | 'assistant';
  content: string;
  tokens_used?: number;
  created_at: string;
}

export interface ChatSession {
  id: string;
  title?: string;
  context_type?: string;
  message_count: number;
  created_at: string;
  last_message_at?: string;
}

// Training types
export interface TrainingPath {
  id: string;
  name: string;
  description: string;
  category: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  estimated_hours: number;
  modules: Array<{
    id: string;
    name: string;
    description: string;
    duration_minutes: number;
  }>;
  skills: string[];
  icon: string;
  color: string;
}

export interface CTFChallenge {
  id: string;
  name: string;
  description: string;
  category: string;
  difficulty: 'beginner' | 'intermediate' | 'advanced' | 'expert';
  points: number;
  solve_count: number;
  tags: string[];
}

// Vulnerability types
export type VulnerabilitySeverity = 'critical' | 'high' | 'medium' | 'low';
export type VulnerabilityStatus = 'open' | 'in_progress' | 'resolved' | 'accepted' | 'false_positive';

export interface Vulnerability {
  id: string;
  cve_id?: string;
  cwe_id?: string;
  title: string;
  description?: string;
  severity: VulnerabilitySeverity;
  cvss_score?: number;
  status: VulnerabilityStatus;
  affected_asset_id?: string;
  ai_recommendation?: string;
  discovered_at: string;
  resolved_at?: string;
}

// Asset types
export interface Asset {
  id: string;
  name: string;
  asset_type: string;
  ip_address?: string;
  hostname?: string;
  os?: string;
  criticality: 'critical' | 'high' | 'medium' | 'low';
  status: 'active' | 'inactive' | 'maintenance' | 'decommissioned';
  vulnerability_count: string;
  risk_score?: string;
}
