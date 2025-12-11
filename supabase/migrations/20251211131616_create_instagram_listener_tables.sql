/*
  # Modernização HumaniQ Pulse - Instagram & LinkedIn Listener
  
  1. Nova estrutura de tabelas
    - `monitored_posts` - Posts encontrados e monitorados
    - `comment_history` - Histórico de comentários feitos
    - `listener_config` - Configurações dos listeners
    - `blacklist` - Blacklist de concorrentes
    - `notifications` - Sistema de notificações
    - `analytics` - Métricas e analytics em tempo real
    
  2. Segurança
    - RLS habilitado em todas as tabelas
    - Políticas para usuários autenticados
    - Políticas para public (API key)
    
  3. Features
    - Timestamps automáticos
    - Soft delete
    - Full-text search
    - Indexes otimizados
*/

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =============================================
-- MONITORED POSTS (Instagram & LinkedIn)
-- =============================================
CREATE TABLE IF NOT EXISTS monitored_posts (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform VARCHAR(20) NOT NULL CHECK (platform IN ('instagram', 'linkedin')),
  post_id VARCHAR(255) NOT NULL,
  url TEXT NOT NULL,
  author VARCHAR(255),
  username VARCHAR(255),
  caption TEXT,
  keywords_found TEXT[] DEFAULT '{}',
  is_competitor BOOLEAN DEFAULT false,
  commented BOOLEAN DEFAULT false,
  comment_id VARCHAR(255),
  found_at TIMESTAMPTZ DEFAULT now(),
  commented_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now(),
  deleted_at TIMESTAMPTZ,
  
  UNIQUE(platform, post_id)
);

-- Index for performance
CREATE INDEX IF NOT EXISTS idx_monitored_posts_platform ON monitored_posts(platform);
CREATE INDEX IF NOT EXISTS idx_monitored_posts_commented ON monitored_posts(commented) WHERE deleted_at IS NULL;
CREATE INDEX IF NOT EXISTS idx_monitored_posts_found_at ON monitored_posts(found_at DESC);
CREATE INDEX IF NOT EXISTS idx_monitored_posts_keywords ON monitored_posts USING GIN(keywords_found);

-- Full-text search index
CREATE INDEX IF NOT EXISTS idx_monitored_posts_search ON monitored_posts USING GIN(to_tsvector('portuguese', coalesce(caption, '')));

-- =============================================
-- COMMENT HISTORY
-- =============================================
CREATE TABLE IF NOT EXISTS comment_history (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform VARCHAR(20) NOT NULL CHECK (platform IN ('instagram', 'linkedin')),
  post_id UUID REFERENCES monitored_posts(id) ON DELETE SET NULL,
  post_url TEXT,
  comment_id VARCHAR(255),
  comment_text TEXT NOT NULL,
  template_used VARCHAR(100),
  status VARCHAR(50) DEFAULT 'success',
  error_message TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  deleted_at TIMESTAMPTZ
);

