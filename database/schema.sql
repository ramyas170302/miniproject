
-- ==========================================
-- 1. DEPARTMENTS TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    email TEXT NOT NULL,
    description TEXT
);


-- ==========================================
-- 2. USERS TABLE
-- Stores both citizens and managers
-- ==========================================

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,

    role TEXT NOT NULL
        CHECK (role IN ('citizen', 'manager')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- ==========================================
-- 3. COMPLAINTS TABLE
-- ==========================================

CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    -- Citizen information
    user_id INTEGER,
    citizen_name TEXT NOT NULL,
    citizen_email TEXT NOT NULL,

    -- Complaint information
    category TEXT NOT NULL,
    description TEXT NOT NULL,

    -- Department information
    department_id INTEGER,

    -- AI priority classification
    priority TEXT DEFAULT 'Medium'
        CHECK (priority IN ('High', 'Medium', 'Low')),

    priority_reason TEXT,

    -- Complaint status
    status TEXT DEFAULT 'Pending'
        CHECK (status IN ('Pending', 'In Progress', 'Resolved')),

    -- Date and time
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id)
        REFERENCES users(id),

    FOREIGN KEY (department_id)
        REFERENCES departments(id)
);


-- ==========================================
-- 4. INDEXES FOR FASTER SEARCHING
-- ==========================================

CREATE INDEX IF NOT EXISTS idx_users_email
ON users(email);

CREATE INDEX IF NOT EXISTS idx_complaints_user
ON complaints(user_id);

CREATE INDEX IF NOT EXISTS idx_complaints_priority
ON complaints(priority);

CREATE INDEX IF NOT EXISTS idx_complaints_status
ON complaints(status);

CREATE INDEX IF NOT EXISTS idx_complaints_created
ON complaints(created_at);
