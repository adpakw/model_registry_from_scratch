-- +goose Up
-- +goose StatementBegin
CREATE TABLE IF NOT EXISTS models (
    id UUID PRIMARY KEY,
    name TEXT NOT NULL,
    version TEXT NOT NULL,
    team TEXT NOT NULL,
    description TEXT,
    status TEXT NOT NULL DEFAULT 'development',
    tag TEXT,
    type TEXT NOT NULL,
    extension TEXT NOT NULL,
    metadata TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    is_active BOOLEAN NOT NULL DEFAULT TRUE
);
-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
SELECT 'down SQL query';
-- +goose StatementEnd