-- Indexes
CREATE INDEX IF NOT EXISTS idx_comment_history_platform ON comment_history(platform);
CREATE INDEX IF NOT EXISTS idx_comment_history_created_at ON comment_history(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_comment_history_status ON comment_history(status);

-- =============================================
-- LISTENER CONFIG
-- =============================================
CREATE TABLE IF NOT EXISTS listener_config (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform VARCHAR(20) NOT NULL UNIQUE CHECK (platform IN ('instagram', 'linkedin')),
  enabled BOOLEAN DEFAULT false,
  keywords TEXT[] DEFAULT '{}',
  hashtags TEXT[] DEFAULT '{}',
  search_queries TEXT[] DEFAULT '{}',
  delay_between_searches INTEGER DEFAULT 600,
  delay_between_comments INTEGER DEFAULT 1800,
  max_comments_per_day INTEGER DEFAULT 10,
  max_posts_per_search INTEGER DEFAULT 20,
  retroactive_days INTEGER DEFAULT 14,
  config JSONB DEFAULT '{}',
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- Insert default configs
INSERT INTO listener_config (platform, enabled, keywords, hashtags, max_comments_per_day) VALUES
  ('instagram', false, 
   ARRAY['nova nr01', 'riscos psicossociais', 'saúde mental trabalho']::TEXT[],
   ARRAY['NR01', 'novaNR01', 'riscospsicossociais', 'saudemental', 'SST']::TEXT[],
   10),
  ('linkedin', false,
   ARRAY['nova nr01', 'riscos psicossociais', 'mapeamento psicossocial']::TEXT[],
   ARRAY[]::TEXT[],
   15)
ON CONFLICT (platform) DO NOTHING;

-- =============================================
-- BLACKLIST
-- =============================================
CREATE TABLE IF NOT EXISTS blacklist (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform VARCHAR(20) NOT NULL CHECK (platform IN ('instagram', 'linkedin')),
  type VARCHAR(20) NOT NULL CHECK (type IN ('username', 'keyword')),
  value TEXT NOT NULL,
  reason TEXT,
  created_at TIMESTAMPTZ DEFAULT now(),
  created_by VARCHAR(255),
  
  UNIQUE(platform, type, value)
);

-- Index
CREATE INDEX IF NOT EXISTS idx_blacklist_platform_type ON blacklist(platform, type);

-- =============================================
-- NOTIFICATIONS
-- =============================================
CREATE TABLE IF NOT EXISTS notifications (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform VARCHAR(20) NOT NULL,
  type VARCHAR(50) NOT NULL,
  title TEXT NOT NULL,
  message TEXT NOT NULL,
  data JSONB DEFAULT '{}',
  read BOOLEAN DEFAULT false,
  created_at TIMESTAMPTZ DEFAULT now()
);

-- Index
CREATE INDEX IF NOT EXISTS idx_notifications_created_at ON notifications(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_notifications_read ON notifications(read);

-- =============================================
-- ANALYTICS
-- =============================================
CREATE TABLE IF NOT EXISTS analytics (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  platform VARCHAR(20) NOT NULL,
  event_type VARCHAR(50) NOT NULL,
  metric_name VARCHAR(100) NOT NULL,
  metric_value NUMERIC DEFAULT 0,
  metadata JSONB DEFAULT '{}',
  timestamp TIMESTAMPTZ DEFAULT now()
);

-- Index for time-series queries
CREATE INDEX IF NOT EXISTS idx_analytics_timestamp ON analytics(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_analytics_platform_event ON analytics(platform, event_type);

-- =============================================
-- ROW LEVEL SECURITY (RLS)
-- =============================================

-- Enable RLS on all tables
ALTER TABLE monitored_posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE comment_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE listener_config ENABLE ROW LEVEL SECURITY;
ALTER TABLE blacklist ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE analytics ENABLE ROW LEVEL SECURITY;

-- Public policies (for API key access)
CREATE POLICY "Allow public read on monitored_posts"
  ON monitored_posts FOR SELECT
  TO public
  USING (deleted_at IS NULL);

CREATE POLICY "Allow public insert on monitored_posts"
  ON monitored_posts FOR INSERT
  TO public
  WITH CHECK (true);

CREATE POLICY "Allow public update on monitored_posts"
  ON monitored_posts FOR UPDATE
  TO public
  USING (deleted_at IS NULL)
  WITH CHECK (true);

CREATE POLICY "Allow public read on comment_history"
  ON comment_history FOR SELECT
  TO public
  USING (deleted_at IS NULL);

CREATE POLICY "Allow public insert on comment_history"
  ON comment_history FOR INSERT
  TO public
  WITH CHECK (true);

CREATE POLICY "Allow public read/update on listener_config"
  ON listener_config FOR ALL
  TO public
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Allow public all on blacklist"
  ON blacklist FOR ALL
  TO public
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Allow public all on notifications"
  ON notifications FOR ALL
  TO public
  USING (true)
  WITH CHECK (true);

CREATE POLICY "Allow public all on analytics"
  ON analytics FOR ALL
  TO public
  USING (true)
  WITH CHECK (true);

-- =============================================
-- TRIGGERS
-- =============================================

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_monitored_posts_updated_at
  BEFORE UPDATE ON monitored_posts
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_listener_config_updated_at
  BEFORE UPDATE ON listener_config
  FOR EACH ROW
  EXECUTE FUNCTION update_updated_at_column();

-- =============================================
-- VIEWS (para queries otimizadas)
-- =============================================

-- View: Posts pendentes de comentário
CREATE OR REPLACE VIEW pending_posts AS
SELECT 
  p.*,
  EXTRACT(EPOCH FROM (now() - p.found_at)) / 3600 AS hours_since_found
FROM monitored_posts p
WHERE 
  p.commented = false 
  AND p.is_competitor = false
  AND p.deleted_at IS NULL
ORDER BY p.found_at ASC;

-- View: Estatísticas diárias
CREATE OR REPLACE VIEW daily_stats AS
SELECT 
  platform,
  date_trunc('day', created_at) AS date,
  COUNT(*) FILTER (WHERE commented = true) AS comments_made,
  COUNT(*) AS posts_found,
  COUNT(*) FILTER (WHERE is_competitor = true) AS competitors_blocked,
  AVG(EXTRACT(EPOCH FROM (commented_at - found_at)) / 3600) AS avg_hours_to_comment
FROM monitored_posts
WHERE deleted_at IS NULL
GROUP BY platform, date_trunc('day', created_at)
ORDER BY date DESC;

-- View: Top keywords
CREATE OR REPLACE VIEW top_keywords AS
SELECT 
  platform,
  unnest(keywords_found) AS keyword,
  COUNT(*) AS frequency
FROM monitored_posts
WHERE deleted_at IS NULL
GROUP BY platform, keyword
ORDER BY frequency DESC
LIMIT 20;
