-- =====================================================
-- TABLA PRINCIPAL: Sesiones de clase
-- Copia y pega este SQL en Supabase > SQL Editor
-- =====================================================

CREATE TABLE IF NOT EXISTS class_sessions (
  id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
  class_number INTEGER NOT NULL CHECK (class_number BETWEEN 1 AND 12),
  status TEXT NOT NULL CHECK (status IN ('hecha', 'cancelada')),
  reason TEXT,
  session_date DATE NOT NULL DEFAULT CURRENT_DATE,
  month_year TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Índices para consultas rápidas por mes
CREATE INDEX IF NOT EXISTS idx_class_sessions_month_year 
  ON class_sessions (month_year);

CREATE INDEX IF NOT EXISTS idx_class_sessions_date 
  ON class_sessions (session_date);

-- Habilitar acceso público (Row Level Security desactivado para uso personal)
ALTER TABLE class_sessions ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Allow all for anon" ON class_sessions
  FOR ALL TO anon
  USING (true)
  WITH CHECK (true);
