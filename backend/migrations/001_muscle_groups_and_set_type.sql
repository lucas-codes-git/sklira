-- migration-statement
ALTER TABLE sets
ADD COLUMN IF NOT EXISTS set_type VARCHAR(10) NOT NULL DEFAULT 'working'
-- migration-statement
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conname = 'ck_sets_set_type'
          AND conrelid = 'sets'::regclass
    ) THEN
        ALTER TABLE sets
        ADD CONSTRAINT ck_sets_set_type
        CHECK (set_type IN ('warmup', 'working', 'failure'));
    END IF;
END;
$$
-- migration-statement
INSERT INTO muscle_groups (id, slug, name)
VALUES
    ('10000000-0000-4000-8000-000000000001', 'chest', 'Chest'),
    ('10000000-0000-4000-8000-000000000002', 'back', 'Back'),
    ('10000000-0000-4000-8000-000000000003', 'shoulders', 'Shoulders'),
    ('10000000-0000-4000-8000-000000000004', 'biceps', 'Biceps'),
    ('10000000-0000-4000-8000-000000000005', 'triceps', 'Triceps'),
    ('10000000-0000-4000-8000-000000000006', 'forearms', 'Forearms'),
    ('10000000-0000-4000-8000-000000000007', 'core', 'Core'),
    ('10000000-0000-4000-8000-000000000008', 'glutes', 'Glutes'),
    ('10000000-0000-4000-8000-000000000009', 'quadriceps', 'Quadriceps'),
    ('10000000-0000-4000-8000-000000000010', 'hamstrings', 'Hamstrings'),
    ('10000000-0000-4000-8000-000000000011', 'calves', 'Calves')
ON CONFLICT (slug) DO NOTHING
